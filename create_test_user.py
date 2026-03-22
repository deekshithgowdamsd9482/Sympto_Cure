"""
Create a test user for testing the application
"""
from app import app
from db_models import User
from extensions import db

with app.app_context():
    print("Creating test user...")
    
    # Check if test user already exists
    existing_user = User.query.filter_by(email='test@example.com').first()
    
    if existing_user:
        print("Test user already exists!")
        print(f"Email: test@example.com")
        print(f"Password: test123")
    else:
        # Create new test user
        test_user = User(
            username='testuser',
            email='test@example.com',
            first_name='Test',
            last_name='User',
            is_active=True
        )
        test_user.set_password('test123')
        
        db.session.add(test_user)
        db.session.commit()
        
        print("✓ Test user created successfully!")
        print(f"Email: test@example.com")
        print(f"Password: test123")
        print("\nYou can now log in with these credentials.")
