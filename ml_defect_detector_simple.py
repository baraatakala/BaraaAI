"""
Simplified ML Defect Detector for Building Survey Analysis
This module provides basic AI-enhanced defect detection capabilities.
"""

import re
import json
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class HybridDefectDetector:
    """
    Hybrid defect detector combining rule-based and simple ML-inspired scoring
    for building survey analysis.
    """
    
    def __init__(self):
        """Initialize the detector with enhanced pattern matching."""
        self.defect_patterns = {
            'structural': {
                'keywords': [
                    'crack', 'fracture', 'settlement', 'subsidence', 'structural damage',
                    'foundation issues', 'load bearing', 'structural defect', 'collapse',
                    'beam damage', 'column damage', 'wall crack', 'ceiling crack',
                    'structural failure', 'building movement', 'foundation crack'
                ],
                'severity_indicators': {
                    'critical': ['collapse', 'structural failure', 'immediate danger', 'unsafe'],
                    'high': ['major crack', 'significant damage', 'load bearing', 'structural defect'],
                    'medium': ['minor crack', 'hairline crack', 'cosmetic crack'],
                    'low': ['surface crack', 'paint crack']
                }
            },
            'moisture': {
                'keywords': [
                    'water damage', 'leak', 'moisture', 'damp', 'mold', 'mould',
                    'water ingress', 'flooding', 'water stain', 'condensation',
                    'humidity', 'wet rot', 'dry rot', 'water penetration',
                    'roof leak', 'plumbing leak', 'basement flooding'
                ],
                'severity_indicators': {
                    'critical': ['flooding', 'major leak', 'structural water damage'],
                    'high': ['active leak', 'significant moisture', 'mold growth'],
                    'medium': ['minor leak', 'dampness', 'condensation'],
                    'low': ['minor moisture', 'slight dampness']
                }
            },
            'electrical': {
                'keywords': [
                    'electrical fault', 'wiring', 'electrical hazard', 'short circuit',
                    'electrical fire', 'power failure', 'electrical safety', 'exposed wire',
                    'faulty wiring', 'electrical shock', 'circuit breaker', 'fuse box',
                    'electrical installation', 'power outlet', 'electrical system'
                ],
                'severity_indicators': {
                    'critical': ['electrical fire', 'electrical shock', 'exposed wire', 'electrical hazard'],
                    'high': ['faulty wiring', 'electrical fault', 'safety concern'],
                    'medium': ['minor electrical issue', 'outlet problem'],
                    'low': ['cosmetic electrical']
                }
            },
            'plumbing': {
                'keywords': [
                    'plumbing', 'pipe', 'drainage', 'sewer', 'toilet', 'sink',
                    'water pressure', 'blocked drain', 'pipe leak', 'plumbing fault',
                    'water system', 'heating system', 'boiler', 'radiator'
                ],
                'severity_indicators': {
                    'critical': ['major pipe burst', 'sewer backup', 'no water'],
                    'high': ['pipe leak', 'blocked sewer', 'heating failure'],
                    'medium': ['low water pressure', 'minor leak'],
                    'low': ['dripping tap', 'minor drainage issue']
                }
            },
            'hvac': {
                'keywords': [
                    'heating', 'ventilation', 'air conditioning', 'hvac', 'boiler',
                    'radiator', 'air quality', 'ventilation system', 'heating system',
                    'cooling system', 'air flow', 'temperature control'
                ],
                'severity_indicators': {
                    'critical': ['no heating', 'carbon monoxide', 'gas leak'],
                    'high': ['heating failure', 'poor ventilation', 'system breakdown'],
                    'medium': ['inefficient system', 'minor issue'],
                    'low': ['maintenance needed']
                }
            },
            'safety': {
                'keywords': [
                    'fire safety', 'fire exit', 'smoke detector', 'fire alarm',
                    'emergency exit', 'safety hazard', 'dangerous', 'unsafe',
                    'fire risk', 'safety equipment', 'first aid', 'emergency'
                ],
                'severity_indicators': {
                    'critical': ['fire hazard', 'unsafe', 'immediate danger', 'emergency'],
                    'high': ['safety hazard', 'fire risk', 'safety concern'],
                    'medium': ['minor safety issue', 'safety equipment'],
                    'low': ['safety maintenance']
                }
            },
            'cosmetic': {
                'keywords': [
                    'paint', 'decoration', 'cosmetic', 'appearance', 'aesthetic',
                    'surface damage', 'wear and tear', 'scratches', 'scuffs',
                    'discoloration', 'fading', 'surface defect'
                ],
                'severity_indicators': {
                    'critical': [],
                    'high': [],
                    'medium': ['significant cosmetic damage'],
                    'low': ['paint wear', 'minor scratches', 'cosmetic issue']
                }
            }
        }
        
        self.location_patterns = [
            r'in the ([^,.]{1,30})',
            r'at the ([^,.]{1,30})', 
            r'on the ([^,.]{1,30})',
            r'near the ([^,.]{1,30})',
            r'around the ([^,.]{1,30})',
            r'within the ([^,.]{1,30})',
            r'throughout the ([^,.]{1,30})',
            r'inside the ([^,.]{1,30})',
            r'outside the ([^,.]{1,30})',
            r'above the ([^,.]{1,30})',
            r'below the ([^,.]{1,30})'
        ]
        
        logger.info("HybridDefectDetector initialized successfully")
    
    def detect_defects(self, text: str) -> List[Dict[str, Any]]:
        """
        Enhanced defect detection using hybrid approach.
        
        Args:
            text: Input text from building survey report
            
        Returns:
            List of detected defects with metadata
        """
        if not text or len(text.strip()) < 10:
            logger.warning("Text too short for meaningful analysis")
            return []
        
        logger.info(f"Analyzing text of length: {len(text)}")
        
        # Preprocess text
        text = self._preprocess_text(text)
        
        # Split into analysis segments
        segments = self._segment_text(text)
        
        defects = []
        
        for segment in segments:
            segment_defects = self._analyze_segment(segment)
            defects.extend(segment_defects)
        
        # Post-process and deduplicate
        defects = self._deduplicate_defects(defects)
        defects = self._rank_defects(defects)
        
        logger.info(f"Detected {len(defects)} defects")
        return defects
    
    def _preprocess_text(self, text: str) -> str:
        """Clean and normalize text for analysis."""
        # Convert to lowercase for consistent matching
        text = text.lower()
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove excessive punctuation but keep sentence structure
        text = re.sub(r'[^\w\s.,;:!?()-]', ' ', text)
        
        return text.strip()
    
    def _segment_text(self, text: str) -> List[str]:
        """Split text into meaningful analysis segments."""
        # Split by sentences and paragraphs
        sentences = re.split(r'[.!?]+', text)
        paragraphs = text.split('\n')
        
        # Combine and filter segments
        segments = []
        
        for segment in sentences + paragraphs:
            segment = segment.strip()
            if 10 <= len(segment) <= 500:  # Reasonable segment length
                segments.append(segment)
        
        return segments
    
    def _analyze_segment(self, segment: str) -> List[Dict[str, Any]]:
        """Analyze a single text segment for defects."""
        defects = []
        
        for category, data in self.defect_patterns.items():
            for keyword in data['keywords']:
                if keyword in segment:
                    defect = self._create_defect(segment, category, keyword, data)
                    if defect:
                        defects.append(defect)
                    break  # Only match first keyword per category per segment
        
        return defects
    
    def _create_defect(self, segment: str, category: str, keyword: str, pattern_data: Dict) -> Dict[str, Any]:
        """Create a defect object from matched segment."""
        # Determine severity
        severity = self._determine_severity(segment, pattern_data['severity_indicators'])
        
        # Extract location
        location = self._extract_location(segment)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(segment, category, keyword)
        
        # Skip very low confidence detections
        if confidence < 0.4:
            return None
        
        return {
            'category': category,
            'severity': severity,
            'description': self._clean_description(segment),
            'location': location,
            'confidence': round(confidence, 3),
            'keyword_matched': keyword,
            'detection_method': 'hybrid_ml'
        }
    
    def _determine_severity(self, segment: str, severity_indicators: Dict) -> str:
        """Determine severity level based on indicators."""
        for severity in ['critical', 'high', 'medium', 'low']:
            indicators = severity_indicators.get(severity, [])
            if any(indicator in segment for indicator in indicators):
                return severity
        return 'medium'  # Default severity
    
    def _extract_location(self, segment: str) -> str:
        """Extract location information from segment."""
        for pattern in self.location_patterns:
            matches = re.findall(pattern, segment)
            if matches:
                return matches[0].strip()[:30]
        return 'unspecified location'
    
    def _calculate_confidence(self, segment: str, category: str, keyword: str) -> float:
        """Calculate confidence score using multiple factors."""
        base_confidence = 0.6
        
        # Keyword specificity boost
        if len(keyword.split()) > 1:  # Multi-word keywords are more specific
            base_confidence += 0.1
        
        # Category context boost
        category_words = self.defect_patterns[category]['keywords']
        context_matches = sum(1 for word in category_words if word in segment)
        if context_matches > 1:
            base_confidence += min(0.2, context_matches * 0.05)
        
        # Technical language indicators
        technical_terms = [
            'inspection', 'assessment', 'evaluation', 'condition', 'defect',
            'issue', 'problem', 'fault', 'damage', 'repair', 'maintenance'
        ]
        if any(term in segment for term in technical_terms):
            base_confidence += 0.1
        
        # Severity indicators boost confidence
        if any(word in segment for word in ['critical', 'major', 'significant', 'serious']):
            base_confidence += 0.1
        elif any(word in segment for word in ['minor', 'slight', 'cosmetic']):
            base_confidence += 0.05
        
        # Length and structure bonus for detailed descriptions
        if 50 <= len(segment) <= 200:
            base_confidence += 0.05
        
        return min(0.95, base_confidence)  # Cap at 95%
    
    def _clean_description(self, segment: str) -> str:
        """Clean and format description text."""
        # Capitalize first letter
        description = segment.strip()
        if description:
            description = description[0].upper() + description[1:]
        
        # Limit length
        if len(description) > 150:
            description = description[:147] + '...'
        
        return description
    
    def _deduplicate_defects(self, defects: List[Dict]) -> List[Dict]:
        """Remove duplicate defects based on similarity."""
        unique_defects = []
        
        for defect in defects:
            is_duplicate = False
            for existing in unique_defects:
                if (existing['category'] == defect['category'] and
                    existing['location'] == defect['location'] and
                    self._similarity_score(existing['description'], defect['description']) > 0.8):
                    is_duplicate = True
                    # Keep the one with higher confidence
                    if defect['confidence'] > existing['confidence']:
                        unique_defects.remove(existing)
                        unique_defects.append(defect)
                    break
            
            if not is_duplicate:
                unique_defects.append(defect)
        
        return unique_defects
    
    def _similarity_score(self, text1: str, text2: str) -> float:
        """Calculate simple similarity score between two texts."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _rank_defects(self, defects: List[Dict]) -> List[Dict]:
        """Rank defects by severity and confidence."""
        severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        
        return sorted(defects, 
                     key=lambda x: (severity_order.get(x['severity'], 0), x['confidence']), 
                     reverse=True)
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the ML model."""
        return {
            'name': 'Hybrid Defect Detector',
            'version': '1.0.0',
            'type': 'rule-based with ML-inspired scoring',
            'categories': list(self.defect_patterns.keys()),
            'features': [
                'Multi-pattern keyword matching',
                'Context-aware severity detection',
                'Location extraction',
                'Confidence scoring',
                'Duplicate detection',
                'Smart ranking'
            ]
        }

# Backward compatibility
class SimpleDefectDetector(HybridDefectDetector):
    """Alias for backward compatibility."""
    pass
