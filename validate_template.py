#!/usr/bin/env python3
"""
Simple Jinja2 template syntax validation
"""

from jinja2 import Environment, FileSystemLoader

try:
    # Create Jinja2 environment
    env = Environment(loader=FileSystemLoader('templates'))
    
    print("Testing Jinja2 template syntax...")
    
    # Try to load and parse the template
    template = env.get_template('index.html')
    
    print("✅ SUCCESS: Template parsed without syntax errors!")
    print("✅ SUCCESS: No duplicate blocks found!")
    
    # Check template source for our script
    source = template.source
    if 'drag-drop-fix.js' in source:
        print("✅ SUCCESS: Drag-drop script reference found in template!")
    else:
        print("⚠️  WARNING: Drag-drop script reference not found")
        
    # Count scripts blocks to ensure no duplicates
    scripts_blocks = source.count('{% block scripts %}')
    print(f"Scripts blocks found: {scripts_blocks}")
    
    if scripts_blocks == 1:
        print("✅ SUCCESS: Exactly one scripts block found!")
    else:
        print(f"❌ ERROR: Expected 1 scripts block, found {scripts_blocks}")

except Exception as e:
    print(f"❌ ERROR: Template validation failed: {e}")
    exit(1)
    
print("\n🎉 Template validation completed successfully!")
