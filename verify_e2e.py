#!/usr/bin/env python3
"""
End-to-end verification script using Axiom Zero
"""

import argparse
from pathlib import Path
import json

from axiom_zero.axiom_zero import AxiomZero

def main():
    parser = argparse.ArgumentParser(
        description="Axiom Zero: End-to-End Formal Verification"
    )
    parser.add_argument("--input", type=str, required=True,
                        help="Path to Python file to verify")
    parser.add_argument("--spec", type=str, default=None,
                        help="Optional Lean specification file")
    parser.add_argument("--agent-checkpoint", type=str, default=None,
                        help="Path to trained agent checkpoint")
    parser.add_argument("--translator-model", type=str, default=None,
                        help="Path to fine-tuned translator model")
    parser.add_argument("--output", type=str, default=None,
                        help="Output file for verification result")
    parser.add_argument("--max-steps", type=int, default=50,
                        help="Maximum proof search steps")
    parser.add_argument("--mock-verifier", action="store_true",
                        help="Use mock verifier (for development)")
    parser.add_argument("--show-trajectory", action="store_true",
                        help="Show proof search trajectory")
    parser.add_argument("--stats", action="store_true",
                        help="Show verification statistics")
    
    args = parser.parse_args()
    
    # Load Python code
    if not Path(args.input).exists():
        print(f"Error: Input file not found: {args.input}")
        return 1
    
    with open(args.input, 'r') as f:
        python_code = f.read()
    
    # Load specification if provided
    spec = None
    if args.spec and Path(args.spec).exists():
        with open(args.spec, 'r') as f:
            spec = f.read()
    
    # Initialize Axiom Zero
    axiom_zero = AxiomZero(
        translator_model_path=args.translator_model,
        proof_agent_checkpoint=args.agent_checkpoint,
        use_mock_verifier=args.mock_verifier
    )
    
    # Run verification
    result = axiom_zero.verify_code(
        python_code=python_code,
        spec=spec,
        max_proof_steps=args.max_steps,
        return_trajectory=args.show_trajectory
    )
    
    # Display results
    print("\n" + "=" * 60)
    print("VERIFICATION RESULT")
    print("=" * 60)
    print(f"Status: {'✓ VERIFIED' if result['verified'] else '✗ FAILED'}")
    print(f"Message: {result['message']}")
    print(f"Proof steps: {result['proof_steps']}")
    print(f"Translation: {result['translation_method']}")
    print("=" * 60)
    
    if result['lean_code']:
        print("\nGenerated Lean Code:")
        print("-" * 60)
        print(result['lean_code'])
        print("-" * 60)
    
    if result['proof']:
        print("\nGenerated Proof:")
        print("-" * 60)
        print(result['proof'])
        print("-" * 60)
    
    if args.show_trajectory and 'trajectory' in result:
        print("\nProof Search Trajectory:")
        print("-" * 60)
        trajectory = result['trajectory']
        print(f"States explored: {len(trajectory.states)}")
        print(f"Success: {trajectory.success}")
        print("-" * 60)
    
    # Show statistics
    if args.stats:
        stats = axiom_zero.get_statistics()
        print("\nStatistics:")
        print("-" * 60)
        print(json.dumps(stats, indent=2))
        print("-" * 60)
    
    # Export if requested
    if args.output:
        axiom_zero.export_verification(result, args.output)
    
    return 0 if result['verified'] else 1

if __name__ == "__main__":
    exit(main())
