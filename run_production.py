#!/usr/bin/env python3
"""
Production startup script for DDS Academy Building Defect Detector
"""
import os
import sys
from app import create_app, init_database, create_sample_data

def main():
    """Main application entry point"""
    # Set environment
    os.environ.setdefault('FLASK_ENV', 'production')
    
    # Create application
    app = create_app('production')
    
    # Initialize database
    with app.app_context():
        init_database()
        # Only create sample data in development
        if app.config.get('DEBUG', False):
            create_sample_data()
    
    # Get port from environment or use default
    port = int(os.environ.get('PORT', app.config.get('PORT', 7777)))
    host = os.environ.get('HOST', app.config.get('HOST', '0.0.0.0'))
    
    print(f"🚀 Starting DDS Academy Building Defect Detector...")
    print(f"📍 Environment: {os.environ.get('FLASK_ENV', 'production')}")
    print(f"🌐 Server: http://{host}:{port}")
    print(f"📊 ML Detection: {'Enabled' if app.config.get('ML_ENABLED') else 'Disabled'}")
    
    # Run application
    app.run(
        host=host,
        port=port,
        debug=app.config.get('DEBUG', False),
        threaded=True
    )

if __name__ == '__main__':
    main()
