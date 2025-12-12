#!/usr/bin/env python3
"""
Basic test to check if core components work
"""

print("Basic Axiom Zero Test")

# Test basic imports
print("Testing basic imports...")

try:
    import ast
    print("✓ AST imported")
except Exception as e:
    print(f"✗ AST import failed: {e}")

try:
    from typing import Dict, Optional, Any
    print("✓ Typing imported")
except Exception as e:
    print(f"✗ Typing import failed: {e}")

try:
    import torch
    print("✓ PyTorch imported")
except Exception as e:
    print(f"✗ PyTorch import failed: {e}")

try:
    import numpy as np
    print("✓ NumPy imported")
except Exception as e:
    print(f"✗ NumPy import failed: {e}")

# Test core components
print("\nTesting core components...")

try:
    from axiom_zero.parser.python_parser import PythonParser
    print("✓ PythonParser imported")
    
    parser = PythonParser()
    print("✓ PythonParser instantiated")
    
    # Test parsing simple code
    code = "def add(a: int, b: int) -> int:\n    return a + b"
    ir = parser.parse(code)
    print("✓ Simple code parsed")
    print(f"  Functions found: {list(ir.functions.keys())}")
    
except Exception as e:
    print(f"✗ Core component test failed: {e}")
    import traceback
    traceback.print_exc()

print("\nBasic test completed.")