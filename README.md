# Siyame - GenAI Startup Validation Platform

Siyame is a comprehensive GenAI-powered startup validation and policy alignment platform designed specifically for Ethiopian entrepreneurs. The platform uses advanced AI agents to analyze business models, validate market potential, and provide detailed policy alignment analysis.

## 🚀 Architecture

This project is separated into two independent applications:

### Frontend (React + TypeScript)
- **Location**: `./frontend/`
- **Port**: http://localhost:3000
- **Technology**: React, TypeScript, Tailwind CSS, Vite

### Backend (FastAPI + Python)
- **Location**: `./backend/`
- **Port**: http://localhost:8000
- **Technology**: FastAPI, PostgreSQL, CrewAI, LangChain

## 🛠️ Quick Start

### 1. Backend Setup

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Setup database and environment
python setup_database.py

# Update .env file with your API keys
# Edit .env and add your GEMINI_API_KEY and GROQ_API_KEY

# Start the backend server
python main.py
```

### 2. Frontend Setup

```bash
cd frontend

# Install Node.js dependencies
npm install

# Start the development server
npm run dev
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📋 Prerequisites

### Backend Requirements
- Python 3.8+
- PostgreSQL 12+
- API keys for Gemini and Groq

### Frontend Requirements
- Node.js 16+ and npm

## 🔧 Configuration

### Backend Environment Variables

Create `backend/.env`:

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

### Frontend Environment Variables

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

## 🚀 Features

### Frontend Features
- **Modern Responsive Design**: Beautiful, production-ready UI with Tailwind CSS
- **User Authentication**: Secure login/signup system
- **Document Upload**: Support for PDF, DOCX, and TXT business documents
- **Guided Questionnaire**: Comprehensive multi-step form for business model input
- **Interactive Reports**: Executive scorecards with data visualizations
- **Report History**: View and manage previous analysis reports

### Backend Features
- **RESTful API**: FastAPI-based backend with automatic documentation
- **PostgreSQL Database**: Robust data persistence with SQLAlchemy ORM
- **AI-Powered Analysis**: CrewAI agents with Gemini and Groq LLMs
- **Document Processing**: Automated text extraction from various file formats
- **Vector Database**: Chroma DB for knowledge base and RAG implementation
- **Watchdog Service**: Automatic knowledge base updates

### AI Core Features
- **Multi-Agent System**: Specialized CrewAI agents for different analysis aspects
- **Policy Alignment**: Detailed analysis against Ethiopian startup policies
- **Market Validation**: Comprehensive business model assessment
- **Actionable Recommendations**: Concrete steps for business improvement
- **Executive Scorecard**: Quantitative scoring across key business dimensions

## 📊 API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /token` - User login
- `GET /me` - Get current user info

### Business Analysis
- `POST /upload-document` - Upload and analyze business document
- `POST /submit-questionnaire` - Submit questionnaire for analysis
- `GET /reports` - Get user's reports
- `GET /reports/{report_id}` - Get specific report

## 🤖 AI Analysis Pipeline

The platform uses a sophisticated AI pipeline with multiple specialized agents:

1. **Policy Alignment Agent** (Gemini): Analyzes alignment with Ethiopian startup policies
2. **Business Model Validator** (Groq): Evaluates business viability and market potential
3. **Market Analysis Agent** (Groq): Assesses market opportunities and competition
4. **Recommendation Agent** (Gemini): Generates actionable improvement recommendations

## 📈 Report Structure

Each Siyame report includes:

- **Executive Scorecard**: Quantitative scores (1-10) for key business dimensions
- **Policy Alignment Breakdown**: Specific policy articles and eligible incentives
- **Qualitative Review**: SWOT analysis with strengths, weaknesses, opportunities, threats
- **Actionable Recommendations**: Prioritized, time-bound improvement suggestions
- **Next Steps**: Clear action items for immediate implementation

## 🔒 Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Input validation and sanitization
- CORS protection
- SQL injection prevention with ORM

## 🚀 Deployment

### Backend Deployment
1. Set up PostgreSQL database
2. Configure environment variables
3. Install dependencies: `pip install -r requirements.txt`
4. Run migrations and start server: `python main.py`

### Frontend Deployment
1. Build the application: `npm run build`
2. Deploy the `dist` folder to your hosting service
3. Configure API endpoint in production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the individual README files in `frontend/` and `backend/` directories

## 🔮 Future Enhancements

- Multi-language support (Amharic, Oromo)
- Advanced financial modeling
- Integration with Ethiopian government APIs
- Mobile application
- Real-time collaboration features
- Advanced analytics dashboard

---

Built with ❤️ for Ethiopian entrepreneurs