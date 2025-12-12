#!/usr/bin/env python3
"""
Simple Axiom Zero Demo
"""

import sys
import os

# Set encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("AXIOM ZERO - DEMO")
print("=" * 60)

# Test imports
print("\n[1/3] Importing core components...")
try:
    from axiom_zero import AxiomZero
    print("[OK] AxiomZero imported")
except Exception as e:
    print(f"[FAIL] Import error: {e}")
    sys.exit(1)

# Initialize
print("\n[2/3] Initializing Axiom Zero...")
try:
    axiom_zero = AxiomZero(use_mock_verifier=True)
except Exception as e:
    print(f"[FAIL] Initialization error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Run verification
print("\n[3/3] Running verification...")

test_code = """
def add(a: int, b: int) -> int:
    '''Add two integers'''
    return a + b
"""

print("\nTest code:")
print("-" * 60)
print(test_code)
print("-" * 60)

try:
    result = axiom_zero.verify_code(test_code)
    
    print("\n" + "=" * 60)
    print("RESULT")
    print("=" * 60)
    print(f"Verified: {result['verified']}")
    print(f"Message: {result['message']}")
    print(f"Translation method: {result.get('translation_method', 'N/A')}")
    print(f"Proof steps: {result['proof_steps']}")
    
    if result.get('lean_code'):
        print("\n" + "-" * 60)
        print("Generated Lean Code:")
        print("-" * 60)
        print(result['lean_code'])
    
    if result.get('proof'):
        print("\n" + "-" * 60)
        print("Generated Proof:")
        print("-" * 60)
        print(result['proof'])
    
    print("\n" + "=" * 60)
    if result['verified']:
        print("SUCCESS: Code verified!")
    else:
        print("FAILED: Verification unsuccessful")
    print("=" * 60)
    
except Exception as e:
    print(f"\n[FAIL] Verification error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
