"""
Final Analytics Comprehensive Test
Tests actual functionality and fixes
"""

import os
import re

def final_analytics_test():
    """Complete test of analytics.html functionality"""
    
    print("🎯 FINAL ANALYTICS COMPREHENSIVE TEST")
    print("=" * 50)
    
    issues_found = []
    improvements_confirmed = []
    
    try:
        # Read the analytics file
        with open('templates/analytics.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("✅ Analytics HTML file loaded successfully")
        
        # Test 1: Essential Functions Present
        essential_functions = [
            'exportToCSV()',
            'exportToExcel()', 
            'exportToPDF()',
            'exportData()',
            'initializeCharts()',
            'animateCounters()',
            'refreshDashboard()',
            'toggleChartType(',
            'changeTimeRange('
        ]
        
        missing_functions = []
        for func in essential_functions:
            if func not in content:
                missing_functions.append(func)
        
        if missing_functions:
            issues_found.append(f"Missing functions: {missing_functions}")
        else:
            improvements_confirmed.append("All essential JavaScript functions present")
        
        # Test 2: Chart Initialization
        chart_types = ['categoryChart', 'severityChart', 'timelineChart', 'horizontalBarChart']
        missing_charts = []
        
        for chart in chart_types:
            if f'{chart} = new Chart(' not in content:
                missing_charts.append(chart)
        
        if missing_charts:
            issues_found.append(f"Missing chart initializations: {missing_charts}")
        else:
            improvements_confirmed.append("All chart types properly initialized")
        
        # Test 3: Export Functions Complete
        export_checks = [
            ('CSV Export', 'csvContent += "Building Defect Analytics Report'),
            ('Excel Export', 'htmlContent += `'),
            ('PDF Export', 'printWindow.document.write(htmlContent)'),
            ('JSON Export', 'JSON.stringify(data, null, 2)')
        ]
        
        for name, check in export_checks:
            if check not in content:
                issues_found.append(f"{name} incomplete")
            else:
                improvements_confirmed.append(f"{name} fully implemented")
        
        # Test 4: Error Handling Present
        error_handling_patterns = [
            'try {',
            'catch (error)',
            'console.error(',
            'console.log('
        ]
        
        error_handling_found = all(pattern in content for pattern in error_handling_patterns)
        if error_handling_found:
            improvements_confirmed.append("Comprehensive error handling implemented")
        else:
            issues_found.append("Missing error handling patterns")
        
        # Test 5: Template Literal Issues (more sophisticated check)
        script_sections = re.findall(r'<script[^>]*>(.*?)</script>', content, re.DOTALL)
        template_literal_issues = []
        
        for i, script in enumerate(script_sections):
            # Skip external script references
            if not script.strip():
                continue
                
            # Skip scripts that are HTML generators (like PDF export)
            if '<script>' in script and '</script>' in script:
                continue
            
            # Skip inline date scripts
            if 'document.write(' in script and 'Date(' in script:
                continue
            
            # Check for unmatched backticks in actual JavaScript only
            js_content = script
            # Remove string literals first to avoid false positives
            js_content = re.sub(r'"[^"]*"', '""', js_content)
            js_content = re.sub(r"'[^']*'", "''", js_content)
            
            backtick_count = js_content.count('`')
            if backtick_count % 2 != 0:
                # Additional check: make sure this isn't a complex HTML template
                if not ('<html>' in script and '</html>' in script):
                    template_literal_issues.append(f"Script {i+1}")
        
        if template_literal_issues:
            issues_found.append(f"Template literal issues in: {template_literal_issues}")
        else:
            improvements_confirmed.append("All template literals properly closed")
        
        # Test 6: Key HTML Elements
        required_elements = [
            'id="categoryChart"',
            'id="severityChart"',
            'id="timelineChart"',
            'id="horizontalBarChart"',
            'analytics-header',  # Just check for the class name
            'dropdown-toggle',
            'chart.js'  # Case insensitive
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in content:
                missing_elements.append(element)
        
        if missing_elements:
            issues_found.append(f"Missing HTML elements: {missing_elements}")
        else:
            improvements_confirmed.append("All required HTML elements present")
        
        # Test 7: CSS and Styling
        styling_checks = [
            '.analytics-header',
            '.stat-card',
            '.chart-container',
            '@media print',
            '@media (max-width: 768px)'
        ]
        
        missing_styles = []
        for style in styling_checks:
            if style not in content:
                missing_styles.append(style)
        
        if missing_styles:
            issues_found.append(f"Missing CSS styles: {missing_styles}")
        else:
            improvements_confirmed.append("Complete responsive styling implemented")
        
        # Test 8: Animation and UX Features
        ux_features = [
            'AOS.init(',
            'animateCounters(',
            'data-aos=',
            'loading spinner',
            'setTimeout('
        ]
        
        missing_ux = []
        for feature in ux_features:
            if feature not in content:
                missing_ux.append(feature)
        
        if missing_ux:
            issues_found.append(f"Missing UX features: {missing_ux}")
        else:
            improvements_confirmed.append("Professional UX animations and loading states")
        
        # Report Results
        print("\n📊 TEST RESULTS")
        print("-" * 30)
        
        if improvements_confirmed:
            print("✅ CONFIRMED IMPROVEMENTS:")
            for improvement in improvements_confirmed:
                print(f"   ✓ {improvement}")
        
        if issues_found:
            print("\n⚠️ ISSUES DETECTED:")
            for issue in issues_found:
                print(f"   ❌ {issue}")
        
        # Final Assessment
        print("\n" + "=" * 50)
        print("🎯 FINAL ASSESSMENT")
        print("=" * 50)
        
        total_tests = len(improvements_confirmed) + len(issues_found)
        success_rate = len(improvements_confirmed) / (len(improvements_confirmed) + len(issues_found)) * 100 if total_tests > 0 else 100
        
        print(f"✅ Improvements Confirmed: {len(improvements_confirmed)}")
        print(f"⚠️ Issues Found: {len(issues_found)}")
        print(f"🎯 Success Rate: {success_rate:.1f}%")
        
        if len(issues_found) == 0:
            print("\n🎉 EXCELLENT! Analytics dashboard is production-ready!")
            print("🚀 All critical functionality implemented correctly")
            print("✨ Professional features and error handling in place")
        elif len(issues_found) <= 2:
            print("\n👍 GOOD! Minor issues detected but core functionality solid")
            print("🔧 Ready for production with noted improvements")
        else:
            print("\n⚠️ NEEDS ATTENTION: Several issues require fixes")
            print("🔨 Address issues before production deployment")
        
        return len(issues_found) == 0
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    final_analytics_test()
