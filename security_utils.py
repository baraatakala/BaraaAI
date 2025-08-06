"""
Enhanced Security Module for Building Defect Detector
Production-grade security features for Railway deployment
"""

from functools import wraps
from flask import request, abort, current_app
import hashlib
import hmac
import time
import re
from datetime import datetime, timedelta

# Rate limiting storage
_rate_limit_storage = {}

def rate_limit(max_requests=100, window=3600):  # 100 requests per hour default
    """Rate limiting decorator"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get client IP
            client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            if client_ip:
                client_ip = client_ip.split(',')[0].strip()
            
            current_time = time.time()
            window_start = current_time - window
            
            # Clean old entries
            cleanup_rate_limit_storage(window_start)
            
            # Check current rate
            if client_ip not in _rate_limit_storage:
                _rate_limit_storage[client_ip] = []
            
            # Remove old requests
            _rate_limit_storage[client_ip] = [
                req_time for req_time in _rate_limit_storage[client_ip] 
                if req_time > window_start
            ]
            
            # Check if rate limit exceeded
            if len(_rate_limit_storage[client_ip]) >= max_requests:
                abort(429)  # Too Many Requests
            
            # Add current request
            _rate_limit_storage[client_ip].append(current_time)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def cleanup_rate_limit_storage(window_start):
    """Clean old rate limit entries"""
    for ip in list(_rate_limit_storage.keys()):
        _rate_limit_storage[ip] = [
            req_time for req_time in _rate_limit_storage[ip] 
            if req_time > window_start
        ]
        if not _rate_limit_storage[ip]:
            del _rate_limit_storage[ip]

def secure_headers(response):
    """Add security headers to response"""
    # XSS Protection
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Content Type Options
    response.headers['X-Content-Type-Options'] = 'nosniff'
    
    # Frame Options
    response.headers['X-Frame-Options'] = 'DENY'
    
    # Content Security Policy
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
        "font-src 'self' https://cdnjs.cloudflare.com; "
        "img-src 'self' data:; "
        "connect-src 'self';"
    )
    
    # Strict Transport Security (HTTPS only)
    if request.is_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    
    return response

def validate_file_upload(file):
    """Enhanced file upload validation"""
    if not file or not file.filename:
        return False, "No file provided"
    
    # Check file extension
    allowed_extensions = {'.txt', '.docx', '.doc', '.pdf'}
    file_ext = file.filename.lower().split('.')[-1] if '.' in file.filename else ''
    if f'.{file_ext}' not in allowed_extensions:
        return False, f"File type .{file_ext} not allowed"
    
    # Check file size (16MB limit)
    file.seek(0, 2)  # Seek to end
    file_size = file.tell()
    file.seek(0)  # Reset to beginning
    
    if file_size > 16 * 1024 * 1024:  # 16MB
        return False, "File too large (16MB maximum)"
    
    if file_size == 0:
        return False, "Empty file not allowed"
    
    # Check filename for malicious patterns
    dangerous_patterns = ['../', '..\\', '<script', 'javascript:', 'vbscript:']
    filename_lower = file.filename.lower()
    
    for pattern in dangerous_patterns:
        if pattern in filename_lower:
            return False, "Filename contains dangerous characters"
    
    return True, "File validation passed"

def sanitize_input(text):
    """Sanitize user input"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    text = re.sub(r'[<>"\']', '', str(text))
    
    # Limit length
    if len(text) > 1000:
        text = text[:1000]
    
    return text.strip()

def generate_csrf_token():
    """Generate CSRF token"""
    import secrets
    return secrets.token_urlsafe(32)

def validate_csrf_token(token, expected_token):
    """Validate CSRF token"""
    if not token or not expected_token:
        return False
    return hmac.compare_digest(token, expected_token)

class SecurityMiddleware:
    """Security middleware class"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize security middleware"""
        app.before_request(self.before_request)
        app.after_request(self.after_request)
    
    def before_request(self):
        """Security checks before request"""
        # Block common attack patterns
        user_agent = request.headers.get('User-Agent', '').lower()
        blocked_agents = ['sqlmap', 'nmap', 'masscan', 'nikto']
        
        for blocked in blocked_agents:
            if blocked in user_agent:
                abort(403)
        
        # Check for suspicious request patterns
        if request.method == 'POST':
            content_length = request.content_length
            if content_length and content_length > 50 * 1024 * 1024:  # 50MB limit
                abort(413)  # Request Entity Too Large
    
    def after_request(self, response):
        """Add security headers after request"""
        return secure_headers(response)

# File upload security scanner
def scan_uploaded_file(file_path):
    """Basic security scan of uploaded file"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read(1024)  # Read first 1KB
        
        # Check for suspicious patterns
        suspicious_patterns = [
            b'<script',
            b'javascript:',
            b'vbscript:',
            b'<?php',
            b'<%',
            b'exec(',
            b'eval(',
        ]
        
        content_lower = content.lower()
        for pattern in suspicious_patterns:
            if pattern in content_lower:
                return False, f"Suspicious content detected"
        
        return True, "File scan passed"
        
    except Exception as e:
        return False, f"File scan error: {str(e)}"
