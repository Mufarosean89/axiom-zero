from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Union
from enum import Enum

class IRNodeType(Enum):
    FUNCTION = "function"
    VARIABLE = "variable"
    CONSTANT = "constant"
    BINOP = "binop"
    UNARYOP = "unaryop"
    CALL = "call"
    RETURN = "return"
    ASSIGN = "assign"
    IF = "if"
    LOOP = "loop"
    TENSOR_OP = "tensor_op"
    ATTRIBUTE = "attribute"

class DataType(Enum):
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    TENSOR = "tensor"
    LIST = "list"
    UNKNOWN = "unknown"

@dataclass
class IRNode:
    node_type: IRNodeType
    value: Any = None
    children: List['IRNode'] = field(default_factory=list)
    data_type: DataType = DataType.UNKNOWN
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_child(self, child: 'IRNode'):
        self.children.append(child)
    
    def to_dict(self) -> Dict:
        return {
            "type": self.node_type.value,
            "value": self.value,
            "data_type": self.data_type.value,
            "children": [c.to_dict() for c in self.children],
            "metadata": self.metadata
        }

@dataclass
class IntermediateRepresentation:
    root: IRNode
    functions: Dict[str, IRNode] = field(default_factory=dict)
    variables: Dict[str, DataType] = field(default_factory=dict)
    imports: List[str] = field(default_factory=list)
    
    def get_function(self, name: str) -> Optional[IRNode]:
        return self.functions.get(name)
    
    def add_function(self, name: str, node: IRNode):
        self.functions[name] = node
    
    def get_all_operations(self) -> List[IRNode]:
        ops = []
        def traverse(node: IRNode):
            ops.append(node)
            for child in node.children:
                traverse(child)
        traverse(self.root)
        return ops
    
    def to_dict(self) -> Dict:
        return {
            "root": self.root.to_dict(),
            "functions": {k: v.to_dict() for k, v in self.functions.items()},
            "variables": {k: v.value for k, v in self.variables.items()},
            "imports": self.imports
        }
