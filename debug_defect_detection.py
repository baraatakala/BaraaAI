#!/usr/bin/env python3
"""
Debug script to test defect detection with a sample building inspection report
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_defect_detection():
    print("🔍 Testing Defect Detection")
    print("=" * 50)
    
    # Import the detection modules
    try:
        from ml_defect_detector_simple import HybridDefectDetector
        print("✅ Successfully imported HybridDefectDetector")
        
        # Initialize the detector
        detector = HybridDefectDetector()
        print("✅ Successfully initialized detector")
        
    except Exception as e:
        print(f"❌ Error importing detector: {e}")
        return
    
    # Test with sample building inspection text
    sample_texts = [
        # Test 1: Simple defects
        "There are cracks in the wall near the kitchen. Water damage is visible in the basement. The electrical wiring appears to be faulty.",
        
        # Test 2: More detailed inspection report
        """Building Inspection Report
        
        Property Address: 123 Main Street
        Inspection Date: August 5, 2025
        
        FINDINGS:
        
        1. Structural Issues:
        - Major crack observed in the foundation wall extending approximately 2 feet
        - Load-bearing beam shows signs of stress and minor sagging
        
        2. Moisture Problems:
        - Water stains visible on ceiling in bedroom
        - Basement shows evidence of water intrusion during heavy rains
        - Dampness detected around bathroom tiles
        
        3. Electrical Concerns:
        - Exposed wiring found in utility room poses safety hazard
        - Several outlets lack proper grounding
        - Main electrical panel is outdated and should be upgraded
        
        4. HVAC System:
        - Heating system requires maintenance
        - Air ducts show dust accumulation
        - Thermostat not functioning correctly
        
        5. Plumbing Issues:
        - Minor leak detected under kitchen sink
        - Water pressure is low in upstairs bathroom
        - Hot water heater shows signs of corrosion
        
        Overall Assessment: The property requires attention to several maintenance items, with electrical safety being the highest priority.
        """,
        
        # Test 3: No defects text
        "The building is in excellent condition. All systems are functioning properly. No maintenance issues were identified during the inspection."
    ]
    
    for i, text in enumerate(sample_texts, 1):
        print(f"\n🧪 TEST {i}: Analyzing sample text")
        print(f"Text length: {len(text)} characters")
        print(f"Preview: {text[:100]}...")
        
        try:
            # Test the detection
            defects = detector.detect_defects(text)
            
            print(f"✅ Detection completed!")
            print(f"📊 Results: {len(defects)} defects found")
            
            if defects:
                print("\n📋 Detected Defects:")
                for j, defect in enumerate(defects, 1):
                    print(f"  {j}. {defect.get('category', 'Unknown').upper()}: {defect.get('description', 'No description')}")
                    print(f"     Severity: {defect.get('severity', 'Unknown')}")
                    print(f"     Confidence: {defect.get('confidence', 0):.1%}")
                    print(f"     Location: {defect.get('location', 'Not specified')}")
                    print()
            else:
                print("⚠️ No defects detected!")
                
        except Exception as e:
            print(f"❌ Error during detection: {e}")
            import traceback
            traceback.print_exc()
    
    # Test the pattern matching specifically
    print(f"\n🔍 Testing Pattern Categories:")
    patterns = detector.defect_patterns
    for category, data in patterns.items():
        keywords = data['keywords'][:5]  # Show first 5 keywords
        print(f"  {category.upper()}: {', '.join(keywords)}...")
    
    print(f"\n📊 Total categories: {len(patterns)}")
    total_keywords = sum(len(data['keywords']) for data in patterns.values())
    print(f"📊 Total keywords: {total_keywords}")

def test_simple_detection():
    """Test the simple rule-based detection as fallback"""
    print(f"\n🔧 Testing Simple Rule-Based Detection")
    print("-" * 50)
    
    try:
        # Import the simple detection function
        from app import detect_defects_simple
        
        test_text = "There are major cracks in the wall and water damage in the basement. Electrical wiring is faulty."
        
        defects = detect_defects_simple(test_text)
        print(f"✅ Simple detection: {len(defects)} defects found")
        
        for defect in defects:
            print(f"  - {defect}")
            
    except Exception as e:
        print(f"❌ Error in simple detection: {e}")

if __name__ == "__main__":
    os.chdir("c:/Users/isc/VS_Code/defect_detector_web_2025")
    test_defect_detection()
    test_simple_detection()
    
    print(f"\n🎯 TROUBLESHOOTING SUGGESTIONS:")
    print("1. Check if your DOCX file contains actual building defect keywords")
    print("2. Try uploading a TXT file with clear defect descriptions")
    print("3. Check browser console for JavaScript errors")
    print("4. Verify the file upload process completed successfully")
    print("\n🚀 If this debug shows defects but your upload doesn't, the issue is likely in the text extraction from DOCX.")
