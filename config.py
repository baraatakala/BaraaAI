"""
Configuration settings for Building Defect Detector
DDS Academy AI Application Building Challenge
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dds-academy-building-defect-detector-2025'
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
    DATABASE = 'building_defects.db'
    
    # Security settings
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # Performance settings
    SEND_FILE_MAX_AGE_DEFAULT = 31536000  # 1 year for static files
    
    # ML Configuration
    ML_ENABLED = True  # Set to False to use only rule-based detection
    
    # Logging Configuration
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'app.log'
    
    # Application settings
    PORT = 7777  # Unique port for DDS Academy portal
    HOST = '0.0.0.0'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    BASE_URL = 'http://localhost:7777'

class ProductionConfig(Config):
    """Production configuration for Railway deployment"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.urandom(32).hex()
    SESSION_COOKIE_SECURE = True  # Requires HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    BASE_URL = os.environ.get('BASE_URL') or 'https://yourdomain.railway.app'
    
    # Production database configuration
    DATABASE = os.environ.get('DATABASE_URL') or 'building_defects_prod.db'
    
    # Performance settings
    SEND_FILE_MAX_AGE_DEFAULT = 86400  # 1 day cache for static files
    
    # Security settings
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600  # 1 hour
    
    # Railway specific settings
    PORT = int(os.environ.get('PORT', 7777))
    HOST = '0.0.0.0'
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = 'uploads'
    
    # Logging configuration
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/app.log'

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE = ':memory:'  # In-memory database for tests
    BASE_URL = 'http://localhost:7777'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
