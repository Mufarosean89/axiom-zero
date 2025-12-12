print("Testing parser import...")

try:
    print("Importing axiom_zero.parser.python_parser...")
    from axiom_zero.parser.python_parser import PythonParser
    print("✓ PythonParser imported successfully")
    
    print("Creating PythonParser instance...")
    parser = PythonParser()
    print("✓ PythonParser instance created successfully")
    
    # Test parsing simple code
    simple_code = "def add(a: int, b: int) -> int:\n    return a + b"
    print("Parsing simple code...")
    ir = parser.parse(simple_code)
    print("✓ Code parsed successfully")
    print(f"Functions found: {list(ir.functions.keys())}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("Parser test completed.")