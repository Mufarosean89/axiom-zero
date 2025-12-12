import unittest
from axiom_zero.parser.python_parser import PythonParser
from axiom_zero.parser.ir import IRNodeType, DataType

class TestPythonParser(unittest.TestCase):
    
    def setUp(self):
        self.parser = PythonParser()
    
    def test_simple_function(self):
        code = """
def add(a: int, b: int) -> int:
    return a + b
"""
        ir = self.parser.parse(code)
        
        self.assertIn("add", ir.functions)
        func_node = ir.get_function("add")
        self.assertEqual(func_node.node_type, IRNodeType.FUNCTION)
        self.assertEqual(func_node.value, "add")
        self.assertEqual(func_node.metadata["args"], ["a", "b"])
    
    def test_binary_operation(self):
        code = """
def multiply(x: int, y: int) -> int:
    return x * y
"""
        ir = self.parser.parse(code)
        func_node = ir.get_function("multiply")
        
        return_node = func_node.children[0]
        self.assertEqual(return_node.node_type, IRNodeType.RETURN)
        
        binop_node = return_node.children[0]
        self.assertEqual(binop_node.node_type, IRNodeType.BINOP)
        self.assertEqual(binop_node.value, "*")
    
    def test_pytorch_detection(self):
        code = """
import torch

def matmul(a, b):
    return torch.matmul(a, b)
"""
        ir = self.parser.parse(code)
        
        self.assertIn("torch", ir.imports)
        
        func_node = ir.get_function("matmul")
        return_node = func_node.children[0]
        call_node = return_node.children[0]
        
        self.assertEqual(call_node.node_type, IRNodeType.TENSOR_OP)
        self.assertTrue(call_node.metadata.get("is_pytorch", False))
    
    def test_conditional(self):
        code = """
def max_value(a: int, b: int) -> int:
    if a > b:
        return a
    else:
        return b
"""
        ir = self.parser.parse(code)
        func_node = ir.get_function("max_value")
        
        if_node = func_node.children[0]
        self.assertEqual(if_node.node_type, IRNodeType.IF)
    
    def test_loop(self):
        code = """
def sum_range(n: int) -> int:
    total = 0
    for i in range(n):
        total = total + i
    return total
"""
        ir = self.parser.parse(code)
        func_node = ir.get_function("sum_range")
        
        operations = ir.get_all_operations()
        loop_nodes = [op for op in operations if op.node_type == IRNodeType.LOOP]
        self.assertGreater(len(loop_nodes), 0)

if __name__ == "__main__":
    unittest.main()
