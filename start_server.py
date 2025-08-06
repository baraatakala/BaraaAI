#!/usr/bin/env python3
import subprocess
import sys
import os
import time

print("Starting Building Defect Detector on port 7777...")
print("Navigate to: http://localhost:7777")
print("Analytics page: http://localhost:7777/analytics")
print("Debug test: http://localhost:7777/static/test_chart_debug.html")
print("Press Ctrl+C to stop")

# Change to the app directory
os.chdir("c:/Users/isc/VS_Code/defect_detector_web_2025")

try:
    # Start the Flask app
    subprocess.run([sys.executable, "app.py"], check=True)
except KeyboardInterrupt:
    print("\nStopping server...")
except Exception as e:
    print(f"Error starting server: {e}")
    input("Press Enter to continue...")
