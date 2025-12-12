from typing import List, Dict, Any, Optional
from axiom_zero.parser.ir import IntermediateRepresentation, IRNode, IRNodeType, DataType
from axiom_zero.generator.proof_tactics import ProofTactic, TacticType

class LeanGenerator:
    
    def __init__(self):
        self.lean_code: List[str] = []
        self.imports: List[str] = [
            "import Mathlib.Tactic",
            "import Mathlib.Data.Nat.Basic",
            "import Mathlib.Algebra.Ring.Basic"
        ]
        self.indent_level = 0
    
    def generate(self, ir: IntermediateRepresentation, spec: Optional[str] = None) -> str:
        self.lean_code = []
        
        self._add_imports()
        self.lean_code.append("")
        
        for func_name, func_node in ir.functions.items():
            lean_func = self._generate_function(func_node, func_name)
            self.lean_code.append(lean_func)
            self.lean_code.append("")
            
            if spec:
                theorem = self._generate_theorem(func_name, spec)
                self.lean_code.append(theorem)
                self.lean_code.append("")
        
        return "\n".join(self.lean_code)
    
    def generate_proof(self, theorem_name: str, tactics: List[ProofTactic]) -> str:
        proof_lines = [f"theorem {theorem_name} : Prop := by"]
        
        for tactic in tactics:
            proof_lines.append(f"  {tactic.to_lean()}")
        
        return "\n".join(proof_lines)
    
    def _add_imports(self):
        for imp in self.imports:
            self.lean_code.append(imp)
    
    def _generate_function(self, func_node: IRNode, func_name: str) -> str:
        args = func_node.metadata.get("args", [])
        arg_types = func_node.metadata.get("arg_types", [])
        
        lean_args = []
        for i, arg in enumerate(args):
            arg_type = arg_types[i] if i < len(arg_types) else DataType.UNKNOWN
            lean_type = self._datatype_to_lean(arg_type)
            lean_args.append(f"({arg} : {lean_type})")
        
        args_str = " ".join(lean_args)
        
        return_type = self._infer_return_type(func_node)
        
        body = self._generate_function_body(func_node)
        
        func_def = f"def {func_name} {args_str} : {return_type} :=\n{body}"
        
        return func_def
    
    def _generate_function_body(self, func_node: IRNode) -> str:
        for child in func_node.children:
            if child.node_type == IRNodeType.RETURN:
                if len(child.children) > 0:
                    return "  " + self._generate_expression(child.children[0])
        
        return "  ()"
    
    def _generate_expression(self, node: IRNode) -> str:
        if node.node_type == IRNodeType.CONSTANT:
            return str(node.value)
        
        elif node.node_type == IRNodeType.VARIABLE:
            return node.value
        
        elif node.node_type == IRNodeType.BINOP:
            if len(node.children) >= 2:
                left = self._generate_expression(node.children[0])
                right = self._generate_expression(node.children[1])
                
                op_map = {
                    "+": "+", "-": "-", "*": "*", "/": "/",
                    "**": "^", "%": "%", "//": "/"
                }
                op = op_map.get(node.value, node.value)
                
                return f"({left} {op} {right})"
        
        elif node.node_type == IRNodeType.CALL:
            func_name = node.value
            args = [self._generate_expression(child) for child in node.children]
            args_str = " ".join(args)
            return f"{func_name} {args_str}"
        
        elif node.node_type == IRNodeType.TENSOR_OP:
            return self._generate_tensor_operation(node)
        
        return "sorry"
    
    def _generate_tensor_operation(self, node: IRNode) -> str:
        op_name = node.value
        
        tensor_op_map = {
            "matmul": "Matrix.mul",
            "add": "Add.add",
            "mul": "Mul.mul",
            "relu": "max 0"
        }
        
        lean_op = tensor_op_map.get(op_name.lower(), op_name)
        
        args = [self._generate_expression(child) for child in node.children]
        
        if len(args) == 1:
            return f"({lean_op} {args[0]})"
        elif len(args) == 2:
            return f"({lean_op} {args[0]} {args[1]})"
        else:
            return f"{lean_op}"
    
    def _generate_theorem(self, func_name: str, spec: str) -> str:
        theorem_name = f"{func_name}_correct"
        
        theorem = f"theorem {theorem_name} : {spec} := by\n  sorry"
        
        return theorem
    
    def _datatype_to_lean(self, dtype: DataType) -> str:
        type_map = {
            DataType.INT: "ℤ",
            DataType.FLOAT: "ℝ",
            DataType.BOOL: "Bool",
            DataType.TENSOR: "Matrix ℝ",
            DataType.LIST: "List",
            DataType.UNKNOWN: "Type"
        }
        return type_map.get(dtype, "Type")
    
    def _infer_return_type(self, func_node: IRNode) -> str:
        for child in func_node.children:
            if child.node_type == IRNodeType.RETURN:
                if len(child.children) > 0:
                    expr = child.children[0]
                    
                    if expr.data_type != DataType.UNKNOWN:
                        return self._datatype_to_lean(expr.data_type)
                    
                    if expr.node_type == IRNodeType.BINOP:
                        return "ℤ"
                    elif expr.node_type == IRNodeType.TENSOR_OP:
                        return "Matrix ℝ"
        
        return "Type"
    
    def add_custom_import(self, import_stmt: str):
        if import_stmt not in self.imports:
            self.imports.append(import_stmt)

class ProofState:
    
    def __init__(self, goal: str, hypotheses: List[str] = None):
        self.goal = goal
        self.hypotheses = hypotheses or []
        self.is_complete = False
    
    def apply_tactic(self, tactic: ProofTactic) -> 'ProofState':
        new_state = ProofState(self.goal, self.hypotheses.copy())
        
        if tactic.tactic_type == TacticType.INTRO:
            new_state.hypotheses.append("h : assumption")
        
        elif tactic.tactic_type in [TacticType.REFLEXIVITY, TacticType.TRIVIAL]:
            new_state.is_complete = True
        
        return new_state
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "goal": self.goal,
            "hypotheses": self.hypotheses,
            "is_complete": self.is_complete
        }
