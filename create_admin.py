"""
Create initial admin user for SymptoCure
Run this script once to create the first admin account
"""
from app import app, db
from db_models import User, ROLE_ADMIN
from werkzeug.security import generate_password_hash
from datetime import datetime

def create_admin():
    with app.app_context():
        # Check if admin already exists
        admin = User.query.filter_by(role=ROLE_ADMIN).first()
        
        if admin:
            print(f"[INFO] Admin user already exists: {admin.email}")
            return
        
        # Create admin user
        admin_user = User(
            username='admin',
            email='admin@symptocure.com',
            password_hash=generate_password_hash('Admin@123', method='pbkdf2:sha256'),
            first_name='System',
            last_name='Administrator',
            role=ROLE_ADMIN,
            is_admin=True,
            is_active=True,
            date_joined=datetime.utcnow()
        )
        
        try:
            db.session.add(admin_user)
            db.session.commit()
            print("[SUCCESS] Admin user created successfully!")
            print("=" * 50)
            print("Admin Credentials:")
            print("Email: admin@symptocure.com")
            print("Password: Admin@123")
            print("=" * 50)
            print("⚠️  IMPORTANT: Please change the password after first login!")
        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] Failed to create admin user: {e}")

if __name__ == '__main__':
    create_admin()
