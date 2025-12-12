print("Testing individual component imports...")

components = [
    "axiom_zero.translation.hybrid_translator",
    "axiom_zero.agent.proof_agent", 
    "axiom_zero.core.proof_state",
    "axiom_zero.verifier.lean_verifier"
]

for component in components:
    try:
        print(f"Importing {component}...")
        __import__(component)
        print(f"✓ {component} imported successfully")
    except Exception as e:
        print(f"✗ Error importing {component}: {e}")

print("Component test completed.")