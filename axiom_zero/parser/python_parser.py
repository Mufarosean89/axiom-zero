import ast
from typing import Dict, List, Optional, Any, Union
from axiom_zero.parser.ir import (
    IntermediateRepresentation, IRNode, IRNodeType, DataType
)

class PythonParser:
    
    def __init__(self):
        self.ir: Optional[IntermediateRepresentation] = None
        self.current_scope: Dict[str, DataType] = {}
    
    def parse(self, source_code: str) -> IntermediateRepresentation:
        tree = ast.parse(source_code)
        root_node = IRNode(node_type=IRNodeType.FUNCTION, value="__module__")
        
        self.ir = IntermediateRepresentation(root=root_node)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.ir.imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    self.ir.imports.append(f"{module}.{alias.name}")
        
        for node in tree.body:
            ir_node = self._visit_node(node)
            if ir_node:
                root_node.add_child(ir_node)
                
                if isinstance(node, ast.FunctionDef):
                    self.ir.add_function(node.name, ir_node)
        
        return self.ir
    
    def _visit_node(self, node: ast.AST) -> Optional[IRNode]:
        if isinstance(node, ast.FunctionDef):
            return self._visit_function(node)
        elif isinstance(node, ast.Assign):
            return self._visit_assign(node)
        elif isinstance(node, ast.Return):
            return self._visit_return(node)
        elif isinstance(node, ast.If):
            return self._visit_if(node)
        elif isinstance(node, ast.For) or isinstance(node, ast.While):
            return self._visit_loop(node)
        elif isinstance(node, ast.Expr):
            return self._visit_node(node.value)
        elif isinstance(node, ast.BinOp):
            return self._visit_binop(node)
        elif isinstance(node, ast.UnaryOp):
            return self._visit_unaryop(node)
        elif isinstance(node, ast.Call):
            return self._visit_call(node)
        elif isinstance(node, ast.Name):
            return self._visit_name(node)
        elif isinstance(node, ast.Constant):
            return self._visit_constant(node)
        elif isinstance(node, ast.Attribute):
            return self._visit_attribute(node)
        else:
            return None
    
    def _visit_function(self, node: ast.FunctionDef) -> IRNode:
        func_node = IRNode(
            node_type=IRNodeType.FUNCTION,
            value=node.name,
            metadata={
                "args": [arg.arg for arg in node.args.args],
                "arg_types": [self._infer_type(arg.annotation) for arg in node.args.args]
            }
        )
        
        for stmt in node.body:
            child = self._visit_node(stmt)
            if child:
                func_node.add_child(child)
        
        return func_node
    
    def _visit_assign(self, node: ast.Assign) -> IRNode:
        assign_node = IRNode(node_type=IRNodeType.ASSIGN)
        
        for target in node.targets:
            if isinstance(target, ast.Name):
                assign_node.metadata["target"] = target.id
        
        value_node = self._visit_node(node.value)
        if value_node:
            assign_node.add_child(value_node)
        
        return assign_node
    
    def _visit_return(self, node: ast.Return) -> IRNode:
        return_node = IRNode(node_type=IRNodeType.RETURN)
        
        if node.value:
            value_node = self._visit_node(node.value)
            if value_node:
                return_node.add_child(value_node)
        
        return return_node
    
    def _visit_if(self, node: ast.If) -> IRNode:
        if_node = IRNode(node_type=IRNodeType.IF)
        
        test_node = self._visit_node(node.test)
        if test_node:
            if_node.add_child(test_node)
        
        for stmt in node.body:
            child = self._visit_node(stmt)
            if child:
                if_node.add_child(child)
        
        for stmt in node.orelse:
            child = self._visit_node(stmt)
            if child:
                if_node.add_child(child)
        
        return if_node
    
    def _visit_loop(self, node: Union[ast.For, ast.While]) -> IRNode:
        loop_node = IRNode(node_type=IRNodeType.LOOP)
        
        if isinstance(node, ast.For):
            loop_node.metadata["type"] = "for"
            if isinstance(node.target, ast.Name):
                loop_node.metadata["target"] = node.target.id
            iter_node = self._visit_node(node.iter)
            if iter_node:
                loop_node.add_child(iter_node)
        else:
            loop_node.metadata["type"] = "while"
            test_node = self._visit_node(node.test)
            if test_node:
                loop_node.add_child(test_node)
        
        for stmt in node.body:
            child = self._visit_node(stmt)
            if child:
                loop_node.add_child(child)
        
        return loop_node
    
    def _visit_binop(self, node: ast.BinOp) -> IRNode:
        op_map = {
            ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/",
            ast.Mod: "%", ast.Pow: "**", ast.FloorDiv: "//",
            ast.BitAnd: "&", ast.BitOr: "|", ast.BitXor: "^"
        }
        
        binop_node = IRNode(
            node_type=IRNodeType.BINOP,
            value=op_map.get(type(node.op), "unknown")
        )
        
        left = self._visit_node(node.left)
        right = self._visit_node(node.right)
        
        if left:
            binop_node.add_child(left)
        if right:
            binop_node.add_child(right)
        
        return binop_node
    
    def _visit_unaryop(self, node: ast.UnaryOp) -> IRNode:
        op_map = {
            ast.UAdd: "+", ast.USub: "-", ast.Not: "not", ast.Invert: "~"
        }
        
        unaryop_node = IRNode(
            node_type=IRNodeType.UNARYOP,
            value=op_map.get(type(node.op), "unknown")
        )
        
        operand = self._visit_node(node.operand)
        if operand:
            unaryop_node.add_child(operand)
        
        return unaryop_node
    
    def _visit_call(self, node: ast.Call) -> IRNode:
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr
        
        is_tensor_op = self._is_pytorch_operation(func_name, node)
        
        call_node = IRNode(
            node_type=IRNodeType.TENSOR_OP if is_tensor_op else IRNodeType.CALL,
            value=func_name,
            metadata={"is_pytorch": is_tensor_op}
        )
        
        for arg in node.args:
            arg_node = self._visit_node(arg)
            if arg_node:
                call_node.add_child(arg_node)
        
        return call_node
    
    def _visit_name(self, node: ast.Name) -> IRNode:
        return IRNode(
            node_type=IRNodeType.VARIABLE,
            value=node.id,
            data_type=self.current_scope.get(node.id, DataType.UNKNOWN)
        )
    
    def _visit_constant(self, node: ast.Constant) -> IRNode:
        value = node.value
        data_type = DataType.UNKNOWN
        
        if isinstance(value, int):
            data_type = DataType.INT
        elif isinstance(value, float):
            data_type = DataType.FLOAT
        elif isinstance(value, bool):
            data_type = DataType.BOOL
        
        return IRNode(
            node_type=IRNodeType.CONSTANT,
            value=value,
            data_type=data_type
        )
    
    def _visit_attribute(self, node: ast.Attribute) -> IRNode:
        attr_node = IRNode(
            node_type=IRNodeType.ATTRIBUTE,
            value=node.attr
        )
        
        value_node = self._visit_node(node.value)
        if value_node:
            attr_node.add_child(value_node)
        
        return attr_node
    
    def _is_pytorch_operation(self, func_name: str, node: ast.Call) -> bool:
        pytorch_ops = {
            "matmul", "mm", "bmm", "dot", "add", "sub", "mul", "div",
            "relu", "sigmoid", "tanh", "softmax", "conv2d", "linear",
            "max_pool2d", "avg_pool2d", "dropout", "batch_norm"
        }
        
        if func_name.lower() in pytorch_ops:
            return True
        
        if isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                if node.func.value.id in ["torch", "F", "nn"]:
                    return True
        
        return False
    
    def _infer_type(self, annotation: Optional[ast.expr]) -> DataType:
        if annotation is None:
            return DataType.UNKNOWN
        
        if isinstance(annotation, ast.Name):
            type_map = {
                "int": DataType.INT,
                "float": DataType.FLOAT,
                "bool": DataType.BOOL,
                "Tensor": DataType.TENSOR
            }
            return type_map.get(annotation.id, DataType.UNKNOWN)
        
        return DataType.UNKNOWN
