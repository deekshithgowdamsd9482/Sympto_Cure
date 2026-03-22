@echo off
echo ============================================================
echo SymptoCure - Multi-Role Authentication Setup
echo ============================================================
echo.

echo [Step 1/3] Recreating database with new schema...
echo.
echo yes | python recreate_db.py
echo.

echo [Step 2/3] Verifying admin account...
python create_admin.py
echo.

echo [Step 3/3] Starting application...
echo.
echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo You can now access:
echo   - Login: http://localhost:5001/auth/login
echo   - Signup: http://localhost:5001/auth/signup
echo.
echo Default Admin Credentials:
echo   Email: admin@symptocure.com
echo   Password: Admin@123
echo.
echo ============================================================
echo.

python app.py
