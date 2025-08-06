@echo off
echo Starting Building Defect Detector on localhost:7777
echo.
cd /d "c:\Users\isc\VS_Code\defect_detector_web_2025"
python start_simple.py
echo.
echo Server stopped. Press any key to exit.
pause > nul
