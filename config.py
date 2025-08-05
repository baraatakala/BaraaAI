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
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SESSION_COOKIE_SECURE = True  # Requires HTTPS
    BASE_URL = os.environ.get('BASE_URL') or 'https://yourdomain.com'
    
    # Production database (could be upgraded to PostgreSQL)
    DATABASE = os.environ.get('DATABASE_URL') or 'building_defects_prod.db'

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
