#!/usr/bin/env python3
"""
Debug Upload Process
Test file upload and defect detection pipeline
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from docx import Document
import re

# Copy the exact defect detection from app.py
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

def extract_location(text):
    """Extract location information from text"""
    locations = ['kitchen', 'bathroom', 'bedroom', 'living room', 'basement', 'attic', 'garage', 'roof', 'foundation', 'exterior', 'interior', 'upstairs', 'downstairs', 'hallway', 'dining room', 'laundry room', 'utility room', 'closet', 'balcony', 'porch', 'deck', 'yard', 'driveway', 'walkway', 'entrance', 'exit', 'window', 'door', 'ceiling', 'floor', 'wall']
    
    text_lower = text.lower()
    for location in locations:
        if location in text_lower:
            return location
    return 'general'

def calculate_confidence(keyword, text, category):
    """Calculate confidence score for defect detection"""
    confidence = 0.5  # Base confidence
    
    # Increase confidence based on keyword specificity
    keyword_specificity = {
        'crack': 0.8, 'leak': 0.8, 'damage': 0.7, 'structural': 0.9,
        'electrical': 0.8, 'plumbing': 0.8, 'moisture': 0.7
    }
    confidence = keyword_specificity.get(keyword, 0.5)
    
    # Adjust based on context
    if any(sev_word in text for sev_word in SEVERITY_KEYWORDS['critical']):
        confidence += 0.2
    elif any(sev_word in text for sev_word in SEVERITY_KEYWORDS['high']):
        confidence += 0.15
    elif any(sev_word in text for sev_word in SEVERITY_KEYWORDS['medium']):
        confidence += 0.1
    
    # Ensure confidence is within bounds
    return min(max(confidence, 0.0), 1.0)

def detect_defects_simple(text):
    """Enhanced rule-based defect detection"""
    print(f"🔍 Starting defect detection on text length: {len(text)} characters")
    print(f"📝 Text preview: {text[:200]}...")
    
    defects = []
    
    # Split text into sentences and paragraphs for better analysis
    sentences = re.split(r'[.!?]+', text)
    paragraphs = text.split('\n')
    
    # Combine both sentence and paragraph analysis
    text_segments = sentences + paragraphs
    
    print(f"📊 Processing {len(text_segments)} text segments...")
    
    for i, segment in enumerate(text_segments):
        segment = segment.strip()
        if len(segment) < 5:  # Reduced minimum length for better detection
            continue
        
        segment_lower = segment.lower()
        
        # Check each category
        for category, keywords in DEFECT_CATEGORIES.items():
            for keyword in keywords:
                if keyword in segment_lower:
                    print(f"✅ Found match: '{keyword}' in category '{category}'")
                    print(f"   Segment: {segment[:100]}...")
                    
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
                        print(f"   ➕ Added defect: {defect['category']} - confidence: {defect['confidence']:.2f}")
                    break  # Only match first keyword per segment
    
    # Remove very low confidence detections
    original_count = len(defects)
    defects = [d for d in defects if d['confidence'] > 0.3]
    print(f"🔧 Filtered defects: {original_count} → {len(defects)} (removed low confidence)")
    
    # Sort by confidence and severity
    severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
    defects.sort(key=lambda x: (severity_order.get(x['severity'], 0), x['confidence']), reverse=True)
    
    print(f"🎯 Final result: {len(defects)} defects detected")
    return defects

def test_sample_text():
    """Test with sample building inspection text"""
    sample_text = """
    BUILDING INSPECTION REPORT
    
    Property Address: 123 Main Street
    Inspection Date: August 2025
    
    STRUCTURAL ISSUES:
    - Large crack visible in the foundation wall near the east corner
    - Water damage noted in the basement due to moisture seepage
    - Roof tiles are missing in several areas, causing potential leaks
    
    ELECTRICAL CONCERNS:
    - Outdated wiring in the kitchen poses safety hazards
    - Several electrical outlets not functioning properly
    
    PLUMBING PROBLEMS:
    - Blocked drain in the main bathroom
    - Water pressure issues throughout the house
    
    RECOMMENDATIONS:
    - Immediate attention required for structural cracks
    - Replace electrical wiring as a high priority
    - Address plumbing blockages promptly
    """
    
    print("🧪 TESTING SAMPLE TEXT")
    print("=" * 50)
    defects = detect_defects_simple(sample_text)
    
    print("\n📋 DETECTED DEFECTS:")
    for i, defect in enumerate(defects, 1):
        print(f"{i}. {defect['category'].upper()} - {defect['severity']}")
        print(f"   Description: {defect['description']}")
        print(f"   Confidence: {defect['confidence']:.2f}")
        print(f"   Location: {defect['location']}")
        print()

def test_uploaded_file():
    """Test by checking uploads folder for files"""
    uploads_dir = "uploads"
    if os.path.exists(uploads_dir):
        files = [f for f in os.listdir(uploads_dir) if f.endswith(('.docx', '.txt'))]
        if files:
            print(f"📁 Found {len(files)} files in uploads folder")
            for file in files:
                filepath = os.path.join(uploads_dir, file)
                print(f"\n🔍 Testing file: {file}")
                
                try:
                    if file.endswith('.docx'):
                        doc = Document(filepath)
                        text = []
                        for paragraph in doc.paragraphs:
                            if paragraph.text.strip():
                                text.append(paragraph.text)
                        content = '\n'.join(text)
                    else:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                    
                    print(f"📄 Extracted {len(content)} characters")
                    defects = detect_defects_simple(content)
                    print(f"✅ Result: {len(defects)} defects found")
                    
                except Exception as e:
                    print(f"❌ Error processing {file}: {e}")
        else:
            print("📂 No files found in uploads folder")
    else:
        print("📂 Uploads folder doesn't exist")

if __name__ == "__main__":
    print("🚀 DEFECT DETECTION DEBUG TOOL")
    print("=" * 50)
    
    # Test 1: Sample text
    test_sample_text()
    
    print("\n" + "=" * 50)
    
    # Test 2: Check uploaded files
    test_uploaded_file()
