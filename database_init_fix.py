"""
COMPREHENSIVE DATABASE INITIALIZATION
This function will be called at app startup to ensure database is properly configured
"""

def init_database_with_migration():
    """Initialize database with proper migration and error handling"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    try:
        # Create reports table if not exists
        cursor.execute('''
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
        ''')
        
        # Create defects table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS defects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER,
                category TEXT,
                severity TEXT,
                description TEXT,
                location TEXT,
                confidence REAL,
                FOREIGN KEY (report_id) REFERENCES reports (id)
            )
        ''')
        
        # Check if keyword_matched column exists and add it if missing
        cursor.execute("PRAGMA table_info(defects)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'keyword_matched' not in columns:
            print("🔧 Adding missing keyword_matched column...")
            cursor.execute("ALTER TABLE defects ADD COLUMN keyword_matched TEXT")
            print("✅ Added keyword_matched column successfully")
        
        # Check reports table for missing columns
        cursor.execute("PRAGMA table_info(reports)")
        report_columns = [row[1] for row in cursor.fetchall()]
        
        if 'processing_time' not in report_columns:
            cursor.execute("ALTER TABLE reports ADD COLUMN processing_time REAL")
            print("✅ Added processing_time column to reports")
            
        if 'avg_confidence' not in report_columns:
            cursor.execute("ALTER TABLE reports ADD COLUMN avg_confidence REAL")
            print("✅ Added avg_confidence column to reports")
        
        # Create user settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_name TEXT NOT NULL,
                setting_value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        print("✅ Database initialization completed successfully")
        
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
    finally:
        conn.close()

# Replace the old init_database function
