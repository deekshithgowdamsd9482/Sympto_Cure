
@echo off
REM SymptoCure Setup Script for Windows
REM This script automates the setup process

echo.
echo ====================================================
echo   SymptoCure - AI Disease Prediction System
echo   Windows Setup Script
echo ====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [1/5] Python found!
echo.

REM Create virtual environment
echo [2/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo Virtual environment created!
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo Virtual environment activated!
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed!
echo.

REM Train the model
echo [5/5] Training ML model...
python ml\train_model.py
if errorlevel 1 (
    echo ERROR: Failed to train model
    pause
    exit /b 1
)
echo Model trained successfully!
echo.

echo ====================================================
echo   Setup Complete!
echo ====================================================
echo.
echo To run SymptoCure:
echo   1. Make sure virtual environment is activated
echo   2. Run: python app.py
echo   3. Open browser to: http://localhost:5000
echo.
echo To activate virtual environment later:
echo   venv\Scripts\activate.bat
echo.
echo To deactivate virtual environment:
echo   deactivate
echo.
pause
