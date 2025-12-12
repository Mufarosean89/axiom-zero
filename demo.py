#!/usr/bin/env python3
"""
Demo script for Axiom Zero - Following the Python API example from README
"""

print("Axiom Zero Demo Starting...")

try:
    print("Importing AxiomZero...")
    from axiom_zero import AxiomZero
    print("✓ AxiomZero imported successfully")
    
    print("Initializing AxiomZero with mock verifier...")
    axiom_zero = AxiomZero(use_mock_verifier=True)
    print("✓ AxiomZero initialized")
    
    # Simple Python code to verify
    python_code = """
def add(a: int, b: int) -> int:
    return a + b
"""
    
    print("Verifying Python code...")
    result = axiom_zero.verify_code(python_code)
    
    print("\n" + "="*50)
    print("VERIFICATION RESULT")
    print("="*50)
    print(f"Verified: {result['verified']}")
    print(f"Message: {result['message']}")
    print(f"Translation method: {result['translation_method']}")
    print(f"Proof steps: {result['proof_steps']}")
    
    if result['lean_code']:
        print("\nGenerated Lean Code:")
        print("-"*30)
        print(result['lean_code'])
    
    if result['proof']:
        print("\nGenerated Proof:")
        print("-"*20)
        print(result['proof'])
    
    print("\nDemo completed successfully!")
    
except Exception as e:
    print(f"Error running demo: {e}")
    import traceback
    traceback.print_exc()

print("Axiom Zero Demo Finished.")