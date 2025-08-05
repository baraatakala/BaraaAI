@echo off
echo 🏗️ Starting DDS Academy Building Defect Detector...
echo ================================================
echo.

cd /d "%~dp0"

echo 🔍 Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo 📦 Checking dependencies...
python -c "import flask" >nul 2>&1
if %errorlevel% neq 0 (
    echo 📥 Installing required packages...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

echo 📂 Setting up environment...
if not exist "uploads" mkdir uploads
if not exist "building_defects.db" (
    echo 🗄️ Initializing database...
    python -c "from app import init_database; init_database()"
)

echo.
echo 🚀 Starting Flask application...
echo 🌐 Open your browser and go to: http://localhost:5000
echo ⚠️ Press Ctrl+C to stop the server
echo.

python app.py

pause
