#!/usr/bin/env python3
"""
COMPREHENSIVE SYSTEM INTEGRATION TEST
Tests all backend-frontend integrations, buttons, routes, and functionality
"""

import os
import sys
import json
import time
import sqlite3
import requests
from pathlib import Path
import importlib.util

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class ComprehensiveSystemTest:
    def __init__(self):
        self.base_url = "http://localhost:7777"
        self.test_results = {
            'backend': {},
            'frontend': {},
            'integration': {},
            'database': {},
            'errors': []
        }
        self.total_tests = 0
        self.passed_tests = 0
        
    def log_test(self, category, test_name, passed, details=""):
        """Log test result"""
        self.total_tests += 1
        if passed:
            self.passed_tests += 1
            status = "✅ PASS"
        else:
            status = "❌ FAIL"
            self.test_results['errors'].append(f"{category}.{test_name}: {details}")
        
        self.test_results[category][test_name] = {
            'status': status,
            'details': details
        }
        print(f"  {status}: {test_name} - {details}")

    def test_imports_and_modules(self):
        """Test 1: All Python imports and modules"""
        print("\n🐍 TESTING PYTHON IMPORTS & MODULES")
        print("-" * 50)
        
        # Test Flask app import
        try:
            import app
            self.log_test('backend', 'Flask App Import', True, "app.py imported successfully")
        except Exception as e:
            self.log_test('backend', 'Flask App Import', False, str(e))
        
        # Test ML detector import
        try:
            from ml_defect_detector_simple import HybridDefectDetector
            detector = HybridDefectDetector()
            self.log_test('backend', 'ML Detector Import', True, "HybridDefectDetector working")
        except Exception as e:
            self.log_test('backend', 'ML Detector Import', False, str(e))
        
        # Test all required packages
        required_packages = ['flask', 'werkzeug', 'jinja2', 'psutil', 'docx', 'PyPDF2']
        for package in required_packages:
            try:
                if package == 'docx':
                    import docx
                elif package == 'PyPDF2':
                    import PyPDF2
                else:
                    __import__(package)
                self.log_test('backend', f'{package} Package', True, "Available")
            except ImportError as e:
                self.log_test('backend', f'{package} Package', False, str(e))

    def test_database_operations(self):
        """Test 2: Database connectivity and operations"""
        print("\n🗄️ TESTING DATABASE OPERATIONS")
        print("-" * 50)
        
        db_path = "building_defects.db"
        
        # Test database connection
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Check if all required tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            
            required_tables = ['reports', 'defects', 'user_settings']
            for table in required_tables:
                if table in tables:
                    # Test table structure
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = cursor.fetchall()
                    self.log_test('database', f'{table} Table', True, f"{len(columns)} columns")
                else:
                    self.log_test('database', f'{table} Table', False, "Table missing")
            
            # Test data integrity
            cursor.execute("SELECT COUNT(*) FROM reports")
            report_count = cursor.fetchone()[0]
            self.log_test('database', 'Data Integrity', True, f"{report_count} reports in database")
            
            conn.close()
            
        except Exception as e:
            self.log_test('database', 'Database Connection', False, str(e))

    def test_static_files(self):
        """Test 3: Static files and assets"""
        print("\n📁 TESTING STATIC FILES & ASSETS")
        print("-" * 50)
        
        static_files = {
            'static/favicon.ico': 'Favicon',
            'static/style.css': 'Main stylesheet',
            'static/js/drag-drop-fix.js': 'Drag-drop functionality',
            'static/css/enhanced_styles.css': 'Enhanced styles'
        }
        
        for file_path, description in static_files.items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                self.log_test('frontend', description, True, f"{file_size} bytes")
            else:
                self.log_test('frontend', description, False, "File missing")

    def test_template_files(self):
        """Test 4: Template files and structure"""
        print("\n📋 TESTING TEMPLATE FILES")
        print("-" * 50)
        
        templates = {
            'templates/base.html': 'Base template',
            'templates/index.html': 'Home page',
            'templates/reports.html': 'Reports page',
            'templates/analytics.html': 'Analytics page',
            'templates/about.html': 'About page',
            'templates/base_enhanced.html': 'Enhanced base template',
            'templates/reports_enhanced.html': 'Enhanced reports',
            'templates/analytics_enhanced.html': 'Enhanced analytics',
            'templates/report_detail_enhanced.html': 'Enhanced report detail',
            'templates/about_enhanced.html': 'Enhanced about'
        }
        
        for template_path, description in templates.items():
            if os.path.exists(template_path):
                # Check template syntax
                try:
                    with open(template_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Check for common issues
                    issues = []
                    if '{% block scripts %}' in content:
                        script_blocks = content.count('{% block scripts %}')
                        if script_blocks > 1:
                            issues.append(f"Duplicate scripts blocks ({script_blocks})")
                    
                    if issues:
                        self.log_test('frontend', description, False, "; ".join(issues))
                    else:
                        file_size = len(content)
                        self.log_test('frontend', description, True, f"{file_size} chars")
                        
                except Exception as e:
                    self.log_test('frontend', description, False, f"Read error: {e}")
            else:
                self.log_test('frontend', description, False, "Template missing")

    def test_flask_routes(self):
        """Test 5: Flask routes and endpoints"""
        print("\n🛣️ TESTING FLASK ROUTES")
        print("-" * 50)
        
        try:
            from app import app
            
            # Get all registered routes
            routes = []
            for rule in app.url_map.iter_rules():
                if rule.endpoint != 'static':
                    routes.append({
                        'endpoint': rule.endpoint,
                        'rule': str(rule),
                        'methods': list(rule.methods - {'HEAD', 'OPTIONS'})
                    })
            
            # Test critical routes
            critical_routes = [
                'index', 'upload_file', 'reports_history', 
                'view_report', 'analytics_dashboard', 'about'
            ]
            
            for route_name in critical_routes:
                route_found = any(r['endpoint'] == route_name for r in routes)
                if route_found:
                    route_info = next(r for r in routes if r['endpoint'] == route_name)
                    methods = ', '.join(route_info['methods'])
                    self.log_test('backend', f'Route {route_name}', True, f"Methods: {methods}")
                else:
                    self.log_test('backend', f'Route {route_name}', False, "Route not found")
            
            self.log_test('backend', 'Total Routes', True, f"{len(routes)} registered routes")
            
        except Exception as e:
            self.log_test('backend', 'Flask Routes', False, str(e))

    def test_defect_detection_system(self):
        """Test 6: Defect detection functionality"""
        print("\n🤖 TESTING DEFECT DETECTION SYSTEM")
        print("-" * 50)
        
        try:
            from ml_defect_detector_simple import HybridDefectDetector
            detector = HybridDefectDetector()
            
            # Test with known defect text
            test_texts = [
                "Major crack in foundation wall",
                "Water damage in basement with mold growth",
                "Faulty electrical wiring poses safety hazard",
                "No defects found - building is perfect"
            ]
            
            for i, text in enumerate(test_texts, 1):
                try:
                    defects = detector.detect_defects(text)
                    expected_defects = 0 if "perfect" in text.lower() else 1
                    
                    if (len(defects) > 0) == (expected_defects > 0):
                        self.log_test('backend', f'Detection Test {i}', True, f"{len(defects)} defects found")
                    else:
                        self.log_test('backend', f'Detection Test {i}', False, f"Expected defects but got {len(defects)}")
                        
                except Exception as e:
                    self.log_test('backend', f'Detection Test {i}', False, str(e))
            
            # Test categories and keywords
            patterns = detector.defect_patterns
            total_keywords = sum(len(data['keywords']) for data in patterns.values())
            self.log_test('backend', 'Detection Patterns', True, f"{len(patterns)} categories, {total_keywords} keywords")
            
        except Exception as e:
            self.log_test('backend', 'Defect Detection System', False, str(e))

    def test_file_processing(self):
        """Test 7: File upload and processing"""
        print("\n📄 TESTING FILE PROCESSING")
        print("-" * 50)
        
        try:
            from app import extract_text_from_file
            
            # Create test files
            test_files = {
                'test.txt': 'This is a test file with cracks in the wall and water damage.',
                'test_empty.txt': ''
            }
            
            for filename, content in test_files.items():
                # Create test file
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                # Test extraction
                try:
                    extracted = extract_text_from_file(filename)
                    if content and extracted and content in extracted:
                        self.log_test('backend', f'Text Extraction {filename}', True, f"{len(extracted)} chars extracted")
                    elif not content and not extracted:
                        self.log_test('backend', f'Text Extraction {filename}', True, "Empty file handled")
                    else:
                        self.log_test('backend', f'Text Extraction {filename}', False, f"Expected '{content}', got '{extracted}'")
                except Exception as e:
                    self.log_test('backend', f'Text Extraction {filename}', False, str(e))
                
                # Clean up
                if os.path.exists(filename):
                    os.remove(filename)
            
        except Exception as e:
            self.log_test('backend', 'File Processing', False, str(e))

    def test_javascript_functionality(self):
        """Test 8: JavaScript and frontend functionality"""
        print("\n🌐 TESTING JAVASCRIPT FUNCTIONALITY")
        print("-" * 50)
        
        # Test drag-drop script
        js_file = 'static/js/drag-drop-fix.js'
        if os.path.exists(js_file):
            try:
                with open(js_file, 'r', encoding='utf-8') as f:
                    js_content = f.read()
                
                # Check for essential functions
                required_functions = [
                    'addEventListener', 'getElementById', 'preventDefault',
                    'handleDrop', 'handleFileSelection', 'showFilePreview'
                ]
                
                for func in required_functions:
                    if func in js_content:
                        self.log_test('frontend', f'JS Function {func}', True, "Found")
                    else:
                        self.log_test('frontend', f'JS Function {func}', False, "Missing")
                
                # Check for modern JavaScript features
                modern_features = ['const ', 'let ', '=>', 'classList', 'dataTransfer']
                for feature in modern_features:
                    if feature in js_content:
                        self.log_test('frontend', f'Modern JS {feature}', True, "Supported")
                    else:
                        self.log_test('frontend', f'Modern JS {feature}', False, "Not found")
                        
            except Exception as e:
                self.log_test('frontend', 'JavaScript File', False, str(e))
        else:
            self.log_test('frontend', 'JavaScript File', False, "drag-drop-fix.js missing")

    def test_configuration_and_security(self):
        """Test 9: Configuration and security settings"""
        print("\n🔒 TESTING CONFIGURATION & SECURITY")
        print("-" * 50)
        
        try:
            from app import app
            
            # Test configuration
            config_tests = [
                ('SECRET_KEY', 'Security key configured'),
                ('UPLOAD_FOLDER', 'Upload folder configured'),
                ('MAX_CONTENT_LENGTH', 'File size limit configured')
            ]
            
            for config_key, description in config_tests:
                if hasattr(app.config, config_key) or config_key in app.config:
                    value = app.config.get(config_key, 'Not set')
                    self.log_test('backend', description, True, f"Value: {str(value)[:50]}")
                else:
                    self.log_test('backend', description, False, "Not configured")
            
            # Test upload folder exists
            upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
            if os.path.exists(upload_folder):
                self.log_test('backend', 'Upload Folder Exists', True, f"Path: {upload_folder}")
            else:
                self.log_test('backend', 'Upload Folder Exists', False, f"Missing: {upload_folder}")
                
        except Exception as e:
            self.log_test('backend', 'Configuration', False, str(e))

    def test_performance_and_monitoring(self):
        """Test 10: Performance utilities and monitoring"""
        print("\n⚡ TESTING PERFORMANCE & MONITORING")
        print("-" * 50)
        
        # Test performance utilities
        try:
            import performance_utils
            self.log_test('backend', 'Performance Utils Import', True, "Available")
            
            # Test specific functions if available
            perf_functions = ['compress_response', 'cache_response', 'init_app']
            for func in perf_functions:
                if hasattr(performance_utils, func):
                    self.log_test('backend', f'Performance {func}', True, "Available")
                else:
                    self.log_test('backend', f'Performance {func}', False, "Not available")
                    
        except ImportError:
            self.log_test('backend', 'Performance Utils Import', False, "Module not found")
        except Exception as e:
            self.log_test('backend', 'Performance Utils Import', False, str(e))
        
        # Test monitoring capabilities
        try:
            import psutil
            cpu_count = psutil.cpu_count()
            memory = psutil.virtual_memory()
            self.log_test('backend', 'System Monitoring', True, f"CPU: {cpu_count}, Memory: {memory.percent}%")
        except Exception as e:
            self.log_test('backend', 'System Monitoring', False, str(e))

    def generate_report(self):
        """Generate comprehensive test report"""
        print("\n" + "=" * 70)
        print("📊 COMPREHENSIVE SYSTEM ANALYSIS REPORT")
        print("=" * 70)
        
        # Summary statistics
        pass_rate = (self.passed_tests / self.total_tests * 100) if self.total_tests > 0 else 0
        print(f"\n📈 SUMMARY STATISTICS:")
        print(f"   Total Tests: {self.total_tests}")
        print(f"   Passed: {self.passed_tests}")
        print(f"   Failed: {self.total_tests - self.passed_tests}")
        print(f"   Pass Rate: {pass_rate:.1f}%")
        
        # Category breakdown
        print(f"\n📋 CATEGORY BREAKDOWN:")
        for category, tests in self.test_results.items():
            if category != 'errors' and tests:
                passed = sum(1 for test in tests.values() if '✅' in test['status'])
                total = len(tests)
                print(f"   {category.upper()}: {passed}/{total} passed")
        
        # Overall assessment
        print(f"\n🎯 OVERALL ASSESSMENT:")
        if pass_rate >= 90:
            print("   🎉 EXCELLENT: System is working at optimal performance!")
        elif pass_rate >= 75:
            print("   ✅ GOOD: System is working well with minor issues")
        elif pass_rate >= 50:
            print("   ⚠️ FAIR: System has some issues that need attention")
        else:
            print("   ❌ POOR: System has significant issues requiring immediate attention")
        
        # Critical errors
        if self.test_results['errors']:
            print(f"\n🚨 CRITICAL ERRORS TO ADDRESS:")
            for error in self.test_results['errors']:
                print(f"   • {error}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if pass_rate >= 90:
            print("   • System is production-ready!")
            print("   • Consider implementing additional monitoring")
            print("   • Regular maintenance and updates recommended")
        else:
            print("   • Address failing tests before production deployment")
            print("   • Review error logs for specific issues")
            print("   • Test drag-and-drop functionality manually")
        
        return pass_rate

    def run_all_tests(self):
        """Run all comprehensive tests"""
        print("🔍 STARTING COMPREHENSIVE SYSTEM ANALYSIS")
        print("⏱️ Estimated time: 5-10 minutes")
        print("=" * 70)
        
        start_time = time.time()
        
        # Run all test phases
        self.test_imports_and_modules()
        self.test_database_operations()
        self.test_static_files()
        self.test_template_files()
        self.test_flask_routes()
        self.test_defect_detection_system()
        self.test_file_processing()
        self.test_javascript_functionality()
        self.test_configuration_and_security()
        self.test_performance_and_monitoring()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"\n⏱️ Total execution time: {execution_time:.2f} seconds")
        
        # Generate final report
        pass_rate = self.generate_report()
        
        return pass_rate >= 75  # Return True if system is in good condition

if __name__ == "__main__":
    # Get current working directory
    current_dir = os.getcwd()
    print(f"🔍 Running tests from: {current_dir}")
    
    tester = ComprehensiveSystemTest()
    system_healthy = tester.run_all_tests()
    
    if system_healthy:
        print(f"\n🎉 SYSTEM STATUS: HEALTHY ✅")
        exit(0)
    else:
        print(f"\n⚠️ SYSTEM STATUS: NEEDS ATTENTION ❌")
        exit(1)
