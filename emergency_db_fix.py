#!/usr/bin/env python3
"""
EMERGENCY DATABASE FIX
This will completely recreate the database with the correct schema
"""

import sqlite3
import os
import json
from datetime import datetime

def backup_existing_data():
    """Backup existing data before recreating database"""
    backup_data = {'reports': [], 'defects': []}
    
    try:
        if os.path.exists('building_defects.db'):
            conn = sqlite3.connect('building_defects.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Backup reports
            try:
                cursor.execute("SELECT * FROM reports")
                reports = cursor.fetchall()
                backup_data['reports'] = [dict(row) for row in reports]
                print(f"✅ Backed up {len(backup_data['reports'])} reports")
            except Exception as e:
                print(f"⚠️ Could not backup reports: {e}")
            
            # Backup defects
            try:
                cursor.execute("SELECT * FROM defects")
                defects = cursor.fetchall()
                backup_data['defects'] = [dict(row) for row in defects]
                print(f"✅ Backed up {len(backup_data['defects'])} defects")
            except Exception as e:
                print(f"⚠️ Could not backup defects: {e}")
            
            conn.close()
    except Exception as e:
        print(f"⚠️ Backup failed: {e}")
    
    return backup_data

def create_new_database():
    """Create new database with correct schema"""
    print("🗄️ Creating new database with correct schema...")
    
    # Remove old database
    if os.path.exists('building_defects.db'):
        os.rename('building_defects.db', f'building_defects_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db')
        print("✅ Old database backed up")
    
    # Create new database
    conn = sqlite3.connect('building_defects.db')
    cursor = conn.cursor()
    
    # Create reports table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            file_type TEXT,
            total_defects INTEGER,
            analysis_data TEXT,
            processing_time REAL,
            avg_confidence REAL
        )
    """)
    
    # Create defects table with ALL required columns including keyword_matched
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS defects (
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
    """)
    
    # Create user settings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_name TEXT NOT NULL,
            setting_value TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    print("✅ New database created with correct schema")

def restore_data(backup_data):
    """Restore backed up data to new database"""
    if not backup_data['reports'] and not backup_data['defects']:
        print("📝 No data to restore, creating sample data...")
        create_sample_data()
        return
    
    conn = sqlite3.connect('building_defects.db')
    cursor = conn.cursor()
    
    # Restore reports
    for report in backup_data['reports']:
        cursor.execute("""
            INSERT INTO reports 
            (id, filename, upload_date, file_type, total_defects, analysis_data, processing_time, avg_confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            report.get('id'),
            report.get('filename'),
            report.get('upload_date'),
            report.get('file_type'),
            report.get('total_defects'),
            report.get('analysis_data'),
            report.get('processing_time', 0.0),
            report.get('avg_confidence', 0.0)
        ))
    
    # Restore defects with keyword_matched column
    for defect in backup_data['defects']:
        cursor.execute("""
            INSERT INTO defects 
            (id, report_id, category, severity, description, location, confidence, keyword_matched)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            defect.get('id'),
            defect.get('report_id'),
            defect.get('category'),
            defect.get('severity'),
            defect.get('description'),
            defect.get('location'),
            defect.get('confidence'),
            defect.get('keyword_matched', 'unknown')  # Default value for missing column
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Restored {len(backup_data['reports'])} reports and {len(backup_data['defects'])} defects")

def create_sample_data():
    """Create sample data for testing"""
    conn = sqlite3.connect('building_defects.db')
    cursor = conn.cursor()
    
    # Insert sample report
    cursor.execute("""
        INSERT INTO reports 
        (filename, file_type, total_defects, processing_time, avg_confidence)
        VALUES (?, ?, ?, ?, ?)
    """, ('emergency_fix_test.txt', 'txt', 5, 125.5, 0.82))
    
    report_id = cursor.lastrowid
    
    # Insert sample defects with keyword_matched
    sample_defects = [
        (report_id, 'structural', 'critical', 'Foundation crack requiring immediate repair', 'Foundation', 0.95, 'crack'),
        (report_id, 'moisture', 'high', 'Water damage in basement area', 'Basement', 0.88, 'water damage'),
        (report_id, 'electrical', 'medium', 'Faulty outlet in kitchen', 'Kitchen', 0.75, 'outlet'),
        (report_id, 'plumbing', 'high', 'Pipe leak under sink', 'Kitchen sink', 0.82, 'leak'),
        (report_id, 'roofing', 'medium', 'Missing roof tiles', 'Roof', 0.70, 'roof')
    ]
    
    cursor.executemany("""
        INSERT INTO defects 
        (report_id, category, severity, description, location, confidence, keyword_matched)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, sample_defects)
    
    conn.commit()
    conn.close()
    print("✅ Sample data created")

def verify_database():
    """Verify the database schema is correct"""
    conn = sqlite3.connect('building_defects.db')
    cursor = conn.cursor()
    
    # Check defects table schema
    cursor.execute("PRAGMA table_info(defects)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print(f"✅ Defects table columns: {column_names}")
    
    required_columns = ['id', 'report_id', 'category', 'severity', 'description', 'location', 'confidence', 'keyword_matched']
    missing_columns = [col for col in required_columns if col not in column_names]
    
    if missing_columns:
        print(f"❌ Missing columns: {missing_columns}")
        return False
    else:
        print("✅ All required columns present")
    
    # Test insert
    try:
        cursor.execute("""
            INSERT INTO defects 
            (report_id, category, severity, description, location, confidence, keyword_matched)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (999, 'test', 'low', 'test', 'test', 0.5, 'test'))
        
        cursor.execute("DELETE FROM defects WHERE report_id = 999")
        conn.commit()
        print("✅ Insert test successful")
        return True
    except Exception as e:
        print(f"❌ Insert test failed: {e}")
        return False
    finally:
        conn.close()

def main():
    """Main emergency fix function"""
    print("🚨 EMERGENCY DATABASE FIX")
    print("=" * 30)
    
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    print(f"📁 Working in: {os.getcwd()}")
    
    # Step 1: Backup existing data
    backup_data = backup_existing_data()
    
    # Step 2: Create new database
    create_new_database()
    
    # Step 3: Restore data
    restore_data(backup_data)
    
    # Step 4: Verify database
    if verify_database():
        print("\n🎉 DATABASE EMERGENCY FIX SUCCESSFUL!")
        print("✅ keyword_matched column is now present")
        print("✅ Upload functionality should work perfectly")
        
        # Start the Flask app
        print("\n🚀 Starting Flask application...")
        try:
            from app import app
            print("✅ App imported successfully")
            print("🌐 Server starting on http://localhost:7777")
            app.run(debug=True, host='0.0.0.0', port=7777, use_reloader=False)
        except Exception as e:
            print(f"❌ App start error: {e}")
    else:
        print("\n❌ Database fix verification failed")

if __name__ == '__main__':
    main()
