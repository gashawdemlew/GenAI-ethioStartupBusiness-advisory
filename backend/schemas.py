from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    created_at: datetime
    is_admin: bool = False
    
    class Config:
        from_attributes = True

class ReportCreate(BaseModel):
    content: str

class ReportResponse(BaseModel):
    id: int
    user_id: int
    report_content: str
    created_at: datetime
    business_name: Optional[str] = None
    
    class Config:
        from_attributes = True

class AdminReportResponse(BaseModel):
    id: int
    user_id: int
    user_email: str
    user_full_name: str
    business_name: str
    overall_score: float
    created_at: datetime
    
    class Config:
        from_attributes = True

class AdminStatsResponse(BaseModel):
    total_users: int
    total_reports: int
    total_document_requests: int
    total_questionnaire_requests: int
    average_score: float
    score_distribution: dict
    platform_usage_trend: list

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None