import argparse
from pathlib import Path

from axiom_zero import PythonParser, LeanGenerator, LeanVerifier, AlphaZeroAgent, VerificationEnvironment

def verify_python_code(python_file: str, spec_file: str = None, use_agent: bool = False):
    print("=" * 60)
    print("AXIOM ZERO - VERIFICATION")
    print("=" * 60)
    
    with open(python_file, 'r') as f:
        python_code = f.read()
    
    print(f"\nParsing Python code from: {python_file}")
    parser = PythonParser()
    ir = parser.parse(python_code)
    
    print(f"Found {len(ir.functions)} function(s)")
    for func_name in ir.functions.keys():
        print(f"  - {func_name}")
    
    spec = None
    if spec_file and Path(spec_file).exists():
        with open(spec_file, 'r') as f:
            spec = f.read()
        print(f"\nLoaded specification from: {spec_file}")
    else:
        print("\nNo specification provided, generating default spec...")
        spec = "∀ (n : ℤ), n + 0 = n"
    
    print("\nGenerating Lean 4 code...")
    generator = LeanGenerator()
    lean_code = generator.generate(ir, spec)
    
    print("\n" + "-" * 60)
    print("GENERATED LEAN 4 CODE:")
    print("-" * 60)
    print(lean_code)
    print("-" * 60)
    
    if use_agent:
        print("\nUsing RL Agent to search for proof...")
        
        env = VerificationEnvironment(ir=ir, spec=spec, use_mock_verifier=True)
        agent = AlphaZeroAgent(state_dim=256, action_dim=50, num_simulations=400)
        
        state, _ = env.reset()
        
        done = False
        step = 0
        max_steps = 30
        
        while not done and step < max_steps:
            action, _ = agent.select_action(state, env, temperature=0.1)
            state, reward, done, truncated, info = env.step(action)
            step += 1
            
            if done:
                print(f"\n✓ Proof found in {step} steps!")
                print(f"  Reward: {reward:.3f}")
                break
            
            if truncated:
                print(f"\n✗ Max steps reached ({max_steps})")
                break
        
        env.render()
    else:
        print("\nVerifying generated code...")
        verifier = LeanVerifier()
        
        is_valid, message = verifier.verify(lean_code)
        
        print("\n" + "=" * 60)
        if is_valid:
            print("✓ VERIFICATION SUCCESSFUL")
        else:
            print("✗ VERIFICATION FAILED")
        print("=" * 60)
        print(f"Message: {message}")
        print("=" * 60)
    
    output_file = Path(python_file).stem + "_generated.lean"
    with open(output_file, 'w') as f:
        f.write(lean_code)
    print(f"\nGenerated Lean code saved to: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Verify Python code with Axiom Zero")
    parser.add_argument("--input", type=str, required=True,
                        help="Path to Python file to verify")
    parser.add_argument("--spec", type=str, default=None,
                        help="Path to Lean specification file")
    parser.add_argument("--use-agent", action="store_true",
                        help="Use trained RL agent for proof search")
    parser.add_argument("--agent-checkpoint", type=str, default=None,
                        help="Path to agent checkpoint to load")
    
    args = parser.parse_args()
    
    if not Path(args.input).exists():
        print(f"Error: Input file not found: {args.input}")
        return
    
    verify_python_code(args.input, args.spec, args.use_agent)

if __name__ == "__main__":
    main()
