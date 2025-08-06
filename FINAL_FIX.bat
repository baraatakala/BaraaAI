@echo off
echo 🏗️ Building Defect Detector - FINAL FIX
echo ========================================

cd /d "c:\Users\isc\VS_Code\defect_detector_web_2025"

echo 🗄️ Fixing database...
python -c "import sqlite3, os; os.remove('building_defects.db') if os.path.exists('building_defects.db') else None; conn = sqlite3.connect('building_defects.db'); cursor = conn.cursor(); cursor.execute('CREATE TABLE reports (id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL, upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP, file_type TEXT, total_defects INTEGER, analysis_data TEXT, processing_time REAL, avg_confidence REAL)'); cursor.execute('CREATE TABLE defects (id INTEGER PRIMARY KEY AUTOINCREMENT, report_id INTEGER, category TEXT, severity TEXT, description TEXT, location TEXT, confidence REAL, keyword_matched TEXT, FOREIGN KEY (report_id) REFERENCES reports (id))'); cursor.execute('CREATE TABLE user_settings (id INTEGER PRIMARY KEY AUTOINCREMENT, setting_name TEXT NOT NULL, setting_value TEXT NOT NULL, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)'); conn.commit(); conn.close(); print('Database fixed!')"

echo.
echo ✅ Database fixed successfully!
echo 🚀 Starting Flask server...
echo 🌐 Open your browser to: http://localhost:7777
echo.

python app.py

pause
