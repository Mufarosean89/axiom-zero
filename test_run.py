#!/usr/bin/env python3
"""
Simple test script to run Axiom Zero
"""

try:
    from axiom_zero import AxiomZero
    
    def main():
        print("=" * 60)
        print("AXIOM ZERO - TEST RUN")
        print("=" * 60)
        
        # Simple Python code to verify
        python_code = """
def add(a: int, b: int) -> int:
    return a + b
"""
        
        # Initialize Axiom Zero with mock verifier for quick testing
        print("\nInitializing Axiom Zero...")
        axiom_zero = AxiomZero(use_mock_verifier=True)
        
        print("\nVerifying Python code...")
        result = axiom_zero.verify_code(python_code)
        
        print("\nResult:")
        print(f"Verified: {result['verified']}")
        print(f"Message: {result['message']}")
        
        if result['lean_code']:
            print("\nGenerated Lean Code:")
            print(result['lean_code'])

    if __name__ == "__main__":
        main()
        
except Exception as e:
    print(f"Error running Axiom Zero: {e}")
    import traceback
    traceback.print_exc()