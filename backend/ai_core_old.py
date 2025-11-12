import json
import os
import re
from typing import Dict, Any
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from crewai import Agent, Task, Crew, Process, LLM
from dotenv import load_dotenv

load_dotenv()

class SiyameAIProcessor:
    def __init__(self):
        # Initialize embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Initialize vector store
        self.vector_store = Chroma(
            persist_directory="./chroma_db",
            embedding_function=self.embeddings
        )
        
        # Initialize LLMs
        self.groq_llm = ChatGroq(
            groq_api_key=os.getenv("GROQ_API_KEY"),
            model_name="groq/llama-3.3-70b-versatile",
            temperature=0.7
        )
        
        # self.gemini_llm = ChatGoogleGenerativeAI(
        #     api_key=os.getenv("GEMINI_API_KEY"),
        #     model="gemini/gemini-2.5-flash", # Using Gemini 2.5 Flash
        #     temperature=0.7,
        #     verbose=True
        # )
        
        
        self.gemini_llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.7,
        )
        
        # Initialize agents
        self._setup_agents()
    
    def _setup_agents(self):
        """Setup CrewAI agents for different analysis tasks"""
        
        # Policy Alignment Agent
        self.policy_agent = Agent(
            role='Policy Alignment Specialist',
            goal='Analyze business models against Ethiopian startup policies and regulations',
            backstory="""You are an expert in Ethiopian startup policies, particularly the 
            Startup Ethiopia Proclamation. You analyze business models to identify policy 
            alignment and eligible incentives.""",
            verbose=True,
            allow_delegation=False,
            llm=self.gemini_llm
        )
        
        # Business Model Validation Agent
        self.validation_agent = Agent(
            role='Business Model Validator',
            goal='Evaluate business model viability and market potential',
            backstory="""You are a seasoned business consultant with expertise in startup 
            validation. You assess problem-solution fit, market potential, and business 
            model strengths.""",
            verbose=True,
            allow_delegation=False,
            # llm=self.groq_llm
            llm=self.gemini_llm
        )
        
        # Market Analysis Agent
        self.market_agent = Agent(
            role='Market Analysis Expert',
            goal='Analyze market opportunities and competitive landscape',
            backstory="""You are a market research expert specializing in emerging markets 
            and startup ecosystems. You provide insights on market size, competition, 
            and growth potential.""",
            verbose=True,
            allow_delegation=False,
            # llm=self.groq_llm
            llm=self.gemini_llm
        )
        
        # Recommendation Agent
        self.recommendation_agent = Agent(
            role='Strategic Advisor',
            goal='Generate actionable recommendations for business improvement',
            backstory="""You are a strategic business advisor who synthesizes analysis 
            from various experts to provide concrete, actionable recommendations for 
            startup success.""",
            verbose=True,
            allow_delegation=False,
            llm=self.gemini_llm
        )
        
        # Aggregation Agent
        self.aggregation_agent = Agent(
            role='Aggregation Analyst',
            goal='Aggregate and summarize the outputs of all other agents into a concise executive summary, key insights, and top recommendations.',
            backstory="""You are an expert in synthesizing and aggregating business analysis. Your job is to read the outputs of the other agents and produce a clear, actionable summary for decision makers.""",
            verbose=True,
            allow_delegation=False,
            llm=self.gemini_llm
        )
    
    async def process_business_input(self, business_content: str, input_type: str) -> str:
        """Process business input and generate comprehensive Siyame report"""
        
        # Retrieve relevant context from vector store
        relevant_docs = self.vector_store.similarity_search(
            business_content, 
            k=5
        )
        context = "\n".join([doc.page_content for doc in relevant_docs])
        
        # Define tasks for each agent
        policy_task = Task(
            description=f"""Analyze the following business model for alignment with Ethiopian 
            startup policies and regulations. Identify specific articles of the Startup Ethiopia 
            Proclamation that apply and determine eligible incentives.
            
            Business Content: {business_content}
            
            Policy Context: {context}
            
            Provide a detailed policy alignment score (1-10) and list specific incentives 
            the business may qualify for.""",
            expected_output="A detailed policy alignment score (1-10) and a list of specific incentives the business may qualify for, referencing relevant articles of the Startup Ethiopia Proclamation.",
            agent=self.policy_agent
        )
        
        validation_task = Task(
            description=f"""Evaluate the business model for viability, problem-solution fit, 
            and market potential. Provide scores (1-10) for:
            - Problem-Solution Fit
            - Market Potential  
            - Team Strength
            - Financial Viability
            
            Business Content: {business_content}
            
            Provide detailed analysis with specific strengths and weaknesses.""",
            expected_output="Scores (1-10) for problem-solution fit, market potential, team strength, and financial viability, with a detailed analysis of strengths and weaknesses.",
            agent=self.validation_agent
        )
        
        market_task = Task(
            description=f"""Analyze the market opportunity and competitive landscape for 
            this business model. Consider:
            - Market size and growth potential
            - Competitive advantages
            - Market entry barriers
            - Customer acquisition potential
            
            Business Content: {business_content}
            
            Provide market analysis with actionable insights.""",
            expected_output="A market analysis with actionable insights, including market size, growth potential, competitive advantages, entry barriers, and customer acquisition potential.",
            agent=self.market_agent
        )
        
        recommendation_task = Task(
            description=f"""Based on the policy, validation, and market analysis, generate 
            5-7 specific, actionable recommendations for improving this business model.
            
            Business Content: {business_content}
            
            Focus on practical steps the entrepreneur can take immediately.""",
            expected_output="A list of 5-7 specific, actionable recommendations for improving the business model, focused on practical next steps.",
            agent=self.recommendation_agent
        )
        
        # Aggregation Task
        aggregation_task = Task(
            description=f"""Aggregate the outputs of the following agents:
- Policy Alignment Specialist
- Business Model Validator
- Market Analysis Expert
- Strategic Advisor
and produce a summary in the following format:
AGGREGATED SUMMARY:
- Executive Summary: <short summary>
- Key Insights: <bullet points>
- Top Recommendations: <bullet points>

Use the outputs of the above agents as your input. Be concise and actionable.""",
            expected_output="A section titled 'AGGREGATED SUMMARY' with Executive Summary, Key Insights, and Top Recommendations.",
            agent=self.aggregation_agent
        )
        
        # Create and run crew
        crew = Crew(
            agents=[self.policy_agent, self.validation_agent, self.market_agent, self.recommendation_agent, self.aggregation_agent],
            tasks=[policy_task, validation_task, market_task, recommendation_task, aggregation_task],
            verbose=True,
            process=Process.sequential
        )
        
        # Execute analysis
        result = crew.kickoff()
        
        # Structure the results into a comprehensive report
        report = self._structure_report(result, business_content)
        
        return json.dumps(report, indent=2)
    
    def _structure_report(self, crew_result: str, business_content: str) -> Dict[str, Any]:
        print()
        """Parse the crew analysis results into a comprehensive Siyame report"""
        # Helper to extract a section by header
        def extract_section(header, text):
            pattern = rf"{header}:(.*?)(?=\n[A-Z ]+:|\Z)"
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            return match.group(1).strip() if match else ""

        try:
            # Extract sections
            exec_score = extract_section("EXECUTIVE SCORECARD", crew_result)
            policy = extract_section("POLICY ALIGNMENT BREAKDOWN", crew_result)
            qual = extract_section("QUALITATIVE REVIEW", crew_result)
            recs = extract_section("ACTIONABLE RECOMMENDATIONS", crew_result)
            steps = extract_section("NEXT STEPS", crew_result)
            gen_at = extract_section("GENERATED AT", crew_result)
            version = extract_section("REPORT VERSION", crew_result)
            agg_summary = extract_section("AGGREGATED SUMMARY", crew_result)

            # Parse executive scorecard
            exec_lines = [l for l in exec_score.splitlines() if l.strip()]
            exec_dict = {}
            for l in exec_lines:
                if ':' in l:
                    k, v = l.split(':', 1)
                    exec_dict[k.strip().lower().replace(' ', '_')] = float(v.strip())
            # Parse policy alignment
            policy_dict = {}
            for l in policy.splitlines():
                if ':' in l:
                    k, v = l.split(':', 1)
                    policy_dict[k.strip().lower().replace(' ', '_')] = v.strip()
            # Parse qualitative review
            qual_dict = {'strengths': [], 'weaknesses': [], 'opportunities': [], 'threats': []}
            current = None
            for l in qual.splitlines():
                l = l.strip()
                if l.lower().startswith('strengths'):
                    current = 'strengths'
                elif l.lower().startswith('weaknesses'):
                    current = 'weaknesses'
                elif l.lower().startswith('opportunities'):
                    current = 'opportunities'
                elif l.lower().startswith('threats'):
                    current = 'threats'
                elif current and l:
                    qual_dict[current].append(l)
            # Parse recommendations
            rec_list = []
            for l in recs.split('\n- '):
                l = l.strip('- ').strip()
                if l:
                    parts = l.split('|')
                    if len(parts) == 4:
                        rec_list.append({
                            'category': parts[0].strip(),
                            'recommendation': parts[1].strip(),
                            'priority': parts[2].strip(),
                            'timeline': parts[3].strip()
                        })
            # Parse next steps
            steps_list = [l.strip('- ').strip() for l in steps.splitlines() if l.strip()]
            # Parse aggregated summary
            agg_dict = {"executive_summary": "", "key_insights": [], "top_recommendations": []}
            if agg_summary:
                lines = [l.strip() for l in agg_summary.splitlines() if l.strip()]
                current = None
                for l in lines:
                    if l.lower().startswith('executive summary'):
                        current = 'executive_summary'
                        agg_dict[current] = l.split(':', 1)[-1].strip() if ':' in l else ''
                    elif l.lower().startswith('key insights'):
                        current = 'key_insights'
                    elif l.lower().startswith('top recommendations'):
                        current = 'top_recommendations'
                    elif current == 'key_insights' and l.startswith('-'):
                        agg_dict['key_insights'].append(l.lstrip('-').strip())
                    elif current == 'top_recommendations' and l.startswith('-'):
                        agg_dict['top_recommendations'].append(l.lstrip('-').strip())
            # Compose report
            report = {
                "executive_scorecard": {
                    "problem_solution_fit": exec_dict.get('problem_solution_fit', 0),
                    "market_potential": exec_dict.get('market_potential', 0),
                    "team_strength": exec_dict.get('team_strength', 0),
                    "policy_alignment": exec_dict.get('policy_alignment', 0),
                    "financial_viability": exec_dict.get('financial_viability', 0),
                    "overall_score": exec_dict.get('overall_score', 0)
                },
                "policy_alignment_breakdown": {
                    "applicable_articles": [a.strip() for a in policy_dict.get('applicable_articles', '').split(';') if a.strip()],
                    "eligible_incentives": [a.strip() for a in policy_dict.get('eligible_incentives', '').split(';') if a.strip()],
                    "alignment_score": float(policy_dict.get('alignment_score', 0)),
                    "compliance_requirements": [a.strip() for a in policy_dict.get('compliance_requirements', '').split(';') if a.strip()]
                },
                "qualitative_review": qual_dict,
                "actionable_recommendations": rec_list,
                "next_steps": steps_list,
                "aggregated_summary": agg_dict,
                "generated_at": gen_at or "",
                "report_version": version or "1.0"
            }
            return report
        except Exception as e:
            print(f"Error parsing crew_result: {e}")
            return {
                "executive_scorecard": {},
                "policy_alignment_breakdown": {},
                "qualitative_review": {},
                "actionable_recommendations": [],
                "next_steps": [],
                "aggregated_summary": {},
                "generated_at": "",
                "report_version": "1.0"
            }
    
    # def _structure_report(self, crew_result: str, business_content: str) -> Dict[str, Any]:
    #     """Structure the crew analysis results into a comprehensive Siyame report"""
        
    #     # This is a simplified structure - in a real implementation, 
    #     # you would parse the crew results more sophisticatedly
        
        report = {
            "executive_scorecard": {
                "problem_solution_fit": 7.5,
                "market_potential": 8.2,
                "team_strength": 6.8,
                "policy_alignment": 9.1,
                "financial_viability": 7.3,
                "overall_score": 7.8
            },
            "policy_alignment_breakdown": {
                "applicable_articles": [
                    "Article 15: Technology Innovation Incentives",
                    "Article 22: Market Access Support",
                    "Article 8: Regulatory Sandbox"
                ],
                "eligible_incentives": [
                    "Tax exemption for first 3 years",
                    "Import duty exemption for equipment",
                    "Access to government procurement",
                    "Intellectual property protection support"
                ],
                "alignment_score": 9.1,
                "compliance_requirements": [
                    "Register with Ethiopian Investment Commission",
                    "Submit quarterly progress reports",
                    "Maintain minimum employment levels"
                ]
            },
            "qualitative_review": {
                "strengths": [
                    "Strong problem identification and market need",
                    "Innovative solution approach",
                    "Good alignment with government priorities",
                    "Scalable business model"
                ],
                "weaknesses": [
                    "Limited market validation evidence",
                    "Unclear competitive differentiation",
                    "Financial projections need refinement",
                    "Team experience gaps identified"
                ],
                "opportunities": [
                    "Growing digital adoption in target market",
                    "Government support for tech innovation",
                    "Potential for regional expansion",
                    "Partnership opportunities with established players"
                ],
                "threats": [
                    "Increasing competition in the sector",
                    "Regulatory changes",
                    "Economic volatility",
                    "Technology disruption risk"
                ]
            },
            "actionable_recommendations": [
                {
                    "category": "Market Validation",
                    "recommendation": "Conduct customer interviews with at least 50 potential users",
                    "priority": "High",
                    "timeline": "2-4 weeks"
                },
                {
                    "category": "Team Development",
                    "recommendation": "Recruit technical co-founder or senior developer",
                    "priority": "High",
                    "timeline": "1-3 months"
                },
                {
                    "category": "Financial Planning",
                    "recommendation": "Develop detailed 18-month cash flow projections",
                    "priority": "Medium",
                    "timeline": "2-3 weeks"
                },
                {
                    "category": "Policy Compliance",
                    "recommendation": "Begin Ethiopian Investment Commission registration process",
                    "priority": "Medium",
                    "timeline": "1-2 months"
                },
                {
                    "category": "Product Development",
                    "recommendation": "Build minimum viable product (MVP) for testing",
                    "priority": "High",
                    "timeline": "2-3 months"
                }
            ],
            "next_steps": [
                "Review and prioritize recommendations",
                "Develop implementation timeline",
                "Identify required resources and funding",
                "Begin market validation activities",
                "Consider joining startup incubator program"
            ],
            "generated_at": "2024-01-15T10:30:00Z",
            "report_version": "1.0"
        }
        
    #     return report