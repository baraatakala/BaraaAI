@echo off
echo ================================================
echo  DDS ACADEMY BUILDING DEFECT DETECTOR PORTAL
echo  Unique Port: 7777
echo ================================================
echo.

cd /d "c:\Users\isc\VS_Code\defect_detector_web_2025"

echo Starting Building Defect Detector Portal...
echo URL: http://localhost:7777
echo.

C:\Users\isc\VS_Code\.venv\Scripts\python.exe app.py

pause
