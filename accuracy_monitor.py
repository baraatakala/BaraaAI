"""
Accuracy Monitoring and Improvement System
This module tracks detection accuracy and provides insights for improvement.
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import logging
from collections import defaultdict, Counter
import statistics

logger = logging.getLogger(__name__)

class AccuracyMonitor:
    """Monitor and track detection accuracy over time."""
    
    def __init__(self, db_path: str = "accuracy_monitoring.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Initialize accuracy monitoring database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create tables for accuracy tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detection_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    text_length INTEGER,
                    processing_time REAL,
                    detector_type TEXT,
                    total_detections INTEGER,
                    avg_confidence REAL,
                    session_data TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS individual_detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    category TEXT,
                    severity TEXT,
                    confidence REAL,
                    location TEXT,
                    is_primary_match BOOLEAN,
                    keyword_matched TEXT,
                    user_feedback TEXT,
                    is_correct BOOLEAN,
                    timestamp TEXT,
                    FOREIGN KEY (session_id) REFERENCES detection_sessions (id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS accuracy_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    metric_name TEXT,
                    metric_value REAL,
                    category TEXT,
                    timestamp TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS improvement_suggestions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    suggestion_type TEXT,
                    description TEXT,
                    priority INTEGER,
                    impact_score REAL,
                    implementation_status TEXT,
                    timestamp TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Accuracy monitoring database initialized")
            
        except Exception as e:
            logger.error(f"Error initializing accuracy database: {e}")
    
    def record_detection_session(self, detections: List[Dict[str, Any]], 
                               processing_time: float, detector_type: str,
                               text_length: int, session_data: Dict = None) -> int:
        """Record a detection session for accuracy tracking."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Calculate session metrics
            total_detections = len(detections)
            avg_confidence = statistics.mean([d['confidence'] for d in detections]) if detections else 0.0
            
            # Insert session record
            cursor.execute('''
                INSERT INTO detection_sessions 
                (timestamp, text_length, processing_time, detector_type, 
                 total_detections, avg_confidence, session_data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().isoformat(),
                text_length,
                processing_time,
                detector_type,
                total_detections,
                avg_confidence,
                json.dumps(session_data or {})
            ))
            
            session_id = cursor.lastrowid
            
            # Insert individual detections
            for detection in detections:
                cursor.execute('''
                    INSERT INTO individual_detections 
                    (session_id, category, severity, confidence, location,
                     is_primary_match, keyword_matched, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    session_id,
                    detection.get('category'),
                    detection.get('severity'),
                    detection.get('confidence'),
                    detection.get('location'),
                    detection.get('is_primary_match', False),
                    detection.get('keyword_matched'),
                    datetime.now().isoformat()
                ))
            
            conn.commit()
            conn.close()
            
            return session_id
            
        except Exception as e:
            logger.error(f"Error recording detection session: {e}")
            return -1
    
    def record_user_feedback(self, detection_id: int, feedback: str, is_correct: bool):
        """Record user feedback on detection accuracy."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE individual_detections 
                SET user_feedback = ?, is_correct = ?
                WHERE id = ?
            ''', (feedback, is_correct, detection_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Recorded user feedback for detection {detection_id}")
            
        except Exception as e:
            logger.error(f"Error recording user feedback: {e}")
    
    def calculate_accuracy_metrics(self, days_back: int = 30) -> Dict[str, Any]:
        """Calculate accuracy metrics over specified time period."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cutoff_date = (datetime.now() - timedelta(days=days_back)).isoformat()
            
            # Overall accuracy metrics
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_sessions,
                    AVG(total_detections) as avg_detections_per_session,
                    AVG(avg_confidence) as overall_avg_confidence,
                    AVG(processing_time) as avg_processing_time,
                    AVG(text_length) as avg_text_length
                FROM detection_sessions 
                WHERE timestamp > ?
            ''', (cutoff_date,))
            
            session_metrics = cursor.fetchone()
            
            # Category breakdown
            cursor.execute('''
                SELECT 
                    category,
                    COUNT(*) as count,
                    AVG(confidence) as avg_confidence,
                    AVG(CASE WHEN is_correct = 1 THEN 1.0 ELSE 0.0 END) as accuracy_rate
                FROM individual_detections d
                JOIN detection_sessions s ON d.session_id = s.id
                WHERE s.timestamp > ? AND d.user_feedback IS NOT NULL
                GROUP BY category
            ''', (cutoff_date,))
            
            category_metrics = cursor.fetchall()
            
            # Severity breakdown
            cursor.execute('''
                SELECT 
                    severity,
                    COUNT(*) as count,
                    AVG(confidence) as avg_confidence,
                    AVG(CASE WHEN is_correct = 1 THEN 1.0 ELSE 0.0 END) as accuracy_rate
                FROM individual_detections d
                JOIN detection_sessions s ON d.session_id = s.id
                WHERE s.timestamp > ? AND d.user_feedback IS NOT NULL
                GROUP BY severity
            ''', (cutoff_date,))
            
            severity_metrics = cursor.fetchall()
            
            # Confidence correlation with accuracy
            cursor.execute('''
                SELECT 
                    CASE 
                        WHEN confidence >= 0.9 THEN 'Very High (0.9+)'
                        WHEN confidence >= 0.8 THEN 'High (0.8-0.9)'
                        WHEN confidence >= 0.7 THEN 'Medium (0.7-0.8)'
                        WHEN confidence >= 0.6 THEN 'Low (0.6-0.7)'
                        ELSE 'Very Low (<0.6)'
                    END as confidence_range,
                    COUNT(*) as count,
                    AVG(CASE WHEN is_correct = 1 THEN 1.0 ELSE 0.0 END) as accuracy_rate
                FROM individual_detections d
                JOIN detection_sessions s ON d.session_id = s.id
                WHERE s.timestamp > ? AND d.user_feedback IS NOT NULL
                GROUP BY confidence_range
            ''', (cutoff_date,))
            
            confidence_correlation = cursor.fetchall()
            
            conn.close()
            
            # Compile metrics
            metrics = {
                'period_days': days_back,
                'session_metrics': {
                    'total_sessions': session_metrics[0] or 0,
                    'avg_detections_per_session': round(session_metrics[1] or 0, 2),
                    'overall_avg_confidence': round(session_metrics[2] or 0, 3),
                    'avg_processing_time': round(session_metrics[3] or 0, 3),
                    'avg_text_length': round(session_metrics[4] or 0, 0)
                },
                'category_breakdown': [
                    {
                        'category': row[0],
                        'count': row[1],
                        'avg_confidence': round(row[2], 3),
                        'accuracy_rate': round(row[3] * 100, 1) if row[3] else None
                    }
                    for row in category_metrics
                ],
                'severity_breakdown': [
                    {
                        'severity': row[0],
                        'count': row[1],
                        'avg_confidence': round(row[2], 3),
                        'accuracy_rate': round(row[3] * 100, 1) if row[3] else None
                    }
                    for row in severity_metrics
                ],
                'confidence_correlation': [
                    {
                        'confidence_range': row[0],
                        'count': row[1],
                        'accuracy_rate': round(row[2] * 100, 1) if row[2] else None
                    }
                    for row in confidence_correlation
                ],
                'timestamp': datetime.now().isoformat()
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating accuracy metrics: {e}")
            return {}
    
    def generate_improvement_suggestions(self, metrics: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Generate suggestions for improving detection accuracy."""
        if not metrics:
            metrics = self.calculate_accuracy_metrics()
        
        suggestions = []
        
        # Check overall accuracy
        overall_confidence = metrics.get('session_metrics', {}).get('overall_avg_confidence', 0)
        if overall_confidence < 0.7:
            suggestions.append({
                'type': 'threshold_adjustment',
                'description': f'Consider raising confidence threshold. Current average: {overall_confidence:.3f}',
                'priority': 3,
                'impact_score': 0.8,
                'implementation': 'Adjust min_confidence_threshold in detection_config.py'
            })
        
        # Check category performance
        for category in metrics.get('category_breakdown', []):
            if category.get('accuracy_rate') and category['accuracy_rate'] < 70:
                suggestions.append({
                    'type': 'category_improvement',
                    'description': f"'{category['category']}' category has low accuracy: {category['accuracy_rate']}%",
                    'priority': 2,
                    'impact_score': 0.6,
                    'implementation': f"Review and enhance '{category['category']}' detection patterns"
                })
        
        # Check confidence correlation
        confidence_data = metrics.get('confidence_correlation', [])
        high_conf_data = next((c for c in confidence_data if 'Very High' in c['confidence_range']), None)
        low_conf_data = next((c for c in confidence_data if 'Very Low' in c['confidence_range']), None)
        
        if high_conf_data and high_conf_data.get('accuracy_rate', 0) < 90:
            suggestions.append({
                'type': 'confidence_calibration',
                'description': f"High-confidence detections have lower accuracy than expected: {high_conf_data['accuracy_rate']}%",
                'priority': 2,
                'impact_score': 0.7,
                'implementation': 'Implement confidence calibration based on user feedback'
            })
        
        # Check processing performance
        avg_processing_time = metrics.get('session_metrics', {}).get('avg_processing_time', 0)
        if avg_processing_time > 5.0:
            suggestions.append({
                'type': 'performance_optimization',
                'description': f'Processing time is high: {avg_processing_time:.2f}s average',
                'priority': 1,
                'impact_score': 0.4,
                'implementation': 'Optimize text preprocessing or enable caching'
            })
        
        # Sort by priority and impact
        suggestions.sort(key=lambda x: (x['priority'], -x['impact_score']), reverse=True)
        
        return suggestions
    
    def get_accuracy_trends(self, days_back: int = 90) -> Dict[str, List]:
        """Get accuracy trends over time."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cutoff_date = (datetime.now() - timedelta(days=days_back)).isoformat()
            
            # Daily accuracy trend
            cursor.execute('''
                SELECT 
                    DATE(timestamp) as date,
                    AVG(avg_confidence) as avg_confidence,
                    AVG(total_detections) as avg_detections,
                    COUNT(*) as session_count
                FROM detection_sessions
                WHERE timestamp > ?
                GROUP BY DATE(timestamp)
                ORDER BY date
            ''', (cutoff_date,))
            
            daily_trends = cursor.fetchall()
            
            # Category trends over time
            cursor.execute('''
                SELECT 
                    DATE(s.timestamp) as date,
                    d.category,
                    AVG(d.confidence) as avg_confidence,
                    COUNT(*) as count
                FROM individual_detections d
                JOIN detection_sessions s ON d.session_id = s.id
                WHERE s.timestamp > ?
                GROUP BY DATE(s.timestamp), d.category
                ORDER BY date, d.category
            ''', (cutoff_date,))
            
            category_trends = cursor.fetchall()
            
            conn.close()
            
            return {
                'daily_trends': [
                    {
                        'date': row[0],
                        'avg_confidence': round(row[1], 3),
                        'avg_detections': round(row[2], 1),
                        'session_count': row[3]
                    }
                    for row in daily_trends
                ],
                'category_trends': [
                    {
                        'date': row[0],
                        'category': row[1],
                        'avg_confidence': round(row[2], 3),
                        'count': row[3]
                    }
                    for row in category_trends
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting accuracy trends: {e}")
            return {'daily_trends': [], 'category_trends': []}
    
    def export_accuracy_report(self, output_path: str = None) -> str:
        """Export comprehensive accuracy report."""
        if not output_path:
            output_path = f"accuracy_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # Gather all accuracy data
        metrics_30d = self.calculate_accuracy_metrics(30)
        metrics_7d = self.calculate_accuracy_metrics(7)
        trends = self.get_accuracy_trends()
        suggestions = self.generate_improvement_suggestions(metrics_30d)
        
        report = {
            'report_timestamp': datetime.now().isoformat(),
            'metrics_30_days': metrics_30d,
            'metrics_7_days': metrics_7d,
            'trends': trends,
            'improvement_suggestions': suggestions,
            'summary': {
                'current_accuracy_status': self._assess_accuracy_status(metrics_30d),
                'key_recommendations': suggestions[:3],  # Top 3 recommendations
                'performance_grade': self._calculate_performance_grade(metrics_30d)
            }
        }
        
        try:
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Accuracy report exported to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting accuracy report: {e}")
            return ""
    
    def _assess_accuracy_status(self, metrics: Dict) -> str:
        """Assess overall accuracy status."""
        confidence = metrics.get('session_metrics', {}).get('overall_avg_confidence', 0)
        
        if confidence >= 0.85:
            return "Excellent"
        elif confidence >= 0.75:
            return "Good" 
        elif confidence >= 0.65:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def _calculate_performance_grade(self, metrics: Dict) -> str:
        """Calculate performance grade A-F."""
        confidence = metrics.get('session_metrics', {}).get('overall_avg_confidence', 0)
        
        if confidence >= 0.9:
            return "A"
        elif confidence >= 0.8:
            return "B"
        elif confidence >= 0.7:
            return "C"
        elif confidence >= 0.6:
            return "D"
        else:
            return "F"

# Global accuracy monitor instance
accuracy_monitor = AccuracyMonitor()
