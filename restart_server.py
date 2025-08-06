"""
RESTART SERVER WITH FIXED CODE
This will start the server with the updated error-handling code
"""

import os
import sys

def main():
    print("🔄 RESTARTING SERVER WITH FIXES")
    print("=" * 35)
    
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    print(f"📁 Working directory: {os.getcwd()}")
    
    print("✅ Code updated with error handling for missing keyword_matched column")
    print("🚀 Starting Flask server...")
    
    try:
        from app import app
        print("✅ App imported successfully")
        print("🌐 Server starting on http://localhost:7777")
        print("🔧 The app will now automatically fix database schema issues")
        print("📤 Upload functionality should work correctly")
        print("\n🛑 Press Ctrl+C to stop server")
        print("=" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=7777, use_reloader=False)
        
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
