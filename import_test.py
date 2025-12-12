print("Testing AxiomZero import...")

try:
    print("Attempting to import AxiomZero...")
    from axiom_zero.axiom_zero import AxiomZero
    print("AxiomZero imported successfully!")
    
    print("Attempting to create AxiomZero instance with mock verifier...")
    axiom_zero = AxiomZero(use_mock_verifier=True)
    print("AxiomZero instance created successfully!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("Import test completed.")