"""
Detection Integration Script
Integrates enhanced ML detector with the main Flask application.
"""

import sys
import os
import logging
from typing import Dict, List, Any, Optional

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from ml_defect_detector_enhanced import EnhancedDefectDetector
    from detection_config import detection_config
    from accuracy_monitor import accuracy_monitor
    ENHANCED_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Enhanced detector not available: {e}")
    ENHANCED_AVAILABLE = False

try:
    from ml_defect_detector_simple import HybridDefectDetector
    SIMPLE_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Simple detector not available: {e}")
    SIMPLE_AVAILABLE = False

logger = logging.getLogger(__name__)

class IntegratedDetector:
    """
    Integrated detection system that combines enhanced and simple detectors
    with accuracy monitoring and configuration management.
    """
    
    def __init__(self):
        self.enhanced_detector = None
        self.simple_detector = None
        self.config = detection_config
        self.monitor = accuracy_monitor
        
        # Initialize available detectors
        self._initialize_detectors()
        
    def _initialize_detectors(self):
        """Initialize available detection systems."""
        try:
            if ENHANCED_AVAILABLE and self.config.get('use_enhanced_detector', True):
                self.enhanced_detector = EnhancedDefectDetector()
                logger.info("Enhanced ML detector initialized")
            
            if SIMPLE_AVAILABLE:
                self.simple_detector = HybridDefectDetector()
                logger.info("Simple detector initialized as fallback")
                
        except Exception as e:
            logger.error(f"Error initializing detectors: {e}")
    
    def detect_defects(self, text: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Detect defects using the best available detector with accuracy monitoring.
        
        Args:
            text: Input text from building survey report
            context: Additional context information
            
        Returns:
            List of detected defects with enhanced metadata
        """
        import time
        start_time = time.time()
        
        # Validate input
        if not text or len(text.strip()) < self.config.get('min_text_length', 50):
            logger.warning("Input text too short for analysis")
            return []
        
        # Choose detector
        detector_used = None
        results = []
        
        try:
            # Try enhanced detector first
            if self.enhanced_detector and self.config.get('use_enhanced_detector', True):
                results = self.enhanced_detector.detect_defects(text, context)
                detector_used = "enhanced"
                logger.info(f"Enhanced detector found {len(results)} defects")
                
            # Fallback to simple detector if needed
            elif self.simple_detector and (not results or self.config.get('fallback_to_simple', True)):
                if not results:
                    logger.info("Using simple detector (enhanced not available or failed)")
                else:
                    logger.info("Using simple detector as fallback")
                    
                results = self.simple_detector.detect_defects(text)
                detector_used = "simple"
                
                # Convert simple detector results to enhanced format
                results = self._convert_simple_results(results)
                
        except Exception as e:
            logger.error(f"Detection error: {e}")
            # Try fallback if primary failed
            if self.simple_detector and detector_used != "simple":
                try:
                    results = self.simple_detector.detect_defects(text)
                    results = self._convert_simple_results(results)
                    detector_used = "simple_fallback"
                    logger.info("Successfully used fallback detector")
                except Exception as fallback_error:
                    logger.error(f"Fallback detector also failed: {fallback_error}")
                    return []
        
        # Post-process results
        if results:
            results = self._post_process_results(results, text, context)
        
        # Record session for accuracy monitoring
        processing_time = time.time() - start_time
        if self.config.get('track_statistics', True):
            try:
                session_id = self.monitor.record_detection_session(
                    results, processing_time, detector_used or "unknown", 
                    len(text), context
                )
                
                # Add session info to results
                for result in results:
                    result['session_id'] = session_id
                    result['processing_time'] = processing_time
                    
            except Exception as e:
                logger.error(f"Error recording session: {e}")
        
        logger.info(f"Detection completed: {len(results)} defects in {processing_time:.3f}s using {detector_used}")
        return results
    
    def _convert_simple_results(self, simple_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Convert simple detector results to enhanced format."""
        converted = []
        
        for result in simple_results:
            enhanced_result = {
                'category': result.get('category', 'unknown'),
                'severity': result.get('severity', 'medium'),
                'description': result.get('description', ''),
                'location': result.get('location', 'location not specified'),
                'confidence': result.get('confidence', 0.5),
                'keyword_matched': result.get('keyword_matched', ''),
                'is_primary_match': False,  # Simple detector doesn't distinguish
                'severity_confidence': 0.5,  # Default for simple detector
                'context_analysis': {},     # Simple detector doesn't provide
                'detection_method': result.get('detection_method', 'simple'),
                'timestamp': result.get('timestamp', ''),
                'detection_rank': len(converted) + 1,
                'relative_confidence': 1.0  # Will be recalculated
            }
            
            converted.append(enhanced_result)
        
        # Recalculate relative confidence
        if converted:
            max_conf = max(r['confidence'] for r in converted)
            for result in converted:
                result['relative_confidence'] = result['confidence'] / max_conf if max_conf > 0 else 0
        
        return converted
    
    def _post_process_results(self, results: List[Dict[str, Any]], 
                             text: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Post-process detection results for quality and consistency."""
        
        # Apply confidence threshold
        min_confidence = self.config.get('min_confidence_threshold', 0.6)
        filtered_results = [r for r in results if r.get('confidence', 0) >= min_confidence]
        
        if len(filtered_results) != len(results):
            logger.info(f"Filtered {len(results) - len(filtered_results)} low-confidence detections")
        
        # Apply quality filters if enabled
        if self.config.get('enable_quality_filters', True):
            filtered_results = self._apply_quality_filters(filtered_results)
        
        # Limit number of results
        max_results = self.config.get('max_defects_per_analysis', 20)
        if len(filtered_results) > max_results:
            # Keep highest confidence/severity results
            filtered_results = sorted(
                filtered_results, 
                key=lambda x: (x.get('confidence', 0), self._get_severity_weight(x.get('severity', 'medium'))),
                reverse=True
            )[:max_results]
            logger.info(f"Limited results to top {max_results} detections")
        
        # Sort results by priority if configured
        if self.config.get('sort_by_priority', True):
            filtered_results = self._sort_by_priority(filtered_results)
        
        # Add UI enhancement metadata
        for i, result in enumerate(filtered_results):
            result['display_rank'] = i + 1
            result['ui_color'] = self._get_ui_color(result.get('category', 'unknown'))
            result['severity_icon'] = self._get_severity_icon(result.get('severity', 'medium'))
            result['confidence_percentage'] = round(result.get('confidence', 0) * 100, 1)
        
        return filtered_results
    
    def _apply_quality_filters(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply quality filters to results."""
        quality_filters = self.config.get('quality_filters', {})
        filtered = []
        
        for result in results:
            # Check word count
            description = result.get('description', '')
            word_count = len(description.split())
            
            min_words = quality_filters.get('min_word_count', 5)
            max_words = quality_filters.get('max_word_count', 100)
            
            if not (min_words <= word_count <= max_words):
                continue
            
            # Check if severity is required
            if quality_filters.get('require_severity', True):
                if not result.get('severity'):
                    continue
            
            # Check for incomplete sentences
            if quality_filters.get('filter_incomplete_sentences', True):
                if not description.strip().endswith(('.', '!', '?')):
                    continue
            
            # Check for repetitive text
            if quality_filters.get('filter_repetitive_text', True):
                words = description.lower().split()
                if len(set(words)) < len(words) * 0.7:  # Too much repetition
                    continue
            
            filtered.append(result)
        
        return filtered
    
    def _sort_by_priority(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort results by priority (severity, confidence, category priority)."""
        category_priorities = self.config.get('category_priorities', {})
        
        def priority_key(result):
            severity_weight = self._get_severity_weight(result.get('severity', 'medium'))
            confidence = result.get('confidence', 0)
            category_priority = category_priorities.get(result.get('category', 'unknown'), 0.5)
            
            # Combine factors (higher = higher priority)
            return (severity_weight, confidence, category_priority)
        
        return sorted(results, key=priority_key, reverse=True)
    
    def _get_severity_weight(self, severity: str) -> float:
        """Get numerical weight for severity level."""
        weights = {'critical': 5.0, 'high': 4.0, 'medium': 2.0, 'low': 1.0}
        return weights.get(severity.lower(), 2.0)
    
    def _get_ui_color(self, category: str) -> str:
        """Get UI color for category."""
        colors = {
            'structural': '#dc3545',    # Red
            'electrical': '#fd7e14',    # Orange
            'safety': '#dc3545',        # Red
            'moisture': '#0dcaf0',      # Cyan
            'hvac': '#6f42c1',         # Purple
            'plumbing': '#0d6efd',     # Blue
            'cosmetic': '#6c757d'       # Gray
        }
        return colors.get(category.lower(), '#6c757d')
    
    def _get_severity_icon(self, severity: str) -> str:
        """Get FontAwesome icon for severity."""
        icons = {
            'critical': 'fas fa-exclamation-triangle text-danger',
            'high': 'fas fa-exclamation-circle text-warning',
            'medium': 'fas fa-info-circle text-info',
            'low': 'fas fa-check-circle text-success'
        }
        return icons.get(severity.lower(), 'fas fa-info-circle text-info')
    
    def get_detector_info(self) -> Dict[str, Any]:
        """Get information about available detectors and configuration."""
        return {
            'enhanced_detector_available': self.enhanced_detector is not None,
            'simple_detector_available': self.simple_detector is not None,
            'current_config': self.config.get_accuracy_settings(),
            'performance_profile': self.config.get_performance_profile(),
            'accuracy_status': self._get_accuracy_status()
        }
    
    def _get_accuracy_status(self) -> Dict[str, Any]:
        """Get current accuracy status."""
        try:
            metrics = self.monitor.calculate_accuracy_metrics(7)  # Last 7 days
            return {
                'recent_sessions': metrics.get('session_metrics', {}).get('total_sessions', 0),
                'avg_confidence': metrics.get('session_metrics', {}).get('overall_avg_confidence', 0),
                'performance_grade': self.monitor._calculate_performance_grade(metrics)
            }
        except Exception as e:
            logger.error(f"Error getting accuracy status: {e}")
            return {'status': 'unknown'}
    
    def optimize_configuration(self, optimization_type: str = 'accuracy'):
        """Optimize detector configuration."""
        if optimization_type == 'accuracy':
            self.config.optimize_for_accuracy()
            logger.info("Configuration optimized for accuracy")
        elif optimization_type == 'speed':
            self.config.optimize_for_speed()
            logger.info("Configuration optimized for speed")
    
    def record_user_feedback(self, detection_results: List[Dict[str, Any]], 
                           feedback: List[Dict[str, Any]]):
        """Record user feedback for accuracy improvement."""
        try:
            for i, result in enumerate(detection_results):
                if i < len(feedback):
                    feedback_item = feedback[i]
                    session_id = result.get('session_id')
                    detection_id = result.get('id')  # Assumes results have database IDs
                    
                    if detection_id:
                        self.monitor.record_user_feedback(
                            detection_id,
                            feedback_item.get('comment', ''),
                            feedback_item.get('is_correct', True)
                        )
                        
            logger.info(f"Recorded feedback for {len(feedback)} detections")
            
        except Exception as e:
            logger.error(f"Error recording user feedback: {e}")

# Global integrated detector instance
integrated_detector = IntegratedDetector()

def detect_building_defects(text: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    Main function for detecting building defects with enhanced accuracy.
    
    Args:
        text: Building survey text
        context: Optional context information
        
    Returns:
        List of detected defects with enhanced metadata
    """
    return integrated_detector.detect_defects(text, context)

def get_detection_info() -> Dict[str, Any]:
    """Get information about the detection system."""
    return integrated_detector.get_detector_info()

def optimize_for_accuracy():
    """Optimize detection system for maximum accuracy."""
    integrated_detector.optimize_configuration('accuracy')

def optimize_for_speed():
    """Optimize detection system for maximum speed."""
    integrated_detector.optimize_configuration('speed')

def get_accuracy_report(days_back: int = 30) -> Dict[str, Any]:
    """Get accuracy report for specified time period."""
    return accuracy_monitor.calculate_accuracy_metrics(days_back)

def export_accuracy_report(output_path: str = None) -> str:
    """Export comprehensive accuracy report."""
    return accuracy_monitor.export_accuracy_report(output_path)
