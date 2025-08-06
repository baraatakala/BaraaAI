import sys
import os

print("🔍 DIAGNOSTIC TEST")
print("=" * 40)
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")
print(f"Python path: {sys.path[0]}")

# Test imports
try:
    import flask
    print("✅ Flask imported successfully")
except ImportError as e:
    print(f"❌ Flask import error: {e}")

try:
    import sqlite3
    print("✅ SQLite3 imported successfully")
except ImportError as e:
    print(f"❌ SQLite3 import error: {e}")

try:
    import docx
    print("✅ python-docx imported successfully")
except ImportError as e:
    print(f"❌ python-docx import error: {e}")

# Test database
try:
    conn = sqlite3.connect('building_defects.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"✅ Database connected, tables: {[t[0] for t in tables]}")
    conn.close()
except Exception as e:
    print(f"❌ Database error: {e}")

# Test config
try:
    from config import config
    print("✅ Config imported successfully")
except ImportError as e:
    print(f"❌ Config import error: {e}")

print("\n🚀 Starting Flask app test...")
try:
    from app import app
    print("✅ App imported successfully")
    print("🌐 Starting server on port 7777...")
    app.run(debug=True, host='0.0.0.0', port=7777)
except Exception as e:
    print(f"❌ App error: {e}")
    import traceback
    traceback.print_exc()
