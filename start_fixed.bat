@echo off
echo 🏗️ DDS Academy Building Defect Detector
echo ==========================================
echo.
echo 📁 Changing to project directory...
cd /d "c:\Users\isc\VS_Code\defect_detector_web_2025"

echo 🔍 Checking Python and dependencies...
python --version

echo.
echo 🗄️ Running database migration...
python -c "import sqlite3; conn = sqlite3.connect('building_defects.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(defects)'); columns = [row[1] for row in cursor.fetchall()]; print(f'Defects columns: {columns}'); conn.close()"

echo.
echo 🚀 Starting Flask server...
echo 🌐 Open your browser to: http://localhost:7777
echo 🛑 Press Ctrl+C to stop
echo.
python app.py

pause
