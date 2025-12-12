print("Testing minimal imports...")

# Test basic Python functionality
print("1. Basic Python working")

# Test importing standard libraries
try:
    import ast
    print("2. AST module imported")
except Exception as e:
    print(f"2. Error importing AST: {e}")

# Test importing typing
try:
    from typing import Dict, Optional, Any
    print("3. Typing module imported")
except Exception as e:
    print(f"3. Error importing typing: {e}")

print("Minimal test completed.")