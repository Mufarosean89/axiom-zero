#!/usr/bin/env python3
"""
Run a simple verification and write results to a file
"""

# Write all output to a file
import sys
import os

# Redirect stdout and stderr to a file
with open("verification_output.txt", "w") as f:
    # Save original stdout/stderr
    original_stdout = sys.stdout
    original_stderr = sys.stderr
    
    # Redirect to file
    sys.stdout = f
    sys.stderr = f
    
    try:
        f.write("Axiom Zero Simple Verification Test\n")
        f.write("=" * 40 + "\n")
        
        f.write("Importing AxiomZero...\n")
        from axiom_zero import AxiomZero
        f.write("✓ AxiomZero imported\n")
        
        f.write("Initializing with mock verifier...\n")
        axiom_zero = AxiomZero(use_mock_verifier=True)
        f.write("✓ Initialized\n")
        
        f.write("Running verification...\n")
        python_code = """
def add(a: int, b: int) -> int:
    return a + b
"""
        
        result = axiom_zero.verify_code(python_code)
        f.write("✓ Verification completed\n")
        
        f.write("\nResults:\n")
        f.write(f"Verified: {result['verified']}\n")
        f.write(f"Message: {result['message']}\n")
        f.write(f"Translation method: {result['translation_method']}\n")
        f.write(f"Proof steps: {result['proof_steps']}\n")
        
        if result['lean_code']:
            f.write("\nLean Code:\n")
            f.write(result['lean_code'] + "\n")
            
        if result['proof']:
            f.write("\nProof:\n")
            f.write(result['proof'] + "\n")
            
        f.write("\nTest completed successfully!\n")
        
    except Exception as e:
        f.write(f"Error: {e}\n")
        import traceback
        f.write(traceback.format_exc())
    
    # Restore original stdout/stderr
    sys.stdout = original_stdout
    sys.stderr = original_stderr

print("Verification test completed. Check verification_output.txt for results.")