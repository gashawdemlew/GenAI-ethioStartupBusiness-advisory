import os
import uuid
import json
from typing import Dict, Any
from pathlib import Path
import PyPDF2
from docx import Document
from fastapi import UploadFile

class DocumentProcessor:
    def __init__(self):
        self.upload_dir = Path("uploads")
        self.upload_dir.mkdir(exist_ok=True)
    
    async def save_uploaded_file(self, file: UploadFile, user_id: int) -> str:
        """Save uploaded file to disk and return file path"""
        # Create user-specific directory
        user_dir = self.upload_dir / str(user_id)
        user_dir.mkdir(exist_ok=True)
        
        # Generate unique filename
        file_extension = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = user_dir / unique_filename
        
        # Save file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        return str(file_path)
    
    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text content from various file formats"""
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        if extension == '.pdf':
            return self._extract_from_pdf(file_path)
        elif extension == '.docx':
            return self._extract_from_docx(file_path)
        elif extension == '.txt':
            return self._extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    def questionnaire_to_text(self, questionnaire_data: Dict[str, Any]) -> str:
        """Convert questionnaire data to formatted text"""
        text_parts = []
        
        # Business Overview
        if 'business_name' in questionnaire_data:
            text_parts.append(f"Business Name: {questionnaire_data['business_name']}")
        
        if 'industry' in questionnaire_data:
            text_parts.append(f"Industry: {questionnaire_data['industry']}")
        
        # Problem Statement
        if 'problem_statement' in questionnaire_data:
            text_parts.append(f"Problem Statement: {questionnaire_data['problem_statement']}")
        
        # Solution
        if 'solution_description' in questionnaire_data:
            text_parts.append(f"Solution: {questionnaire_data['solution_description']}")
        
        # Target Market
        if 'target_market' in questionnaire_data:
            text_parts.append(f"Target Market: {questionnaire_data['target_market']}")
        
        # Revenue Model
        if 'revenue_model' in questionnaire_data:
            text_parts.append(f"Revenue Model: {questionnaire_data['revenue_model']}")
        
        # Team
        if 'team_description' in questionnaire_data:
            text_parts.append(f"Team: {questionnaire_data['team_description']}")
        
        # Financial Projections
        if 'financial_projections' in questionnaire_data:
            text_parts.append(f"Financial Projections: {questionnaire_data['financial_projections']}")
        
        # Go-to-Market Strategy
        if 'gtm_strategy' in questionnaire_data:
            text_parts.append(f"Go-to-Market Strategy: {questionnaire_data['gtm_strategy']}")
        
        return "\n\n".join(text_parts)
    
    def save_questionnaire_data(self, questionnaire_data: Dict[str, Any], user_id: int) -> str:
        """Save questionnaire data as JSON and text files"""
        # Create user-specific directory
        user_dir = self.upload_dir / str(user_id)
        user_dir.mkdir(exist_ok=True)
        
        # Generate unique filename
        unique_filename = f"questionnaire_{uuid.uuid4()}.txt"
        file_path = user_dir / unique_filename
        
        # Convert to text and save
        text_content = self.questionnaire_to_text(questionnaire_data)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
        
        return str(file_path)