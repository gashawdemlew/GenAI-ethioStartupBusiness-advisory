from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

## Setuping the database
# psql -h localhost -p 5432 -U postgres -d siyame_db

# Database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://siyame:siyame123@localhost:5432/siyame_db")

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

def init_db():
    """Initialize database tables"""
    from models import User, Report, UserInput
    Base.metadata.create_all(bind=engine)