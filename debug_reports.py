#!/usr/bin/env python3
"""
Detailed test to debug the reports route
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
import sqlite3

def debug_reports_route():
    """Debug the reports route in detail"""
    print("Debugging reports route...")
    
    app = create_app()
    
    # First, check if the database exists and has reports
    db_path = app.config.get('DATABASE', 'building_defects.db')
    print(f"Database path: {db_path}")
    
    if os.path.exists(db_path):
        print("✅ Database exists")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT COUNT(*) FROM reports")
            count = cursor.fetchone()[0]
            print(f"Reports in database: {count}")
            
            if count > 0:
                cursor.execute("SELECT id, filename, upload_date, total_defects FROM reports LIMIT 3")
                reports = cursor.fetchall()
                print("Sample reports:")
                for report in reports:
                    print(f"  ID: {report[0]}, File: {report[1]}, Date: {report[2]}, Defects: {report[3]}")
            
        except Exception as e:
            print(f"Database query error: {e}")
        finally:
            conn.close()
    else:
        print("❌ Database does not exist")
    
    # Test the route with error handling
    with app.test_client() as client:
        print("\nTesting reports route...")
        try:
            response = client.get('/reports')
            print(f"Status Code: {response.status_code}")
            
            if response.status_code != 200:
                print("Response data:")
                print(response.data.decode('utf-8')[:1000])
            else:
                print("✅ Reports route successful!")
                
        except Exception as e:
            print(f"Route error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    debug_reports_route()
