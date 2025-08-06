import sqlite3
import os

def fix_database_permanently():
    """Fix the database schema issue permanently"""
    print("🔧 FIXING DATABASE SCHEMA PERMANENTLY")
    print("=" * 40)
    
    db_path = 'building_defects.db'
    
    try:
        # Check current schema
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📊 Checking current database schema...")
        cursor.execute("PRAGMA table_info(defects)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"Current defects table columns: {column_names}")
        
        # Check if keyword_matched column exists
        if 'keyword_matched' not in column_names:
            print("❌ keyword_matched column is MISSING")
            print("🔧 Adding keyword_matched column...")
            
            cursor.execute("ALTER TABLE defects ADD COLUMN keyword_matched TEXT")
            conn.commit()
            print("✅ Added keyword_matched column successfully")
        else:
            print("✅ keyword_matched column already exists")
        
        # Verify the fix
        cursor.execute("PRAGMA table_info(defects)")
        new_columns = cursor.fetchall()
        new_column_names = [col[1] for col in new_columns]
        print(f"Updated defects table columns: {new_column_names}")
        
        # Test insert to make sure it works
        print("🧪 Testing database insert...")
        cursor.execute("""
            INSERT INTO defects 
            (report_id, category, severity, description, location, confidence, keyword_matched) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (999, 'test', 'low', 'test defect', 'test location', 0.5, 'test'))
        
        # Delete the test record
        cursor.execute("DELETE FROM defects WHERE report_id = 999")
        conn.commit()
        
        print("✅ Database insert test successful")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database fix error: {e}")
        return False

if __name__ == '__main__':
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    success = fix_database_permanently()
    
    if success:
        print("\n🎉 DATABASE PERMANENTLY FIXED!")
        print("The upload functionality should now work correctly.")
    else:
        print("\n❌ Database fix failed. Manual intervention required.")
