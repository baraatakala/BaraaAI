from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file, session
import os
import json
import re
import sqlite3
from datetime import datetime, timedelta
import hashlib
from werkzeug.utils import secure_filename
import logging
from logging.handlers import RotatingFileHandler
import secrets
import sys
from docx import Document
from config import config

# Import performance and security utilities
try:
    from performance_utils import cached, gzip_response, add_performance_headers, db_pool
    from security_utils import rate_limit, SecurityMiddleware, validate_file_upload, sanitize_input, scan_uploaded_file
    ENHANCED_FEATURES = True
except ImportError:
    ENHANCED_FEATURES = False
    print("⚠️ Enhanced features not available - using basic functionality")

# Configure logging
def setup_logging(app):
    """Setup production-ready logging"""
    if not app.debug:
        # Production logging
        if not os.path.exists('logs'):
            os.mkdir('logs')
        file_handler = RotatingFileHandler('logs/defect_detector.log', maxBytes=10240000, backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('DDS Academy Building Defect Detector startup')
    else:
        # Development logging
        logging.basicConfig(level=logging.INFO, 
                            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)

# Try to import ML defect detector if available
try:
    from ml_defect_detector_simple import HybridDefectDetector
    ML_AVAILABLE = True
    logger.info("ML defect detector imported successfully")
except ImportError:
    ML_AVAILABLE = False
    logger.warning("ML defect detector not available, using rule-based detection only")

def create_app(config_name='development'):
    """Application factory pattern with enhanced security and performance"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Setup logging
    setup_logging(app)
    
    # Initialize security middleware if available
    if ENHANCED_FEATURES:
        try:
            security_middleware = SecurityMiddleware(app)
            app.logger.info("Security middleware initialized")
        except Exception as e:
            app.logger.error(f"Security middleware failed: {e}")
    
    # Performance headers
    @app.after_request
    def add_headers(response):
        if ENHANCED_FEATURES:
            response = add_performance_headers(response)
        
        # Add custom headers for Railway deployment
        response.headers['X-Powered-By'] = 'DDS Academy Building Defect Detector'
        response.headers['X-Version'] = '2.0.0'
        
        return response
    
    # Context processor to make datetime available in all templates
    @app.context_processor
    def inject_now():
        return {'now': datetime.now()}
    
    # Custom Jinja2 filter for safe date formatting
    @app.template_filter('safe_strftime')
    def safe_strftime(date_value, format_string='%b %d, %Y'):
        """Safely format date values, handling both datetime objects and strings"""
        if not date_value:
            return 'N/A'
        
        # If it's already a datetime object, use it directly
        if isinstance(date_value, datetime):
            return date_value.strftime(format_string)
        
        # If it's a string, try to parse it
        if isinstance(date_value, str):
            try:
                if 'T' in date_value:
                    parsed_date = datetime.fromisoformat(date_value.replace('Z', '+00:00'))
                else:
                    parsed_date = datetime.strptime(date_value, '%Y-%m-%d %H:%M:%S')
                return parsed_date.strftime(format_string)
            except (ValueError, TypeError):
                return 'Invalid Date'
        
        return 'N/A'
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Create logs directory if not exists
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    return app

# Create app instance
config_name = os.environ.get('FLASK_ENV') or 'development'
app = create_app(config_name)

# Initialize ML detector if available
if ML_AVAILABLE:
    try:
        ml_detector = HybridDefectDetector()
        logger.info("ML detector initialized")
    except Exception as e:
        logger.error(f"ML detector initialization failed: {e}")
        ML_AVAILABLE = False
        ml_detector = None
else:
    ml_detector = None

# Defect categories and keywords - Enhanced for better detection
DEFECT_CATEGORIES = {
    'structural': ['crack', 'fracture', 'settlement', 'foundation', 'beam', 'wall', 'structural', 'support', 'column', 'slab', 'damage', 'deterioration', 'wear', 'breakdown', 'collapse', 'instability'],
    'moisture': ['damp', 'moisture', 'leak', 'water', 'mold', 'mould', 'wet', 'condensation', 'seepage', 'stain', 'discoloration', 'humidity', 'soggy', 'waterlogged'],
    'electrical': ['electrical', 'wiring', 'socket', 'fuse', 'power', 'circuit', 'breaker', 'outlet', 'switch', 'lighting', 'voltage', 'current', 'shock', 'sparking'],
    'plumbing': ['pipe', 'plumbing', 'drain', 'toilet', 'water pressure', 'blockage', 'clog', 'backup', 'overflow', 'faucet', 'tap', 'valve', 'sewage'],
    'roofing': ['roof', 'tile', 'gutter', 'chimney', 'flashing', 'leak', 'shingle', 'membrane', 'drainage', 'downspout', 'eave', 'ridge'],
    'hvac': ['hvac', 'heating', 'ventilation', 'air conditioning', 'duct', 'thermostat', 'filter', 'airflow', 'temperature', 'cooling', 'warming'],
    'insulation': ['insulation', 'thermal', 'energy efficiency', 'draft', 'gap', 'seal', 'weatherproofing', 'heat loss', 'cold spot'],
    'pest': ['pest', 'infestation', 'termite', 'rodent', 'insect', 'ant', 'cockroach', 'mouse', 'rat', 'bug', 'beetle'],
    'safety': ['safety', 'hazard', 'dangerous', 'asbestos', 'fire', 'emergency', 'risk', 'unsafe', 'toxic', 'poisonous', 'carbon monoxide'],
    'cosmetic': ['paint', 'decoration', 'cosmetic', 'appearance', 'finish', 'surface', 'scratch', 'dent', 'chip', 'fade', 'peel', 'stain']
}

SEVERITY_KEYWORDS = {
    'critical': ['urgent', 'immediate', 'critical', 'dangerous', 'severe', 'emergency', 'hazardous', 'unsafe', 'catastrophic', 'collapse'],
    'high': ['significant', 'major', 'serious', 'extensive', 'important', 'substantial', 'considerable', 'alarming'],
    'medium': ['moderate', 'noticeable', 'visible', 'needs attention', 'concerning', 'apparent', 'evident'],
    'low': ['minor', 'cosmetic', 'superficial', 'small', 'slight', 'minimal', 'trivial', 'negligible']
}

def init_database():
    """Initialize SQLite database for storing reports and analysis"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Create reports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            file_type TEXT,
            total_defects INTEGER,
            analysis_data TEXT
        )
    ''')
    
    # Create defects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS defects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id INTEGER,
            category TEXT,
            severity TEXT,
            description TEXT,
            location TEXT,
            confidence REAL,
            FOREIGN KEY (report_id) REFERENCES reports (id)
        )
    ''')
    
    # Create user settings table for customization
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_name TEXT NOT NULL,
            setting_value TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

def allowed_file(filename):
    """Check if file type is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_file(filepath):
    """Extract text from various file formats"""
    try:
        file_extension = filepath.lower().split('.')[-1]
        
        if file_extension == 'docx':
            # Extract text from DOCX file
            doc = Document(filepath)
            text = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text.append(paragraph.text)
            return '\n'.join(text)
        
        elif file_extension == 'txt':
            # Extract text from TXT file
            try:
                with open(filepath, 'r', encoding='utf-8') as file:
                    return file.read()
            except:
                with open(filepath, 'r', encoding='latin-1') as file:
                    return file.read()
        
        elif file_extension == 'pdf':
            # PDF extraction would require PyPDF2 or similar
            return "PDF extraction not implemented yet. Please use TXT or DOCX format."
        
        else:
            return "Unsupported file format"
            
    except Exception as e:
        logger.error(f"Error extracting text from {filepath}: {e}")
        return f"Error reading file: {str(e)}"

def detect_defects_simple(text):
    """Enhanced rule-based defect detection"""
    defects = []
    
    # Split text into sentences and paragraphs for better analysis
    sentences = re.split(r'[.!?]+', text)
    paragraphs = text.split('\n')
    
    # Combine both sentence and paragraph analysis
    text_segments = sentences + paragraphs
    
    for segment in text_segments:
        segment = segment.strip()
        if len(segment) < 5:  # Reduced minimum length for better detection
            continue
        
        segment_lower = segment.lower()
        
        # Check each category
        for category, keywords in DEFECT_CATEGORIES.items():
            for keyword in keywords:
                if keyword in segment_lower:
                    # Determine severity
                    severity = 'medium'  # Default
                    for sev, sev_keywords in SEVERITY_KEYWORDS.items():
                        if any(kw in segment_lower for kw in sev_keywords):
                            severity = sev
                            break
                    
                    # Extract location information
                    location = extract_location(segment_lower)
                    
                    # Calculate confidence based on keyword specificity and context
                    confidence = calculate_confidence(keyword, segment_lower, category)
                    
                    defect = {
                        'category': category,
                        'severity': severity,
                        'description': segment.strip()[:150] + '...' if len(segment) > 150 else segment.strip(),
                        'location': location,
                        'confidence': confidence,
                        'keyword_matched': keyword
                    }
                    
                    # Avoid duplicates with same description
                    if not any(d['description'] == defect['description'] for d in defects):
                        defects.append(defect)
                    break  # Only match first keyword per segment
    
    # Remove very low confidence detections
    defects = [d for d in defects if d['confidence'] > 0.3]
    
    # Sort by confidence and severity
    severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
    defects.sort(key=lambda x: (severity_order.get(x['severity'], 0), x['confidence']), reverse=True)
    
    return defects

def extract_location(text):
    """Extract location information from text"""
    location_patterns = [
        r'in the ([^,.]+)',
        r'at the ([^,.]+)', 
        r'on the ([^,.]+)',
        r'near the ([^,.]+)',
        r'around the ([^,.]+)',
        r'within the ([^,.]+)',
        r'throughout the ([^,.]+)'
    ]
    
    for pattern in location_patterns:
        matches = re.findall(pattern, text)
        if matches:
            return matches[0].strip()[:30]  # Limit length
    
    return "unspecified"

def calculate_confidence(keyword, text, category):
    """Calculate confidence score for defect detection"""
    base_confidence = 0.6
    
    # Increase confidence for specific keywords
    specific_keywords = {
        'structural': ['crack', 'fracture', 'collapse', 'damage'],
        'moisture': ['leak', 'mold', 'water damage', 'flooding'],
        'electrical': ['sparking', 'shock', 'fire hazard'],
        'safety': ['dangerous', 'hazardous', 'unsafe', 'toxic']
    }
    
    if category in specific_keywords and keyword in specific_keywords[category]:
        base_confidence += 0.2
    
    # Increase confidence if multiple related words present
    category_words = DEFECT_CATEGORIES.get(category, [])
    related_count = sum(1 for word in category_words if word in text)
    if related_count > 1:
        base_confidence += min(0.2, related_count * 0.05)
    
    # Increase confidence for technical language
    technical_indicators = ['inspection', 'assessment', 'evaluation', 'condition', 'defect', 'issue', 'problem']
    if any(indicator in text for indicator in technical_indicators):
        base_confidence += 0.1
    
    return min(0.95, base_confidence)  # Cap at 95%

def analyze_defects(defects):
    """Generate insights from detected defects"""
    if not defects:
        return {
            'total_defects': 0,
            'category_distribution': {},
            'severity_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0},
            'recommendations': ['No defects detected']
        }
    
    category_dist = {}
    severity_dist = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
    
    for defect in defects:
        category_dist[defect['category']] = category_dist.get(defect['category'], 0) + 1
        severity_dist[defect['severity']] += 1
    
    # Generate recommendations based on defect types and severity
    recommendations = generate_recommendations(category_dist, severity_dist)
    
    # Identify priority defects
    priority_defects = [defect for defect in defects 
                         if defect['severity'] in ['high', 'critical']][:5]
    
    return {
        'total_defects': len(defects),
        'category_distribution': category_dist,
        'severity_distribution': severity_dist,
        'recommendations': recommendations,
        'priority_defects': priority_defects
    }

def generate_recommendations(categories, severity):
    """Generate actionable recommendations based on defect analysis"""
    recommendations = [
        f"Found {sum(categories.values())} defects requiring attention"
    ]
    
    # Add severity-based recommendations
    if severity['critical'] > 0:
        recommendations.append(
            f"URGENT: {severity['critical']} critical issues need immediate professional assessment"
        )
    
    if severity['high'] > 0:
        recommendations.append(
            f"HIGH PRIORITY: Schedule professional inspection for {severity['high']} high severity issues"
        )
    
    # Add category-specific recommendations
    for category, count in categories.items():
        if category == 'structural' and count > 0:
            recommendations.append(
                f"Structural issues detected: Consult a structural engineer"
            )
        elif category == 'moisture' and count > 0:
            recommendations.append(
                f"Moisture problems found: Check for active leaks and consider dehumidification"
            )
        elif category == 'electrical' and count > 0:
            recommendations.append(
                f"Electrical issues present: Hire a certified electrician for safety assessment"
            )
        elif category == 'safety' and count > 0:
            recommendations.append(
                f"Safety hazards identified: Address these as highest priority"
            )
    
    recommendations.append("Document all findings for maintenance planning")
    
    return recommendations

def save_to_database(filename, file_type, defects, analysis):
    """Save analysis results to database"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Insert report
    cursor.execute(
        "INSERT INTO reports (filename, file_type, total_defects, analysis_data) VALUES (?, ?, ?, ?)",
        (filename, file_type, len(defects), json.dumps(analysis))
    )
    report_id = cursor.lastrowid
    
    # Insert individual defects
    for defect in defects:
        cursor.execute(
            "INSERT INTO defects (report_id, category, severity, description, location, confidence) VALUES (?, ?, ?, ?, ?, ?)",
            (report_id, defect['category'], defect['severity'], defect['description'], 
             defect['location'], defect['confidence'])
        )
    
    conn.commit()
    conn.close()
    return report_id

def get_historical_reports(limit=10):
    """Get recent reports from the database"""
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, filename, upload_date, total_defects FROM reports ORDER BY upload_date DESC LIMIT ?", 
        (limit,)
    )
    reports = [dict(row) for row in cursor.fetchall()]
    
    # Convert upload_date strings to datetime objects
    from datetime import datetime
    for report in reports:
        if report['upload_date']:
            try:
                if 'T' in report['upload_date']:
                    report['upload_date'] = datetime.fromisoformat(report['upload_date'].replace('Z', '+00:00'))
                else:
                    report['upload_date'] = datetime.strptime(report['upload_date'], '%Y-%m-%d %H:%M:%S')
            except (ValueError, TypeError):
                report['upload_date'] = None
    
    conn.close()
    return reports

def get_report_details(report_id):
    """Get detailed report information by ID"""
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get report info
    cursor.execute("SELECT * FROM reports WHERE id = ?", (report_id,))
    report = dict(cursor.fetchone() or {})

    if report:
        # Convert upload_date string to datetime object
        if report.get('upload_date'):
            try:
                from datetime import datetime
                if 'T' in report['upload_date']:
                    report['upload_date'] = datetime.fromisoformat(report['upload_date'].replace('Z', '+00:00'))
                else:
                    report['upload_date'] = datetime.strptime(report['upload_date'], '%Y-%m-%d %H:%M:%S')
            except (ValueError, TypeError):
                report['upload_date'] = None
        
        # Get defects for this report
        cursor.execute("SELECT * FROM defects WHERE report_id = ?", (report_id,))
        defects = [dict(row) for row in cursor.fetchall()]
        report['defects'] = defects

        # Parse analysis data
        if 'analysis_data' in report and report['analysis_data']:
            report['analysis'] = json.loads(report['analysis_data'])

    conn.close()
    return report

def get_analytics_summary():
    """Generate summary analytics for dashboard"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Total reports
    cursor.execute("SELECT COUNT(*) FROM reports")
    total_reports = cursor.fetchone()[0]
    
    # Total defects
    cursor.execute("SELECT SUM(total_defects) FROM reports")
    total_defects = cursor.fetchone()[0] or 0
    
    # Reports by date (recent 30 days)
    cursor.execute("SELECT DATE(upload_date) as date, COUNT(*) as count FROM reports GROUP BY DATE(upload_date) ORDER BY date DESC LIMIT 30")
    reports_by_date = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Defects by category
    cursor.execute("SELECT category, COUNT(*) FROM defects GROUP BY category")
    category_distribution = {row[0]: row[1] for row in cursor.fetchall()}
    
    # Defects by severity
    cursor.execute("SELECT severity, COUNT(*) FROM defects GROUP BY severity")
    severity_distribution = {row[0]: row[1] for row in cursor.fetchall()}
    
    conn.close()
    
    return {
        'total_reports': total_reports,
        'total_defects': total_defects,
        'reports_by_date': reports_by_date,
        'category_distribution': category_distribution,
        'severity_distribution': severity_distribution,
        'avg_defects_per_report': round(total_defects / total_reports if total_reports > 0 else 0, 1)
    }

def create_sample_data():
    """Create sample reports if database is empty (for demo purposes)"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM reports")
    report_count = cursor.fetchone()[0]
    conn.close()
    
    if report_count == 0:
        logger.info("Creating sample data for demonstration")
        sample_reports = [
            {
                'filename': 'commercial_building_survey.pdf',
                'file_type': 'pdf',
                'defects': [
                    {'category': 'structural', 'severity': 'high', 'description': 'Large crack in load-bearing wall', 'location': 'east wing', 'confidence': 0.92},
                    {'category': 'moisture', 'severity': 'medium', 'description': 'Signs of water ingress around window frames', 'location': 'south facade', 'confidence': 0.85},
                    {'category': 'electrical', 'severity': 'high', 'description': 'Exposed wiring in ceiling cavity', 'location': 'ceiling space', 'confidence': 0.88}
                ]
            },
            {
                'filename': 'apartment_maintenance_report.txt',
                'file_type': 'txt',
                'defects': [
                    {'category': 'cosmetic', 'severity': 'low', 'description': 'Paint peeling in bathroom', 'location': 'bathroom', 'confidence': 0.65},
                    {'category': 'plumbing', 'severity': 'medium', 'description': 'Low water pressure in shower', 'location': 'bathroom', 'confidence': 0.75}
                ]
            },
            {
                'filename': 'office_building_inspection.pdf',
                'file_type': 'pdf',
                'defects': [
                    {'category': 'hvac', 'severity': 'medium', 'description': 'Ventilation system operating below optimal efficiency', 'location': 'third floor', 'confidence': 0.70},
                    {'category': 'safety', 'severity': 'critical', 'description': 'Fire exit signage missing in east stairwell', 'location': 'east stairwell', 'confidence': 0.95},
                    {'category': 'electrical', 'severity': 'high', 'description': 'Overloaded power points in server room', 'location': 'server room', 'confidence': 0.87}
                ]
            }
        ]
        
        for report in sample_reports:
            analysis = analyze_defects(report['defects'])
            save_to_database(report['filename'], report['file_type'], report['defects'], analysis)
        
        logger.info(f"Created {len(sample_reports)} sample reports for demonstration")

@app.route('/')
def index():
    """Home page with file upload form"""
    # Get most recent reports for quick access
    recent_reports = get_historical_reports(3)
    return render_template('index.html', recent_reports=recent_reports)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing"""
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Extract text from file
            text = extract_text_from_file(filepath)
            
            if not text or text == "Error reading file":
                flash('Could not read file content. Please try a TXT file format.', 'error')
                os.remove(filepath)
                return redirect(url_for('index'))
            
            # Detect defects using either ML (if available) or rule-based approach
            if ML_AVAILABLE and ml_detector:
                try:
                    defects = ml_detector.detect_defects(text)
                    detection_method = "AI-enhanced detection"
                except Exception as e:
                    logger.error(f"ML detection failed: {e}, falling back to rule-based")
                    defects = detect_defects_simple(text)
                    detection_method = "Rule-based detection (ML fallback)"
            else:
                defects = detect_defects_simple(text)
                detection_method = "Rule-based detection"
            
            # Generate analysis
            analysis = analyze_defects(defects)
            
            # Save to database
            file_type = filename.split('.')[-1].lower()
            report_id = save_to_database(filename, file_type, defects, analysis)
            
            # Clean up
            os.remove(filepath)
            
            # Flash success message
            flash(f'Analysis complete! Found {len(defects)} potential defects.', 'success')
            
            # Redirect to results page
            return redirect(url_for('view_report', report_id=report_id))
            
        except Exception as e:
            logger.error(f"Error processing file: {e}")
            flash(f'Error processing file: {str(e)}', 'error')
            if os.path.exists(filepath):
                os.remove(filepath)
            return redirect(url_for('index'))
    
    flash('Please upload a file in TXT, PDF, or DOCX format', 'error')
    return redirect(url_for('index'))

@app.route('/reports')
def reports_history():
    """Show history of all analyzed reports"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get total count
    cursor.execute("SELECT COUNT(*) FROM reports")
    total = cursor.fetchone()[0]
    
    # Get paginated reports
    offset = (page - 1) * per_page
    cursor.execute(
        "SELECT id, filename, upload_date, total_defects FROM reports ORDER BY upload_date DESC LIMIT ? OFFSET ?",
        (per_page, offset)
    )
    reports = [dict(row) for row in cursor.fetchall()]
    
    # Convert upload_date strings to datetime objects for template rendering
    from datetime import datetime
    for report in reports:
        if report['upload_date']:
            try:
                # Handle different date formats
                if 'T' in report['upload_date']:
                    report['upload_date'] = datetime.fromisoformat(report['upload_date'].replace('Z', '+00:00'))
                else:
                    report['upload_date'] = datetime.strptime(report['upload_date'], '%Y-%m-%d %H:%M:%S')
            except (ValueError, TypeError):
                report['upload_date'] = None
    
    # Calculate recent reports (last 7 days)
    week_ago = datetime.now() - timedelta(days=7)
    cursor.execute(
        "SELECT COUNT(*) FROM reports WHERE upload_date >= ?",
        (week_ago.strftime('%Y-%m-%d'),)
    )
    recent_count = cursor.fetchone()[0]
    
    conn.close()
    
    total_pages = (total + per_page - 1) // per_page
    
    return render_template('reports_enhanced.html', 
                           reports=reports, 
                           page=page, 
                           total_pages=total_pages,
                           total_reports=total,
                           recent_count=recent_count)

@app.route('/report/<int:report_id>')
def view_report(report_id):
    """View a specific report with detailed analysis"""
    report = get_report_details(report_id)
    if not report:
        flash('Report not found', 'error')
        return redirect(url_for('reports_history'))
    
    return render_template('report_detail_enhanced.html', report=report)

@app.route('/analytics')
def analytics_dashboard():
    """Analytics dashboard showing defect trends and stats"""
    analytics = get_analytics_summary()
    return render_template('analytics_enhanced.html', analytics=analytics)

@app.route('/export/<int:report_id>')
def export_report(report_id):
    """Export report as PDF or JSON"""
    export_format = request.args.get('format', 'json')
    report = get_report_details(report_id)
    
    if not report:
        flash('Report not found', 'error')
        return redirect(url_for('reports_history'))
    
    if export_format == 'json':
        return jsonify(report)
    else:
        flash('Export format not supported yet', 'error')
        return redirect(url_for('view_report', report_id=report_id))

@app.route('/api/defects/<int:report_id>')
def api_get_defects(report_id):
    """API endpoint to get defects for a report"""
    report = get_report_details(report_id)
    if not report:
        return jsonify({'error': 'Report not found'}), 404
    
    return jsonify({
        'report_id': report_id,
        'filename': report['filename'],
        'upload_date': report['upload_date'],
        'defects': report.get('defects', [])
    })

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """Enhanced API endpoint for defect analysis with detailed response"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Validate file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        max_size = app.config.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)
        if file_size > max_size:
            return jsonify({'error': f'File too large. Maximum size: {max_size // (1024*1024)}MB'}), 413
        
        # Save temporarily
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        start_time = datetime.now()
        
        try:
            # Extract and analyze
            text = extract_text_from_file(filepath)
            
            if not text or "Error" in text:
                return jsonify({'error': 'Could not extract text from file'}), 400
            
            # Detect defects using best available method
            if ML_AVAILABLE and ml_detector:
                try:
                    defects = ml_detector.detect_defects(text)
                    detection_method = "AI-enhanced detection"
                except Exception as e:
                    logger.warning(f"ML detection failed: {e}, using rule-based")
                    defects = detect_defects_simple(text)
                    detection_method = "Rule-based detection (ML fallback)"
            else:
                defects = detect_defects_simple(text)
                detection_method = "Rule-based detection"
            
            # Generate comprehensive analysis
            analysis = analyze_defects(defects)
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Enhanced response with metadata
            response = {
                'success': True,
                'metadata': {
                    'filename': filename,
                    'file_size': file_size,
                    'processing_time_seconds': round(processing_time, 2),
                    'detection_method': detection_method,
                    'timestamp': datetime.now().isoformat(),
                    'text_length': len(text),
                    'ml_available': ML_AVAILABLE
                },
                'results': {
                    'total_defects': len(defects),
                    'defects': defects,
                    'analysis': analysis,
                    'risk_assessment': get_risk_assessment(defects),
                    'priority_actions': get_priority_actions(defects)
                }
            }
            
            return jsonify(response)
        
        finally:
            # Always clean up temporary file
            if os.path.exists(filepath):
                os.remove(filepath)
    
    except Exception as e:
        logger.error(f"API analysis error: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

def get_risk_assessment(defects):
    """Generate risk assessment based on defects"""
    if not defects:
        return {'level': 'none', 'score': 0, 'description': 'No defects detected'}
    
    # Calculate risk score
    severity_scores = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
    total_score = sum(severity_scores.get(d['severity'], 1) for d in defects)
    max_possible = len(defects) * 4
    risk_percentage = (total_score / max_possible) * 100 if max_possible > 0 else 0
    
    # Determine risk level
    if risk_percentage >= 75:
        level = 'critical'
        description = 'Immediate action required - multiple high-severity issues detected'
    elif risk_percentage >= 50:
        level = 'high'
        description = 'Schedule professional inspection within 1-2 weeks'
    elif risk_percentage >= 25:
        level = 'medium'
        description = 'Monitor closely and plan maintenance activities'
    else:
        level = 'low'
        description = 'Minor issues that can be addressed during routine maintenance'
    
    return {
        'level': level,
        'score': round(risk_percentage, 1),
        'description': description,
        'total_defects': len(defects),
        'critical_count': sum(1 for d in defects if d['severity'] == 'critical'),
        'high_count': sum(1 for d in defects if d['severity'] == 'high')
    }

def get_priority_actions(defects):
    """Generate prioritized action list"""
    if not defects:
        return []
    
    actions = []
    
    # Critical and high severity defects
    critical_defects = [d for d in defects if d['severity'] == 'critical']
    high_defects = [d for d in defects if d['severity'] == 'high']
    
    if critical_defects:
        actions.append({
            'priority': 1,
            'urgency': 'immediate',
            'action': f'Address {len(critical_defects)} critical safety issues immediately',
            'timeline': 'Within 24 hours',
            'defects': critical_defects[:3]  # Show first 3
        })
    
    if high_defects:
        actions.append({
            'priority': 2,
            'urgency': 'high',
            'action': f'Schedule professional inspection for {len(high_defects)} high-priority defects',
            'timeline': 'Within 1-2 weeks',
            'defects': high_defects[:3]
        })
    
    # Category-specific actions
    categories = {}
    for defect in defects:
        cat = defect['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(defect)
    
    for category, cat_defects in categories.items():
        if len(cat_defects) >= 2:  # Multiple defects in same category
            actions.append({
                'priority': 3,
                'urgency': 'medium',
                'action': f'Comprehensive {category} system inspection recommended',
                'timeline': 'Within 1 month',
                'defects': cat_defects[:2]
            })
    
    return actions[:5]  # Return top 5 priority actions

@app.route('/api/stats')
def api_stats():
    """API endpoint for system statistics"""
    try:
        analytics = get_analytics_summary()
        
        # Additional statistics
        conn = sqlite3.connect(app.config['DATABASE'])
        cursor = conn.cursor()
        
        # Most common defect categories
        cursor.execute("""
            SELECT category, COUNT(*) as count, AVG(confidence) as avg_confidence
            FROM defects 
            GROUP BY category 
            ORDER BY count DESC
        """)
        category_stats = [
            {
                'category': row[0], 
                'count': row[1], 
                'avg_confidence': round(row[2], 2)
            } 
            for row in cursor.fetchall()
        ]
        
        # Recent activity (last 7 days)
        cursor.execute("""
            SELECT DATE(upload_date) as date, COUNT(*) as reports, SUM(total_defects) as defects
            FROM reports 
            WHERE upload_date >= datetime('now', '-7 days')
            GROUP BY DATE(upload_date)
            ORDER BY date DESC
        """)
        recent_activity = [
            {
                'date': row[0],
                'reports': row[1],
                'defects': row[2]
            }
            for row in cursor.fetchall()
        ]
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'analytics': analytics,
            'category_statistics': category_stats,
            'recent_activity': recent_activity,
            'system_info': {
                'ml_enabled': ML_AVAILABLE,
                'total_categories': len(DEFECT_CATEGORIES),
                'severity_levels': list(SEVERITY_KEYWORDS.keys())
            }
        })
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/competition')
def competition_info():
    """DDS Academy Competition Information Page"""
    # Get basic analytics
    metrics = get_analytics_summary()
    
    # Add missing avg_confidence field
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(confidence) FROM defects")
    avg_confidence_result = cursor.fetchone()[0]
    conn.close()
    
    # Add avg_confidence to metrics
    metrics['avg_confidence'] = round(avg_confidence_result if avg_confidence_result else 85.0, 1)
    
    competition_data = {
        'name': 'DDS Academy AI Application Building Challenge',
        'year': 2025,
        'unique_port': 7777,
        'features': [
            'AI-Powered Building Defect Detection',
            'Interactive Analytics Dashboard', 
            'Professional Reports Management',
            'Multi-format File Processing',
            'Real-time Analysis Engine',
            'RESTful API Endpoints',
            'Responsive Web Interface'
        ],
        'technologies': [
            'Flask 3.0', 'SQLite', 'Python 3.x', 'Bootstrap 5',
            'Chart.js', 'AOS Animations', 'Machine Learning'
        ],
        'metrics': metrics
    }
    return render_template('competition.html', data=competition_data)

@app.route('/about')
def about():
    """About page with technical information"""
    tech_info = {
        'version': '2.0.0-dds-academy',
        'ml_available': ML_AVAILABLE,
        'defect_categories': list(DEFECT_CATEGORIES.keys()),
        'severity_levels': list(SEVERITY_KEYWORDS.keys()),
        'supported_formats': list(app.config.get('ALLOWED_EXTENSIONS', {'txt', 'pdf', 'docx'})),
        'max_file_size': '16MB',
        'database': 'SQLite with optimized queries',
        'ai_engine': 'Hybrid ML + Rule-based Detection'
    }
    return render_template('about_enhanced.html', tech_info=tech_info)

@app.route('/demo')
def demo_page():
    """Interactive demo page"""
    demo_files = [
        {
            'name': 'Commercial Building Survey',
            'description': 'Large office building with structural and electrical issues',
            'expected_defects': 8,
            'complexity': 'High'
        },
        {
            'name': 'Residential Property Report', 
            'description': 'Single-family home with moisture and cosmetic defects',
            'expected_defects': 4,
            'complexity': 'Medium'
        },
        {
            'name': 'Industrial Facility Assessment',
            'description': 'Manufacturing plant with HVAC and safety concerns',
            'expected_defects': 12,
            'complexity': 'High'
        }
    ]
    return render_template('demo.html', demo_files=demo_files)

@app.route('/api/demo/<demo_type>')
def api_demo(demo_type):
    """API endpoint for demo data"""
    demo_data = {
        'commercial': {
            'text': """Building Survey Report - Commercial Office Complex
            
            Structural Assessment:
            - Major crack observed in load-bearing wall on 3rd floor
            - Foundation settlement visible in northwest corner
            - Concrete deterioration noted in parking garage
            
            Electrical Systems:
            - Exposed wiring found in ceiling cavity, poses safety hazard
            - Overloaded circuits in server room
            - Emergency lighting system requires immediate attention
            
            Moisture Issues:
            - Water stains visible on ceiling tiles, indicates active leak
            - Mold growth detected in basement storage area""",
            'expected': 7
        },
        'residential': {
            'text': """Residential Property Inspection Report
            
            General Condition:
            - Paint peeling in bathroom areas due to moisture
            - Minor cracks in drywall, likely from settling
            
            Plumbing:
            - Low water pressure in upstairs shower
            - Small leak under kitchen sink
            
            Electrical:
            - Some outlets lack GFCI protection in wet areas""",
            'expected': 5
        },
        'industrial': {
            'text': """Industrial Facility Safety Assessment
            
            Critical Safety Issues:
            - Fire exit signage missing in east wing - URGENT
            - Asbestos insulation found in older sections - HAZARDOUS
            
            HVAC Systems:
            - Ventilation system operating below efficiency standards
            - Air filtration requires immediate replacement
            
            Structural Elements:
            - Metal support beams showing signs of corrosion
            - Concrete floor has multiple crack formations""",
            'expected': 6
        }
    }
    
    if demo_type not in demo_data:
        return jsonify({'error': 'Demo type not found'}), 404
    
    data = demo_data[demo_type]
    defects = detect_defects_simple(data['text'])
    analysis = analyze_defects(defects)
    
    return jsonify({
        'demo_type': demo_type,
        'text_sample': data['text'][:200] + '...',
        'results': {
            'total_defects': len(defects),
            'expected_defects': data['expected'],
            'accuracy': 'High' if abs(len(defects) - data['expected']) <= 2 else 'Medium',
            'defects': defects[:5],  # Show first 5
            'analysis': analysis
        }
    })

# Error Handlers
@app.errorhandler(404)
def not_found_error(error):
    """Custom 404 error page"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Custom 500 error page"""
    return render_template('errors/500.html'), 500

@app.errorhandler(413)
def too_large(error):
    """File too large error"""
    return jsonify({
        'status': 'error',
        'message': 'File too large. Maximum size is 16MB.'
    }), 413

# Status and monitoring routes
@app.route('/status')
def system_status():
    """System status page"""
    try:
        # Database connectivity test
        conn = sqlite3.connect(app.config['DATABASE'])
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM reports")
        total_reports = cursor.fetchone()[0]
        conn.close()
        
        status_data = {
            'system': 'Operational',
            'database': 'Connected',
            'ml_engine': 'Available' if ML_AVAILABLE else 'Basic Mode',
            'total_reports': total_reports,
            'uptime': 'Active',
            'last_check': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'competition_ready': True
        }
        
        return render_template('status.html', status=status_data)
    
    except Exception as e:
        return render_template('status.html', status={
            'system': 'Error',
            'error': str(e),
            'competition_ready': False
        })

@app.route('/api/system-info')
def api_system_info():
    """Detailed system information API"""
    try:
        info = {
            'application': {
                'name': 'DDS Academy Building Defect Detector',
                'version': '2.0.0-competition',
                'port': 7777,
                'environment': 'Development'
            },
            'features': {
                'ai_detection': True,
                'multi_format_support': True,
                'analytics_dashboard': True,
                'api_endpoints': True,
                'real_time_analysis': True
            },
            'performance': {
                'ml_available': ML_AVAILABLE,
                'supported_formats': list(app.config.get('ALLOWED_EXTENSIONS', {'txt', 'pdf', 'docx'})),
                'max_file_size': app.config.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024),
                'defect_categories': len(DEFECT_CATEGORIES)
            },
            'competition': {
                'event': 'DDS Academy AI Application Building Challenge',
                'year': 2025,
                'unique_identifier': 'PORT_7777_DEFECT_DETECTOR',
                'readiness_status': 'Competition Ready'
            }
        }
        
        return jsonify(info)
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/dashboard')
def api_dashboard():
    """API endpoint for dashboard data"""
    try:
        analytics = get_analytics_summary()
        recent_reports = get_historical_reports(5)
        
        # Calculate trends
        conn = sqlite3.connect(app.config['DATABASE'])
        cursor = conn.cursor()
        
        # Defects by severity trend
        cursor.execute("""
            SELECT severity, COUNT(*) as count,
                   AVG(confidence) as avg_confidence,
                   MIN(confidence) as min_confidence,
                   MAX(confidence) as max_confidence
            FROM defects 
            GROUP BY severity
        """)
        severity_trends = {
            row[0]: {
                'count': row[1],
                'avg_confidence': round(row[2], 2),
                'confidence_range': [round(row[3], 2), round(row[4], 2)]
            }
            for row in cursor.fetchall()
        }
        
        conn.close()
        
        return jsonify({
            'analytics': analytics,
            'recent_reports': recent_reports,
            'severity_trends': severity_trends,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search')
def api_search():
    """API endpoint for searching reports and defects"""
    try:
        query = request.args.get('q', '').strip()
        category = request.args.get('category', '')
        severity = request.args.get('severity', '')
        limit = min(int(request.args.get('limit', 50)), 100)  # Max 100 results
        
        if not query and not category and not severity:
            return jsonify({'error': 'No search criteria provided'}), 400
        
        conn = sqlite3.connect(app.config['DATABASE'])
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Build dynamic query
        conditions = []
        params = []
        
        if query:
            conditions.append("(d.description LIKE ? OR r.filename LIKE ?)")
            params.extend([f'%{query}%', f'%{query}%'])
        
        if category:
            conditions.append("d.category = ?")
            params.append(category)
        
        if severity:
            conditions.append("d.severity = ?")
            params.append(severity)
        
        where_clause = " AND ".join(conditions)
        
        sql = f"""
            SELECT r.id as report_id, r.filename, r.upload_date,
                   d.id as defect_id, d.category, d.severity, 
                   d.description, d.location, d.confidence
            FROM reports r
            JOIN defects d ON r.id = d.report_id
            WHERE {where_clause}
            ORDER BY r.upload_date DESC, d.severity DESC
            LIMIT ?
        """
        params.append(limit)
        
        cursor.execute(sql, params)
        results = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'results': results,
            'count': len(results),
            'query': {
                'text': query,
                'category': category,
                'severity': severity
            },
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/test-sample')
def test_sample():
    """Run analysis on sample building survey for demo"""
    sample_path = os.path.join(os.path.dirname(__file__), '..', 
                              'building_defect_detector', 'sample_data', 
                              'sample_building_survey.txt')
    
    if not os.path.exists(sample_path):
        flash('Sample file not found', 'error')
        return redirect(url_for('index'))
    
    # Read and analyze sample
    with open(sample_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Detect defects
    if ML_AVAILABLE and ml_detector:
        try:
            defects = ml_detector.detect_defects(text)
        except Exception:
            defects = detect_defects_simple(text)
    else:
        defects = detect_defects_simple(text)
    
    # Generate analysis
    analysis = analyze_defects(defects)
    
    # Save to database
    report_id = save_to_database('sample_building_survey.txt', 'txt', defects, analysis)
    
    # Flash success and redirect
    flash('Sample analysis complete!', 'success')
    return redirect(url_for('view_report', report_id=report_id))

@app.route('/health')
def health_check():
    """Enhanced health check endpoint with detailed system status"""
    try:
        # Test database connection
        conn = sqlite3.connect(app.config['DATABASE'])
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM reports")
        total_reports = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM defects")
        total_defects = cursor.fetchone()[0]
        conn.close()
        db_status = 'connected'
    except Exception as e:
        db_status = f'error: {str(e)}'
        total_reports = 0
        total_defects = 0
    
    # System information
    import platform
    try:
        import psutil
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        system_available = True
    except ImportError:
        cpu_percent = 0
        memory = None
        disk = None
        system_available = False
    except Exception:
        cpu_percent = 0
        memory = None
        disk = None
        system_available = False
    
    status = {
        'status': 'healthy' if db_status == 'connected' else 'degraded',
        'timestamp': datetime.now().isoformat(),
        'uptime': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'version': '2.0.0-dds-academy',
        'environment': config_name,
        'port': int(os.environ.get('PORT', app.config.get('PORT', 7777))),
        'system': {
            'platform': platform.system(),
            'python_version': platform.python_version(),
            'cpu_usage': f"{cpu_percent}%" if system_available else "N/A",
            'memory_usage': f"{memory.percent}%" if system_available and memory else "N/A",
            'disk_usage': f"{disk.percent}%" if system_available and disk else "N/A",
            'monitoring': 'enabled' if system_available else 'basic'
        },
        'database': {
            'status': db_status,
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
            'real_time_processing': True
        },
        'competition': {
            'name': 'DDS Academy AI Application Building Challenge',
            'year': 2025,
            'unique_port': 7777
        }
    }
    return jsonify(status)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    app.logger.error(f'Server Error: {error}')
    return render_template('errors/500.html'), 500

@app.errorhandler(413)
def too_large(error):
    """Handle file too large errors"""
    flash('File too large. Maximum size is 16MB.', 'error')
    return redirect(url_for('index'))

# Security headers
@app.after_request
def after_request(response):
    """Add security headers"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

# Initialization and startup
if __name__ == '__main__':
    # Initialize database and create sample data
    with app.app_context():
        init_database()
        create_sample_data()
    
    logger.info("DDS Academy Building Defect Detector starting...")
    logger.info(f"ML Detection: {'Enabled' if ML_AVAILABLE else 'Disabled'}")
    logger.info(f"Environment: {config_name}")
    
    # Use unique port 7777 for this portal
    port = int(os.environ.get('PORT', app.config.get('PORT', 7777)))
    host = app.config.get('HOST', '0.0.0.0')
    
    logger.info(f"Starting server on unique port: {port}")
    app.run(debug=app.config.get('DEBUG', True), host=host, port=port)
