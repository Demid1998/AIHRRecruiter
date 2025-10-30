#!/usr/bin/env python3
"""
Initialize database and create first admin user
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import init_db, SessionLocal
from app.models.user import User
from app.services.auth import get_password_hash


def create_admin_user():
    """Create default admin user for testing"""
    db = SessionLocal()
    try:
        # Check if admin user already exists
        existing_user = db.query(User).filter(User.email == "hr@company.com").first()
        if existing_user:
            print("Admin user already exists")
            return
        
        # Create admin user
        # Limit password to 72 bytes for bcrypt
        password = "password123"[:72]
        admin_user = User(
            email="hr@company.com",
            name="HR Admin",
            role="admin",
            password_hash=get_password_hash(password)
        )
        db.add(admin_user)
        db.commit()
        print("✅ Admin user created successfully!")
        print("   Email: hr@company.com")
        print("   Password: password123")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("✅ Database tables created")
    
    print("\nCreating admin user...")
    create_admin_user()
    
    print("\n✅ Database initialization complete!")
