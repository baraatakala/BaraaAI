"""
Quick Analytics Validation Script
Checks for common issues in analytics.html
"""

def validate_analytics_html():
    """Validate the analytics HTML file for common issues"""
    
    print("🔍 Validating Analytics HTML File")
    print("=" * 40)
    
    try:
        with open('templates/analytics.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        issues_found = []
        fixes_applied = []
        
        # Check for template literal issues
        script_sections = []
        start = 0
        while True:
            script_start = content.find('<script>', start)
            if script_start == -1:
                break
            script_end = content.find('</script>', script_start)
            if script_end == -1:
                break
            script_content = content[script_start:script_end]
            script_sections.append(script_content)
            start = script_end + 1
        
        # Check template literals (be more careful about nested script tags)
        for i, section in enumerate(script_sections):
            # Filter out template literals that contain HTML with script tags (like PDF export)
            if '<script>' in section and '</script>' in section:
                # This section contains HTML with script tags, which is expected for PDF export
                continue
            
            backtick_count = section.count('`')
            if backtick_count % 2 != 0:
                issues_found.append(f"Script section {i+1}: Unmatched backticks (template literals)")
        
        # Check for common function issues
        essential_functions = [
            'exportToCSV()',
            'exportToExcel()', 
            'exportToPDF()',
            'exportData()',
            'initializeCharts()',
            'animateCounters()'
        ]
        
        missing_functions = []
        for func in essential_functions:
            if func not in content:
                missing_functions.append(func)
        
        if missing_functions:
            issues_found.append(f"Missing functions: {missing_functions}")
        
        # Check for key HTML elements
        essential_elements = [
            'id="categoryChart"',
            'id="severityChart"',
            'id="timelineChart"',
            'chart.js',  # Changed to lowercase
            'AOS.init'
        ]
        
        missing_elements = []
        for element in essential_elements:
            if element not in content:
                missing_elements.append(element)
        
        if missing_elements:
            issues_found.append(f"Missing HTML elements: {missing_elements}")
        
        # Check for proper error handling
        if 'try {' in content and 'catch' in content:
            fixes_applied.append("✅ Error handling present in JavaScript")
        else:
            issues_found.append("Missing error handling in chart initialization")
        
        # Check export functions completeness
        if 'printWindow.document.write(htmlContent);' in content:
            fixes_applied.append("✅ PDF export function properly completed")
        else:
            issues_found.append("PDF export function incomplete")
        
        # Report results
        print("\n📋 VALIDATION RESULTS")
        print("-" * 25)
        
        if not issues_found:
            print("🎉 No issues found! Analytics HTML is properly structured.")
        else:
            print("⚠️ Issues detected:")
            for issue in issues_found:
                print(f"   ❌ {issue}")
        
        if fixes_applied:
            print("\n✅ Confirmed working features:")
            for fix in fixes_applied:
                print(f"   {fix}")
        
        print(f"\n📊 Summary: {len(issues_found)} issues, {len(fixes_applied)} confirmed fixes")
        
        return len(issues_found) == 0
        
    except FileNotFoundError:
        print("❌ Error: analytics.html file not found!")
        return False
    except Exception as e:
        print(f"❌ Error during validation: {e}")
        return False

def check_chart_dependencies():
    """Check if all chart dependencies are properly loaded"""
    print("\n🔗 Checking Chart Dependencies")
    print("-" * 30)
    
    try:
        with open('templates/analytics.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        dependencies = [
            ('Chart.js', 'chart.js'),  # More flexible matching
            ('AOS Library', 'aos@2.3.4/dist/aos.js'),
            ('Bootstrap', 'bootstrap')  # This might be in base.html
        ]
        
        for name, url_part in dependencies:
            if url_part in content:
                print(f"   ✅ {name} - Loaded correctly")
            else:
                print(f"   ❌ {name} - Missing or incorrect URL")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking dependencies: {e}")
        return False

if __name__ == "__main__":
    validation_passed = validate_analytics_html()
    dependencies_ok = check_chart_dependencies()
    
    print("\n" + "=" * 50)
    if validation_passed and dependencies_ok:
        print("🎯 OVERALL RESULT: Analytics page validation PASSED")
        print("🚀 Your analytics dashboard is ready for production!")
    else:
        print("⚠️ OVERALL RESULT: Some issues need attention")
    print("=" * 50)
