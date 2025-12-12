#!/usr/bin/env python3
"""
Simple demo to test AxiomZero initialization
"""

print("Simple Axiom Zero Demo")

try:
    print("Step 1: Importing AxiomZero")
    from axiom_zero.axiom_zero import AxiomZero
    print("Step 1: SUCCESS")
    
    print("Step 2: Creating AxiomZero instance with mock verifier")
    axiom_zero = AxiomZero(use_mock_verifier=True)
    print("Step 2: SUCCESS")
    
    print("Simple demo completed!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("Simple demo finished.")