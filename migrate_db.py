"""
Database migration script to add new role-based authentication fields
Run this to update existing database schema
"""
from app import app, db
from db_models import User
from sqlalchemy import text

def migrate_database():
    with app.app_context():
        try:
            # Add new columns to users table if they don't exist
            with db.engine.connect() as conn:
                # Check if columns exist
                result = conn.execute(text("PRAGMA table_info(users)"))
                columns = [row[1] for row in result]
                
                migrations = []
                
                if 'role' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'user' NOT NULL")
                
                if 'specialty' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN specialty VARCHAR(100)")
                
                if 'hospital' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN hospital VARCHAR(200)")
                
                if 'city' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN city VARCHAR(100)")
                
                if 'license_number' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN license_number VARCHAR(100)")
                
                if 'is_approved' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN is_approved BOOLEAN DEFAULT 0")
                
                if 'approval_date' not in columns:
                    migrations.append("ALTER TABLE users ADD COLUMN approval_date DATETIME")
                
                # Execute migrations
                for migration in migrations:
                    try:
                        conn.execute(text(migration))
                        conn.commit()
                        print(f"[SUCCESS] Executed: {migration}")
                    except Exception as e:
                        print(f"[WARN] Migration may have already been applied: {e}")
                
                if migrations:
                    print("\n[SUCCESS] Database migration completed!")
                else:
                    print("[INFO] Database is already up to date!")
                
                # Update existing users to have 'user' role if not set
                conn.execute(text("UPDATE users SET role = 'user' WHERE role IS NULL OR role = ''"))
                conn.commit()
                print("[SUCCESS] Updated existing users with default role")
                
        except Exception as e:
            print(f"[ERROR] Migration failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    print("=" * 60)
    print("SymptoCure Database Migration")
    print("=" * 60)
    migrate_database()
    print("=" * 60)
