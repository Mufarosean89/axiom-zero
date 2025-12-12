from typing import Optional, Tuple
from axiom_zero.translation.rule_based_translator import RuleBasedTranslator
from axiom_zero.translation.neural_translator import NeuralTranslator, TRANSFORMERS_AVAILABLE
from axiom_zero.translation.validator import TranslationValidator

class HybridTranslator:
    """
    Hybrid translator combining rule-based and neural approaches
    
    Strategy:
    1. Try rule-based translation for simple patterns
    2. Fall back to neural translation for complex cases
    3. Validate all translations
    """
    
    def __init__(
        self,
        neural_model_path: Optional[str] = None,
        use_validation: bool = True
    ):
        self.rule_based = RuleBasedTranslator()
        
        self.neural = None
        if TRANSFORMERS_AVAILABLE and neural_model_path:
            try:
                self.neural = NeuralTranslator(checkpoint_path=neural_model_path)
                print("✓ Neural translator loaded")
            except:
                print("⚠ Neural translator failed to load, using rule-based only")
        
        self.validator = TranslationValidator() if use_validation else None
        
        self.stats = {
            "rule_based_success": 0,
            "neural_success": 0,
            "validation_failures": 0,
            "total_translations": 0
        }
    
    def translate(
        self,
        python_code: str,
        validate: bool = True,
        return_proof: bool = False
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Translate Python code to Lean specification
        
        Args:
            python_code: Python function code
            validate: Whether to validate translation
            return_proof: Whether to return a proof skeleton
            
        Returns:
            (lean_spec, proof_skeleton) or (None, None)
        """
        
        self.stats["total_translations"] += 1
        
        lean_spec = None
        method_used = None
        
        if self.rule_based.can_translate(python_code):
            lean_spec = self.rule_based.translate_to_lean(python_code)
            method_used = "rule_based"
            self.stats["rule_based_success"] += 1
        
        if not lean_spec and self.neural:
            lean_spec = self.neural.translate(python_code)
            method_used = "neural"
            self.stats["neural_success"] += 1
        
        if not lean_spec:
            return None, None
        
        if validate and self.validator:
            is_valid, message = self._validate_translation(
                python_code, lean_spec
            )
            
            if not is_valid:
                print(f"Validation failed ({method_used}): {message}")
                self.stats["validation_failures"] += 1
                return None, None
        
        proof_skeleton = self._generate_proof_skeleton(lean_spec) if return_proof else None
        
        return lean_spec, proof_skeleton
    
    def _validate_translation(
        self,
        python_code: str,
        lean_spec: str
    ) -> Tuple[bool, str]:
        """Validate that translation preserves semantics"""
        
        try:
            python_results, msg = self.validator.run_tests(python_code)
            
            if python_results is None:
                return False, f"Python execution failed: {msg}"
            
            if not python_results.get("all_passed", False):
                return False, "Python tests failed"
            
            semantics_match, match_msg = self.validator.semantics_match(
                python_results, lean_spec, python_code
            )
            
            return semantics_match, match_msg
        
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def _generate_proof_skeleton(self, lean_spec: str) -> str:
        """Generate proof skeleton from specification"""
        
        if "theorem" not in lean_spec:
            return ""
        
        lines = lean_spec.split('\n')
        skeleton_lines = []
        
        in_theorem = False
        for line in lines:
            if "theorem" in line:
                in_theorem = True
                skeleton_lines.append(line)
            elif in_theorem:
                if ":= by" in line:
                    skeleton_lines.append(line)
                    skeleton_lines.append("  sorry")
                    break
                else:
                    skeleton_lines.append(line)
        
        return '\n'.join(skeleton_lines)
    
    def get_statistics(self) -> dict:
        """Get translation statistics"""
        
        stats = self.stats.copy()
        
        if stats["total_translations"] > 0:
            stats["success_rate"] = (
                (stats["rule_based_success"] + stats["neural_success"]) /
                stats["total_translations"]
            )
            stats["validation_failure_rate"] = (
                stats["validation_failures"] /
                stats["total_translations"]
            )
        
        return stats
    
    def batch_translate(
        self,
        python_codes: list,
        validate: bool = True
    ) -> list:
        """Translate multiple functions"""
        
        results = []
        
        for code in python_codes:
            spec, proof = self.translate(code, validate=validate, return_proof=True)
            results.append({
                "code": code,
                "spec": spec,
                "proof": proof,
                "success": spec is not None
            })
        
        return results
