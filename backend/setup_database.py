#!/usr/bin/env python3
"""
Database setup script for Siyame platform
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e.stderr}")
        return None

def setup_postgresql():
    """Setup PostgreSQL database"""
    print("Setting up PostgreSQL database...")
    
    # Check if PostgreSQL is installed
    pg_version = run_command("psql --version", "Checking PostgreSQL installation")
    if not pg_version:
        print("\nPostgreSQL is not installed. Please install PostgreSQL first:")
        print("- Ubuntu/Debian: sudo apt-get install postgresql postgresql-contrib")
        print("- macOS: brew install postgresql")
        print("- Windows: Download from https://www.postgresql.org/download/")
        return False
    
    # Create database and user
    commands = [
        "sudo -u postgres createuser -s siyame",
        "sudo -u postgres createdb siyame_db -O siyame",
        "sudo -u postgres psql -c \"ALTER USER siyame PASSWORD 'siyame123';\""
    ]
    
    for cmd in commands:
        result = run_command(cmd, f"Running: {cmd}")
        if result is None:
            print(f"Failed to execute: {cmd}")
            print("You may need to create the database manually:")
            print("1. sudo -u postgres psql")
            print("2. CREATE USER postgres WITH PASSWORD 'Gashu0000';")
            print("3. CREATE DATABASE siyame_db OWNER postgres;")
            print("4. GRANT ALL PRIVILEGES ON DATABASE siyame_db TO postgres;")
            return False
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        "uploads",
        "knowledge_base",
        "chroma_db"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Created directory: {directory}")

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if not env_file.exists():
        env_content = """# Database
DATABASE_URL=postgresql://postgres:Gashu0000@localhost:5432/siyame_db

# File Storage
UPLOAD_DIR=./uploads
KNOWLEDGE_BASE_DIR=./knowledge_base
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("✓ Created .env file")
        print("⚠️  Please update the API keys in the .env file")
    else:
        print("✓ .env file already exists")

def main():
    """Main setup function"""
    print("🚀 Setting up Siyame Backend")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Create .env file
    create_env_file()
    
    # Setup PostgreSQL
    if not setup_postgresql():
        print("\n⚠️  Database setup failed. Please set up PostgreSQL manually.")
        print("You can still run the application by updating the DATABASE_URL in .env")
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed!")
    print("\nNext steps:")
    print("1. Update API keys in .env file")
    print("2. Install Python dependencies: pip install -r requirements.txt")
    print("3. Run the application: python main.py")
    print("\nFor frontend:")
    print("1. cd ../frontend")
    print("2. npm install")
    print("3. npm run dev")

if __name__ == "__main__":
    main()