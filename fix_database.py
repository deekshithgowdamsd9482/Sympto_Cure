"""
Fix database schema by recreating tables
This will drop and recreate all tables to match the current models
"""
import os
from app import app
from extensions import db
from db_models import User, Disease, Prediction, Statistics, Doctor, Consultation

with app.app_context():
    print("=" * 60)
    print("Fixing Database Schema")
    print("=" * 60)
    
    # Drop all tables
    print("\n[1/3] Dropping all existing tables...")
    db.drop_all()
    print("✓ All tables dropped")
    
    # Create all tables with updated schema
    print("\n[2/3] Creating tables with updated schema...")
    db.create_all()
    print("✓ All tables created")
    
    # Verify tables
    print("\n[3/3] Verifying tables...")
    inspector = db.inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"✓ Created {len(tables)} tables: {', '.join(tables)}")
    
    # Check doctors table columns
    if 'doctors' in tables:
        columns = [col['name'] for col in inspector.get_columns('doctors')]
        print(f"\n✓ Doctors table columns: {', '.join(columns)}")
        if 'city' in columns:
            print("✓ 'city' column exists in doctors table")
        else:
            print("✗ 'city' column MISSING from doctors table")
    
    print("\n" + "=" * 60)
    print("Database schema fix complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run 'python populate_db.py' to add sample data")
    print("2. Restart the application")
