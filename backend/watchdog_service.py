import os
import time
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from docx import Document

class KnowledgeBaseHandler(FileSystemEventHandler):
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vector_store = Chroma(
            persist_directory="./chroma_db",
            embedding_function=self.embeddings
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        # Debounce dictionary: file_path -> last processed timestamp
        self._last_processed = {}
        self._debounce_seconds = 2
        
    def on_created(self, event):
        if not event.is_directory:
            now = time.time()
            self._last_processed[event.src_path] = now
            print(f"New file added: {event.src_path}")
            self.process_file(event.src_path)
    
    def on_modified(self, event):
        if not event.is_directory:
            now = time.time()
            last_time = self._last_processed.get(event.src_path, 0)
            # If modified within debounce window after creation, skip
            if now - last_time < self._debounce_seconds:
                print(f"Skipping on_modified for {event.src_path} due to debounce.")
                return
            self._last_processed[event.src_path] = now
            print(f"File modified: {event.src_path}")
            # Remove old embeddings and add new ones
            self.remove_file_from_vector_store(event.src_path)
            self.process_file(event.src_path)
    
    def on_deleted(self, event):
        if not event.is_directory:
            print(f"File deleted: {event.src_path}")
            self.remove_file_from_vector_store(event.src_path)
    
    def process_file(self, file_path):
        """Process a file and add it to the vector store"""
        try:
            file_path = Path(file_path)
            extension = file_path.suffix.lower()
            
            # Extract text based on file type
            if extension == '.pdf':
                text = self._extract_from_pdf(file_path)
            elif extension == '.docx':
                text = self._extract_from_docx(file_path)
            elif extension == '.txt':
                text = self._extract_from_txt(file_path)
            else:
                print(f"Unsupported file format: {extension}")
                return
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            # Create metadata for each chunk
            metadatas = [
                {
                    "source": str(file_path),
                    "filename": file_path.name,
                    "chunk_index": i
                }
                for i in range(len(chunks))
            ]
            
            # Add to vector store
            self.vector_store.add_texts(
                texts=chunks,
                metadatas=metadatas
            )
            
            print(f"Successfully processed {file_path.name} with {len(chunks)} chunks")
            
        except Exception as e:
            print(f"Error processing file {file_path}: {str(e)}")
    
    def remove_file_from_vector_store(self, file_path):
        """Remove all chunks of a file from the vector store by matching metadata 'source' to file_path"""
        try:
            file_path = str(file_path)
            print(f"Removing embeddings for {file_path}")
            # Retrieve all documents and their metadata from the vector store
            collection = self.vector_store.get()
            ids_to_delete = []
            for idx, metadata in enumerate(collection.get('metadatas', [])):
                if metadata.get('source') == file_path:
                    ids_to_delete.append(collection['ids'][idx])
            if ids_to_delete:
                self.vector_store.delete(ids=ids_to_delete)
                print(f"Deleted {len(ids_to_delete)} vectors for {file_path}")
            else:
                print(f"No vectors found for {file_path}")
        except Exception as e:
            print(f"Error removing file from vector store: {str(e)}")
    
    def _extract_from_pdf(self, file_path):
        """Extract text from PDF file"""
        loader = PyPDFLoader(str(file_path))
        documents = loader.load()
        return "\n".join([doc.page_content for doc in documents])
    
    def _extract_from_docx(self, file_path):
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    def _extract_from_txt(self, file_path):
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()

def start_watchdog_service():
    """Start the watchdog service for monitoring knowledge base directory"""
    knowledge_base_dir = Path("knowledge_base")
    knowledge_base_dir.mkdir(exist_ok=True)
    
    # Initialize sample knowledge base files
    initialize_knowledge_base(knowledge_base_dir)
    
    # Start watchdog
    event_handler = KnowledgeBaseHandler()
    observer = Observer()
    observer.schedule(event_handler, str(knowledge_base_dir), recursive=True)
    observer.start()
    
    print(f"Watchdog service started for {knowledge_base_dir}")
    
    return observer

def initialize_knowledge_base(kb_dir: Path):
    """Initialize knowledge base with sample policy documents"""
    
    # Sample Startup Ethiopia Proclamation content
    startup_proclamation = """
STARTUP ETHIOPIA PROCLAMATION

Article 8: Regulatory Sandbox
The Commission may establish regulatory sandboxes to allow startups to test innovative products and services under relaxed regulatory requirements.

Article 15: Technology Innovation Incentives
Startups engaged in technology innovation shall be eligible for:
- Tax exemption for the first three years of operation
- Import duty exemption for equipment and machinery
- Access to government procurement opportunities

Article 22: Market Access Support  
The government shall facilitate market access for startups through:
- Preferential procurement policies
- Trade facilitation services
- Export promotion support

Article 29: Intellectual Property Protection
Startups shall receive expedited processing for:
- Patent applications
- Trademark registrations
- Copyright protections

PRIORITY SECTORS:
- Agriculture Technology (Agri-tech)
- Health Technology (Health-tech) 
- Financial Technology (Fintech)
- Green Technology and Renewable Energy
- Tourism and Hospitality Technology
- Education Technology (EdTech)
- E-commerce and Digital Platforms

ELIGIBILITY CRITERIA:
- Must be registered in Ethiopia
- Less than 5 years since incorporation
- Annual revenue less than 10 million ETB
- Employs fewer than 50 people
- Demonstrates innovation potential
"""
    
    # Sample business framework content
    business_framework = """
BUSINESS MODEL VALIDATION FRAMEWORK

1. PROBLEM-SOLUTION FIT
- Clear problem identification
- Target customer validation
- Solution effectiveness
- Market need verification

2. MARKET POTENTIAL ASSESSMENT
- Total Addressable Market (TAM)
- Serviceable Available Market (SAM)  
- Market growth rate
- Competitive landscape analysis

3. TEAM EVALUATION CRITERIA
- Founder-market fit
- Technical capabilities
- Business development skills
- Track record and experience

4. FINANCIAL VIABILITY INDICATORS
- Revenue model clarity
- Cost structure optimization
- Funding requirements
- Path to profitability

5. SCALABILITY FACTORS
- Business model scalability
- Technology infrastructure
- Operational efficiency
- Geographic expansion potential
"""
    
    # Save sample documents
    startup_proclamation_file = kb_dir / "startup_ethiopia_proclamation.txt"
    business_framework_file = kb_dir / "business_validation_framework.txt"
    
    if not startup_proclamation_file.exists():
        with open(startup_proclamation_file, 'w', encoding='utf-8') as f:
            f.write(startup_proclamation)
    
    if not business_framework_file.exists():
        with open(business_framework_file, 'w', encoding='utf-8') as f:
            f.write(business_framework)
    
    print("Knowledge base initialized with sample documents")