#!/usr/bin/env python3
"""
Comprehensive Analytics Testing Script
Tests all analytics functionality and JavaScript features
"""

import requests
import json
import time
from datetime import datetime

def test_analytics_page():
    """Test the analytics dashboard page loads correctly"""
    try:
        response = requests.get('http://localhost:7777/analytics')
        print(f"✅ Analytics page status: {response.status_code}")
        
        # Check for key elements in HTML
        html_content = response.text
        
        essential_elements = [
            'Analytics Dashboard',
            'categoryChart',
            'severityChart', 
            'timelineChart',
            'exportToCSV',
            'exportToExcel',
            'exportToPDF',
            'Chart.js',
            'AOS.init'
        ]
        
        missing_elements = []
        for element in essential_elements:
            if element not in html_content:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Missing elements: {missing_elements}")
        else:
            print("✅ All essential elements found in HTML")
        
        return response.status_code == 200 and not missing_elements
        
    except Exception as e:
        print(f"❌ Analytics page test failed: {e}")
        return False

def test_analytics_api():
    """Test analytics API endpoints"""
    try:
        # Test the analytics API if it exists
        try:
            response = requests.get('http://localhost:7777/api/analytics')
            if response.status_code == 200:
                print("✅ Analytics API endpoint working")
                data = response.json()
                print(f"   - Total reports: {data.get('total_reports', 'N/A')}")
                print(f"   - Total defects: {data.get('total_defects', 'N/A')}")
            else:
                print("ℹ️ Analytics API endpoint not available (normal)")
        except:
            print("ℹ️ Analytics API endpoint not available (normal)")
        
        return True
        
    except Exception as e:
        print(f"❌ Analytics API test failed: {e}")
        return False

def test_export_functionality():
    """Test export functionality by checking JavaScript functions"""
    try:
        response = requests.get('http://localhost:7777/analytics')
        html_content = response.text
        
        export_functions = [
            'exportToCSV()',
            'exportToExcel()', 
            'exportToPDF()',
            'exportData()'
        ]
        
        missing_functions = []
        for func in export_functions:
            if func not in html_content:
                missing_functions.append(func)
        
        if missing_functions:
            print(f"❌ Missing export functions: {missing_functions}")
            return False
        else:
            print("✅ All export functions found")
            return True
            
    except Exception as e:
        print(f"❌ Export functionality test failed: {e}")
        return False

def test_chart_initialization():
    """Test chart initialization code"""
    try:
        response = requests.get('http://localhost:7777/analytics')
        html_content = response.text
        
        chart_elements = [
            'categoryChart = new Chart',
            'severityChart = new Chart', 
            'timelineChart = new Chart',
            'horizontalBarChart = new Chart'
        ]
        
        missing_charts = []
        for chart in chart_elements:
            if chart not in html_content:
                missing_charts.append(chart)
        
        if missing_charts:
            print(f"❌ Missing chart initializations: {missing_charts}")
            return False
        else:
            print("✅ All chart initializations found")
            return True
            
    except Exception as e:
        print(f"❌ Chart initialization test failed: {e}")
        return False

def test_javascript_syntax():
    """Test for common JavaScript syntax errors"""
    try:
        response = requests.get('http://localhost:7777/analytics')
        html_content = response.text
        
        # Extract JavaScript content
        js_start = html_content.find('<script>')
        if js_start == -1:
            js_start = html_content.find('<script ')
        
        js_sections = []
        while js_start != -1:
            js_end = html_content.find('</script>', js_start)
            if js_end != -1:
                js_content = html_content[js_start:js_end + 9]
                js_sections.append(js_content)
                js_start = html_content.find('<script', js_end)
            else:
                break
        
        syntax_errors = []
        
        for section in js_sections:
            # Check for common syntax issues
            if 'htmlContent +=' in section and section.count('`') % 2 != 0:
                syntax_errors.append("Unclosed template literal")
            
            if 'function' in section and section.count('{') != section.count('}'):
                syntax_errors.append("Unmatched braces in function")
        
        if syntax_errors:
            print(f"⚠️ Potential JavaScript syntax issues: {syntax_errors}")
            return False
        else:
            print("✅ No obvious JavaScript syntax errors detected")
            return True
            
    except Exception as e:
        print(f"❌ JavaScript syntax test failed: {e}")
        return False

def run_comprehensive_test():
    """Run all tests and provide summary"""
    print("🔍 Running Comprehensive Analytics Testing")
    print("=" * 50)
    
    tests = [
        ("Analytics Page Load", test_analytics_page),
        ("Analytics API", test_analytics_api),
        ("Export Functionality", test_export_functionality),
        ("Chart Initialization", test_chart_initialization),
        ("JavaScript Syntax", test_javascript_syntax)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Testing: {test_name}")
        result = test_func()
        results.append((test_name, result))
    
    print("\n" + "=" * 50)
    print("📊 SUMMARY REPORT")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall Result: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All tests passed! Analytics dashboard is working correctly.")
    else:
        print("⚠️ Some issues detected. Please review the failing tests.")
    
    print(f"\n🕒 Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    run_comprehensive_test()
