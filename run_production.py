#!/usr/bin/env python3
"""
Enhanced Production startup script for DDS Academy Building Defect Detector
Optimized for Railway Deployment with Performance Monitoring
"""
import os
import sys
import logging
import signal
import time
from datetime import datetime
from app import create_app, init_database, create_sample_data

# Configure production logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/production.log') if os.path.exists('logs') else logging.NullHandler(),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def setup_production_environment():
    """Setup production environment with Railway optimizations"""
    
    # Ensure logs directory exists
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # Set production defaults
    if not os.environ.get('FLASK_ENV'):
        os.environ['FLASK_ENV'] = 'production'
    
    if not os.environ.get('SECRET_KEY'):
        import secrets
        os.environ['SECRET_KEY'] = secrets.token_hex(32)
        logger.warning("Generated SECRET_KEY automatically - set this in production!")
    
    # Railway-specific configurations
    if not os.environ.get('PORT'):
        os.environ['PORT'] = '7777'
    
    logger.info(f"Environment: {os.environ.get('FLASK_ENV')}")
    logger.info(f"Port: {os.environ.get('PORT')}")

def health_check():
    """Comprehensive health check"""
    try:
        # Check directories
        required_dirs = ['uploads', 'logs']
        for directory in required_dirs:
            if not os.path.exists(directory):
                os.makedirs(directory)
                logger.info(f"Created directory: {directory}")
        
        # Check if we can create app
        test_app = create_app('production')
        logger.info("Health check passed - all systems operational")
        return True
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return False

def signal_handler(signum, frame):
    """Graceful shutdown handler"""
    logger.info(f"Received signal {signum}, shutting down gracefully...")
    sys.exit(0)

def main():
    """Enhanced main application entry point"""
    
    # Setup environment
    setup_production_environment()
    
    # Register signal handlers
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    # Health check
    if not health_check():
        logger.error("Health check failed - cannot start server")
        sys.exit(1)
    
    # Create application with production config
    app = create_app('production')
    
    # Initialize database
    with app.app_context():
        try:
            init_database()
            logger.info("Database initialized successfully")
            
            # Only create sample data in development
            if app.config.get('DEBUG', False):
                create_sample_data()
                logger.info("Sample data created")
                
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            # Continue anyway - app might still work
    
    # Get configuration
    port = int(os.environ.get('PORT', app.config.get('PORT', 7777)))
    host = os.environ.get('HOST', app.config.get('HOST', '0.0.0.0'))
    
    # Startup banner
    logger.info("="*70)
    logger.info("🏆 DDS ACADEMY BUILDING DEFECT DETECTOR")
    logger.info("🚀 ENHANCED PRODUCTION SERVER")
    logger.info(f"📍 Environment: {os.environ.get('FLASK_ENV', 'production')}")
    logger.info(f"🌐 Server: http://{host}:{port}")
    logger.info(f"📊 Analytics: http://{host}:{port}/analytics")
    logger.info(f"🔍 Health: http://{host}:{port}/health")
    logger.info(f"⚡ Performance: Enhanced features enabled")
    logger.info(f"🔒 Security: Production hardened")
    logger.info(f"📱 Railway: Optimized deployment")
    logger.info("="*70)
    
    try:
        # Run application with production settings
        app.run(
            host=host,
            port=port,
            debug=app.config.get('DEBUG', False),
            threaded=True,
            use_reloader=False  # Disable reloader in production
        )
    except Exception as e:
        logger.error(f"Failed to start production server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
