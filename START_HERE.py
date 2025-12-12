"""
AXIOM ZERO - QUICK START DEMO
Run this to see Axiom Zero in action
"""
print("=" * 70)
print("AXIOM ZERO - FORMAL VERIFICATION DEMO")
print("=" * 70)
print()

# Test 1: Import
print("[1/3] Testing imports...")
try:
    from axiom_zero.translation.rule_based_translator import RuleBasedTranslator
    print("      [OK] Imports successful")
except Exception as e:
    print(f"      [FAIL] {e}")
    exit(1)

# Test 2: Translation
print()
print("[2/3] Testing translation...")
print()
code = """def add(a: int, b: int) -> int:
    return a + b"""

print("Input:")
print(code)
print()

translator = RuleBasedTranslator()
spec = translator.translate_to_lean(code)

if spec:
    print("Generated Lean specification:")
    print("-" * 70)
    print(spec)
    print("-" * 70)
else:
    print("[FAIL] Translation failed")
    exit(1)

# Test 3: End-to-end
print()
print("[3/3] Testing Axiom Zero...")
print()

try:
    from axiom_zero import AxiomZero
    
    axiom_zero = AxiomZero(use_mock_verifier=True)
    
    print("Running verification on 3 examples...")
    print()
    
    examples = [
        "def add(a, b): return a + b",
        "def mul(x, y): return x * y",
        "def max_val(a, b): return a if a > b else b"
    ]
    
    for i, code in enumerate(examples, 1):
        print(f"Example {i}: {code[:30]}...")
        result = axiom_zero.verify_code(code, max_proof_steps=10)
        print(f"  Status: {result['message']}")
        print(f"  Translation: {result.get('translation_method', 'N/A')}")
        print()
    
    print("=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)
    print()
    print("Next steps:")
    print("  - See END_TO_END_GUIDE.md for full documentation")
    print("  - Run: python train_selfplay.py (train the agent)")
    print("  - Run: python verify_e2e.py --input your_file.py")
    
except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()
