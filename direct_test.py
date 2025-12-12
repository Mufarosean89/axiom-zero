#!/usr/bin/env python3
"""
Direct test of Axiom Zero functionality
"""

# Write everything to a file
with open("direct_test_output.txt", "w") as f:
    try:
        f.write("Direct Axiom Zero Test\n")
        f.write("=====================\n")
        
        f.write("Step 1: Importing modules\n")
        from axiom_zero import AxiomZero
        f.write("SUCCESS: Imported AxiomZero\n")
        
        f.write("Step 2: Initializing AxiomZero with mock verifier\n")
        axiom_zero = AxiomZero(use_mock_verifier=True)
        f.write("SUCCESS: AxiomZero initialized\n")
        
        f.write("Step 3: Running simple verification\n")
        python_code = """
def add(a: int, b: int) -> int:
    return a + b
"""
        
        result = axiom_zero.verify_code(python_code)
        f.write("SUCCESS: Verification completed\n")
        
        f.write("\nResults:\n")
        f.write(f"Verified: {result['verified']}\n")
        f.write(f"Message: {result['message']}\n")
        f.write(f"Translation method: {result['translation_method']}\n")
        f.write(f"Proof steps: {result['proof_steps']}\n")
        
        f.write("\nTest completed successfully!\n")
        
    except Exception as e:
        f.write(f"ERROR: {str(e)}\n")
        import traceback
        f.write(traceback.format_exc())

print("Direct test completed. Check direct_test_output.txt for results.")