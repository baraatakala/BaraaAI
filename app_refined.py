"""
DDS Academy Building Defect Detector - Refined Application
===========================================================

Enhanced Flask application for AI-powered building defect detection with:
- Clean architecture and best practices
- Comprehensive error handling
- Performance optimizations
- Security enhancements
- Professional code structure

Author: DDS Academy Competition Entry
Version: 2.1.0-refined
"""

# Standard library imports
import os
import sys
import json
import re
import sqlite3
import secrets
import logging
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Union, Tuple, Any

# Third-party imports
from flask import (
    Flask, render_template, request, jsonify, redirect, 
    url_for, flash, send_file, session, current_app
)
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from logging.handlers import RotatingFileHandler
from docx import Document

# Local imports
from config import config

# Constants
APP_VERSION = "2.1.0-refined"
DEFAULT_PORT = 7777
MAX_FILE_SIZE_MB = 16
DEFAULT_CONFIDENCE_THRESHOLD = 0.3

class AppConstants:
    """Application constants for better maintainability"""
    
    # Defect categories with enhanced keywords
    DEFECT_CATEGORIES = {
        'structural': [
            'crack', 'fracture', 'settlement', 'foundation', 'beam', 'wall', 
            'structural', 'support', 'column', 'slab', 'damage', 'deterioration', 
            'wear', 'breakdown', 'collapse', 'instability', 'subsidence', 'deformation'
        ],
        'moisture': [
            'damp', 'moisture', 'leak', 'water', 'mold', 'mould', 'wet', 
            'condensation', 'seepage', 'stain', 'discoloration', 'humidity', 
            'soggy', 'waterlogged', 'dripping', 'flooding', 'dampness'
        ],
        'electrical': [
            'electrical', 'wiring', 'socket', 'fuse', 'power', 'circuit', 
            'breaker', 'outlet', 'switch', 'lighting', 'voltage', 'current', 
            'shock', 'sparking', 'short-circuit', 'overload'
        ],
        'plumbing': [
            'pipe', 'plumbing', 'drain', 'toilet', 'water pressure', 'blockage', 
            'clog', 'backup', 'overflow', 'faucet', 'tap', 'valve', 'sewage', 
            'leak', 'burst', 'corrosion'
        ],
        'roofing': [
            'roof', 'tile', 'gutter', 'chimney', 'flashing', 'leak', 'shingle', 
            'membrane', 'drainage', 'downspout', 'eave', 'ridge', 'skylight', 'slate'
        ],
        'hvac': [
            'hvac', 'heating', 'ventilation', 'air conditioning', 'duct', 
            'thermostat', 'filter', 'airflow', 'temperature', 'cooling', 
            'warming', 'furnace', 'boiler'
        ],
        'insulation': [
            'insulation', 'thermal', 'energy efficiency', 'draft', 'gap', 
            'seal', 'weatherproofing', 'heat loss', 'cold spot', 'thermal bridge'
        ],
        'pest': [
            'pest', 'infestation', 'termite', 'rodent', 'insect', 'ant', 
            'cockroach', 'mouse', 'rat', 'bug', 'beetle', 'wood worm', 'vermin'
        ],
        'safety': [
            'safety', 'hazard', 'dangerous', 'asbestos', 'fire', 'emergency', 
            'risk', 'unsafe', 'toxic', 'poisonous', 'carbon monoxide', 
            'lead paint', 'radon'
        ],
        'cosmetic': [
            'paint', 'decoration', 'cosmetic', 'appearance', 'finish', 'surface', 
            'scratch', 'dent', 'chip', 'fade', 'peel', 'stain', 'discoloration'
        ]
    }
    
    # Severity keywords with enhanced detection
    SEVERITY_KEYWORDS = {
        'critical': [
            'urgent', 'immediate', 'critical', 'dangerous', 'severe', 
            'emergency', 'hazardous', 'unsafe', 'catastrophic', 'collapse',
            'life-threatening', 'imminent danger'
        ],
        'high': [
            'significant', 'major', 'serious', 'extensive', 'important', 
            'substantial', 'considerable', 'alarming', 'pressing', 'acute'
        ],
        'medium': [
            'moderate', 'noticeable', 'visible', 'needs attention', 'concerning', 
            'apparent', 'evident', 'noteworthy', 'observable'
        ],
        'low': [
            'minor', 'cosmetic', 'superficial', 'small', 'slight', 'minimal', 
            'trivial', 'negligible', 'inconsequential'
        ]
    }

class SecurityManager:
    """Enhanced security management"""
    
    @staticmethod
    def validate_filename(filename: str) -> bool:
        """Validate filename for security"""
        if not filename or '..' in filename or filename.startswith('.'):
            return False
        return True
    
    @staticmethod
    def sanitize_input(text: str, max_length: int = 10000) -> str:
        """Sanitize user input"""
        if not text:
            return ""
        
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[<>"\']', '', text)
        
        # Limit length
        return sanitized[:max_length]
    
    @staticmethod
    def generate_secure_filename(original_filename: str) -> str:
        """Generate secure filename with timestamp"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        secure_name = secure_filename(original_filename)
        random_suffix = secrets.token_hex(4)
        
        name, ext = os.path.splitext(secure_name)
        return f"{timestamp}_{name}_{random_suffix}{ext}"

class DatabaseManager:
    """Enhanced database operations with connection pooling"""
    
    def __init__(self, database_path: str):
        self.database_path = database_path
        self._connection_pool = []
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.database_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    
    def init_database(self) -> None:
        """Initialize database with optimized schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Enhanced reports table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    original_filename TEXT NOT NULL,
                    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    file_type TEXT NOT NULL,
                    file_size INTEGER,
                    total_defects INTEGER DEFAULT 0,
                    processing_time REAL,
                    analysis_data TEXT,
                    risk_score REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Enhanced defects table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS defects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id INTEGER NOT NULL,
                    category TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT NOT NULL,
                    location TEXT,
                    confidence REAL NOT NULL,
                    keyword_matched TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (report_id) REFERENCES reports (id) ON DELETE CASCADE
                )
            ''')
            
            # User settings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_name TEXT NOT NULL UNIQUE,
                    setting_value TEXT NOT NULL,
                    setting_type TEXT DEFAULT 'string',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_reports_date ON reports(upload_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_defects_report ON defects(report_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_defects_category ON defects(category)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_defects_severity ON defects(severity)')
            
            conn.commit()

class DefectDetector:
    """Enhanced defect detection with improved algorithms"""
    
    def __init__(self, confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD):
        self.confidence_threshold = confidence_threshold
        self.location_patterns = [
            r'in the ([^,.!?]{1,30})',
            r'at the ([^,.!?]{1,30})', 
            r'on the ([^,.!?]{1,30})',
            r'near the ([^,.!?]{1,30})',
            r'around the ([^,.!?]{1,30})',
            r'within the ([^,.!?]{1,30})',
            r'throughout the ([^,.!?]{1,30})'
        ]
    
    def detect_defects(self, text: str) -> List[Dict[str, Any]]:
        """Enhanced defect detection with improved accuracy"""
        if not text or len(text.strip()) < 10:
            return []
        
        defects = []
        
        # Preprocess text
        text = self._preprocess_text(text)
        
        # Split into meaningful segments
        segments = self._segment_text(text)
        
        # Analyze each segment
        for segment in segments:
            segment_defects = self._analyze_segment(segment)
            defects.extend(segment_defects)
        
        # Remove duplicates and low-confidence detections
        defects = self._filter_defects(defects)
        
        # Sort by priority (severity + confidence)
        defects = self._sort_defects(defects)
        
        return defects
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for better analysis"""
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common OCR errors
        text = text.replace('•', '.')
        text = text.replace('–', '-')
        text = text.replace('"', '"').replace('"', '"')
        
        return text.strip()
    
    def _segment_text(self, text: str) -> List[str]:
        """Intelligently segment text for analysis"""
        # Split by sentences and paragraphs
        sentences = re.split(r'[.!?]+', text)
        paragraphs = text.split('\n')
        
        # Combine and filter segments
        segments = []
        for segment in sentences + paragraphs:
            segment = segment.strip()
            if 5 <= len(segment) <= 500:  # Optimal segment length
                segments.append(segment)
        
        return segments
    
    def _analyze_segment(self, segment: str) -> List[Dict[str, Any]]:
        """Analyze individual segment for defects"""
        defects = []
        segment_lower = segment.lower()
        
        # Check each category
        for category, keywords in AppConstants.DEFECT_CATEGORIES.items():
            best_match = self._find_best_keyword_match(segment_lower, keywords)
            
            if best_match:
                defect = {
                    'category': category,
                    'severity': self._determine_severity(segment_lower),
                    'description': self._clean_description(segment),
                    'location': self._extract_location(segment_lower),
                    'confidence': self._calculate_confidence(
                        best_match, segment_lower, category
                    ),
                    'keyword_matched': best_match
                }
                defects.append(defect)
        
        return defects
    
    def _find_best_keyword_match(self, text: str, keywords: List[str]) -> Optional[str]:
        """Find the best matching keyword in text"""
        matches = []
        
        for keyword in keywords:
            # Check for exact match
            if keyword in text:
                # Calculate match quality (longer keywords = better)
                quality = len(keyword) / len(text)
                matches.append((keyword, quality))
        
        if matches:
            # Return keyword with highest quality
            return max(matches, key=lambda x: x[1])[0]
        
        return None
    
    def _determine_severity(self, text: str) -> str:
        """Determine severity based on context"""
        severity_scores = {}
        
        for severity, keywords in AppConstants.SEVERITY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                severity_scores[severity] = score
        
        if severity_scores:
            return max(severity_scores, key=severity_scores.get)
        
        return 'medium'  # Default severity
    
    def _extract_location(self, text: str) -> str:
        """Extract location information with improved patterns"""
        for pattern in self.location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                location = matches[0].strip()
                if len(location) > 3:  # Valid location
                    return location[:50]  # Limit length
        
        return "unspecified"
    
    def _calculate_confidence(self, keyword: str, text: str, category: str) -> float:
        """Calculate confidence with improved algorithm"""
        base_confidence = 0.6
        
        # Keyword specificity bonus
        if len(keyword) > 6:
            base_confidence += 0.1
        
        # Category context bonus
        category_words = AppConstants.DEFECT_CATEGORIES.get(category, [])
        related_count = sum(1 for word in category_words if word in text)
        if related_count > 1:
            base_confidence += min(0.25, related_count * 0.05)
        
        # Technical language bonus
        technical_terms = [
            'inspection', 'assessment', 'evaluation', 'condition', 
            'defect', 'issue', 'problem', 'damage', 'deterioration'
        ]
        if any(term in text for term in technical_terms):
            base_confidence += 0.15
        
        # Severity context bonus
        severity_terms = [word for words in AppConstants.SEVERITY_KEYWORDS.values() 
                         for word in words]
        if any(term in text for term in severity_terms):
            base_confidence += 0.1
        
        return min(0.98, base_confidence)  # Cap at 98%
    
    def _clean_description(self, text: str) -> str:
        """Clean and truncate description"""
        text = text.strip()
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Truncate if too long
        max_length = 200
        if len(text) > max_length:
            text = text[:max_length].rsplit(' ', 1)[0] + '...'
        
        return text
    
    def _filter_defects(self, defects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter and deduplicate defects"""
        # Remove low confidence defects
        defects = [d for d in defects if d['confidence'] >= self.confidence_threshold]
        
        # Remove duplicates based on description similarity
        unique_defects = []
        for defect in defects:
            is_duplicate = False
            for existing in unique_defects:
                if self._are_similar_descriptions(
                    defect['description'], 
                    existing['description']
                ):
                    # Keep the one with higher confidence
                    if defect['confidence'] > existing['confidence']:
                        unique_defects.remove(existing)
                        unique_defects.append(defect)
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_defects.append(defect)
        
        return unique_defects
    
    def _are_similar_descriptions(self, desc1: str, desc2: str) -> bool:
        """Check if two descriptions are similar"""
        # Simple similarity check based on common words
        words1 = set(desc1.lower().split())
        words2 = set(desc2.lower().split())
        
        if not words1 or not words2:
            return False
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        similarity = len(intersection) / len(union)
        return similarity > 0.7  # 70% similarity threshold
    
    def _sort_defects(self, defects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort defects by priority"""
        severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        
        return sorted(
            defects,
            key=lambda x: (
                severity_order.get(x['severity'], 0),
                x['confidence']
            ),
            reverse=True
        )

class FileProcessor:
    """Enhanced file processing with better error handling"""
    
    SUPPORTED_EXTENSIONS = {'txt', 'docx', 'pdf'}
    
    @staticmethod
    def is_allowed_file(filename: str) -> bool:
        """Check if file extension is allowed"""
        if not filename or '.' not in filename:
            return False
        
        extension = filename.rsplit('.', 1)[1].lower()
        return extension in FileProcessor.SUPPORTED_EXTENSIONS
    
    @staticmethod
    def extract_text(filepath: str) -> Tuple[str, Optional[str]]:
        """Extract text from file, return (text, error_message)"""
        try:
            file_extension = Path(filepath).suffix.lower().lstrip('.')
            
            if file_extension == 'docx':
                return FileProcessor._extract_from_docx(filepath)
            elif file_extension == 'txt':
                return FileProcessor._extract_from_txt(filepath)
            elif file_extension == 'pdf':
                return FileProcessor._extract_from_pdf(filepath)
            else:
                return "", f"Unsupported file format: {file_extension}"
        
        except Exception as e:
            current_app.logger.error(f"File extraction error: {e}")
            return "", f"Error reading file: {str(e)}"
    
    @staticmethod
    def _extract_from_docx(filepath: str) -> Tuple[str, Optional[str]]:
        """Extract text from DOCX file"""
        try:
            doc = Document(filepath)
            text_parts = []
            
            # Extract paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text.strip())
            
            text = '\n'.join(text_parts)
            return text, None if text else "Document appears to be empty"
        
        except Exception as e:
            return "", f"Error reading DOCX file: {str(e)}"
    
    @staticmethod
    def _extract_from_txt(filepath: str) -> Tuple[str, Optional[str]]:
        """Extract text from TXT file with encoding detection"""
        encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(filepath, 'r', encoding=encoding) as file:
                    text = file.read().strip()
                    return text, None if text else "File appears to be empty"
            except UnicodeDecodeError:
                continue
            except Exception as e:
                return "", f"Error reading TXT file: {str(e)}"
        
        return "", "Could not decode file with any supported encoding"
    
    @staticmethod
    def _extract_from_pdf(filepath: str) -> Tuple[str, Optional[str]]:
        """Extract text from PDF file"""
        try:
            import PyPDF2
            
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_parts = []
                
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text.strip():
                        text_parts.append(text.strip())
                
                text = '\n'.join(text_parts)
                return text, None if text else "PDF appears to contain no readable text"
        
        except ImportError:
            return "", "PDF processing requires PyPDF2 library"
        except Exception as e:
            return "", f"Error reading PDF file: {str(e)}"

class AnalyticsEngine:
    """Enhanced analytics with comprehensive insights"""
    
    @staticmethod
    def analyze_defects(defects: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive analysis from defects"""
        if not defects:
            return AnalyticsEngine._empty_analysis()
        
        # Basic distributions
        category_dist = {}
        severity_dist = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        confidence_sum = 0
        
        for defect in defects:
            # Category distribution
            category = defect['category']
            category_dist[category] = category_dist.get(category, 0) + 1
            
            # Severity distribution
            severity = defect['severity']
            if severity in severity_dist:
                severity_dist[severity] += 1
            
            # Confidence tracking
            confidence_sum += defect.get('confidence', 0)
        
        # Calculate metrics
        avg_confidence = confidence_sum / len(defects) if defects else 0
        risk_score = AnalyticsEngine._calculate_risk_score(defects)
        
        # Generate insights
        recommendations = AnalyticsEngine._generate_recommendations(
            category_dist, severity_dist, defects
        )
        
        priority_defects = [
            defect for defect in defects 
            if defect['severity'] in ['high', 'critical']
        ][:5]
        
        return {
            'total_defects': len(defects),
            'category_distribution': category_dist,
            'severity_distribution': severity_dist,
            'avg_confidence': round(avg_confidence, 2),
            'risk_score': risk_score,
            'recommendations': recommendations,
            'priority_defects': priority_defects,
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    @staticmethod
    def _empty_analysis() -> Dict[str, Any]:
        """Return empty analysis structure"""
        return {
            'total_defects': 0,
            'category_distribution': {},
            'severity_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0},
            'avg_confidence': 0,
            'risk_score': 0,
            'recommendations': ['No defects detected - property appears to be in good condition'],
            'priority_defects': [],
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    @staticmethod
    def _calculate_risk_score(defects: List[Dict[str, Any]]) -> float:
        """Calculate overall risk score (0-100)"""
        if not defects:
            return 0.0
        
        severity_weights = {'critical': 4.0, 'high': 3.0, 'medium': 2.0, 'low': 1.0}
        total_weighted_score = 0
        
        for defect in defects:
            severity = defect['severity']
            confidence = defect.get('confidence', 0.5)
            weight = severity_weights.get(severity, 1.0)
            
            # Weight by confidence
            total_weighted_score += weight * confidence
        
        # Normalize to 0-100 scale
        max_possible = len(defects) * 4.0  # All critical at 100% confidence
        risk_percentage = min(100.0, (total_weighted_score / max_possible) * 100)
        
        return round(risk_percentage, 1)
    
    @staticmethod
    def _generate_recommendations(
        categories: Dict[str, int], 
        severity: Dict[str, int], 
        defects: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        total_defects = sum(categories.values())
        if total_defects == 0:
            return ['No defects detected - property appears to be in good condition']
        
        recommendations.append(f"Found {total_defects} defects requiring attention")
        
        # Severity-based recommendations
        if severity['critical'] > 0:
            recommendations.append(
                f"⚠️ URGENT: {severity['critical']} critical issues need immediate professional attention"
            )
        
        if severity['high'] > 0:
            recommendations.append(
                f"🔴 HIGH PRIORITY: Schedule professional inspection for {severity['high']} high-severity issues within 1-2 weeks"
            )
        
        if severity['medium'] > 0:
            recommendations.append(
                f"🟡 MEDIUM: Plan maintenance for {severity['medium']} moderate issues within 1-3 months"
            )
        
        # Category-specific recommendations
        category_recommendations = {
            'structural': 'Consult a structural engineer for safety assessment',
            'electrical': 'Hire a certified electrician for electrical safety inspection',
            'moisture': 'Investigate water sources and consider moisture control measures',
            'plumbing': 'Contact a licensed plumber for system evaluation',
            'roofing': 'Schedule roof inspection by roofing specialist',
            'hvac': 'Have HVAC system serviced by qualified technician',
            'safety': '⚠️ Address safety hazards as highest priority',
            'pest': 'Contact pest control professional for treatment plan'
        }
        
        for category, count in categories.items():
            if count > 0 and category in category_recommendations:
                recommendations.append(
                    f"{category.title()}: {category_recommendations[category]}"
                )
        
        # General recommendations
        if total_defects > 5:
            recommendations.append("Consider comprehensive property inspection due to multiple issues")
        
        recommendations.append("Document all findings and create maintenance schedule")
        recommendations.append("Keep records for insurance and property value purposes")
        
        return recommendations

# Initialize enhanced components
security_manager = SecurityManager()
detector = DefectDetector()
file_processor = FileProcessor()
analytics_engine = AnalyticsEngine()

# Import performance and security utilities
try:
    from performance_utils import cached, gzip_response, add_performance_headers, db_pool
    from security_utils import rate_limit, SecurityMiddleware, validate_file_upload, sanitize_input, scan_uploaded_file
    ENHANCED_FEATURES = True
except ImportError:
    ENHANCED_FEATURES = False
    current_app.logger.warning("Enhanced features not available - using basic functionality") if current_app else print("⚠️ Enhanced features not available")

# Try to import ML defect detector if available
try:
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'building_defect_detector'))
    from ml_defect_detector_simple import HybridDefectDetector
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

def setup_logging(app: Flask) -> None:
    """Setup comprehensive logging with rotation"""
    if not app.debug:
        # Production logging
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        
        file_handler = RotatingFileHandler(
            'logs/defect_detector.log', 
            maxBytes=10240000, 
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('DDS Academy Building Defect Detector startup')
    else:
        # Development logging
        logging.basicConfig(
            level=logging.INFO, 
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

def create_app(config_name: str = 'development') -> Flask:
    """Enhanced application factory with comprehensive setup"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Setup logging
    setup_logging(app)
    
    # Initialize database manager
    db_manager = DatabaseManager(app.config['DATABASE'])
    app.db_manager = db_manager
    
    # Initialize security middleware if available
    if ENHANCED_FEATURES:
        try:
            security_middleware = SecurityMiddleware(app)
            app.logger.info("Security middleware initialized")
        except Exception as e:
            app.logger.error(f"Security middleware failed: {e}")
    
    # Performance and security headers
    @app.after_request
    def add_headers(response):
        """Add comprehensive headers"""
        if ENHANCED_FEATURES:
            response = add_performance_headers(response)
        
        # Security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Custom headers
        response.headers['X-Powered-By'] = 'DDS Academy Building Defect Detector'
        response.headers['X-Version'] = APP_VERSION
        
        return response
    
    # Context processor
    @app.context_processor
    def inject_globals():
        """Inject global variables into templates"""
        return {
            'now': datetime.now(),
            'app_version': APP_VERSION,
            'ml_available': ML_AVAILABLE
        }
    
    # Ensure directories exist
    Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
    Path('logs').mkdir(exist_ok=True)
    
    return app

# Create app instance
config_name = os.environ.get('FLASK_ENV', 'development')
app = create_app(config_name)

# Initialize ML detector if available
ml_detector = None
if ML_AVAILABLE:
    try:
        ml_detector = HybridDefectDetector()
        app.logger.info("ML detector initialized successfully")
    except Exception as e:
        app.logger.error(f"ML detector initialization failed: {e}")
        ML_AVAILABLE = False

# Initialize logger
logger = logging.getLogger(__name__)

# ============================================================================
# ROUTE DEFINITIONS
# ============================================================================

@app.route('/')
def index():
    """Enhanced home page with recent reports"""
    try:
        recent_reports = get_historical_reports(5)
        system_stats = get_basic_stats()
        
        return render_template(
            'index.html', 
            recent_reports=recent_reports,
            stats=system_stats,
            ml_available=ML_AVAILABLE
        )
    except Exception as e:
        app.logger.error(f"Index page error: {e}")
        return render_template('index.html', recent_reports=[], stats={})

@app.route('/upload', methods=['POST'])
def upload_file():
    """Enhanced file upload with comprehensive validation"""
    try:
        # Validate request
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('index'))
        
        file = request.files['file']
        if not file or file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('index'))
        
        # Validate file
        if not file_processor.is_allowed_file(file.filename):
            flash('Please upload a file in TXT, PDF, or DOCX format', 'error')
            return redirect(url_for('index'))
        
        # Security validation
        if not security_manager.validate_filename(file.filename):
            flash('Invalid filename', 'error')
            return redirect(url_for('index'))
        
        # File size validation
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset
        
        max_size = app.config.get('MAX_CONTENT_LENGTH', MAX_FILE_SIZE_MB * 1024 * 1024)
        if file_size > max_size:
            flash(f'File too large. Maximum size: {MAX_FILE_SIZE_MB}MB', 'error')
            return redirect(url_for('index'))
        
        # Save file securely
        original_filename = file.filename
        secure_filename_str = security_manager.generate_secure_filename(original_filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename_str)
        file.save(filepath)
        
        start_time = datetime.now()
        
        try:
            # Extract text
            text, error = file_processor.extract_text(filepath)
            if error:
                flash(f'Could not process file: {error}', 'error')
                return redirect(url_for('index'))
            
            if not text or len(text.strip()) < 10:
                flash('File appears to be empty or contains insufficient text', 'error')
                return redirect(url_for('index'))
            
            # Detect defects
            if ML_AVAILABLE and ml_detector:
                try:
                    defects = ml_detector.detect_defects(text)
                    detection_method = "AI-enhanced detection"
                except Exception as e:
                    app.logger.warning(f"ML detection failed: {e}, using rule-based")
                    defects = detector.detect_defects(text)
                    detection_method = "Rule-based detection (ML fallback)"
            else:
                defects = detector.detect_defects(text)
                detection_method = "Rule-based detection"
            
            # Generate analysis
            analysis = analytics_engine.analyze_defects(defects)
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Save to database
            file_type = Path(original_filename).suffix.lower().lstrip('.')
            report_id = save_to_database(
                secure_filename_str, original_filename, file_type, 
                file_size, defects, analysis, processing_time
            )
            
            # Success message
            flash(
                f'Analysis complete! Found {len(defects)} potential defects using {detection_method}', 
                'success'
            )
            
            return redirect(url_for('view_report', report_id=report_id))
        
        finally:
            # Clean up
            if os.path.exists(filepath):
                os.remove(filepath)
    
    except Exception as e:
        app.logger.error(f"Upload error: {e}")
        flash('An error occurred while processing your file', 'error')
        return redirect(url_for('index'))

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def save_to_database(
    filename: str, 
    original_filename: str, 
    file_type: str, 
    file_size: int,
    defects: List[Dict[str, Any]], 
    analysis: Dict[str, Any], 
    processing_time: float
) -> int:
    """Enhanced database saving with comprehensive data"""
    with app.db_manager.get_connection() as conn:
        cursor = conn.cursor()
        
        # Insert report
        cursor.execute("""
            INSERT INTO reports (
                filename, original_filename, file_type, file_size,
                total_defects, analysis_data, processing_time, risk_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            filename, original_filename, file_type, file_size,
            len(defects), json.dumps(analysis), processing_time,
            analysis.get('risk_score', 0)
        ))
        report_id = cursor.lastrowid
        
        # Insert defects
        for defect in defects:
            cursor.execute("""
                INSERT INTO defects (
                    report_id, category, severity, description, 
                    location, confidence, keyword_matched
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                report_id, defect['category'], defect['severity'],
                defect['description'], defect['location'],
                defect['confidence'], defect.get('keyword_matched', '')
            ))
        
        conn.commit()
        return report_id

def get_historical_reports(limit: int = 10) -> List[Dict[str, Any]]:
    """Get recent reports with enhanced information"""
    try:
        with app.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, original_filename, upload_date, total_defects, 
                       risk_score, processing_time
                FROM reports 
                ORDER BY upload_date DESC 
                LIMIT ?
            """, (limit,))
            
            reports = []
            for row in cursor.fetchall():
                report = dict(row)
                # Format date
                if report['upload_date']:
                    report['upload_date'] = datetime.fromisoformat(
                        report['upload_date']
                    ).strftime('%Y-%m-%d %H:%M')
                reports.append(report)
            
            return reports
    except Exception as e:
        app.logger.error(f"Error fetching historical reports: {e}")
        return []

def get_basic_stats() -> Dict[str, Any]:
    """Get basic system statistics"""
    try:
        with app.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total reports
            cursor.execute("SELECT COUNT(*) FROM reports")
            total_reports = cursor.fetchone()[0]
            
            # Total defects
            cursor.execute("SELECT SUM(total_defects) FROM reports")
            total_defects = cursor.fetchone()[0] or 0
            
            # Average processing time
            cursor.execute("SELECT AVG(processing_time) FROM reports WHERE processing_time IS NOT NULL")
            avg_processing_time = cursor.fetchone()[0] or 0
            
            return {
                'total_reports': total_reports,
                'total_defects': total_defects,
                'avg_processing_time': round(avg_processing_time, 2),
                'system_status': 'operational'
            }
    except Exception as e:
        app.logger.error(f"Error fetching basic stats: {e}")
        return {'system_status': 'error'}

# Continue with more routes...
@app.route('/reports')
def reports_history():
    """Enhanced reports history with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = 10
        
        with app.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get total count
            cursor.execute("SELECT COUNT(*) FROM reports")
            total = cursor.fetchone()[0]
            
            # Get paginated reports
            offset = (page - 1) * per_page
            cursor.execute("""
                SELECT id, original_filename, upload_date, total_defects, 
                       risk_score, file_type, processing_time
                FROM reports 
                ORDER BY upload_date DESC 
                LIMIT ? OFFSET ?
            """, (per_page, offset))
            
            reports = [dict(row) for row in cursor.fetchall()]
            
            # Format dates
            for report in reports:
                if report['upload_date']:
                    report['upload_date'] = datetime.fromisoformat(
                        report['upload_date']
                    ).strftime('%Y-%m-%d %H:%M')
        
        total_pages = (total + per_page - 1) // per_page
        
        return render_template(
            'reports.html',
            reports=reports,
            page=page,
            total_pages=total_pages,
            total_reports=total
        )
    
    except Exception as e:
        app.logger.error(f"Reports history error: {e}")
        flash('Error loading reports history', 'error')
        return render_template('reports.html', reports=[], page=1, total_pages=0, total_reports=0)

@app.route('/report/<int:report_id>')
def view_report(report_id: int):
    """Enhanced report viewing with detailed information"""
    try:
        report = get_report_details(report_id)
        if not report:
            flash('Report not found', 'error')
            return redirect(url_for('reports_history'))
        
        return render_template('report_detail.html', report=report)
    
    except Exception as e:
        app.logger.error(f"View report error: {e}")
        flash('Error loading report', 'error')
        return redirect(url_for('reports_history'))

def get_report_details(report_id: int) -> Optional[Dict[str, Any]]:
    """Get comprehensive report details"""
    try:
        with app.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get report info
            cursor.execute("SELECT * FROM reports WHERE id = ?", (report_id,))
            report_row = cursor.fetchone()
            
            if not report_row:
                return None
            
            report = dict(report_row)
            
            # Get defects
            cursor.execute("""
                SELECT * FROM defects 
                WHERE report_id = ? 
                ORDER BY 
                    CASE severity 
                        WHEN 'critical' THEN 4 
                        WHEN 'high' THEN 3 
                        WHEN 'medium' THEN 2 
                        ELSE 1 
                    END DESC,
                    confidence DESC
            """, (report_id,))
            
            report['defects'] = [dict(row) for row in cursor.fetchall()]
            
            # Parse analysis data
            if report.get('analysis_data'):
                try:
                    report['analysis'] = json.loads(report['analysis_data'])
                except json.JSONDecodeError:
                    report['analysis'] = {}
            
            # Format date
            if report.get('upload_date'):
                report['upload_date'] = datetime.fromisoformat(
                    report['upload_date']
                ).strftime('%Y-%m-%d %H:%M:%S')
            
            return report
    
    except Exception as e:
        app.logger.error(f"Error fetching report details: {e}")
        return None

# Continue with analytics route and remaining functionality...
@app.route('/analytics')
def analytics_dashboard():
    """Enhanced analytics dashboard"""
    try:
        analytics = get_analytics_summary()
        return render_template('analytics.html', analytics=analytics)
    except Exception as e:
        app.logger.error(f"Analytics dashboard error: {e}")
        return render_template('analytics.html', analytics={})

def get_analytics_summary() -> Dict[str, Any]:
    """Generate comprehensive analytics summary"""
    try:
        with app.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Basic metrics
            cursor.execute("SELECT COUNT(*) FROM reports")
            total_reports = cursor.fetchone()[0]
            
            cursor.execute("SELECT SUM(total_defects) FROM reports")
            total_defects = cursor.fetchone()[0] or 0
            
            # Reports by date (last 30 days)
            cursor.execute("""
                SELECT DATE(upload_date) as date, COUNT(*) as count 
                FROM reports 
                WHERE upload_date >= datetime('now', '-30 days')
                GROUP BY DATE(upload_date) 
                ORDER BY date DESC
            """)
            reports_by_date = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Category distribution
            cursor.execute("""
                SELECT category, COUNT(*) 
                FROM defects 
                GROUP BY category 
                ORDER BY COUNT(*) DESC
            """)
            category_distribution = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Severity distribution
            cursor.execute("""
                SELECT severity, COUNT(*) 
                FROM defects 
                GROUP BY severity
            """)
            severity_distribution = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Additional metrics
            cursor.execute("SELECT AVG(risk_score) FROM reports WHERE risk_score IS NOT NULL")
            avg_risk_score = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT AVG(confidence) FROM defects")
            avg_confidence = cursor.fetchone()[0] or 0
            
            return {
                'total_reports': total_reports,
                'total_defects': total_defects,
                'reports_by_date': reports_by_date,
                'category_distribution': category_distribution,
                'severity_distribution': severity_distribution,
                'avg_defects_per_report': round(
                    total_defects / total_reports if total_reports > 0 else 0, 1
                ),
                'avg_risk_score': round(avg_risk_score, 1),
                'avg_confidence': round(avg_confidence, 1)
            }
    
    except Exception as e:
        app.logger.error(f"Analytics summary error: {e}")
        return {
            'total_reports': 0,
            'total_defects': 0,
            'reports_by_date': {},
            'category_distribution': {},
            'severity_distribution': {},
            'avg_defects_per_report': 0,
            'avg_risk_score': 0,
            'avg_confidence': 0
        }

# Health check and system info routes
@app.route('/health')
def health_check():
    """Comprehensive health check endpoint"""
    try:
        # Test database
        with app.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM reports")
            total_reports = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM defects")
            total_defects = cursor.fetchone()[0]
        
        status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': APP_VERSION,
            'environment': config_name,
            'port': int(os.environ.get('PORT', DEFAULT_PORT)),
            'database': {
                'status': 'connected',
                'total_reports': total_reports,
                'total_defects': total_defects
            },
            'ml_system': {
                'status': 'available' if ML_AVAILABLE else 'unavailable',
                'detector_type': 'hybrid' if ML_AVAILABLE else 'rule-based'
            },
            'features': {
                'file_upload': True,
                'analytics_dashboard': True,
                'reports_history': True,
                'api_endpoints': True,
                'enhanced_security': ENHANCED_FEATURES
            }
        }
        
        return jsonify(status)
    
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    """Enhanced 404 handler"""
    app.logger.warning(f"404 error: {request.url}")
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Enhanced 500 handler"""
    app.logger.error(f"500 error: {error}")
    return render_template('errors/500.html'), 500

@app.errorhandler(413)
def too_large(error):
    """File too large handler"""
    flash(f'File too large. Maximum size is {MAX_FILE_SIZE_MB}MB.', 'error')
    return redirect(url_for('index'))

# Initialize and run
if __name__ == '__main__':
    # Initialize database
    with app.app_context():
        app.db_manager.init_database()
        app.logger.info("Database initialized successfully")
    
    # Log startup information
    app.logger.info(f"DDS Academy Building Defect Detector v{APP_VERSION} starting...")
    app.logger.info(f"ML Detection: {'Enabled' if ML_AVAILABLE else 'Disabled'}")
    app.logger.info(f"Enhanced Features: {'Enabled' if ENHANCED_FEATURES else 'Disabled'}")
    app.logger.info(f"Environment: {config_name}")
    
    # Start server
    port = int(os.environ.get('PORT', DEFAULT_PORT))
    host = app.config.get('HOST', '0.0.0.0')
    debug = app.config.get('DEBUG', config_name == 'development')
    
    app.logger.info(f"Starting server on {host}:{port}")
    app.run(debug=debug, host=host, port=port)
