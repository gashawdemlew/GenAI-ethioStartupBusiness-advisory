# Siyame Backend

FastAPI-based backend for the Siyame GenAI startup validation platform.

## Features

- FastAPI REST API with automatic documentation
- PostgreSQL database with SQLAlchemy ORM
- JWT-based authentication
- Document processing (PDF, DOCX, TXT)
- AI-powered analysis using CrewAI agents
- Vector database with Chroma for knowledge base
- Watchdog service for automatic knowledge base updates
- Multi-agent AI system with Gemini and Groq LLMs

## Getting Started

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- API keys for Gemini and Groq

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Setup database and environment
python setup_database.py

# Update .env file with your API keys
# Edit .env and add your GEMINI_API_KEY and GROQ_API_KEY

# Run the application
python main.py
```

The API will be available at http://localhost:8000

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Database
DATABASE_URL=postgresql://siyame:siyame123@localhost:5432/siyame_db

# JWT Secret
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI APIs
GEMINI_API_KEY=your-gemini-api-key
GROQ_API_KEY=your-groq-api-key

# File Storage
UPLOAD_DIR=./uploads
KNOWLEDGE_BASE_DIR=./knowledge_base
```

## Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── database.py             # Database configuration
├── models.py               # SQLAlchemy models
├── schemas.py              # Pydantic schemas
├── auth.py                 # Authentication utilities
├── ai_core.py              # AI processing with CrewAI
├── document_processor.py   # Document handling
├── watchdog_service.py     # Knowledge base monitoring
├── requirements.txt        # Python dependencies
└── setup_database.py       # Database setup script
```

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /token` - User login
- `GET /me` - Get current user info

### Business Analysis
- `POST /upload-document` - Upload and analyze business document
- `POST /submit-questionnaire` - Submit questionnaire for analysis
- `GET /reports` - Get user's reports
- `GET /reports/{report_id}` - Get specific report

## AI Analysis Pipeline

The backend uses a sophisticated AI pipeline with multiple specialized agents:

1. **Policy Alignment Agent** (Gemini): Analyzes alignment with Ethiopian startup policies
2. **Business Model Validator** (Groq): Evaluates business viability and market potential
3. **Market Analysis Agent** (Groq): Assesses market opportunities and competition
4. **Recommendation Agent** (Gemini): Generates actionable improvement recommendations

## Knowledge Base

The system includes a watchdog service that monitors the `knowledge_base` directory for:
- Ethiopian startup policies and regulations
- Business validation frameworks
- Market research data
- Case studies and best practices

Files added to this directory are automatically processed and added to the vector database for AI analysis.

## Running the Application

```bash
# Development
python main.py

# Production (with Gunicorn)
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc