print("Testing basic Python functionality...")
print("If you see this message, Python is working correctly.")

# Test importing basic modules
try:
    import sys
    print(f"Python version: {sys.version}")
except Exception as e:
    print(f"Error importing sys: {e}")

try:
    import os
    print("OS module imported successfully")
except Exception as e:
    print(f"Error importing os: {e}")

print("Test completed.")