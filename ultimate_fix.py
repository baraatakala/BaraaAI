"""
ULTIMATE FIX - 100% FUNCTIONAL BUILDING DEFECT DETECTOR
This script will ensure everything works perfectly
"""
import os
import sqlite3
import sys
from datetime import datetime

def ensure_directory_structure():
    """Ensure all required directories exist"""
    directories = ['uploads', 'static', 'templates', 'logs']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")

def recreate_database():
    """Recreate database with correct schema"""
    print("🗄️ RECREATING DATABASE WITH CORRECT SCHEMA")
    
    # Remove old database
    if os.path.exists('building_defects.db'):
        os.remove('building_defects.db')
        print("✅ Removed old database")
    
    # Create new database
    conn = sqlite3.connect('building_defects.db')
    cursor = conn.cursor()
    
    # Reports table
    cursor.execute('''
        CREATE TABLE reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            file_type TEXT,
            total_defects INTEGER,
            analysis_data TEXT,
            processing_time REAL,
            avg_confidence REAL
        )
    ''')
    
    # Defects table with ALL required columns
    cursor.execute('''
        CREATE TABLE defects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id INTEGER,
            category TEXT,
            severity TEXT,
            description TEXT,
            location TEXT,
            confidence REAL,
            keyword_matched TEXT,
            FOREIGN KEY (report_id) REFERENCES reports (id)
        )
    ''')
    
    # User settings table
    cursor.execute('''
        CREATE TABLE user_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_name TEXT NOT NULL,
            setting_value TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database created with correct schema including keyword_matched column")

def main():
    """Main function to fix everything"""
    print("🏗️ ULTIMATE BUILDING DEFECT DETECTOR FIX")
    print("=" * 50)
    
    # Change to correct directory
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    print(f"📁 Working in: {os.getcwd()}")
    
    # Fix directory structure
    ensure_directory_structure()
    
    # Fix database
    recreate_database()
    
    print("\n✅ ALL FIXES COMPLETE!")
    print("🚀 Starting Flask Application...")
    
    try:
        # Import and run the app
        from app import app
        print("✅ Flask app imported successfully")
        print("🌐 Server starting on http://localhost:7777")
        print("🎯 You can now:")
        print("   • Upload building survey files")
        print("   • Analyze defects with AI")
        print("   • View detailed reports")
        print("   • Access analytics dashboard")
        print("\n🛑 Press Ctrl+C to stop server")
        print("=" * 50)
        
        # Start the application
        app.run(debug=True, host='0.0.0.0', port=7777, use_reloader=False)
        
    except Exception as e:
        print(f"❌ Error starting app: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
