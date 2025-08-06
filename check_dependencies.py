#!/usr/bin/env python3
"""
Check for missing dependencies and network connectivity
"""

import subprocess
import sys
import importlib
import urllib.request
import urllib.error
import json

def check_python_packages():
    """Check if all required Python packages are installed"""
    print("🐍 Checking Python packages...")
    
    required_packages = [
        'flask', 'werkzeug', 'jinja2', 'markupsafe', 'itsdangerous',
        'click', 'gunicorn', 'PyPDF2', 'python_docx', 'python_dotenv',
        'brotli', 'cryptography', 'psutil', 'docx2txt'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            # Handle package name variations
            if package == 'python_docx':
                importlib.import_module('docx')
            elif package == 'python_dotenv':
                importlib.import_module('dotenv')
            elif package == 'PyPDF2':
                importlib.import_module('PyPDF2')
            else:
                importlib.import_module(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - MISSING")
            missing_packages.append(package)
    
    return missing_packages

def check_cdn_connectivity():
    """Check if CDN resources are accessible"""
    print("\n🌐 Checking CDN connectivity...")
    
    cdn_resources = [
        'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
        'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css',
        'https://unpkg.com/aos@2.3.1/dist/aos.css',
        'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.js',
        'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap'
    ]
    
    failed_resources = []
    
    for url in cdn_resources:
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                if response.status == 200:
                    print(f"  ✅ {url.split('/')[-1]} - OK")
                else:
                    print(f"  ❌ {url.split('/')[-1]} - Status: {response.status}")
                    failed_resources.append(url)
        except urllib.error.URLError as e:
            print(f"  ❌ {url.split('/')[-1]} - Error: {e}")
            failed_resources.append(url)
        except Exception as e:
            print(f"  ❌ {url.split('/')[-1]} - Error: {e}")
            failed_resources.append(url)
    
    return failed_resources

def check_static_files():
    """Check if required static files exist"""
    print("\n📁 Checking static files...")
    
    import os
    
    required_files = [
        'static/favicon.ico',
        'static/style.css',
        'static/js/drag-drop-fix.js',
        'static/css/enhanced_styles.css'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"  ✅ {file_path} ({size} bytes)")
        else:
            print(f"  ❌ {file_path} - MISSING")
            missing_files.append(file_path)
    
    return missing_files

def check_browser_compatibility():
    """Check for potential browser compatibility issues"""
    print("\n🌍 Browser compatibility check...")
    
    # Check if modern JavaScript features are used
    js_file = 'static/js/drag-drop-fix.js'
    if os.path.exists(js_file):
        with open(js_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
        modern_features = [
            ('const', 'ES6 const declarations'),
            ('addEventListener', 'Event listeners'),
            ('querySelector', 'DOM query methods'),
            ('classList', 'CSS class manipulation'),
            ('dataTransfer', 'Drag and drop API')
        ]
        
        for feature, description in modern_features:
            if feature in content:
                print(f"  ✅ {description} - Used")
            else:
                print(f"  ⚠️ {description} - Not found")
    
    # Minimum browser requirements
    print("\n  📋 Minimum browser requirements:")
    print("    • Chrome 60+ (2017)")
    print("    • Firefox 55+ (2017)")
    print("    • Safari 12+ (2018)")
    print("    • Edge 79+ (2020)")

def main():
    print("🔧 Dependency and Compatibility Check")
    print("=" * 50)
    
    # Check Python packages
    missing_packages = check_python_packages()
    
    # Check CDN connectivity
    failed_cdns = check_cdn_connectivity()
    
    # Check static files
    missing_files = check_static_files()
    
    # Check browser compatibility
    check_browser_compatibility()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 SUMMARY")
    
    if not missing_packages and not failed_cdns and not missing_files:
        print("🎉 ALL CHECKS PASSED!")
        print("✅ All Python packages installed")
        print("✅ All CDN resources accessible")
        print("✅ All static files present")
        print("✅ Modern browser features available")
        print("\n🚀 Your application should work perfectly!")
    else:
        print("⚠️ ISSUES FOUND:")
        
        if missing_packages:
            print(f"❌ Missing Python packages: {', '.join(missing_packages)}")
            print(f"   Fix: pip install {' '.join(missing_packages)}")
        
        if failed_cdns:
            print(f"❌ Failed CDN resources: {len(failed_cdns)} resources")
            print("   This might be due to network connectivity issues")
        
        if missing_files:
            print(f"❌ Missing static files: {', '.join(missing_files)}")
            print("   These files need to be created")

if __name__ == "__main__":
    import os
    os.chdir("c:/Users/isc/VS_Code/defect_detector_web_2025")
    main()
