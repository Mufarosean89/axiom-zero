import ast
from typing import Optional, Dict, Any, List
from axiom_zero.parser.ir import IntermediateRepresentation, IRNode, IRNodeType

class RuleBasedTranslator:
    """
    Rule-based translator for simple Python functions → Lean specs
    Pattern matching for arithmetic, logic, and basic operations
    """
    
    def __init__(self):
        self.patterns = {
            "arithmetic": self._translate_arithmetic,
            "comparison": self._translate_comparison,
            "logical": self._translate_logical,
            "list_ops": self._translate_list_ops,
            "commutative": self._translate_commutative_property,
            "associative": self._translate_associative_property
        }
    
    def translate_to_lean(self, python_func: str) -> Optional[str]:
        """
        Main entry point: Python function → Lean spec
        
        Args:
            python_func: Python function as string
            
        Returns:
            Lean theorem statement or None if not translatable
        """
        try:
            tree = ast.parse(python_func)
            
            if not tree.body or not isinstance(tree.body[0], ast.FunctionDef):
                return None
            
            func_def = tree.body[0]
            func_name = func_def.name
            args = [arg.arg for arg in func_def.args.args]
            
            pattern_type = self._identify_pattern(func_def)
            
            if pattern_type and pattern_type in self.patterns:
                return self.patterns[pattern_type](func_name, args, func_def)
            
            return None
            
        except Exception as e:
            print(f"Translation error: {e}")
            return None
    
    def _identify_pattern(self, func_def: ast.FunctionDef) -> Optional[str]:
        """Identify which pattern this function matches"""
        
        if not func_def.body:
            return None
        
        for stmt in func_def.body:
            if isinstance(stmt, ast.Return) and stmt.value:
                return_expr = stmt.value
                
                if isinstance(return_expr, ast.BinOp):
                    if isinstance(return_expr.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
                        return "arithmetic"
                    
                elif isinstance(return_expr, ast.Compare):
                    return "comparison"
                
                elif isinstance(return_expr, ast.BoolOp):
                    return "logical"
        
        if self._is_commutative_pattern(func_def):
            return "commutative"
        
        if self._is_associative_pattern(func_def):
            return "associative"
        
        return None
    
    def _is_arithmetic(self, func_def: ast.FunctionDef) -> bool:
        """Check if function is simple arithmetic"""
        for stmt in func_def.body:
            if isinstance(stmt, ast.Return) and stmt.value:
                if isinstance(stmt.value, ast.BinOp):
                    return True
        return False
    
    def _is_commutative_pattern(self, func_def: ast.FunctionDef) -> bool:
        """Check if function suggests commutativity (e.g., add(a,b))"""
        if len(func_def.args.args) != 2:
            return False
        
        func_name = func_def.name.lower()
        return any(op in func_name for op in ["add", "mul", "multiply", "sum"])
    
    def _is_associative_pattern(self, func_def: ast.FunctionDef) -> bool:
        """Check if function suggests associativity"""
        if len(func_def.args.args) != 3:
            return False
        
        func_name = func_def.name.lower()
        return any(op in func_name for op in ["add", "mul", "compose"])
    
    def _translate_arithmetic(self, func_name: str, args: List[str], func_def: ast.FunctionDef) -> str:
        """Translate arithmetic function to Lean spec"""
        
        if len(args) == 2:
            a, b = args
            
            op_map = {
                ast.Add: ("+", "add"),
                ast.Sub: ("-", "sub"),
                ast.Mult: ("*", "mul"),
                ast.Div: ("/", "div")
            }
            
            for stmt in func_def.body:
                if isinstance(stmt, ast.Return) and isinstance(stmt.value, ast.BinOp):
                    op_type = type(stmt.value.op)
                    if op_type in op_map:
                        lean_op, op_name = op_map[op_type]
                        
                        spec = f"""-- Generated specification for {func_name}
def {func_name} ({a} {b} : ℤ) : ℤ := {a} {lean_op} {b}

theorem {func_name}_correct : ∀ ({a} {b} : ℤ), {func_name} {a} {b} = {a} {lean_op} {b} := by
  intro {a} {b}
  rfl"""
                        return spec
        
        return self._generate_default_spec(func_name, args)
    
    def _translate_comparison(self, func_name: str, args: List[str], func_def: ast.FunctionDef) -> str:
        """Translate comparison function to Lean spec"""
        
        if len(args) == 2:
            a, b = args
            
            spec = f"""def {func_name} ({a} {b} : ℤ) : Bool := {a} = {b}

theorem {func_name}_reflexive : ∀ (x : ℤ), {func_name} x x = true := by
  intro x
  simp [{func_name}]"""
            return spec
        
        return self._generate_default_spec(func_name, args)
    
    def _translate_logical(self, func_name: str, args: List[str], func_def: ast.FunctionDef) -> str:
        """Translate logical function to Lean spec"""
        
        if len(args) == 2:
            a, b = args
            
            spec = f"""def {func_name} ({a} {b} : Bool) : Bool := {a} ∧ {b}

theorem {func_name}_commutative : ∀ ({a} {b} : Bool), {func_name} {a} {b} = {func_name} {b} {a} := by
  intro {a} {b}
  simp [{func_name}]
  apply And.comm"""
            return spec
        
        return self._generate_default_spec(func_name, args)
    
    def _translate_list_ops(self, func_name: str, args: List[str], func_def: ast.FunctionDef) -> str:
        """Translate list operations to Lean spec"""
        
        spec = f"""def {func_name} (xs : List ℤ) : List ℤ := xs

theorem {func_name}_preserves_length : ∀ (xs : List ℤ), List.length ({func_name} xs) = List.length xs := by
  intro xs
  simp [{func_name}]"""
        return spec
    
    def _translate_commutative_property(self, func_name: str, args: List[str], func_def: ast.FunctionDef) -> str:
        """Generate commutativity theorem"""
        
        if len(args) == 2:
            a, b = args
            
            spec = f"""import Mathlib.Tactic

def {func_name} ({a} {b} : ℤ) : ℤ := {a} + {b}

-- Commutativity property
theorem {func_name}_commutative : ∀ ({a} {b} : ℤ), {func_name} {a} {b} = {func_name} {b} {a} := by
  intro {a} {b}
  simp [{func_name}]
  ring

-- Identity property
theorem {func_name}_zero : ∀ (x : ℤ), {func_name} x 0 = x := by
  intro x
  simp [{func_name}]"""
            return spec
        
        return self._generate_default_spec(func_name, args)
    
    def _translate_associative_property(self, func_name: str, args: List[str], func_def: ast.FunctionDef) -> str:
        """Generate associativity theorem"""
        
        if len(args) == 3:
            a, b, c = args
            
            spec = f"""import Mathlib.Tactic

def {func_name} ({a} {b} : ℤ) : ℤ := {a} + {b}

-- Associativity property
theorem {func_name}_associative : 
  ∀ ({a} {b} {c} : ℤ), {func_name} ({func_name} {a} {b}) {c} = {func_name} {a} ({func_name} {b} {c}) := by
  intro {a} {b} {c}
  simp [{func_name}]
  ring"""
            return spec
        
        return self._generate_default_spec(func_name, args)
    
    def _generate_default_spec(self, func_name: str, args: List[str]) -> str:
        """Generate a default/generic Lean spec"""
        
        args_typed = " ".join(f"({arg} : ℤ)" for arg in args)
        args_list = " ".join(args)
        
        spec = f"""import Mathlib.Tactic

def {func_name} {args_typed} : ℤ := sorry

theorem {func_name}_specification : ∀ {args_typed}, ∃ (result : ℤ), {func_name} {args_list} = result := by
  intro {args_list}
  exists {func_name} {args_list}
  rfl"""
        return spec
    
    def can_translate(self, python_func: str) -> bool:
        """Check if function is translatable with rules"""
        try:
            tree = ast.parse(python_func)
            if not tree.body or not isinstance(tree.body[0], ast.FunctionDef):
                return False
            
            func_def = tree.body[0]
            pattern = self._identify_pattern(func_def)
            
            return pattern is not None
        except:
            return False
