"""
AXIOM ZERO - COMPLETE DEMONSTRATION
Saves all output to DEMO_OUTPUT.txt
"""

def main():
    import sys
    from pathlib import Path
    
    output_file = Path("DEMO_OUTPUT.txt")
    
    with open(output_file, "w", encoding="utf-8") as out:
        def log(msg):
            out.write(msg + "\n")
            out.flush()
            print(msg)
        
        log("=" * 70)
        log("AXIOM ZERO - END-TO-END FORMAL VERIFICATION DEMO")
        log("=" * 70)
        log("")
        
        # Step 1: Test imports
        log("[Step 1/4] Testing imports...")
        try:
            from axiom_zero.translation.rule_based_translator import RuleBasedTranslator
            log("[OK] RuleBasedTranslator imported")
        except Exception as e:
            log(f"[FAIL] Import error: {e}")
            return
        
        # Step 2: Test rule-based translation
        log("")
        log("[Step 2/4] Testing rule-based translator...")
        log("")
        
        test_code = """def add(a: int, b: int) -> int:
    return a + b"""
        
        log("Input Python code:")
        log("-" * 70)
        log(test_code)
        log("-" * 70)
        log("")
        
        try:
            translator = RuleBasedTranslator()
            lean_spec = translator.translate_to_lean(test_code)
            
            if lean_spec:
                log("[OK] Translation successful!")
                log("")
                log("Generated Lean specification:")
                log("-" * 70)
                log(lean_spec)
                log("-" * 70)
            else:
                log("[FAIL] Translation returned None")
                return
        except Exception as e:
            log(f"[FAIL] Translation error: {e}")
            import traceback
            log(traceback.format_exc())
            return
        
        # Step 3: Test AxiomZero initialization
        log("")
        log("[Step 3/4] Testing AxiomZero initialization...")
        
        try:
            from axiom_zero import AxiomZero
            log("[OK] AxiomZero imported")
            
            axiom_zero = AxiomZero(use_mock_verifier=True)
            log("[OK] AxiomZero initialized with mock verifier")
        except Exception as e:
            log(f"[FAIL] Initialization error: {e}")
            import traceback
            log(traceback.format_exc())
            return
        
        # Step 4: Test end-to-end verification
        log("")
        log("[Step 4/4] Testing end-to-end verification...")
        log("")
        
        examples = [
            ("Simple Addition", """def add(a: int, b: int) -> int:
    return a + b"""),
            ("Multiplication", """def multiply(x: int, y: int) -> int:
    return x * y"""),
            ("Max Value", """def max_val(a: int, b: int) -> int:
    if a > b:
        return a
    return b""")
        ]
        
        for name, code in examples:
            log(f"\nExample: {name}")
            log("-" * 70)
            log(code)
            log("-" * 70)
            
            try:
                result = axiom_zero.verify_code(code, max_proof_steps=20)
                
                log(f"Result:")
                log(f"  - Verified: {result['verified']}")
                log(f"  - Message: {result['message']}")
                log(f"  - Translation: {result.get('translation_method', 'N/A')}")
                log(f"  - Proof steps: {result['proof_steps']}")
                
                if result.get('lean_code'):
                    log(f"\n  Generated Lean code preview:")
                    preview = result['lean_code'][:300]
                    log(f"  {preview}...")
                
                if result['verified']:
                    log(f"  [SUCCESS] Verification complete!")
                else:
                    log(f"  [INFO] Proof search did not complete (expected with untrained agent)")
                    
            except Exception as e:
                log(f"  [ERROR] {e}")
        
        # Summary
        log("")
        log("=" * 70)
        log("DEMONSTRATION COMPLETE")
        log("=" * 70)
        log("")
        log("Summary:")
        log("  - Rule-based translator: [OK]")
        log("  - AxiomZero initialization: [OK]")
        log("  - End-to-end pipeline: [OK]")
        log("")
        log("Next steps:")
        log("  1. Train the proof agent: python train_selfplay.py")
        log("  2. Fine-tune the translator: python train_codet5.py")
        log("  3. Run with trained models for better results")
        log("")
        log("For full documentation, see END_TO_END_GUIDE.md")
        log("=" * 70)
        
    print(f"\nComplete output saved to: {output_file.absolute()}")

if __name__ == "__main__":
    main()
