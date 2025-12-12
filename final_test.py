#!/usr/bin/env python3
"""
Final test to check if we can run Axiom Zero with mock verifier
"""

print("Final Axiom Zero Test")
print("=" * 40)

try:
    print("Step 1: Testing basic imports...")
    import sys
    print(f"✓ Python version: {sys.version}")
    
    import torch
    print("✓ PyTorch imported")
    
    import numpy as np
    print("✓ NumPy imported")
    
    print("\nStep 2: Testing Axiom Zero imports...")
    from axiom_zero import AxiomZero
    print("✓ AxiomZero imported successfully")
    
    print("\nStep 3: Testing Axiom Zero initialization...")
    # Use mock verifier to avoid LeanDojo dependency
    axiom_zero = AxiomZero(use_mock_verifier=True)
    print("✓ AxiomZero initialized with mock verifier")
    
    print("\nStep 4: Testing simple verification...")
    python_code = """
def add(a: int, b: int) -> int:
    return a + b
"""
    
    # This might take a moment to run
    print("Attempting to verify simple function...")
    result = axiom_zero.verify_code(python_code)
    print("✓ Verification completed")
    
    print("\n" + "=" * 40)
    print("RESULTS:")
    print(f"Verified: {result['verified']}")
    print(f"Message: {result['message']}")
    print("=" * 40)
    
    print("\n🎉 Axiom Zero is working with mock verifier!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\nFinal test completed.")