# Debug script to understand import issues
import sys

# Write debug info to a file
with open("debug_log.txt", "w") as f:
    f.write("Starting debug import test\n")
    
    try:
        f.write("Attempting to import axiom_zero.axiom_zero\n")
        from axiom_zero.axiom_zero import AxiomZero
        f.write("Successfully imported AxiomZero\n")
        
        f.write("Attempting to create AxiomZero instance\n")
        axiom_zero = AxiomZero(use_mock_verifier=True)
        f.write("Successfully created AxiomZero instance\n")
        
    except Exception as e:
        f.write(f"Error occurred: {str(e)}\n")
        import traceback
        f.write(traceback.format_exc())
    
    f.write("Debug test completed\n")

print("Debug import test completed. Check debug_log.txt for results.")