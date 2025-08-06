"""
FRONTEND DIAGNOSIS AND SERVER START
This will start the server and check for frontend issues
"""

import os
import sys

def check_frontend_files():
    """Check if all frontend files exist"""
    print("🔍 CHECKING FRONTEND FILES")
    print("=" * 30)
    
    required_files = [
        'templates/base.html',
        'templates/index.html', 
        'static/style.css',
        'static/js/drag-drop-fix.js'
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            missing_files.append(file)
    
    return len(missing_files) == 0

def start_server_with_debug():
    """Start server with enhanced debug information"""
    print("\n🚀 STARTING SERVER WITH DEBUG INFO")
    print("=" * 40)
    
    try:
        from app import app
        
        # Enable template debugging
        app.jinja_env.auto_reload = True
        app.config['TEMPLATES_AUTO_RELOAD'] = True
        
        print("✅ Flask app imported successfully")
        print("🌐 Server starting on http://localhost:7777")
        print("🐛 Debug mode: ON")
        print("📄 Template auto-reload: ON")
        print("\n🔧 If you see a blank page, check:")
        print("   • Browser console for JavaScript errors")
        print("   • Network tab for failed resource loads")
        print("   • Flask debug output for template errors")
        print("\n🛑 Press Ctrl+C to stop server")
        print("=" * 50)
        
        # Start with enhanced debugging
        app.run(
            debug=True, 
            host='0.0.0.0', 
            port=7777,
            use_reloader=False,
            use_debugger=True
        )
        
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main diagnosis function"""
    print("🌐 FRONTEND DIAGNOSIS & SERVER START")
    print("=" * 45)
    
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    print(f"📁 Working directory: {os.getcwd()}")
    
    # Check frontend files
    if check_frontend_files():
        print("\n✅ All frontend files present")
    else:
        print("\n⚠️ Some frontend files are missing")
    
    # Start server
    start_server_with_debug()

if __name__ == '__main__':
    main()
