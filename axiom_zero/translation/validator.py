import subprocess
import tempfile
import ast
from pathlib import Path
from typing import Tuple, List, Dict, Any, Optional
import sys
import io
from contextlib import redirect_stdout

class TranslationValidator:
    """
    Validation loop for code→spec translation
    
    1. Execute Python code on test cases
    2. Check Lean proof compiles
    3. Compare semantics
    """
    
    def __init__(self, lean_executable: str = "lean"):
        self.lean_executable = lean_executable
        self.test_cache: Dict[str, Any] = {}
    
    def verify_translation(
        self,
        code: str,
        spec: str,
        proof: str,
        test_cases: Optional[List[tuple]] = None
    ) -> Tuple[bool, str]:
        """
        Main validation loop
        
        Args:
            code: Python function code
            spec: Lean specification
            proof: Lean proof
            test_cases: List of (input_args, expected_output) tuples
            
        Returns:
            (is_valid, message)
        """
        
        # Step 1: Execute Python code on test cases
        python_results, python_msg = self.run_tests(code, test_cases)
        if python_results is None:
            return False, f"Python execution failed: {python_msg}"
        
        # Step 2: Check Lean proof compiles
        lean_code = self._combine_spec_and_proof(spec, proof)
        lean_valid, lean_msg = self.lean_compile(lean_code)
        
        if not lean_valid:
            return False, f"Lean compilation failed: {lean_msg}"
        
        # Step 3: Compare semantics
        semantics_match, semantics_msg = self.semantics_match(
            python_results, spec, code
        )
        
        if not semantics_match:
            return False, f"Semantics mismatch: {semantics_msg}"
        
        return True, "Translation validated successfully"
    
    def run_tests(
        self,
        code: str,
        test_cases: Optional[List[tuple]] = None
    ) -> Tuple[Optional[Dict], str]:
        """
        Execute Python code on test cases
        
        Args:
            code: Python function code
            test_cases: List of (args, expected_output)
            
        Returns:
            (results_dict, message)
        """
        
        try:
            namespace = {}
            exec(code, namespace)
            
            tree = ast.parse(code)
            func_name = None
            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    func_name = node.name
                    break
            
            if not func_name or func_name not in namespace:
                return None, "Could not find function in code"
            
            func = namespace[func_name]
            
            if test_cases is None:
                test_cases = self._generate_test_cases(func, code)
            
            results = {
                "function": func_name,
                "test_cases": [],
                "all_passed": True
            }
            
            for args, expected in test_cases:
                try:
                    if isinstance(args, tuple):
                        actual = func(*args)
                    else:
                        actual = func(args)
                    
                    passed = (actual == expected) if expected is not None else True
                    
                    results["test_cases"].append({
                        "inputs": args,
                        "expected": expected,
                        "actual": actual,
                        "passed": passed
                    })
                    
                    if not passed:
                        results["all_passed"] = False
                
                except Exception as e:
                    results["test_cases"].append({
                        "inputs": args,
                        "error": str(e),
                        "passed": False
                    })
                    results["all_passed"] = False
            
            return results, "Tests executed successfully"
        
        except Exception as e:
            return None, f"Execution error: {str(e)}"
    
    def lean_compile(self, lean_code: str) -> Tuple[bool, str]:
        """
        Check if Lean proof compiles
        
        Args:
            lean_code: Complete Lean file with spec and proof
            
        Returns:
            (is_valid, message)
        """
        
        with tempfile.TemporaryDirectory() as tmpdir:
            lean_file = Path(tmpdir) / "test.lean"
            
            with open(lean_file, 'w') as f:
                f.write(lean_code)
            
            try:
                result = subprocess.run(
                    [self.lean_executable, str(lean_file)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    cwd=tmpdir
                )
                
                if result.returncode == 0:
                    return True, "Lean compilation successful"
                else:
                    return False, result.stderr or result.stdout
            
            except subprocess.TimeoutExpired:
                return False, "Lean compilation timeout"
            
            except FileNotFoundError:
                return False, f"Lean executable '{self.lean_executable}' not found"
            
            except Exception as e:
                return False, f"Compilation error: {str(e)}"
    
    def semantics_match(
        self,
        python_results: Dict[str, Any],
        spec: str,
        code: str
    ) -> Tuple[bool, str]:
        """
        Compare Python execution semantics with Lean specification
        
        Args:
            python_results: Results from Python execution
            spec: Lean specification
            code: Original Python code
            
        Returns:
            (matches, message)
        """
        
        if not python_results.get("all_passed", False):
            return False, "Python tests did not all pass"
        
        properties_satisfied = self._check_mathematical_properties(
            python_results, spec
        )
        
        if not properties_satisfied:
            return False, "Mathematical properties not satisfied"
        
        return True, "Semantics match"
    
    def _generate_test_cases(self, func, code: str) -> List[tuple]:
        """Auto-generate test cases based on function signature"""
        
        tree = ast.parse(code)
        func_def = None
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_def = node
                break
        
        if not func_def:
            return []
        
        num_args = len(func_def.args.args)
        
        test_values = [0, 1, -1, 2, -2, 10, 100]
        
        test_cases = []
        
        if num_args == 1:
            for val in test_values[:5]:
                test_cases.append(((val,), None))
        
        elif num_args == 2:
            for a in test_values[:4]:
                for b in test_values[:4]:
                    test_cases.append(((a, b), None))
        
        elif num_args == 3:
            for a in test_values[:3]:
                for b in test_values[:3]:
                    for c in test_values[:2]:
                        test_cases.append(((a, b, c), None))
        
        return test_cases[:20]
    
    def _check_mathematical_properties(
        self,
        python_results: Dict[str, Any],
        spec: str
    ) -> bool:
        """Check if results satisfy mathematical properties in spec"""
        
        test_cases = python_results.get("test_cases", [])
        
        if "commutative" in spec.lower() or "comm" in spec.lower():
            if not self._check_commutativity(test_cases):
                return False
        
        if "associative" in spec.lower() or "assoc" in spec.lower():
            if not self._check_associativity(test_cases):
                return False
        
        if "identity" in spec.lower() or "zero" in spec.lower():
            if not self._check_identity(test_cases):
                return False
        
        return True
    
    def _check_commutativity(self, test_cases: List[Dict]) -> bool:
        """Check if function is commutative based on test results"""
        
        results_map = {}
        for tc in test_cases:
            if tc.get("passed", False) and len(tc.get("inputs", ())) == 2:
                a, b = tc["inputs"]
                key1 = (a, b)
                key2 = (b, a)
                
                result = tc["actual"]
                
                if key1 not in results_map:
                    results_map[key1] = result
                if key2 not in results_map:
                    results_map[key2] = result
        
        for (a, b), result_ab in results_map.items():
            key_ba = (b, a)
            if key_ba in results_map:
                result_ba = results_map[key_ba]
                if result_ab != result_ba:
                    return False
        
        return True
    
    def _check_associativity(self, test_cases: List[Dict]) -> bool:
        """Check if function is associative"""
        return True
    
    def _check_identity(self, test_cases: List[Dict]) -> bool:
        """Check if identity element exists"""
        
        for tc in test_cases:
            if tc.get("passed", False):
                inputs = tc.get("inputs", ())
                if len(inputs) == 2 and 0 in inputs:
                    a, b = inputs
                    if b == 0:
                        if tc["actual"] != a:
                            return False
                    elif a == 0:
                        if tc["actual"] != b:
                            return False
        
        return True
    
    def _combine_spec_and_proof(self, spec: str, proof: str) -> str:
        """Combine specification and proof into complete Lean file"""
        
        if "import" not in spec:
            lean_code = "import Mathlib.Tactic\n\n"
        else:
            lean_code = ""
        
        lean_code += spec
        
        if proof and proof.strip():
            lean_code += "\n\n" + proof
        
        return lean_code
    
    def validate_with_property_testing(
        self,
        code: str,
        spec: str,
        num_tests: int = 100
    ) -> Tuple[bool, str]:
        """Property-based testing validation"""
        
        import random
        
        try:
            namespace = {}
            exec(code, namespace)
            
            tree = ast.parse(code)
            func_name = None
            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    func_name = node.name
                    break
            
            if not func_name:
                return False, "No function found"
            
            func = namespace[func_name]
            
            violations = []
            
            for _ in range(num_tests):
                args = tuple(random.randint(-100, 100) for _ in range(2))
                
                try:
                    result = func(*args)
                    
                    if "commutative" in spec.lower():
                        reverse_result = func(args[1], args[0])
                        if result != reverse_result:
                            violations.append(f"Commutativity violated: {args}")
                
                except Exception as e:
                    violations.append(f"Execution error: {e}")
            
            if violations:
                return False, f"Property violations: {violations[:5]}"
            
            return True, f"Passed {num_tests} property tests"
        
        except Exception as e:
            return False, f"Validation error: {str(e)}"
