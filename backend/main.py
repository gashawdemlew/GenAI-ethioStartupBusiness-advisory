from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from datetime import datetime, timedelta
import uuid
import json
from sqlalchemy import func, desc
from collections import defaultdict
from pydantic import BaseModel

from database import SessionLocal, engine, init_db
from models import User, Report, UserInput
from auth import create_access_token, verify_token, get_password_hash, verify_password
from schemas import UserCreate, UserResponse, ReportResponse, ReportCreate, AdminReportResponse, AdminStatsResponse
from ai_core import SiyameAIProcessor
from document_processor import DocumentProcessor
from watchdog_service import start_watchdog_service

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="Siyame API",
    description="GenAI-powered startup validation and policy alignment platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependency to get current user
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = verify_token(token)
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == username).first()
    if user is None:
        raise credentials_exception
    return user

# Initialize AI processor and document processor
ai_processor = SiyameAIProcessor()
doc_processor = DocumentProcessor()

# Start watchdog service for knowledge base
start_watchdog_service()

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    password: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Siyame API is running"}

@app.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return UserResponse(
        id=db_user.id,
        email=db_user.email,
        full_name=db_user.full_name,
        created_at=db_user.created_at,
        is_admin=db_user.is_admin
    )

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        created_at=current_user.created_at,
        is_admin=current_user.is_admin
    )

@app.post("/upload-document", response_model=ReportResponse)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Save uploaded file
        file_path = await doc_processor.save_uploaded_file(file, current_user.id)
        
        # Extract text from document
        text_content = doc_processor.extract_text_from_file(file_path)
        
        # Create user input record
        user_input = UserInput(
            user_id=current_user.id,
            input_type="document",
            file_path=file_path,
            original_filename=file.filename,
            content=text_content
        )
        db.add(user_input)
        db.commit()
        db.refresh(user_input)
        
        # Process with AI
        report_content = await ai_processor.process_business_input(text_content, "document")
        
        # Create report record
        report = Report(
            user_id=current_user.id,
            user_input_id=user_input.id,
            report_content=report_content
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        
        return ReportResponse(
            id=report.id,
            user_id=report.user_id,
            report_content=report.report_content,
            created_at=report.created_at
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing business document: {str(e)}")

@app.post("/submit-questionnaire", response_model=ReportResponse)
async def submit_questionnaire(
    questionnaire_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Convert questionnaire data to text
        text_content = doc_processor.questionnaire_to_text(questionnaire_data)
        
        # Save questionnaire as text file
        file_path = doc_processor.save_questionnaire_data(questionnaire_data, current_user.id)
        
        # Create user input record
        user_input = UserInput(
            user_id=current_user.id,
            input_type="questionnaire",
            file_path=file_path,
            content=text_content
        )
        db.add(user_input)
        db.commit()
        db.refresh(user_input)
        
        # Process with AI
        report_content = await ai_processor.process_business_input(text_content, "questionnaire")
        
        # Create report record
        report = Report(
            user_id=current_user.id,
            user_input_id=user_input.id,
            report_content=report_content
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        
        return ReportResponse(
            id=report.id,
            user_id=report.user_id,
            report_content=report.report_content,
            created_at=report.created_at
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing questionnaire: {str(e)}")

@app.get("/reports", response_model=List[ReportResponse])
async def get_user_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get reports with user input information
    reports = db.query(Report).join(UserInput).filter(
        Report.user_id == current_user.id
    ).order_by(Report.created_at.desc()).all()
    
    report_responses = []
    for report in reports:
        # Prioritize original filename, then business name from content, then generic name
        display_name = f"Report #{report.id}"
        
        # First try: Use original filename if available
        if report.user_input.original_filename:
            display_name = report.user_input.original_filename.replace('.pdf', '').replace('.docx', '').replace('.txt', '').replace('.doc', '')
        else:
            # Second try: Extract business name from report content
            try:
                report_content = json.loads(report.report_content)
                business_name = report_content.get("business_name", "")
                if business_name and business_name != "Business Analysis":
                    display_name = business_name
            except (json.JSONDecodeError, KeyError):
                pass
        
        report_responses.append(ReportResponse(
            id=report.id,
            user_id=report.user_id,
            report_content=report.report_content,
            created_at=report.created_at,
            business_name=display_name
        ))
    
    return report_responses

@app.get("/reports/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    report = db.query(Report).join(UserInput).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Use same logic as get_user_reports for consistency
    display_name = f"Report #{report.id}"
    
    # First try: Use original filename if available
    if report.user_input.original_filename:
        display_name = report.user_input.original_filename.replace('.pdf', '').replace('.docx', '').replace('.txt', '').replace('.doc', '')
    else:
        # Second try: Extract business name from report content
        try:
            report_content = json.loads(report.report_content)
            business_name = report_content.get("business_name", "")
            if business_name and business_name != "Business Analysis":
                display_name = business_name
        except (json.JSONDecodeError, KeyError):
            pass
    
    return ReportResponse(
        id=report.id,
        user_id=report.user_id,
        report_content=report.report_content,
        created_at=report.created_at,
        business_name=display_name
    )

@app.delete("/reports/{report_id}")
async def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    db.delete(report)
    db.commit()
    return {"detail": "Report deleted successfully"}

def get_current_admin(current_user: User = Depends(get_current_user)):
    """Check if current user is admin"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

@app.post("/setup-admin")
async def setup_admin(db: Session = Depends(get_db)):
    """Setup admin user - only call once"""
    # Check if admin already exists
    admin = db.query(User).filter(User.email == "siyame@gmail.com").first()
    if admin:
        return {"message": "Admin user already exists"}
    
    # Create admin user
    hashed_password = get_password_hash("Gashu0000")
    admin_user = User(
        email="siyame@gmail.com",
        full_name="Business Siyame",
        hashed_password=hashed_password,
        is_admin=True
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    return {"message": "Admin user created successfully"}

@app.get("/admin/stats", response_model=AdminStatsResponse)
async def get_admin_stats(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get admin dashboard statistics"""
    
    # Basic counts
    total_users = db.query(User).count()
    total_reports = db.query(Report).count()
    total_document_requests = db.query(UserInput).filter(UserInput.input_type == "document").count()
    total_questionnaire_requests = db.query(UserInput).filter(UserInput.input_type == "questionnaire").count()
    
    # Average score
    reports_with_scores = db.query(Report).all()
    scores = []
    for report in reports_with_scores:
        try:
            report_content = json.loads(report.report_content)
            score = report_content.get("executive_scorecard", {}).get("overall_score", 0)
            if score > 0:
                scores.append(score)
        except (json.JSONDecodeError, KeyError):
            continue
    
    average_score = sum(scores) / len(scores) if scores else 0
    
    # Score distribution
    score_distribution = defaultdict(int)
    for score in scores:
        if score >= 8:
            score_distribution["excellent"] += 1
        elif score >= 6:
            score_distribution["good"] += 1
        else:
            score_distribution["needs_improvement"] += 1
    
    # Platform usage trend (last 30 days)
    thirty_days_ago = datetime.now() - timedelta(days=30)
    usage_trend = []
    
    for i in range(30):
        date = thirty_days_ago + timedelta(days=i)
        next_date = date + timedelta(days=1)
        
        daily_reports = db.query(Report).filter(
            Report.created_at >= date,
            Report.created_at < next_date
        ).count()
        
        daily_users = db.query(User).filter(
            User.created_at >= date,
            User.created_at < next_date
        ).count()
        
        usage_trend.append({
            "date": date.strftime("%Y-%m-%d"),
            "reports": daily_reports,
            "new_users": daily_users
        })
    
    return AdminStatsResponse(
        total_users=total_users,
        total_reports=total_reports,
        total_document_requests=total_document_requests,
        total_questionnaire_requests=total_questionnaire_requests,
        average_score=round(average_score, 2),
        score_distribution=dict(score_distribution),
        platform_usage_trend=usage_trend
    )

@app.get("/admin/reports", response_model=list[AdminReportResponse])
async def get_admin_reports(
    page: int = 1,
    per_page: int = 10,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get paginated reports for admin dashboard"""
    
    offset = (page - 1) * per_page
    
    reports = db.query(Report, User).join(User).order_by(
        desc(Report.created_at)
    ).offset(offset).limit(per_page).all()
    
    admin_reports = []
    for report, user in reports:
        # Extract business name and score
        business_name = f"Report #{report.id}"
        overall_score = 0
        
        try:
            report_content = json.loads(report.report_content)
            business_name = report_content.get("business_name", business_name)
            overall_score = report_content.get("executive_scorecard", {}).get("overall_score", 0)
        except (json.JSONDecodeError, KeyError):
            pass
        
        admin_reports.append(AdminReportResponse(
            id=report.id,
            user_id=report.user_id,
            user_email=user.email,
            user_full_name=user.full_name,
            business_name=business_name,
            overall_score=overall_score,
            created_at=report.created_at
        ))
    
    return admin_reports

@app.get("/admin/reports/count")
async def get_admin_reports_count(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get total number of reports for pagination"""
    total_count = db.query(Report).count()
    return {"total_count": total_count}

@app.get("/admin/reports/{report_id}", response_model=ReportResponse)
async def get_admin_report_detail(
    report_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get report details for admin - can view any report"""
    report = db.query(Report).join(UserInput).filter(
        Report.id == report_id
    ).first()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Use same logic as get_user_reports for consistency
    display_name = f"Report #{report.id}"
    
    # First try: Use original filename if available
    if report.user_input.original_filename:
        display_name = report.user_input.original_filename.replace('.pdf', '').replace('.docx', '').replace('.txt', '').replace('.doc', '')
    else:
        # Second try: Extract business name from report content
        try:
            report_content = json.loads(report.report_content)
            business_name = report_content.get("business_name", "")
            if business_name and business_name != "Business Analysis":
                display_name = business_name
        except (json.JSONDecodeError, KeyError):
            pass
    
    return ReportResponse(
        id=report.id,
        user_id=report.user_id,
        report_content=report.report_content,
        created_at=report.created_at,
        business_name=display_name
    )

@app.put("/me", response_model=UserResponse)
async def update_current_user(
    update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if update.email:
        current_user.email = update.email
    if update.full_name:
        current_user.full_name = update.full_name
    if update.password:
        current_user.hashed_password = get_password_hash(update.password)
    db.commit()
    db.refresh(current_user)
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        created_at=current_user.created_at,
        is_admin=current_user.is_admin
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)