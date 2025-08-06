"""
Performance Enhancement Module for Building Defect Detector
Adds caching, compression, and optimization features
"""

from functools import wraps
from flask import request, make_response
import gzip
import io
import time
from datetime import datetime, timedelta

# Simple in-memory cache for production
_cache = {}
_cache_timestamps = {}

def cached(timeout=300):  # 5 minutes default
    """Simple caching decorator"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Create cache key from function name and args
            cache_key = f"{f.__name__}_{hash(str(args) + str(kwargs))}"
            
            # Check if cached result exists and is still valid
            if cache_key in _cache and cache_key in _cache_timestamps:
                if datetime.now() - _cache_timestamps[cache_key] < timedelta(seconds=timeout):
                    return _cache[cache_key]
            
            # Execute function and cache result
            result = f(*args, **kwargs)
            _cache[cache_key] = result
            _cache_timestamps[cache_key] = datetime.now()
            
            # Clean old cache entries
            cleanup_cache()
            
            return result
        return decorated_function
    return decorator

def cleanup_cache():
    """Remove expired cache entries"""
    now = datetime.now()
    expired_keys = []
    
    for key, timestamp in _cache_timestamps.items():
        if now - timestamp > timedelta(minutes=10):  # Remove entries older than 10 minutes
            expired_keys.append(key)
    
    for key in expired_keys:
        _cache.pop(key, None)
        _cache_timestamps.pop(key, None)

def gzip_response(f):
    """Compress responses with gzip"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        response = make_response(f(*args, **kwargs))
        
        # Check if client accepts gzip encoding
        if 'gzip' not in request.headers.get('Accept-Encoding', ''):
            return response
        
        # Don't compress if response is too small
        if len(response.get_data()) < 1000:
            return response
        
        # Compress the response
        gzip_buffer = io.BytesIO()
        with gzip.GzipFile(fileobj=gzip_buffer, mode='wb') as gzip_file:
            gzip_file.write(response.get_data())
        
        response.set_data(gzip_buffer.getvalue())
        response.headers['Content-Encoding'] = 'gzip'
        response.headers['Content-Length'] = len(response.get_data())
        
        return response
    return decorated_function

def add_performance_headers(response):
    """Add performance-related headers"""
    # Enable browser caching for static resources
    if request.endpoint == 'static':
        response.headers['Cache-Control'] = 'public, max-age=86400'  # 1 day
    
    # Add compression hint
    response.headers['Vary'] = 'Accept-Encoding'
    
    return response

# Database connection optimization
class DatabasePool:
    """Simple database connection management"""
    def __init__(self):
        self.connections = {}
        self.last_used = {}
    
    def get_connection(self, db_path):
        """Get a database connection from pool"""
        import sqlite3
        
        # Clean old connections
        self.cleanup_connections()
        
        if db_path not in self.connections:
            conn = sqlite3.connect(db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self.connections[db_path] = conn
        
        self.last_used[db_path] = datetime.now()
        return self.connections[db_path]
    
    def cleanup_connections(self):
        """Close unused connections"""
        now = datetime.now()
        old_connections = []
        
        for db_path, last_used in self.last_used.items():
            if now - last_used > timedelta(minutes=5):
                old_connections.append(db_path)
        
        for db_path in old_connections:
            if db_path in self.connections:
                self.connections[db_path].close()
                del self.connections[db_path]
                del self.last_used[db_path]

# Global database pool instance
db_pool = DatabasePool()

def compress_response(response_data):
    """Compress response data"""
    if isinstance(response_data, str):
        response_data = response_data.encode('utf-8')
    return gzip.compress(response_data)

def cache_response(key, data, timeout=300):
    """Cache response data"""
    _cache[key] = data
    _cache_timestamps[key] = datetime.now()
    return data

def init_app(app):
    """Initialize performance utilities with Flask app"""
    app.config.setdefault('COMPRESS_RESPONSES', True)
    app.config.setdefault('CACHE_TIMEOUT', 300)
    return app
