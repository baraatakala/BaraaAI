#!/usr/bin/env python3
import os
import sys

print("Starting Building Defect Detector...")
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")

try:
    from app import app
    print("✅ App imported successfully")
    
    print("🚀 Starting Flask server on port 7777...")
    app.run(debug=True, host='0.0.0.0', port=7777)
    
except Exception as e:
    print(f"❌ Error starting server: {e}")
    import traceback
    traceback.print_exc()
