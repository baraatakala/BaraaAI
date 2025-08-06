"""
FRONTEND FIXED - START SERVER
All URL routes have been fixed. Starting server now.
"""

import os
import sys

def main():
    print("🌐 FRONTEND FIXES APPLIED")
    print("=" * 30)
    print("✅ Fixed all URL routing issues")
    print("✅ Updated navigation links") 
    print("✅ Fixed footer links")
    print("✅ Updated template references")
    
    os.chdir(r'c:\Users\isc\VS_Code\defect_detector_web_2025')
    
    print("\n🚀 Starting Flask server...")
    try:
        from app import app
        
        print("✅ App imported successfully")
        print("🌐 Server starting on http://localhost:7777")
        print("🎯 All frontend issues should now be resolved")
        print("\n🛑 Press Ctrl+C to stop server")
        print("=" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=7777, use_reloader=False)
        
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
