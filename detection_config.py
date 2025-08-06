"""
Enhanced Detection Configuration
This file contains configuration options to improve defect detection accuracy.
"""

import os
from typing import Dict, Any

class DetectionConfig:
    """Configuration class for enhanced defect detection."""
    
    def __init__(self):
        self.config = self._load_default_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration with accuracy improvements."""
        return {
            # Model Selection
            'use_enhanced_detector': True,  # Enable enhanced ML detector
            'fallback_to_simple': True,    # Fallback if enhanced fails
            
            # Confidence Thresholds
            'min_confidence_threshold': 0.6,      # Increased from 0.4 for higher accuracy
            'high_confidence_threshold': 0.85,    # Mark high-confidence detections
            'critical_severity_boost': 0.15,      # Boost confidence for critical issues
            
            # Detection Parameters
            'max_defects_per_analysis': 20,       # Prevent over-detection
            'min_text_length': 50,               # Minimum text length for analysis
            'sentence_min_length': 20,            # Minimum sentence length
            
            # Context Analysis
            'enable_context_analysis': True,      # Use contextual information
            'location_extraction': True,          # Extract location information
            'severity_calibration': True,         # Calibrate severity scoring
            
            # Advanced Features
            'cross_validation': True,             # Cross-validate detections
            'duplicate_removal': True,            # Remove duplicate detections
            'confidence_calibration': True,       # Enable confidence calibration
            
            # Performance Settings
            'enable_caching': True,               # Cache frequently analyzed patterns
            'parallel_processing': False,         # Parallel processing (if implemented)
            'max_processing_time': 30.0,         # Max processing time in seconds
            
            # Accuracy Monitoring
            'track_statistics': True,             # Track detection statistics
            'confidence_history_size': 200,       # Number of analyses to track
            'enable_feedback_learning': True,     # Learn from user feedback
            
            # Category-Specific Settings
            'category_priorities': {
                'safety': 1.0,          # Highest priority
                'structural': 0.95,     # Very high priority
                'electrical': 0.9,      # High priority
                'moisture': 0.85,       # High priority
                'hvac': 0.7,           # Medium priority
                'plumbing': 0.7,       # Medium priority
                'cosmetic': 0.5        # Lower priority
            },
            
            # Quality Filters
            'enable_quality_filters': True,
            'quality_filters': {
                'min_word_count': 5,              # Minimum words per detection
                'max_word_count': 100,            # Maximum words per detection
                'require_location': False,         # Don't require location (optional)
                'require_severity': True,         # Require severity determination
                'filter_incomplete_sentences': True,
                'filter_repetitive_text': True
            },
            
            # Learning and Adaptation
            'adaptive_thresholds': True,          # Adapt thresholds based on feedback
            'pattern_learning': True,             # Learn new patterns over time
            'user_feedback_weight': 0.3,         # Weight for user feedback in learning
            
            # Output Formatting
            'include_metadata': True,             # Include detection metadata
            'sort_by_priority': True,            # Sort results by priority
            'group_by_category': False,          # Don't group by category
            'include_confidence_scores': True,    # Show confidence scores
            
            # Database Integration
            'save_detection_results': True,       # Save results to database
            'track_accuracy_metrics': True,      # Track accuracy over time
            'enable_analytics': True,            # Enable analytics features
            
            # API Settings
            'api_timeout': 30,                   # API timeout in seconds
            'rate_limiting': True,               # Enable rate limiting
            'max_requests_per_minute': 60,      # Rate limit
            
            # Debugging and Logging
            'debug_mode': False,                 # Disable debug mode in production
            'detailed_logging': True,           # Enable detailed logging
            'log_confidence_scores': True,      # Log confidence scores
            'log_processing_time': True,        # Log processing time
            
            # UI Enhancement Settings
            'show_confidence_bars': True,        # Show confidence as progress bars
            'highlight_high_severity': True,     # Highlight critical/high severity
            'color_code_categories': True,       # Color code different categories
            'show_detection_source': True,       # Show which detector found each defect
            
            # Export Features
            'enable_detailed_export': True,      # Include all metadata in exports
            'export_confidence_data': True,      # Include confidence data
            'export_processing_stats': True,     # Include processing statistics
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        self.config[key] = value
    
    def update_from_env(self) -> None:
        """Update configuration from environment variables."""
        env_mappings = {
            'DETECTION_USE_ENHANCED': ('use_enhanced_detector', bool),
            'DETECTION_MIN_CONFIDENCE': ('min_confidence_threshold', float),
            'DETECTION_ENABLE_CONTEXT': ('enable_context_analysis', bool),
            'DETECTION_DEBUG_MODE': ('debug_mode', bool),
        }
        
        for env_var, (config_key, type_func) in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                try:
                    if type_func == bool:
                        self.config[config_key] = env_value.lower() in ('true', '1', 'yes', 'on')
                    else:
                        self.config[config_key] = type_func(env_value)
                except (ValueError, TypeError):
                    pass  # Keep default value if conversion fails
    
    def get_accuracy_settings(self) -> Dict[str, Any]:
        """Get settings specifically related to accuracy."""
        accuracy_keys = [
            'use_enhanced_detector', 'min_confidence_threshold', 
            'high_confidence_threshold', 'enable_context_analysis',
            'cross_validation', 'duplicate_removal', 'confidence_calibration',
            'category_priorities', 'quality_filters', 'adaptive_thresholds'
        ]
        
        return {key: self.config.get(key) for key in accuracy_keys if key in self.config}
    
    def optimize_for_accuracy(self) -> None:
        """Optimize configuration for highest accuracy."""
        accuracy_optimizations = {
            'min_confidence_threshold': 0.7,      # Higher threshold
            'enable_context_analysis': True,       # Enable context
            'cross_validation': True,              # Enable cross-validation
            'duplicate_removal': True,             # Remove duplicates
            'confidence_calibration': True,        # Calibrate confidence
            'enable_quality_filters': True,        # Enable quality filters
            'adaptive_thresholds': True,           # Adapt thresholds
            'pattern_learning': True,              # Enable learning
            'filter_incomplete_sentences': True,   # Filter incomplete
            'filter_repetitive_text': True,       # Filter repetitive
            'require_severity': True,             # Require severity
        }
        
        self.config.update(accuracy_optimizations)
    
    def optimize_for_speed(self) -> None:
        """Optimize configuration for fastest processing."""
        speed_optimizations = {
            'min_confidence_threshold': 0.5,      # Lower threshold for speed
            'enable_context_analysis': False,      # Disable context analysis
            'cross_validation': False,             # Disable cross-validation
            'confidence_calibration': False,       # Disable calibration
            'enable_quality_filters': False,       # Disable quality filters
            'adaptive_thresholds': False,          # Disable adaptation
            'pattern_learning': False,             # Disable learning
            'detailed_logging': False,            # Reduce logging
        }
        
        self.config.update(speed_optimizations)
    
    def get_performance_profile(self) -> str:
        """Get current performance profile."""
        if self.config.get('enable_context_analysis') and self.config.get('cross_validation'):
            return "High Accuracy"
        elif not self.config.get('enable_context_analysis') and not self.config.get('cross_validation'):
            return "High Speed"
        else:
            return "Balanced"

# Global configuration instance
detection_config = DetectionConfig()

# Load environment variables
detection_config.update_from_env()

# Optimize for accuracy by default
detection_config.optimize_for_accuracy()
