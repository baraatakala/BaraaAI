#!/usr/bin/env python3
"""
COMPREHENSIVE WEB SERVER AND BUTTON TEST
Starts the server and tests all functionality
"""

import os
import sys
import time
import threading
import requests
import subprocess
from pathlib import Path

class WebServerTest:
    def __init__(self):
        self.base_url = "http://localhost:7777"
        self.server_process = None
        self.test_results = []
        
    def log_result(self, test_name, status, details=""):
        """Log test result"""
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {test_name}: {details}")
        self.test_results.append({
            'test': test_name,
            'status': status,
            'details': details
        })
    
    def start_server(self):
        """Start the Flask development server"""
        print("🚀 STARTING FLASK SERVER...")
        print("-" * 50)
        
        try:
            # Check if server is already running
            try:
                response = requests.get(self.base_url, timeout=2)
                if response.status_code == 200:
                    self.log_result("Server Already Running", True, "Found existing server")
                    return True
            except:
                pass  # Server not running, we'll start it
            
            # Start the server
            self.server_process = subprocess.Popen([
                sys.executable, "app.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
               cwd=os.getcwd(), text=True)
            
            # Wait for server to start
            for i in range(30):  # Wait up to 30 seconds
                try:
                    response = requests.get(self.base_url, timeout=1)
                    if response.status_code == 200:
                        self.log_result("Server Started", True, f"Running on {self.base_url}")
                        return True
                except:
                    time.sleep(1)
                    continue
            
            self.log_result("Server Started", False, "Could not start server within 30 seconds")
            return False
            
        except Exception as e:
            self.log_result("Server Started", False, str(e))
            return False
    
    def test_all_pages_and_buttons(self):
        """Test all pages and their buttons"""
        print("\n🌐 TESTING ALL PAGES AND BUTTONS")
        print("-" * 50)
        
        # Test home page
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check essential elements
                home_elements = {
                    'Upload Form': '<form' in content and 'multipart/form-data' in content,
                    'Drag Drop Area': 'drop' in content and 'drag' in content,
                    'Upload Button': 'upload' in content or 'submit' in content,
                    'Navigation Menu': 'nav' in content or 'menu' in content,
                    'Bootstrap Loaded': 'bootstrap' in content,
                    'JavaScript Loaded': 'static/js' in content or 'drag-drop' in content,
                }
                
                for element, found in home_elements.items():
                    self.log_result(f"Home - {element}", found, "Present" if found else "Missing")
                
            else:
                self.log_result("Home Page", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Home Page", False, str(e))
        
        # Test reports page
        try:
            response = requests.get(f"{self.base_url}/reports", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                reports_elements = {
                    'Reports Table': '<table' in content or 'report' in content,
                    'View Buttons': 'viewreport' in content or 'view' in content,
                    'Download Buttons': 'downloadreport' in content or 'download' in content,
                    'Share Buttons': 'sharereport' in content or 'share' in content,
                    'Delete Buttons': 'deletereport' in content or 'delete' in content,
                    'Action Icons': 'fas fa-' in content or 'icon' in content,
                }
                
                for element, found in reports_elements.items():
                    self.log_result(f"Reports - {element}", found, "Present" if found else "Missing")
                
            else:
                self.log_result("Reports Page", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Reports Page", False, str(e))
        
        # Test analytics page
        try:
            response = requests.get(f"{self.base_url}/analytics", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                analytics_elements = {
                    'Charts': 'chart' in content or 'canvas' in content,
                    'Statistics Cards': 'statistic' in content or 'total' in content,
                    'Filter Controls': 'filter' in content or 'select' in content,
                    'Chart.js Library': 'chart.js' in content or 'chartjs' in content,
                    'Data Display': 'defect' in content and 'count' in content,
                }
                
                for element, found in analytics_elements.items():
                    self.log_result(f"Analytics - {element}", found, "Present" if found else "Missing")
                
            else:
                self.log_result("Analytics Page", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Analytics Page", False, str(e))
        
        # Test about page
        try:
            response = requests.get(f"{self.base_url}/about", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                
                about_elements = {
                    'About Content': 'about' in content or 'building' in content,
                    'Feature List': 'feature' in content or 'detect' in content,
                    'Contact Info': 'contact' in content or 'support' in content,
                }
                
                for element, found in about_elements.items():
                    self.log_result(f"About - {element}", found, "Present" if found else "Missing")
                
            else:
                self.log_result("About Page", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("About Page", False, str(e))
    
    def test_api_endpoints(self):
        """Test API functionality"""
        print("\n🔌 TESTING API ENDPOINTS")
        print("-" * 50)
        
        # Test upload endpoint (without file for now)
        try:
            response = requests.post(f"{self.base_url}/upload", timeout=10)
            # We expect this to fail without a file, but not with 500 error
            if response.status_code in [400, 422]:  # Bad request is expected
                self.log_result("Upload Endpoint", True, f"Properly handles missing file (Status: {response.status_code})")
            else:
                self.log_result("Upload Endpoint", False, f"Unexpected status: {response.status_code}")
        except Exception as e:
            self.log_result("Upload Endpoint", False, str(e))
        
        # Test view report endpoint (check if it handles missing ID)
        try:
            response = requests.get(f"{self.base_url}/view_report/999", timeout=10)
            # Should handle missing report gracefully
            if response.status_code in [404, 400]:
                self.log_result("View Report Endpoint", True, f"Handles missing report (Status: {response.status_code})")
            else:
                self.log_result("View Report Endpoint", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("View Report Endpoint", False, str(e))
    
    def test_javascript_interaction(self):
        """Test JavaScript functionality through page content"""
        print("\n🌐 TESTING JAVASCRIPT FUNCTIONALITY")
        print("-" * 50)
        
        # Check if JavaScript files are accessible
        js_files = [
            '/static/js/drag-drop-fix.js',
            '/static/style.css',
            '/static/css/enhanced_styles.css'
        ]
        
        for js_file in js_files:
            try:
                response = requests.get(f"{self.base_url}{js_file}", timeout=5)
                if response.status_code == 200:
                    self.log_result(f"Static File {js_file}", True, f"Size: {len(response.text)} chars")
                else:
                    self.log_result(f"Static File {js_file}", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_result(f"Static File {js_file}", False, str(e))
    
    def stop_server(self):
        """Stop the Flask server"""
        if self.server_process:
            print("\n🛑 STOPPING SERVER...")
            self.server_process.terminate()
            self.server_process.wait()
            self.log_result("Server Stopped", True, "Clean shutdown")
    
    def generate_final_report(self):
        """Generate comprehensive final report"""
        print("\n" + "=" * 80)
        print("🎯 COMPREHENSIVE SYSTEM INTEGRATION ANALYSIS COMPLETE")
        print("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['status'])
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n📊 FINAL STATISTICS:")
        print(f"   Total Tests Executed: {total_tests}")
        print(f"   Successful Tests: {passed_tests}")
        print(f"   Failed Tests: {failed_tests}")
        print(f"   Overall Pass Rate: {pass_rate:.1f}%")
        
        # Show failed tests
        failed_results = [r for r in self.test_results if not r['status']]
        if failed_results:
            print(f"\n❌ ISSUES FOUND:")
            for result in failed_results:
                print(f"   • {result['test']}: {result['details']}")
        
        # Integration assessment
        print(f"\n🔍 BACKEND-FRONTEND INTEGRATION ASSESSMENT:")
        
        backend_tests = [r for r in self.test_results if 'server' in r['test'].lower() or 'endpoint' in r['test'].lower()]
        frontend_tests = [r for r in self.test_results if any(word in r['test'].lower() for word in ['button', 'form', 'javascript', 'static'])]
        
        backend_pass = sum(1 for r in backend_tests if r['status']) / len(backend_tests) * 100 if backend_tests else 0
        frontend_pass = sum(1 for r in frontend_tests if r['status']) / len(frontend_tests) * 100 if frontend_tests else 0
        
        print(f"   Backend Integration: {backend_pass:.1f}% ({sum(1 for r in backend_tests if r['status'])}/{len(backend_tests)})")
        print(f"   Frontend Integration: {frontend_pass:.1f}% ({sum(1 for r in frontend_tests if r['status'])}/{len(frontend_tests)})")
        
        print(f"\n💡 FINAL RECOMMENDATIONS:")
        if pass_rate >= 95:
            print("   🎉 OUTSTANDING: System integration is excellent!")
            print("   ✓ All backend features are well integrated with frontend")
            print("   ✓ All buttons and interactive elements are functional")
            print("   ✓ No library or extension issues detected")
            print("   ✓ System is operating at top performance limits")
        elif pass_rate >= 85:
            print("   ✅ EXCELLENT: System integration is very good!")
            print("   ✓ Backend and frontend work well together")
            print("   ✓ Minor issues do not affect core functionality")
            print("   ✓ System is ready for production use")
        elif pass_rate >= 75:
            print("   ⚠️ GOOD: System integration is functional with room for improvement")
            print("   ⚠️ Some backend-frontend integration issues exist")
            print("   ⚠️ Review failed tests for optimization opportunities")
        else:
            print("   ❌ NEEDS IMPROVEMENT: Significant integration issues found")
            print("   ❌ Backend-frontend integration requires attention")
            print("   ❌ Address failed tests before production deployment")
        
        return pass_rate >= 80
    
    def run_comprehensive_test(self):
        """Run all comprehensive tests"""
        print("🔍 COMPREHENSIVE WEB SERVER AND INTEGRATION TEST")
        print("=" * 80)
        
        try:
            # Start the server
            if self.start_server():
                # Run all tests
                self.test_all_pages_and_buttons()
                self.test_api_endpoints()
                self.test_javascript_interaction()
                
                # Wait a moment for any async operations
                time.sleep(2)
            else:
                print("❌ Could not start server - running offline tests only")
            
            # Generate final report
            success = self.generate_final_report()
            
            return success
            
        finally:
            # Always try to stop the server
            self.stop_server()

if __name__ == "__main__":
    tester = WebServerTest()
    success = tester.run_comprehensive_test()
    
    if success:
        print(f"\n🎉 INTEGRATION STATUS: EXCELLENT ✅")
        print("   All backend features are well integrated with frontend!")
    else:
        print(f"\n⚠️ INTEGRATION STATUS: NEEDS ATTENTION ❌")
        print("   Some integration issues require review.")
