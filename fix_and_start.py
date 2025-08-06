import sqlite3
import os
import sys

def fix_database():
    """Fix database schema completely"""
    print("🗄️ FIXING DATABASE SCHEMA")
    
    db_path = 'building_defects.db'
    
    try:
        # Backup existing database
        if os.path.exists(db_path):
            os.rename(db_path, 'building_defects_backup.db')
            print("✅ Backed up existing database")
        
        # Create new database with correct schema
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create reports table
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
        
        # Create defects table with keyword_matched column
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
        
        # Create user settings table
        cursor.execute('''
            CREATE TABLE user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_name TEXT NOT NULL,
                setting_value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert test data
        cursor.execute("""
            INSERT INTO reports 
            (filename, file_type, total_defects, processing_time, avg_confidence) 
            VALUES (?, ?, ?, ?, ?)
        """, ('sample_test_report.txt', 'txt', 4, 185.5, 0.85))
        
        report_id = cursor.lastrowid
        
        # Insert test defects
        test_defects = [
            (report_id, 'structural', 'critical', 'Major foundation crack requiring immediate attention', 'Foundation wall', 0.95, 'crack'),
            (report_id, 'moisture', 'high', 'Water damage in basement with mold growth', 'Basement area', 0.88, 'water damage'),
            (report_id, 'electrical', 'medium', 'Faulty electrical outlet in kitchen', 'Kitchen', 0.75, 'outlet'),
            (report_id, 'plumbing', 'high', 'Pipe leak causing floor damage', 'Bathroom', 0.82, 'leak')
        ]
        
        cursor.executemany("""
            INSERT INTO defects 
            (report_id, category, severity, description, location, confidence, keyword_matched)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, test_defects)
        
        conn.commit()
        conn.close()
        
        print("✅ Database created successfully with test data")
        print("✅ All tables have correct schema including keyword_matched column")
        
        return True
        
    except Exception as e:
        print(f"❌ Database creation error: {e}")
        return False

if __name__ == '__main__':
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    if fix_database():
        print("\n✅ DATABASE FIXED SUCCESSFULLY!")
        print("Now starting the Flask application...")
        
        try:
            from app import app
            print("✅ App imported successfully")
            print("🌐 Starting on http://localhost:7777")
            app.run(debug=True, host='0.0.0.0', port=7777)
        except Exception as e:
            print(f"❌ App start error: {e}")
    else:
        print("❌ Database fix failed")
