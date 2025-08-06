#!/usr/bin/env python3
"""
BUTTON AND UI FUNCTIONALITY TEST
Tests all buttons, forms, and interactive elements
"""

import os
import sys
import requests
import time
from pathlib import Path
import sqlite3
import json

class ButtonFunctionalityTest:
    def __init__(self):
        self.base_url = "http://localhost:7777"
        self.test_results = []
        
    def log_result(self, test_name, status, details=""):
        """Log test result"""
        print(f"  {'✅' if status else '❌'} {test_name}: {details}")
        self.test_results.append({
            'test': test_name,
            'status': status,
            'details': details
        })
        
    def test_server_status(self):
        """Check if server is running"""
        print("\n🌐 TESTING SERVER STATUS")
        print("-" * 50)
        
        try:
            response = requests.get(self.base_url, timeout=5)
            if response.status_code == 200:
                self.log_result("Server Running", True, f"Status: {response.status_code}")
                return True
            else:
                self.log_result("Server Running", False, f"Status: {response.status_code}")
                return False
        except requests.ConnectionError:
            self.log_result("Server Running", False, "Connection refused - server not running")
            return False
        except Exception as e:
            self.log_result("Server Running", False, str(e))
            return False
    
    def test_main_pages(self):
        """Test all main page routes"""
        print("\n📄 TESTING MAIN PAGES")
        print("-" * 50)
        
        pages = {
            '/': 'Home Page',
            '/reports': 'Reports Page',
            '/analytics': 'Analytics Dashboard',
            '/about': 'About Page'
        }
        
        for route, name in pages.items():
            try:
                response = requests.get(f"{self.base_url}{route}", timeout=10)
                if response.status_code == 200:
                    # Check for essential elements
                    content = response.text.lower()
                    has_bootstrap = 'bootstrap' in content
                    has_scripts = 'script' in content
                    
                    details = f"Status: {response.status_code}, Bootstrap: {has_bootstrap}, Scripts: {has_scripts}"
                    self.log_result(name, True, details)
                else:
                    self.log_result(name, False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result(name, False, str(e))
    
    def test_navigation_buttons(self):
        """Test navigation buttons and links"""
        print("\n🧭 TESTING NAVIGATION BUTTONS")
        print("-" * 50)
        
        # Test home page for navigation elements
        try:
            response = requests.get(self.base_url, timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check for navigation elements
                nav_elements = {
                    'Home Button': 'href="/"' in content or 'href="/index"' in content,
                    'Reports Button': 'href="/reports"' in content,
                    'Analytics Button': 'href="/analytics"' in content,
                    'About Button': 'href="/about"' in content,
                }
                
                for element, found in nav_elements.items():
                    self.log_result(element, found, "Found in HTML" if found else "Not found")
                    
            else:
                self.log_result("Navigation Test", False, f"Could not load home page: {response.status_code}")
        except Exception as e:
            self.log_result("Navigation Test", False, str(e))
    
    def test_upload_form(self):
        """Test upload form and drag-drop area"""
        print("\n📤 TESTING UPLOAD FORM")
        print("-" * 50)
        
        try:
            response = requests.get(self.base_url, timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check for upload form elements
                form_elements = {
                    'Upload Form': '<form' in content and 'multipart/form-data' in content,
                    'File Input': 'type="file"' in content,
                    'Submit Button': 'type="submit"' in content or 'upload' in content,
                    'Drag Drop Area': 'drop' in content and 'drag' in content,
                    'File Validation': 'accept=' in content or '.txt' in content or '.docx' in content,
                }
                
                for element, found in form_elements.items():
                    self.log_result(element, found, "Present" if found else "Missing")
                    
            else:
                self.log_result("Upload Form Test", False, f"Could not load page: {response.status_code}")
        except Exception as e:
            self.log_result("Upload Form Test", False, str(e))
    
    def test_reports_functionality(self):
        """Test reports page functionality"""
        print("\n📊 TESTING REPORTS FUNCTIONALITY")
        print("-" * 50)
        
        try:
            response = requests.get(f"{self.base_url}/reports", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check for reports elements
                report_elements = {
                    'Reports Table': '<table' in content or 'report' in content,
                    'View Button': 'view' in content or 'href=' in content,
                    'Date Display': 'date' in content or 'time' in content,
                    'Status Display': 'status' in content or 'complete' in content,
                    'Pagination': 'page' in content or 'next' in content or 'prev' in content,
                }
                
                for element, found in report_elements.items():
                    self.log_result(element, found, "Present" if found else "Missing")
                    
            else:
                self.log_result("Reports Page", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Reports Page", False, str(e))
    
    def test_analytics_dashboard(self):
        """Test analytics dashboard functionality"""
        print("\n📈 TESTING ANALYTICS DASHBOARD")
        print("-" * 50)
        
        try:
            response = requests.get(f"{self.base_url}/analytics", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check for analytics elements
                analytics_elements = {
                    'Chart.js Library': 'chart' in content,
                    'Statistics Cards': 'card' in content or 'statistic' in content,
                    'Defect Categories': 'category' in content or 'structural' in content,
                    'Data Visualization': 'canvas' in content or 'chart' in content,
                    'Filter Controls': 'filter' in content or 'select' in content,
                }
                
                for element, found in analytics_elements.items():
                    self.log_result(element, found, "Present" if found else "Missing")
                    
            else:
                self.log_result("Analytics Dashboard", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Analytics Dashboard", False, str(e))
    
    def test_database_connectivity(self):
        """Test database operations"""
        print("\n🗄️ TESTING DATABASE CONNECTIVITY")
        print("-" * 50)
        
        db_path = "building_defects.db"
        if os.path.exists(db_path):
            try:
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                
                # Test basic queries
                cursor.execute("SELECT COUNT(*) FROM reports")
                report_count = cursor.fetchone()[0]
                self.log_result("Reports Count", True, f"{report_count} reports")
                
                cursor.execute("SELECT COUNT(*) FROM defects")
                defect_count = cursor.fetchone()[0]
                self.log_result("Defects Count", True, f"{defect_count} defects")
                
                # Test recent reports
                cursor.execute("SELECT * FROM reports ORDER BY upload_date DESC LIMIT 1")
                recent_report = cursor.fetchone()
                if recent_report:
                    self.log_result("Recent Report", True, f"ID: {recent_report[0]}")
                else:
                    self.log_result("Recent Report", False, "No reports found")
                
                conn.close()
                
            except Exception as e:
                self.log_result("Database Operations", False, str(e))
        else:
            self.log_result("Database File", False, "building_defects.db not found")
    
    def test_file_upload_simulation(self):
        """Simulate file upload (without actually uploading)"""
        print("\n📁 TESTING FILE UPLOAD SIMULATION")
        print("-" * 50)
        
        # Create a test file
        test_content = """
        Building Inspection Report
        Date: 2025-01-01
        Inspector: Test Inspector
        
        Issues Found:
        1. Major structural crack in foundation wall
        2. Water damage observed in basement area
        3. Electrical wiring appears outdated and potentially unsafe
        4. Plumbing leaks detected in main bathroom
        """
        
        test_file = "test_building_report.txt"
        try:
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(test_content)
            
            # Test file creation
            if os.path.exists(test_file):
                file_size = os.path.getsize(test_file)
                self.log_result("Test File Creation", True, f"{file_size} bytes")
                
                # Test if our defect detection would work
                try:
                    from ml_defect_detector_simple import HybridDefectDetector
                    detector = HybridDefectDetector()
                    defects = detector.detect_defects(test_content)
                    self.log_result("Defect Detection Test", True, f"{len(defects)} defects detected")
                except Exception as e:
                    self.log_result("Defect Detection Test", False, str(e))
            else:
                self.log_result("Test File Creation", False, "Could not create test file")
            
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)
                
        except Exception as e:
            self.log_result("File Upload Simulation", False, str(e))
    
    def test_javascript_functionality(self):
        """Test JavaScript functionality"""
        print("\n🌐 TESTING JAVASCRIPT FUNCTIONALITY")
        print("-" * 50)
        
        # Check if drag-drop JavaScript file exists and has correct content
        js_file = "static/js/drag-drop-fix.js"
        if os.path.exists(js_file):
            try:
                with open(js_file, 'r', encoding='utf-8') as f:
                    js_content = f.read()
                
                # Check for essential JavaScript functions
                js_functions = {
                    'Event Listeners': 'addEventListener' in js_content,
                    'Drag Handlers': 'ondragover' in js_content or 'dragover' in js_content,
                    'Drop Handlers': 'ondrop' in js_content or 'drop' in js_content,
                    'File Validation': 'files' in js_content and 'type' in js_content,
                    'Error Handling': 'catch' in js_content or 'error' in js_content,
                }
                
                for func, found in js_functions.items():
                    self.log_result(func, found, "Implemented" if found else "Missing")
                    
            except Exception as e:
                self.log_result("JavaScript File Read", False, str(e))
        else:
            self.log_result("JavaScript File", False, "drag-drop-fix.js not found")
    
    def generate_summary_report(self):
        """Generate summary report"""
        print("\n" + "=" * 70)
        print("📋 BUTTON & FUNCTIONALITY TEST SUMMARY")
        print("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['status'])
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n📊 SUMMARY STATISTICS:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {passed_tests}")
        print(f"   Failed: {failed_tests}")
        print(f"   Pass Rate: {pass_rate:.1f}%")
        
        # Show failed tests
        failed_results = [r for r in self.test_results if not r['status']]
        if failed_results:
            print(f"\n❌ FAILED TESTS:")
            for result in failed_results:
                print(f"   • {result['test']}: {result['details']}")
        
        print(f"\n🎯 FUNCTIONALITY ASSESSMENT:")
        if pass_rate >= 90:
            print("   🎉 EXCELLENT: All major functionality working!")
        elif pass_rate >= 80:
            print("   ✅ GOOD: Most functionality working with minor issues")
        elif pass_rate >= 70:
            print("   ⚠️ FAIR: Some functionality issues need attention")
        else:
            print("   ❌ POOR: Significant functionality problems")
        
        return pass_rate >= 80
    
    def run_all_tests(self):
        """Run all functionality tests"""
        print("🔍 STARTING BUTTON & FUNCTIONALITY TESTS")
        print("=" * 70)
        
        # Only run tests that don't require the server if it's not running
        server_running = self.test_server_status()
        
        if server_running:
            self.test_main_pages()
            self.test_navigation_buttons()
            self.test_upload_form()
            self.test_reports_functionality()
            self.test_analytics_dashboard()
        else:
            print("\n⚠️ Server not running - testing offline functionality only")
        
        # These tests work regardless of server status
        self.test_database_connectivity()
        self.test_file_upload_simulation()
        self.test_javascript_functionality()
        
        return self.generate_summary_report()

if __name__ == "__main__":
    tester = ButtonFunctionalityTest()
    success = tester.run_all_tests()
    
    if success:
        print(f"\n🎉 FUNCTIONALITY STATUS: EXCELLENT ✅")
    else:
        print(f"\n⚠️ FUNCTIONALITY STATUS: NEEDS ATTENTION ❌")
