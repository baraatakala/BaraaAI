import sqlite3
import sys

def migrate_database():
    try:
        conn = sqlite3.connect('building_defects.db')
        cursor = conn.cursor()
        
        print("🔍 Checking current database schema...")
        
        # Check defects table structure
        cursor.execute("PRAGMA table_info(defects)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"Current defects columns: {columns}")
        
        # Add missing keyword_matched column if it doesn't exist
        if 'keyword_matched' not in columns:
            print("🔧 Adding keyword_matched column...")
            cursor.execute("ALTER TABLE defects ADD COLUMN keyword_matched TEXT")
            print("✅ Added keyword_matched column")
        else:
            print("✅ keyword_matched column already exists")
        
        # Check reports table structure  
        cursor.execute("PRAGMA table_info(reports)")
        report_columns = [row[1] for row in cursor.fetchall()]
        print(f"Current reports columns: {report_columns}")
        
        # Add missing columns to reports table
        if 'processing_time' not in report_columns:
            print("🔧 Adding processing_time column...")
            cursor.execute("ALTER TABLE reports ADD COLUMN processing_time REAL")
            print("✅ Added processing_time column")
        else:
            print("✅ processing_time column already exists")
            
        if 'avg_confidence' not in report_columns:
            print("🔧 Adding avg_confidence column...")
            cursor.execute("ALTER TABLE reports ADD COLUMN avg_confidence REAL")
            print("✅ Added avg_confidence column")
        else:
            print("✅ avg_confidence column already exists")
        
        conn.commit()
        conn.close()
        
        print("✅ Database migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        return False

if __name__ == '__main__':
    migrate_database()
