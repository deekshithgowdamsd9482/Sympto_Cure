"""
Simple database recreation script
This will drop and recreate all tables with new schema
WARNING: This will delete all existing data!
"""
from app import app, db
from db_models import User, Disease, Prediction, Doctor, Consultation, Statistics, ROLE_ADMIN
from werkzeug.security import generate_password_hash
from datetime import datetime

def recreate_database():
    with app.app_context():
        print("=" * 60)
        print("SymptoCure Database Recreation")
        print("=" * 60)
        print("\n⚠️  WARNING: This will delete all existing data!")
        
        try:
            # Drop all tables
            print("\n[1/3] Dropping existing tables...")
            db.drop_all()
            print("[SUCCESS] Tables dropped")
            
            # Create all tables with new schema
            print("\n[2/3] Creating new tables...")
            db.create_all()
            print("[SUCCESS] Tables created with new schema")
            
            # Create default admin user
            print("\n[3/3] Creating default admin user...")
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
            
            db.session.add(admin_user)
            db.session.commit()
            
            print("[SUCCESS] Admin user created")
            print("\n" + "=" * 60)
            print("Database recreation completed successfully!")
            print("=" * 60)
            print("\nDefault Admin Credentials:")
            print("  Email: admin@symptocure.com")
            print("  Password: Admin@123")
            print("\n⚠️  IMPORTANT: Change this password after first login!")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n[ERROR] Database recreation failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    response = input("\nThis will DELETE ALL DATA. Continue? (yes/no): ")
    if response.lower() == 'yes':
        recreate_database()
    else:
        print("Operation cancelled.")
