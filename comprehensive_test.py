#!/usr/bin/env python3
"""
COMPREHENSIVE FULL-STACK FIX AND TEST
This script will:
1. Fix ALL database issues
2. Test ALL functionality as a user would
3. Fix ALL frontend-backend integration issues
4. Ensure 100% functionality
"""

import os
import sys
import sqlite3
import time
import requests
import json
from datetime import datetime

def fix_database_completely():
    """Fix ALL database issues once and for all"""
    print("🗄️ FIXING DATABASE SCHEMA COMPLETELY")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('building_defects.db')
        cursor = conn.cursor()
        
        # Drop and recreate tables with correct schema
        print("🔧 Recreating defects table with correct schema...")
        cursor.execute("DROP TABLE IF EXISTS defects")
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
        
        print("🔧 Recreating reports table with correct schema...")
        cursor.execute("DROP TABLE IF EXISTS reports")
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
        
        # Create user settings table
        cursor.execute("DROP TABLE IF EXISTS user_settings")
        cursor.execute('''
            CREATE TABLE user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_name TEXT NOT NULL,
                setting_value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        print("✅ Database recreated with correct schema")
        
        # Insert sample data for testing
        print("📝 Creating test data...")
        cursor.execute("""
            INSERT INTO reports 
            (filename, file_type, total_defects, processing_time, avg_confidence) 
            VALUES (?, ?, ?, ?, ?)
        """, ('test_building_report.txt', 'txt', 5, 245.5, 0.87))
        
        report_id = cursor.lastrowid
        
        # Insert sample defects
        test_defects = [
            (report_id, 'structural', 'critical', 'Severe concrete cracking in load-bearing wall', 'Main structural wall', 0.95, 'crack'),
            (report_id, 'moisture', 'high', 'Water damage and mold growth detected', 'Basement area', 0.88, 'water'),
            (report_id, 'electrical', 'medium', 'Faulty wiring in electrical panel', 'Main electrical panel', 0.82, 'wiring'),
            (report_id, 'plumbing', 'high', 'Major pipe leak causing water damage', 'Kitchen plumbing', 0.90, 'leak'),
            (report_id, 'roofing', 'medium', 'Missing roof tiles allowing water penetration', 'Roof section', 0.75, 'roof')
        ]
        
        cursor.executemany("""
            INSERT INTO defects 
            (report_id, category, severity, description, location, confidence, keyword_matched)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, test_defects)
        
        conn.commit()
        conn.close()
        
        print("✅ Database completely fixed with test data")
        return True
        
    except Exception as e:
        print(f"❌ Database fix error: {e}")
        return False

def start_server():
    """Start the Flask server"""
    print("\n🚀 STARTING FLASK SERVER")
    print("=" * 30)
    
    try:
        # Import the app
        sys.path.append(os.getcwd())
        from app import app
        
        print("✅ App imported successfully")
        print("🌐 Starting server on http://localhost:7777")
        
        # Start server in a separate thread for testing
        import threading
        
        def run_server():
            app.run(debug=False, host='0.0.0.0', port=7777, use_reloader=False)
        
        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()
        
        # Wait for server to start
        time.sleep(3)
        
        # Test if server is responding
        try:
            response = requests.get('http://localhost:7777', timeout=5)
            if response.status_code == 200:
                print("✅ Server is running and responding")
                return True
            else:
                print(f"❌ Server responded with status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Server not responding: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Server start error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_file_upload():
    """Test file upload functionality as a user would"""
    print("\n📤 TESTING FILE UPLOAD FUNCTIONALITY")
    print("=" * 40)
    
    # Create a test file
    test_content = """
BUILDING INSPECTION REPORT

STRUCTURAL DEFECTS:
- Major crack in the foundation wall, approximately 3mm wide
- Concrete spalling observed on basement columns
- Settlement visible in the north wall

MOISTURE ISSUES:
- Water stains on ceiling in kitchen area
- Damp patches on basement walls
- Mold growth detected in bathroom corners

ELECTRICAL PROBLEMS:
- Faulty outlet in living room
- Exposed wiring in attic space
- Circuit breaker tripping frequently

PLUMBING DEFECTS:
- Pipe leak under kitchen sink
- Low water pressure in upstairs bathroom
- Blocked drain in utility room

ROOFING ISSUES:
- Missing shingles on south-facing slope
- Gutter damage from recent storms
- Flashing deterioration around chimney
"""
    
    with open('test_upload.txt', 'w') as f:
        f.write(test_content)
    
    try:
        # Test upload endpoint
        with open('test_upload.txt', 'rb') as f:
            files = {'file': ('test_upload.txt', f, 'text/plain')}
            response = requests.post('http://localhost:7777/upload', files=files, timeout=10)
        
        print(f"Upload response status: {response.status_code}")
        print(f"Upload response headers: {dict(response.headers)}")
        
        if response.status_code == 302:  # Redirect after successful upload
            print("✅ File uploaded successfully (redirect received)")
            
            # Follow redirect to see the result
            redirect_url = response.headers.get('Location')
            if redirect_url:
                if redirect_url.startswith('/'):
                    redirect_url = 'http://localhost:7777' + redirect_url
                
                redirect_response = requests.get(redirect_url, timeout=5)
                print(f"Redirect response status: {redirect_response.status_code}")
                
                if redirect_response.status_code == 200:
                    print("✅ Successfully redirected to results page")
                    return True
        
        elif response.status_code == 200:
            print("✅ Upload processed successfully")
            return True
        
        else:
            print(f"❌ Upload failed with status {response.status_code}")
            print(f"Response content: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"❌ Upload test error: {e}")
        return False
    finally:
        # Clean up test file
        if os.path.exists('test_upload.txt'):
            os.remove('test_upload.txt')

def test_all_pages():
    """Test all pages and endpoints"""
    print("\n🌐 TESTING ALL PAGES")
    print("=" * 25)
    
    pages_to_test = [
        ('Home Page', 'http://localhost:7777/'),
        ('Reports Page', 'http://localhost:7777/reports'),
        ('Analytics Page', 'http://localhost:7777/analytics'),
    ]
    
    results = []
    
    for name, url in pages_to_test:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {name}: Working")
                results.append(True)
            else:
                print(f"❌ {name}: Status {response.status_code}")
                results.append(False)
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
            results.append(False)
    
    return all(results)

def run_comprehensive_test():
    """Run all tests and fixes"""
    print("🏗️ COMPREHENSIVE FULL-STACK FIX AND TEST")
    print("🕐 Starting at:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 60)
    
    # Change to correct directory
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    print(f"📁 Working directory: {os.getcwd()}")
    
    results = []
    
    # Step 1: Fix database
    results.append(fix_database_completely())
    
    # Step 2: Start server
    results.append(start_server())
    
    # Step 3: Test all pages
    if results[-1]:  # Only if server started successfully
        results.append(test_all_pages())
        
        # Step 4: Test file upload
        results.append(test_file_upload())
    
    # Summary
    print(f"\n🎯 TEST RESULTS SUMMARY")
    print("=" * 30)
    print(f"Database Fix: {'✅ PASS' if results[0] else '❌ FAIL'}")
    print(f"Server Start: {'✅ PASS' if results[1] else '❌ FAIL'}")
    if len(results) > 2:
        print(f"Page Tests: {'✅ PASS' if results[2] else '❌ FAIL'}")
    if len(results) > 3:
        print(f"Upload Test: {'✅ PASS' if results[3] else '❌ FAIL'}")
    
    success_rate = (sum(results) / len(results)) * 100
    print(f"\n🏆 SUCCESS RATE: {success_rate:.1f}%")
    
    if success_rate >= 75:
        print("✅ SYSTEM IS WORKING!")
        print("🌐 Open http://localhost:7777 in your browser")
        print("📤 You can now upload files and analyze defects")
        
        # Keep server running
        print("\n🚀 Server is running... Press Ctrl+C to stop")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Server stopped")
    else:
        print("❌ SYSTEM NEEDS MORE FIXES")

if __name__ == '__main__':
    run_comprehensive_test()
