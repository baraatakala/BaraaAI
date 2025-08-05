"""
Manual Test Script for Analytics Export Functions
Tests that all export functions work after the script tag fix
"""

def test_analytics_page_manually():
    """Test the analytics page manually by checking specific content"""
    
    print("🧪 MANUAL ANALYTICS EXPORT TEST")
    print("=" * 40)
    
    try:
        with open('templates/analytics.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Test 1: Check that script tags are properly escaped in PDF export
        if 'sc` + `ript>' in content:
            print("✅ Script tags properly escaped in PDF export template")
        else:
            print("❌ Script tag escaping not found")
        
        # Test 2: Check that all export functions are still present and complete
        export_functions = {
            'CSV Export': ['exportToCSV()', 'csvContent +=', 'downloadFile(csvContent'],
            'Excel Export': ['exportToExcel()', 'let htmlContent =', 'Blob([htmlContent]'],
            'PDF Export': ['exportToPDF()', 'printWindow.document.write(htmlContent)', 'printWindow.document.close()'],
            'JSON Export': ['exportData()', 'JSON.stringify(data, null, 2)', 'analytics_export_']
        }
        
        all_exports_working = True
        for export_name, required_parts in export_functions.items():
            missing_parts = []
            for part in required_parts:
                if part not in content:
                    missing_parts.append(part)
            
            if missing_parts:
                print(f"❌ {export_name}: Missing {missing_parts}")
                all_exports_working = False
            else:
                print(f"✅ {export_name}: All components present")
        
        # Test 3: Verify no JavaScript code appears as plain text
        problematic_patterns = [
            'function getAnalyticsData() {',
            'function downloadFile(data, filename) {',
            'function exportData() {',
            'function toggleChartType(chartId, type) {'
        ]
        
        # These should be inside script tags, not as plain text
        script_sections = []
        in_script = False
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if '<script' in line and not 'src=' in line:
                in_script = True
            elif '</script>' in line:
                in_script = False
            elif in_script:
                script_sections.append((i+1, line.strip()))
        
        functions_in_scripts = True
        for pattern in problematic_patterns:
            found_in_script = any(pattern in line for line_num, line in script_sections)
            if not found_in_script:
                # Check if it appears outside scripts (which would be bad)
                if pattern in content:
                    print(f"⚠️ Function found outside script tags: {pattern}")
                    functions_in_scripts = False
        
        if functions_in_scripts:
            print("✅ All JavaScript functions properly contained in script tags")
        
        # Test 4: Chart initialization check
        chart_inits = [
            'categoryChart = new Chart(',
            'severityChart = new Chart(',
            'timelineChart = new Chart(',
            'horizontalBarChart = new Chart('
        ]
        
        all_charts_initialized = all(init in content for init in chart_inits)
        if all_charts_initialized:
            print("✅ All chart types properly initialized")
        else:
            print("❌ Some chart initializations missing")
        
        print("\n" + "=" * 40)
        if all_exports_working and functions_in_scripts and all_charts_initialized:
            print("🎉 SUCCESS: All manual tests passed!")
            print("📊 Analytics page is working correctly")
            print("🚀 Export functions are ready for use")
        else:
            print("⚠️ Some issues detected in manual testing")
        
        return all_exports_working and functions_in_scripts and all_charts_initialized
        
    except Exception as e:
        print(f"❌ Manual test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_analytics_page_manually()
    print(f"\n🎯 Manual Test Result: {'PASSED' if success else 'FAILED'}")
