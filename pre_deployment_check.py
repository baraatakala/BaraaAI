"""
Pre-Deployment Checklist for DDS Academy Building Defect Detector
Comprehensive system check before production deployment
"""

import os
import json
import re
from datetime import datetime

def check_project_structure():
    """Check if all required files are present"""
    print("📁 CHECKING PROJECT STRUCTURE")
    print("=" * 40)
    
    required_files = [
        'app.py',
        'config.py',
        'requirements.txt',
        'Procfile',
        'runtime.txt',
        'templates/base.html',
        'templates/index.html',
        'templates/analytics.html',
        'templates/reports.html',
        'static/style.css'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def check_dependencies():
    """Check requirements.txt for all necessary dependencies"""
    print("\n📦 CHECKING DEPENDENCIES")
    print("=" * 40)
    
    try:
        with open('requirements.txt', 'r') as f:
            requirements = f.read().lower()
        
        essential_deps = [
            'flask',
            'sqlite3',  # Usually built-in but check usage
            'datetime',  # Built-in
            'werkzeug'
        ]
        
        recommended_deps = [
            'gunicorn',  # For production server
            'python-dotenv',  # For environment variables
        ]
        
        missing_essential = []
        missing_recommended = []
        
        for dep in essential_deps:
            if dep not in requirements and dep not in ['sqlite3', 'datetime']:  # Skip built-ins
                missing_essential.append(dep)
        
        for dep in recommended_deps:
            if dep not in requirements:
                missing_recommended.append(dep)
        
        if missing_essential:
            print(f"❌ Missing essential dependencies: {missing_essential}")
        else:
            print("✅ All essential dependencies present")
        
        if missing_recommended:
            print(f"⚠️ Recommended for production: {missing_recommended}")
        else:
            print("✅ All recommended dependencies present")
        
        return len(missing_essential) == 0
        
    except FileNotFoundError:
        print("❌ requirements.txt not found!")
        return False

def check_security_settings():
    """Check for security configurations"""
    print("\n🔒 CHECKING SECURITY SETTINGS")
    print("=" * 40)
    
    security_issues = []
    
    try:
        with open('app.py', 'r') as f:
            app_content = f.read()
        
        # Check for debug mode
        if 'debug=True' in app_content:
            security_issues.append("Debug mode should be False in production")
        
        # Check for secret key
        if 'SECRET_KEY' not in app_content and 'secret_key' not in app_content and 'config' not in app_content:
            security_issues.append("No SECRET_KEY found - needed for sessions")
        
        # Check for hardcoded secrets
        if 'password' in app_content.lower() or 'api_key' in app_content.lower():
            security_issues.append("Potential hardcoded secrets detected")
        
        if security_issues:
            print("⚠️ Security issues found:")
            for issue in security_issues:
                print(f"   - {issue}")
        else:
            print("✅ Basic security checks passed")
        
        return len(security_issues) == 0
        
    except FileNotFoundError:
        print("❌ app.py not found!")
        return False

def check_database_setup():
    """Check database configuration"""
    print("\n🗄️ CHECKING DATABASE SETUP")
    print("=" * 40)
    
    db_files = [f for f in os.listdir('.') if f.endswith('.db')]
    
    if db_files:
        print(f"✅ Database files found: {db_files}")
        
        # Check if database has data
        try:
            import sqlite3
            for db_file in db_files:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                if tables:
                    print(f"   - {db_file}: {len(tables)} tables found")
                else:
                    print(f"   - {db_file}: No tables found")
                conn.close()
        except Exception as e:
            print(f"   ⚠️ Could not check database contents: {e}")
        
        return True
    else:
        print("⚠️ No database files found - app will create them on first run")
        return True

def check_static_files():
    """Check static files optimization"""
    print("\n🎨 CHECKING STATIC FILES")
    print("=" * 40)
    
    static_issues = []
    
    # Check CSS file
    try:
        with open('static/style.css', 'r') as f:
            css_content = f.read()
        
        if len(css_content) > 100000:  # > 100KB
            static_issues.append("CSS file is large - consider minification")
        
        if '/* TODO' in css_content or '/* FIXME' in css_content:
            static_issues.append("TODO/FIXME comments found in CSS")
        
        print("✅ CSS file checked")
        
    except FileNotFoundError:
        static_issues.append("static/style.css not found")
    
    # Check JS file if exists
    if os.path.exists('static/script.js'):
        try:
            with open('static/script.js', 'r') as f:
                js_content = f.read()
            
            if 'console.log(' in js_content:
                static_issues.append("Console.log statements found - remove for production")
            
            if 'debugger;' in js_content:
                static_issues.append("Debugger statements found - remove for production")
            
            print("✅ JavaScript file checked")
            
        except FileNotFoundError:
            pass
    
    if static_issues:
        print("⚠️ Static file issues:")
        for issue in static_issues:
            print(f"   - {issue}")
    else:
        print("✅ Static files optimized")
    
    return len(static_issues) == 0

def check_deployment_config():
    """Check deployment configuration files"""
    print("\n🚀 CHECKING DEPLOYMENT CONFIG")
    print("=" * 40)
    
    config_issues = []
    
    # Check Procfile
    if os.path.exists('Procfile'):
        with open('Procfile', 'r') as f:
            procfile_content = f.read()
        
        if 'gunicorn' in procfile_content:
            print("✅ Procfile configured with Gunicorn")
        elif 'python' in procfile_content:
            print("⚠️ Procfile uses python directly - consider Gunicorn for production")
        else:
            config_issues.append("Procfile format unclear")
    else:
        config_issues.append("Procfile missing - needed for deployment")
    
    # Check runtime.txt
    if os.path.exists('runtime.txt'):
        with open('runtime.txt', 'r') as f:
            runtime_content = f.read().strip()
        
        if runtime_content.startswith('python-'):
            print(f"✅ Python runtime specified: {runtime_content}")
        else:
            config_issues.append("Invalid runtime.txt format")
    else:
        print("⚠️ runtime.txt missing - platform will use default Python version")
    
    if config_issues:
        print("❌ Deployment config issues:")
        for issue in config_issues:
            print(f"   - {issue}")
        return False
    else:
        return True

def check_performance():
    """Check for performance optimizations"""
    print("\n⚡ CHECKING PERFORMANCE")
    print("=" * 40)
    
    perf_recommendations = []
    
    try:
        with open('app.py', 'r') as f:
            app_content = f.read()
        
        # Check for database connection handling
        if 'sqlite3.connect(' in app_content:
            if 'close()' not in app_content:
                perf_recommendations.append("Consider proper database connection cleanup")
        
        # Check for caching
        if '@cache' not in app_content and 'cache' not in app_content.lower():
            perf_recommendations.append("Consider adding caching for better performance")
        
        # Check for compression
        if 'gzip' not in app_content and 'compress' not in app_content:
            perf_recommendations.append("Consider enabling compression for responses")
        
        if perf_recommendations:
            print("💡 Performance recommendations:")
            for rec in perf_recommendations:
                print(f"   - {rec}")
        else:
            print("✅ Basic performance checks passed")
        
        return True
        
    except FileNotFoundError:
        print("❌ app.py not found!")
        return False

def create_deployment_summary():
    """Create a deployment summary report"""
    print("\n📋 DEPLOYMENT SUMMARY")
    print("=" * 50)
    
    # Run all checks
    checks = [
        ("Project Structure", check_project_structure()),
        ("Dependencies", check_dependencies()),
        ("Security Settings", check_security_settings()),
        ("Database Setup", check_database_setup()),
        ("Static Files", check_static_files()),
        ("Deployment Config", check_deployment_config()),
        ("Performance", check_performance())
    ]
    
    passed_checks = sum(1 for _, result in checks if result)
    total_checks = len(checks)
    
    print(f"\n🎯 OVERALL READINESS: {passed_checks}/{total_checks} checks passed")
    print("-" * 30)
    
    for check_name, result in checks:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {check_name}")
    
    deployment_ready = passed_checks >= total_checks - 1  # Allow 1 non-critical failure
    
    print("\n" + "=" * 50)
    if deployment_ready:
        print("🎉 READY FOR DEPLOYMENT!")
        print("🚀 Your application meets production standards")
    else:
        print("⚠️ NEEDS ATTENTION BEFORE DEPLOYMENT")
        print("🔧 Please address the failed checks above")
    
    print(f"\n📅 Check completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return deployment_ready

if __name__ == "__main__":
    print("🏆 DDS ACADEMY BUILDING DEFECT DETECTOR")
    print("🔍 PRE-DEPLOYMENT CHECKLIST")
    print("=" * 60)
    
    ready = create_deployment_summary()
    
    if ready:
        print("\n🎯 NEXT STEPS:")
        print("1. Test the application one final time locally")
        print("2. Commit all changes to version control")
        print("3. Deploy to your chosen platform (Heroku, Railway, etc.)")
        print("4. Run post-deployment tests")
        print("5. Monitor application performance")
    else:
        print("\n🔧 ACTION REQUIRED:")
        print("1. Address the failed checks above")
        print("2. Re-run this checklist")
        print("3. Proceed with deployment when all checks pass")
