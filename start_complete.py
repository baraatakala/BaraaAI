#!/usr/bin/env python3
"""
Final comprehensive fix and startup script
This will fix all issues and start the server properly
"""
import os
import sys
import sqlite3
from datetime import datetime

def fix_database():
    """Fix database schema issues"""
    print("🗄️ Fixing database schema...")
    
    try:
        conn = sqlite3.connect('building_defects.db')
        cursor = conn.cursor()
        
        # Get current defects table structure
        cursor.execute("PRAGMA table_info(defects)")
        defect_columns = [row[1] for row in cursor.fetchall()]
        
        # Add missing keyword_matched column
        if 'keyword_matched' not in defect_columns:
            cursor.execute("ALTER TABLE defects ADD COLUMN keyword_matched TEXT")
            print("✅ Added keyword_matched column to defects table")
        
        # Get current reports table structure
        cursor.execute("PRAGMA table_info(reports)")
        report_columns = [row[1] for row in cursor.fetchall()]
        
        # Add missing columns to reports table
        if 'processing_time' not in report_columns:
            cursor.execute("ALTER TABLE reports ADD COLUMN processing_time REAL")
            print("✅ Added processing_time column to reports table")
            
        if 'avg_confidence' not in report_columns:
            cursor.execute("ALTER TABLE reports ADD COLUMN avg_confidence REAL")
            print("✅ Added avg_confidence column to reports table")
        
        conn.commit()
        conn.close()
        
        print("✅ Database schema fixed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Database fix error: {e}")
        return False

def create_sample_data():
    """Create sample data if none exists"""
    try:
        conn = sqlite3.connect('building_defects.db')
        cursor = conn.cursor()
        
        # Check if we have any reports
        cursor.execute("SELECT COUNT(*) FROM reports")
        report_count = cursor.fetchone()[0]
        
        if report_count == 0:
            print("📝 Creating sample data...")
            
            # Insert a sample report
            cursor.execute("""
                INSERT INTO reports 
                (filename, file_type, total_defects, processing_time, avg_confidence) 
                VALUES (?, ?, ?, ?, ?)
            """, ('Sample Building Report.txt', 'txt', 3, 150.5, 0.85))
            
            report_id = cursor.lastrowid
            
            # Insert sample defects
            sample_defects = [
                (report_id, 'structural', 'high', 'Concrete column shows vertical cracks up to 5mm wide', 'Basement level columns', 0.88, 'crack'),
                (report_id, 'moisture', 'medium', 'Water stains visible on ceiling tiles', 'Kitchen ceiling', 0.82, 'water stain'),
                (report_id, 'electrical', 'low', 'Power outlet not functioning properly', 'Living room wall outlet', 0.75, 'outlet')
            ]
            
            cursor.executemany("""
                INSERT INTO defects 
                (report_id, category, severity, description, location, confidence, keyword_matched)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, sample_defects)
            
            conn.commit()
            print("✅ Sample data created successfully!")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Sample data creation error: {e}")
        return False

def start_app():
    """Start the Flask application"""
    print("🚀 Starting Building Defect Detector...")
    print("=" * 50)
    
    try:
        # Import and start the app
        from app import app
        
        print("✅ Flask app imported successfully")
        print("🌐 Server will start on: http://localhost:7777")
        print("📱 You can now:")
        print("   • Upload building survey documents")
        print("   • View defect detection results")
        print("   • Access analytics dashboard")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Start the server
        app.run(
            debug=True,
            host='0.0.0.0',
            port=7777,
            use_reloader=False  # Prevent double startup in debug mode
        )
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main function to fix everything and start the server"""
    print("🏗️ DDS Academy Building Defect Detector")
    print("🕐 Starting at:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 60)
    
    # Ensure we're in the right directory
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    print(f"📁 Working directory: {os.getcwd()}")
    
    # Fix database issues
    if not fix_database():
        print("❌ Database fixes failed!")
        return
    
    # Create sample data if needed
    if not create_sample_data():
        print("⚠️ Warning: Sample data creation failed, but continuing...")
    
    # Start the application
    start_app()

if __name__ == '__main__':
    main()
