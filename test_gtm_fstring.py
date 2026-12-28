#!/usr/bin/env python3
"""Test GTM script in f-string context."""

import sys
sys.path.insert(0, 'scripts')

from update_youtube import render_gtm_script

try:
    # Simulate what happens in render_index_html
    gtm_output = render_gtm_script()
    print("GTM Script generated successfully")
    print("Output length:", len(gtm_output))
    print("Output preview:", gtm_output[:100])
    
    # Now test if we can embed it in an f-string like the code does
    test_html = f"""<!doctype html>
<html>
<head>
<title>Test</title>
  {gtm_output}
</head>
</html>"""
    
    print("\nF-string with GTM successful")
    if "GTM-MR6L7NXT" in test_html:
        print("SUCCESS: GTM ID found in final output")
    else:
        print("ERROR: GTM ID not in final output")
        
    # Check the exact output
    print("\nFull test HTML:")
    print(test_html)
    
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
