import json
import os
import re
import datetime
from typing import Dict, Any, List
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
        """
        Initializes the SiyameAIProcessor, setting up embeddings, vector stores,
        and the language models for the agents.
        """
        # Initialize embeddings for document retrieval
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Initialize a Chroma vector store for semantic search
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
        
        self.gemini_llm = LLM(
            # model="gemini/gemini-1.5-flash-latest",
            model="gemini/gemini-2.0-flash",
            temperature=0.7,
        )
        
        # Setup the agents that will form the crew
        self._setup_agents()
    
    def _setup_agents(self):
        """
        Defines and initializes the CrewAI agents for each specialized analysis task.
        """
        
        # Agent 1: Specializes in Ethiopian startup policies
        self.policy_agent = Agent(
            role='Policy Alignment Specialist',
            goal='Analyze business models against Ethiopian startup policies and regulations, identifying alignment and incentives.',
            backstory="""You are an expert in Ethiopian startup policies, particularly the Startup Ethiopia Proclamation. Your role is to meticulously analyze business models to find alignment with national strategic goals and identify all eligible government incentives.""",
            verbose=True,
            allow_delegation=False,
            llm=self.gemini_llm
        )
        
        # Agent 2: Specializes in business model validation
        self.validation_agent = Agent(
            role='Business Model Validator',
            goal='Evaluate the viability, market potential, and overall strength of a business model.',
            backstory="""You are a seasoned business consultant with extensive experience in validating early-stage startups. You critically assess problem-solution fit, market potential, team capabilities, and financial viability to gauge a business's potential for success.""",
            verbose=True,
            allow_delegation=False,
            # llm=self.groq_llm
            llm=self.gemini_llm
        )
        
        # Agent 3: Specializes in market analysis
        self.market_agent = Agent(
            role='Market Analysis Expert',
            goal='Provide a deep analysis of market opportunities, competitive landscape, and strategic positioning.',
            backstory="""You are a market research expert specializing in emerging markets and technology startup ecosystems in Ethiopia. You deliver sharp, data-driven insights on market size, competition, and avenues for growth.""",
            verbose=True,
            allow_delegation=False,
            # llm=self.groq_llm
            llm=self.gemini_llm
        )
        
        # Agent 4: Specializes in generating strategic recommendations
        self.recommendation_agent = Agent(
            role='Strategic Advisor',
            goal='Generate concrete, actionable recommendations to improve the business.',
            backstory="""You are a strategic business advisor who translates complex analysis into clear, actionable steps. You synthesize findings from policy, validation, and market experts to provide a roadmap for startup success.""",
            verbose=True,
            allow_delegation=False,
            llm=self.gemini_llm
        )
        
        # Agent 5: The final report generator
        self.report_generator_agent = Agent(
            role='Final Report Generator',
            goal='Synthesize the analyses from all other agents into a single, comprehensive, and structured JSON report.',
            backstory="""You are an expert in data synthesis and reporting. Your function is to take the detailed analyses from the Policy, Validation, Market, and Strategy agents and aggregate them into a single, clean, and structured JSON document that provides a holistic view of the business.""",
            verbose=True,
            allow_delegation=False,
            llm=self.gemini_llm
        )
    
    async def process_business_input(self, business_content: str, input_type: str) -> str:
        """
        Processes a business input by running it through the CrewAI agents
        and returns a comprehensive JSON report.

        Args:
            business_content: A string describing the business idea or model.

        Returns:
            A JSON string representing the structured report.
        """
        
        # Retrieve relevant policy context from the vector store
        relevant_docs = self.vector_store.similarity_search(
            business_content, 
            k=5
        )
        context = "\n".join([doc.page_content for doc in relevant_docs])
        
        # --- Task Definitions ---

        # Task 1: Policy Analysis
        policy_task = Task(
            description=f"""Analyze the following business model for alignment with Ethiopian startup policies. Use the provided policy context. Identify applicable articles from the Startup Ethiopia Proclamation and list eligible incentives.
            
            Business Content: {business_content}
            Policy Context: {context}
            """,
            expected_output="A detailed analysis of policy alignment, including an alignment score (1-10), a list of applicable policy articles, eligible incentives, and any compliance requirements.",
            agent=self.policy_agent
        )
        
        # Task 2: Business Validation
        validation_task = Task(
            description=f"""Evaluate the core business model. Assess its viability, problem-solution fit, market potential, team strength, and financial viability.
            
            Business Content: {business_content}
            """,
            expected_output="A thorough evaluation with scores (1-10) for problem-solution fit, market potential, team strength, and financial viability. Include a qualitative review of strengths and weaknesses.",
            agent=self.validation_agent
        )
        
        # Task 3: Market Analysis
        market_task = Task(
            description=f"""Analyze the market opportunity and competitive landscape for this business.
            
            Business Content: {business_content}
            """,
            expected_output="A concise market analysis covering market size, growth potential, competitive advantages, and potential threats. Identify key opportunities.",
            agent=self.market_agent
        )
        
        # Task 4: Strategic Recommendations
        recommendation_task = Task(
            description=f"""Based on all the preceding analysis (i.e.context provided) by the other tasks, generate 5-7 specific, actionable recommendations for improving this business. For each recommendation, provide a category, priority, and suggested timeline. Also, outline the immediate next steps for the entrepreneur.
            
            Business Content: {business_content}
            """,
            context=[policy_task, validation_task, market_task],
            expected_output="A list of 5-7 specific, actionable recommendations, each with a category, priority (High, Medium, Low), and timeline. Also, provide a list of concrete next steps.",
            agent=self.recommendation_agent
        )

        # Task 5: Final Report Generation (The Aggregator)
        report_generation_task = Task(
            description=f"""Synthesize the findings from the policy, validation, market, and recommendation analyses into a complete JSON report. You must use the information from the context provided by the other tasks to fill in every field of the JSON structure.

            The final output MUST be a single, valid JSON object and nothing else.
            """,
            # The context parameter ensures this task gets the outputs of the previous tasks
            context=[policy_task, validation_task, market_task, recommendation_task],
            expected_output=f"""
            A single, valid JSON object formatted exactly as follows. Do not add any text before or after the JSON object.

            {{
                "executive_scorecard": {{
                    "problem_solution_fit": <float between 1.0 and 10.0>,
                    "market_potential": <float between 1.0 and 10.0>,
                    "team_strength": <float between 1.0 and 10.0>,
                    "policy_alignment": <float between 1.0 and 10.0>,
                    "financial_viability": <float between 1.0 and 10.0>,
                    "overall_score": <float, the calculated average of the other scores>
                }},
                "policy_alignment_breakdown": {{
                    "applicable_articles": ["<Article Title 1>", "<Article Title 2>", "..."],
                    "eligible_incentives": ["<Incentive 1>", "<Incentive 2>", "..."],
                    "alignment_score": <float between 1.0 and 10.0, same as in scorecard>,
                    "compliance_requirements": ["<Requirement 1>", "<Requirement 2>", "..."]
                }},
                "qualitative_review": {{
                    "strengths": ["<Strength 1>", "<Strength 2>", "..."],
                    "weaknesses": ["<Weakness 1>", "<Weakness 2>", "..."],
                    "opportunities": ["<Opportunity 1>", "<Opportunity 2>", "..."],
                    "threats": ["<Threat 1>", "<Threat 2>", "..."]
                }},
                "actionable_recommendations": [
                    {{
                        "category": "<e.g., Market Validation>",
                        "recommendation": "<Specific recommendation text>",
                        "priority": "<High, Medium, or Low>",
                        "timeline": "<e.g., 2-4 weeks>"
                    }}
                ],
                "next_steps": [
                    "<Next Step 1>",
                    "<Next Step 2>",
                    "..."
                ],
                "generated_at": "{datetime.datetime.now(datetime.timezone.utc).isoformat()}",
                "report_version": "1.0"
            }}
            """,
            agent=self.report_generator_agent
        )
        
        # Create and run the crew
        crew = Crew(
            agents=[
                self.policy_agent, 
                self.validation_agent, 
                self.market_agent, 
                self.recommendation_agent, 
                self.report_generator_agent
            ],
            tasks=[
                policy_task, 
                validation_task, 
                market_task, 
                recommendation_task, 
                report_generation_task
            ],
            verbose=True,
            process=Process.sequential
        )
        
        # Execute analysis. The result is a CrewOutput object.
        result = crew.kickoff()
        
        # Extract the raw string from the CrewOutput object before processing.
        raw_output = result.raw
        
        try:
            # Clean the result string to ensure it's valid JSON
            # The LLM might sometimes wrap the JSON in ```json ... ```
            json_match = re.search(r'\{.*\}', raw_output, re.DOTALL)
            if json_match:
                clean_json_str = json_match.group(0)
                # Use the structured report method to include business name and proper formatting
                structured_report = self._structure_report(clean_json_str, business_content)
                return json.dumps(structured_report, indent=2)
            else:
                # Fallback if no JSON object is found
                error_report = self._structure_report(raw_output, business_content)
                return json.dumps(error_report, indent=2)
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON from crew result: {e}")
            # Use structured report method even for errors to include business name
            error_report = self._structure_report(raw_output, business_content)
            return json.dumps(error_report, indent=2)

    def _structure_report(self, crew_result: str, business_content: str) -> Dict[str, Any]:
        """Parse the crew analysis results into a comprehensive Siyame report"""
        # Helper to extract a section by header
        def extract_section(header, text):
            pattern = rf"{header}:(.*?)(?=\n[A-Z ]+:|\\Z)"
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            return match.group(1).strip() if match else ""

        # Helper to extract business name from content
        def extract_business_name(content):
            # Look for common business name patterns
            lines = content.split('\n')
            for line in lines[:3]:  # Check first 3 lines
                line = line.strip()
                if line:
                    # Look for patterns like "We are developing [Business Name]"
                    # or "Our company [Business Name]" or just standalone business names
                    patterns = [
                        r'(?:We are developing|Our company|Our platform|Our app|Our service)\s+(?:called\s+)?["\']?([^"\']+)["\']?',
                        r'["\']([^"\']+(?:App|Platform|Service|Company|Inc|Ltd|LLC))["\']',
                        r'^([A-Z][a-zA-Z\s]+(?:App|Platform|Service|Company|Inc|Ltd|LLC))'
                    ]
                    for pattern in patterns:
                        match = re.search(pattern, line, re.IGNORECASE)
                        if match:
                            name = match.group(1).strip()
                            # Only return if it looks like a real business name
                            if len(name) > 2 and not name.lower() in ['the', 'our', 'we', 'this', 'that']:
                                return name
            
            # Don't use fallback - let the filename take precedence
            return "Business Analysis"

        try:
            # Extract business name
            business_name = extract_business_name(business_content)
            
            # Extract sections
            exec_summary = extract_section("EXECUTIVE SUMMARY", crew_result)
            key_insights = extract_section("KEY INSIGHTS", crew_result)
            top_recommendations = extract_section("TOP RECOMMENDATIONS", crew_result)
            
            # Parse the JSON structure
            try:
                report_data = json.loads(crew_result)
            except json.JSONDecodeError:
                # If JSON parsing fails, create a basic structure
                report_data = {
                    "executive_scorecard": {"overall_score": 0},
                    "policy_alignment_breakdown": {},
                    "qualitative_review": {},
                    "actionable_recommendations": [],
                    "next_steps": []
                }

            # Build the complete report structure
            report = {
                "business_name": business_name,
                "executive_scorecard": report_data.get("executive_scorecard", {}),
                "policy_alignment_breakdown": report_data.get("policy_alignment_breakdown", {}),
                "qualitative_review": report_data.get("qualitative_review", {}),
                "actionable_recommendations": report_data.get("actionable_recommendations", []),
                "next_steps": report_data.get("next_steps", []),
                "aggregated_summary": {
                    "executive_summary": exec_summary,
                    "key_insights": key_insights,
                    "top_recommendations": top_recommendations
                },
                "generated_at": report_data.get("generated_at", datetime.datetime.now(datetime.timezone.utc).isoformat()),
                "report_version": report_data.get("report_version", "1.0")
            }
            
            return report
            
        except Exception as e:
            print(f"Error structuring report: {e}")
            # Return a basic structure with business name
            return {
                "business_name": extract_business_name(business_content),
                "executive_scorecard": {"overall_score": 0},
                "policy_alignment_breakdown": {},
                "qualitative_review": {},
                "actionable_recommendations": [],
                "next_steps": [],
                "aggregated_summary": {
                    "executive_summary": "",
                    "key_insights": "",
                    "top_recommendations": ""
                },
                "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "report_version": "1.0"
            }
