print("Hello from Python!")
print("Testing basic execution")

import sys
print(f"Python version: {sys.version}")
print(f"Python executable: {sys.executable}")

# Test import
try:
    print("\nTesting axiom_zero import...")
    from axiom_zero.translation.rule_based_translator import RuleBasedTranslator
    print("SUCCESS: RuleBasedTranslator imported")
    
    translator = RuleBasedTranslator()
    print("SUCCESS: Translator instantiated")
    
    code = "def add(a, b): return a + b"
    spec = translator.translate_to_lean(code)
    
    if spec:
        print("SUCCESS: Translation worked!")
        print("\nGenerated Lean code:")
        print(spec[:200])
    else:
        print("FAIL: Translation returned None")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
