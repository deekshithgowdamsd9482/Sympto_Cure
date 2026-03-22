"""
Create user account for anjana@gmail.com
"""
from app import app
from db_models import User
from extensions import db

with app.app_context():
    print("Creating user for anjana@gmail.com...")
    
    # Check if user already exists
    existing_user = User.query.filter_by(email='anjana@gmail.com').first()
    
    if existing_user:
        print("User already exists!")
        print(f"Email: anjana@gmail.com")
        print("Updating password to: anjana123")
        existing_user.set_password('anjana123')
        db.session.commit()
        print("✓ Password updated!")
    else:
        # Create new user
        new_user = User(
            username='anjana',
            email='anjana@gmail.com',
            first_name='Anjana',
            last_name='User',
            is_active=True
        )
        new_user.set_password('anjana123')
        
        db.session.add(new_user)
        db.session.commit()
        
        print("✓ User created successfully!")
    
    print(f"\nLogin credentials:")
    print(f"Email: anjana@gmail.com")
    print(f"Password: anjana123")
