print("Testing rule-based translator import...")

try:
    print("Importing axiom_zero.translation.rule_based_translator...")
    from axiom_zero.translation.rule_based_translator import RuleBasedTranslator
    print("✓ RuleBasedTranslator imported successfully")
    
    print("Creating RuleBasedTranslator instance...")
    translator = RuleBasedTranslator()
    print("✓ RuleBasedTranslator instance created successfully")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("Rule-based translator test completed.")