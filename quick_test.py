"""Quick test of Axiom Zero - writes output to file"""
import sys

# Write to file to avoid encoding issues
with open("test_results.txt", "w", encoding="utf-8") as f:
    f.write("AXIOM ZERO - QUICK TEST\n")
    f.write("=" * 60 + "\n\n")
    
    # Test 1: Import
    f.write("[1] Testing imports...\n")
    try:
        from axiom_zero import AxiomZero
        from axiom_zero.translation.rule_based_translator import RuleBasedTranslator
        f.write("[OK] Imports successful\n\n")
    except Exception as e:
        f.write(f"[FAIL] Import error: {e}\n\n")
        import traceback
        f.write(traceback.format_exc() + "\n")
        sys.exit(1)
    
    # Test 2: Rule-based translator
    f.write("[2] Testing rule-based translator...\n")
    try:
        translator = RuleBasedTranslator()
        code = """def add(a: int, b: int) -> int:
    return a + b"""
        
        spec = translator.translate_to_lean(code)
        if spec:
            f.write("[OK] Translation successful\n")
            f.write(f"Generated spec length: {len(spec)} chars\n\n")
            f.write("Generated Lean code:\n")
            f.write("-" * 60 + "\n")
            f.write(spec + "\n")
            f.write("-" * 60 + "\n\n")
        else:
            f.write("[FAIL] Translation returned None\n\n")
    except Exception as e:
        f.write(f"[FAIL] Translation error: {e}\n\n")
        import traceback
        f.write(traceback.format_exc() + "\n")
    
    # Test 3: AxiomZero initialization
    f.write("[3] Testing AxiomZero initialization...\n")
    try:
        axiom_zero = AxiomZero(use_mock_verifier=True)
        f.write("[OK] AxiomZero initialized with mock verifier\n\n")
    except Exception as e:
        f.write(f"[FAIL] Initialization error: {e}\n\n")
        import traceback
        f.write(traceback.format_exc() + "\n")
        sys.exit(1)
    
    # Test 4: Simple verification
    f.write("[4] Testing end-to-end verification...\n")
    try:
        test_code = """def add(a: int, b: int) -> int:
    return a + b"""
        
        result = axiom_zero.verify_code(test_code, max_proof_steps=20)
        
        f.write(f"[OK] Verification completed\n")
        f.write(f"  - Verified: {result['verified']}\n")
        f.write(f"  - Message: {result['message']}\n")
        f.write(f"  - Translation: {result.get('translation_method', 'N/A')}\n")
        f.write(f"  - Proof steps: {result['proof_steps']}\n\n")
        
        if result['verified']:
            f.write("[SUCCESS] Code verified!\n\n")
        else:
            f.write("[INFO] Verification did not complete (expected for untrained agent)\n\n")
            
    except Exception as e:
        f.write(f"[FAIL] Verification error: {e}\n\n")
        import traceback
        f.write(traceback.format_exc() + "\n")
    
    f.write("=" * 60 + "\n")
    f.write("TEST COMPLETE\n")
    f.write("=" * 60 + "\n")

print("Test completed. Results written to test_results.txt")
