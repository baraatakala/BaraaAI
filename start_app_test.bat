@echo off
echo Starting Building Defect Detector...
echo ====================================

cd /d "c:\Users\isc\VS_Code\defect_detector_web_2025"

echo Checking Python environment...
"C:/Users/isc/VS_Code/.venv/Scripts/python.exe" --version

echo.
echo Testing database and routes...
"C:/Users/isc/VS_Code/.venv/Scripts/python.exe" test_buttons.py

echo.
echo Starting Flask application on port 7777...
echo Navigate to: http://localhost:7777/reports
echo Press Ctrl+C to stop the server
echo.

"C:/Users/isc/VS_Code/.venv/Scripts/python.exe" app.py

pause
