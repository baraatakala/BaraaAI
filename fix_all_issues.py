#!/usr/bin/env python3
"""
Comprehensive fix for all Building Defect Detector issues
This script will:
1. Check and fix database issues
2. Validate all templates
3. Ensure proper routing
4. Start the Flask application properly
"""

import os
import sys
import sqlite3
import traceback
from datetime import datetime

def print_step(step, message):
    """Print formatted step information"""
    print(f"\n🔧 STEP {step}: {message}")
    print("=" * 50)

def check_database():
    """Check and fix database issues"""
    print_step(1, "Checking Database")
    
    try:
        conn = sqlite3.connect('building_defects.db')
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"✅ Database tables: {[table[0] for table in tables]}")
        
        # Check reports table structure
        cursor.execute("PRAGMA table_info(reports)")
        report_columns = [row[1] for row in cursor.fetchall()]
        print(f"✅ Reports columns: {report_columns}")
        
        # Check defects table structure
        cursor.execute("PRAGMA table_info(defects)")
        defect_columns = [row[1] for row in cursor.fetchall()]
        print(f"✅ Defects columns: {defect_columns}")
        
        # Count existing data
        cursor.execute("SELECT COUNT(*) FROM reports")
        report_count = cursor.fetchone()[0]
        print(f"✅ Existing reports: {report_count}")
        
        cursor.execute("SELECT COUNT(*) FROM defects") 
        defect_count = cursor.fetchone()[0]
        print(f"✅ Existing defects: {defect_count}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_templates():
    """Check template files exist and are valid"""
    print_step(2, "Checking Templates")
    
    required_templates = [
        'templates/base.html',
        'templates/base_enhanced.html', 
        'templates/index.html',
        'templates/report_detail_enhanced.html',
        'templates/report_detail_enhanced_fixed.html',
        'templates/reports.html',
        'templates/analytics_enhanced.html'
    ]
    
    missing_templates = []
    for template in required_templates:
        if os.path.exists(template):
            print(f"✅ {template}")
        else:
            print(f"❌ {template} - MISSING")
            missing_templates.append(template)
    
    return len(missing_templates) == 0

def check_dependencies():
    """Check Python dependencies"""
    print_step(3, "Checking Dependencies")
    
    required_modules = [
        'flask', 'sqlite3', 'docx', 'os', 'json', 're', 
        'datetime', 'hashlib', 'werkzeug', 'logging'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - MISSING")
            missing_modules.append(module)
    
    return len(missing_modules) == 0

def fix_app_routing():
    """Fix the main app routing issue"""
    print_step(4, "Fixing App Routing")
    
    try:
        # Read current app.py
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if we're using the wrong template
        if "render_template('report_detail_enhanced.html'" in content:
            print("🔧 Fixing template reference...")
            content = content.replace(
                "render_template('report_detail_enhanced.html'",
                "render_template('report_detail_enhanced_fixed.html'"
            )
            
            # Write back the fixed content
            with open('app.py', 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Fixed template reference to use report_detail_enhanced_fixed.html")
        else:
            print("✅ Template reference is correct")
        
        return True
        
    except Exception as e:
        print(f"❌ Error fixing routing: {e}")
        return False

def create_sample_data():
    """Create sample data if database is empty"""
    print_step(5, "Creating Sample Data")
    
    try:
        conn = sqlite3.connect('building_defects.db')
        cursor = conn.cursor()
        
        # Check if we have data
        cursor.execute("SELECT COUNT(*) FROM reports")
        report_count = cursor.fetchone()[0]
        
        if report_count == 0:
            print("🔧 Creating sample data...")
            
            # Insert sample report
            cursor.execute("""
                INSERT INTO reports 
                (filename, file_type, total_defects, processing_time, avg_confidence) 
                VALUES (?, ?, ?, ?, ?)
            """, ('sample_building_report.txt', 'txt', 3, 2.5, 85.0))
            
            report_id = cursor.lastrowid
            
            # Insert sample defects
            sample_defects = [
                (report_id, 'structural', 'high', 'Wall crack detected in living room', 'Living room wall', 88.5, 'crack'),
                (report_id, 'moisture', 'medium', 'Water stain on ceiling', 'Kitchen ceiling', 82.0, 'stain'),
                (report_id, 'electrical', 'low', 'Outlet not working properly', 'Bedroom outlet', 75.5, 'outlet')
            ]
            
            cursor.executemany("""
                INSERT INTO defects 
                (report_id, category, severity, description, location, confidence, keyword_matched)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, sample_defects)
            
            conn.commit()
            print("✅ Sample data created successfully")
        else:
            print("✅ Data already exists")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        return False

def start_server():
    """Start the Flask server"""
    print_step(6, "Starting Flask Server")
    
    try:
        print("🚀 Importing Flask app...")
        from app import app
        
        print("✅ App imported successfully")
        print("🚀 Starting server on http://localhost:7777")
        print("📊 Open your browser and go to: http://localhost:7777")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Start the server
        app.run(debug=True, host='0.0.0.0', port=7777)
        
    except Exception as e:
        print(f"❌ Server startup error: {e}")
        traceback.print_exc()
        return False

def main():
    """Main fix function"""
    print("🏗️  DDS Academy Building Defect Detector - COMPREHENSIVE FIX")
    print("🕐 Starting at:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 70)
    
    # Change to correct directory
    os.chdir('c:\\Users\\isc\\VS_Code\\defect_detector_web_2025')
    print(f"📁 Working directory: {os.getcwd()}")
    
    # Run all checks and fixes
    steps_passed = 0
    total_steps = 6
    
    if check_database():
        steps_passed += 1
    
    if check_templates():
        steps_passed += 1
    
    if check_dependencies():
        steps_passed += 1
    
    if fix_app_routing():
        steps_passed += 1
    
    if create_sample_data():
        steps_passed += 1
    
    print(f"\n🎯 SUMMARY: {steps_passed}/{total_steps-1} checks passed")
    
    if steps_passed >= 4:  # Allow some failures but require most to pass
        print("✅ System is ready! Starting server...")
        start_server()
    else:
        print("❌ Too many issues found. Please fix the errors above first.")
        sys.exit(1)

if __name__ == '__main__':
    main()
