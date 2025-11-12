#!/usr/bin/env python3
"""
Script to set up the admin user in the database.
Run this script once to create the admin user.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine, init_db
from models import User
from auth import get_password_hash

def setup_admin():
    """Create admin user if it doesn't exist"""
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        admin = db.query(User).filter(User.email == "siyame@gmail.com").first()
        if admin:
            print("Admin user already exists!")
            return
        
        # Create admin user
        # Ensure password is within bcrypt's 72-byte limit
        password = "Gashu0000"
        if len(password.encode('utf-8')) > 72:
            password = password[:72]
        hashed_password = get_password_hash(password)
        admin_user = User(
            email="siyame@gmail.com",
            full_name="Business Siyame",
            hashed_password=hashed_password,
            is_admin=True
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("✅ Admin user created successfully!")
        print(f"Email: siyame@gmail.com")
        print(f"Password: Gashu0000")
        print(f"Full Name: Business Siyame")
        print(f"Admin Status: {admin_user.is_admin}")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Setting up admin user...")
    setup_admin() 