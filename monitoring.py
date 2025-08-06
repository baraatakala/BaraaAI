"""
Enhanced Monitoring and Health Check System
For DDS Academy Building Defect Detector Railway Deployment
"""

import os
import time
import psutil
import sqlite3
from datetime import datetime, timedelta
from flask import jsonify, request
import logging

logger = logging.getLogger(__name__)

class HealthMonitor:
    """Comprehensive health monitoring system"""
    
    def __init__(self, app=None):
        self.app = app
        self.start_time = datetime.now()
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize health monitoring"""
        # Add health check routes
        @app.route('/health')
        def health_check():
            return self.get_health_status()
        
        @app.route('/metrics')
        def metrics():
            return self.get_metrics()
        
        @app.route('/status')
        def status():
            return self.get_detailed_status()
    
    def get_health_status(self):
        """Basic health check"""
        try:
            health_data = {
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'uptime': self.get_uptime(),
                'version': '2.0.0',
                'environment': os.environ.get('FLASK_ENV', 'development'),
                'checks': {
                    'database': self.check_database(),
                    'disk_space': self.check_disk_space(),
                    'memory': self.check_memory(),
                    'directories': self.check_directories()
                }
            }
            
            # Determine overall health
            all_healthy = all(check['status'] == 'ok' for check in health_data['checks'].values())
            health_data['status'] = 'healthy' if all_healthy else 'degraded'
            
            status_code = 200 if all_healthy else 503
            return jsonify(health_data), status_code
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return jsonify({
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }), 500
    
    def get_metrics(self):
        """Performance metrics"""
        try:
            metrics = {
                'system': {
                    'cpu_percent': psutil.cpu_percent(interval=1),
                    'memory_percent': psutil.virtual_memory().percent,
                    'disk_usage': psutil.disk_usage('/').percent,
                    'load_average': os.getloadavg() if hasattr(os, 'getloadavg') else None
                },
                'application': {
                    'uptime_seconds': self.get_uptime_seconds(),
                    'process_id': os.getpid(),
                    'thread_count': psutil.Process().num_threads() if psutil else None
                },
                'database': self.get_database_metrics(),
                'timestamp': datetime.now().isoformat()
            }
            
            return jsonify(metrics)
            
        except Exception as e:
            logger.error(f"Metrics collection failed: {e}")
            return jsonify({'error': str(e)}), 500
    
    def get_detailed_status(self):
        """Detailed application status"""
        try:
            status = {
                'application': {
                    'name': 'DDS Academy Building Defect Detector',
                    'version': '2.0.0',
                    'environment': os.environ.get('FLASK_ENV', 'development'),
                    'started_at': self.start_time.isoformat(),
                    'uptime': self.get_uptime(),
                    'port': os.environ.get('PORT', '7777'),
                    'host': os.environ.get('HOST', '0.0.0.0')
                },
                'features': {
                    'file_upload': True,
                    'defect_detection': True,
                    'analytics_dashboard': True,
                    'export_functions': True,
                    'enhanced_security': os.path.exists('security_utils.py'),
                    'performance_optimization': os.path.exists('performance_utils.py')
                },
                'paths': {
                    'upload_folder': 'uploads',
                    'database': 'building_defects.db',
                    'logs': 'logs',
                    'static': 'static',
                    'templates': 'templates'
                },
                'health': self.get_health_summary(),
                'timestamp': datetime.now().isoformat()
            }
            
            return jsonify(status)
            
        except Exception as e:
            logger.error(f"Status check failed: {e}")
            return jsonify({'error': str(e)}), 500
    
    def check_database(self):
        """Check database connectivity"""
        try:
            conn = sqlite3.connect('building_defects.db', timeout=5)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
            table_count = cursor.fetchone()[0]
            conn.close()
            
            return {
                'status': 'ok' if table_count > 0 else 'warning',
                'tables': table_count,
                'message': f'{table_count} tables found'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def check_disk_space(self):
        """Check disk space"""
        try:
            if psutil:
                disk_usage = psutil.disk_usage('/')
                free_gb = disk_usage.free / (1024**3)
                used_percent = (disk_usage.used / disk_usage.total) * 100
                
                status = 'ok' if used_percent < 90 else 'warning' if used_percent < 95 else 'error'
                
                return {
                    'status': status,
                    'free_gb': round(free_gb, 2),
                    'used_percent': round(used_percent, 1),
                    'message': f'{round(used_percent, 1)}% used, {round(free_gb, 2)}GB free'
                }
            else:
                return {'status': 'unknown', 'message': 'psutil not available'}
                
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def check_memory(self):
        """Check memory usage"""
        try:
            if psutil:
                memory = psutil.virtual_memory()
                used_percent = memory.percent
                available_gb = memory.available / (1024**3)
                
                status = 'ok' if used_percent < 80 else 'warning' if used_percent < 90 else 'error'
                
                return {
                    'status': status,
                    'used_percent': round(used_percent, 1),
                    'available_gb': round(available_gb, 2),
                    'message': f'{round(used_percent, 1)}% used, {round(available_gb, 2)}GB available'
                }
            else:
                return {'status': 'unknown', 'message': 'psutil not available'}
                
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def check_directories(self):
        """Check required directories"""
        try:
            required_dirs = ['uploads', 'logs', 'static', 'templates']
            missing_dirs = []
            
            for directory in required_dirs:
                if not os.path.exists(directory):
                    missing_dirs.append(directory)
            
            status = 'ok' if not missing_dirs else 'error'
            message = 'All directories exist' if not missing_dirs else f'Missing: {", ".join(missing_dirs)}'
            
            return {
                'status': status,
                'message': message,
                'checked': required_dirs,
                'missing': missing_dirs
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_database_metrics(self):
        """Get database metrics"""
        try:
            conn = sqlite3.connect('building_defects.db', timeout=5)
            cursor = conn.cursor()
            
            # Get table counts
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            metrics = {'tables': {}}
            
            for table in tables:
                table_name = table[0]
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                metrics['tables'][table_name] = count
            
            conn.close()
            return metrics
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_uptime(self):
        """Get human-readable uptime"""
        uptime_seconds = self.get_uptime_seconds()
        
        if uptime_seconds < 60:
            return f"{uptime_seconds} seconds"
        elif uptime_seconds < 3600:
            return f"{uptime_seconds // 60} minutes"
        elif uptime_seconds < 86400:
            hours = uptime_seconds // 3600
            minutes = (uptime_seconds % 3600) // 60
            return f"{hours} hours, {minutes} minutes"
        else:
            days = uptime_seconds // 86400
            hours = (uptime_seconds % 86400) // 3600
            return f"{days} days, {hours} hours"
    
    def get_uptime_seconds(self):
        """Get uptime in seconds"""
        return int((datetime.now() - self.start_time).total_seconds())
    
    def get_health_summary(self):
        """Get health summary"""
        try:
            health_data = self.get_health_status()[0].json
            return {
                'overall': health_data['status'],
                'checks_passed': sum(1 for check in health_data['checks'].values() if check['status'] == 'ok'),
                'total_checks': len(health_data['checks'])
            }
        except:
            return {'overall': 'unknown', 'checks_passed': 0, 'total_checks': 0}

# Try to import psutil for system monitoring
try:
    import psutil
except ImportError:
    psutil = None
    logger.warning("psutil not available - some metrics will be limited")
