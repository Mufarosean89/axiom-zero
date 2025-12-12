from typing import Dict, Optional, Any
from pathlib import Path

from axiom_zero.translation.hybrid_translator import HybridTranslator
from axiom_zero.agent.proof_agent import ProofAgent
from axiom_zero.core.proof_state import ProofState, Goal

# Handle LeanDojo import gracefully
try:
    from axiom_zero.verifier.leandojo_verifier import LeanDojoVerifier, LEANDOJO_AVAILABLE
except ImportError:
    print("Warning: Could not import LeanDojo verifier")
    LEANDOJO_AVAILABLE = False
    LeanDojoVerifier = None

class AxiomZero:
    """
    End-to-end formal verification system
    
    Complete pipeline:
    1. Translate Python code to Lean specification
    2. Search for proof using RL agent (AlphaZero-style)
    3. Verify with Lean compiler (WIN CONDITION)
    """
    
    def __init__(
        self,
        translator_model_path: Optional[str] = None,
        proof_agent_checkpoint: Optional[str] = None,
        use_mock_verifier: bool = False,
        state_dim: int = 256,
        action_dim: int = 100
    ):
        print("=" * 60)
        print("AXIOM ZERO - INITIALIZING")
        print("=" * 60)
        
        # 1. Code→Lean Translator
        print("\n[1/3] Loading translator...")
        self.translator = HybridTranslator(
            neural_model_path=translator_model_path,
            use_validation=True
        )
        print("[OK] Translator ready")
        
        # 2. RL Proof Agent
        print("\n[2/3] Loading proof agent...")
        self.proof_agent = ProofAgent(
            state_dim=state_dim,
            action_dim=action_dim,
            hidden_dim=512,
            num_residual_blocks=20,
            num_simulations=800
        )
        
        if proof_agent_checkpoint and Path(proof_agent_checkpoint).exists():
            self.proof_agent.load_checkpoint(proof_agent_checkpoint)
            print(f"[OK] Loaded checkpoint: {proof_agent_checkpoint}")
        else:
            print("[OK] Using untrained agent")
        
        # 3. Lean Compiler/Verifier
        print("\n[3/3] Loading verifier...")
        if use_mock_verifier or not LEANDOJO_AVAILABLE:
            from axiom_zero.verifier.lean_verifier import MockLeanVerifier
            self.verifier = MockLeanVerifier()
            print("[OK] Using mock verifier (for development)")
        else:
            self.verifier = LeanDojoVerifier()
            print("[OK] Using LeanDojo verifier (production)")
        
        print("\n" + "=" * 60)
        print("AXIOM ZERO READY")
        print("=" * 60 + "\n")
        
        self.verification_history = []
    
    def verify_code(
        self,
        python_code: str,
        spec: Optional[str] = None,
        max_proof_steps: int = 50,
        return_trajectory: bool = False
    ) -> Dict[str, Any]:
        """
        Complete verification pipeline
        
        Args:
            python_code: Python function to verify
            spec: Optional Lean specification (auto-generated if None)
            max_proof_steps: Maximum steps for proof search
            return_trajectory: Include proof search trajectory in result
            
        Returns:
            {
                'verified': bool,
                'lean_code': str,
                'proof': str,
                'translation_method': str,
                'proof_steps': int,
                'message': str
            }
        """
        
        print("\n" + "=" * 60)
        print("VERIFICATION PIPELINE")
        print("=" * 60)
        
        result = {
            'verified': False,
            'lean_code': None,
            'proof': None,
            'translation_method': None,
            'proof_steps': 0,
            'message': '',
            'python_code': python_code
        }
        
        # Step 1: Translate to Lean
        print("\n[Step 1] Translating Python -> Lean...")
        
        if spec:
            lean_theorem = spec
            result['translation_method'] = 'provided'
            print("[OK] Using provided specification")
        else:
            lean_spec, proof_skeleton = self.translator.translate(
                python_code,
                validate=True,
                return_proof=True
            )
            
            if not lean_spec:
                result['message'] = "Translation failed"
                print("[FAIL] Translation failed")
                return result
            
            lean_theorem = lean_spec
            result['translation_method'] = self.translator.stats.get('last_method', 'hybrid')
            print(f"[OK] Translation successful ({result['translation_method']})")
        
        result['lean_code'] = lean_theorem
        
        # Step 2: Search for proof (RL agent)
        print("\n[Step 2] Searching for proof (RL agent)...")
        
        initial_state = self._create_proof_state(lean_theorem)
        
        trajectory = self.proof_agent.search_proof(
            initial_state=initial_state,
            lean_compiler=self.verifier,
            max_steps=max_proof_steps,
            temperature=0.1
        )
        
        result['proof_steps'] = len(trajectory.states)
        
        if trajectory.success:
            print(f"[OK] Proof found in {result['proof_steps']} steps")
            
            proof_text = self._extract_proof_from_trajectory(trajectory)
            result['proof'] = proof_text
            
            # Step 3: Verify with Lean compiler (WIN CONDITION)
            print("\n[Step 3] Verifying with Lean compiler...")
            
            complete_lean_code = self._combine_theorem_and_proof(
                lean_theorem, proof_text
            )
            
            is_valid, message = self.verifier.verify(complete_lean_code)
            
            result['verified'] = is_valid
            result['message'] = message
            
            if is_valid:
                print("[OK] VERIFICATION SUCCESSFUL")
            else:
                print(f"[FAIL] Verification failed: {message}")
        else:
            result['message'] = "Proof search failed"
            print(f"[FAIL] Proof search failed after {result['proof_steps']} steps")
        
        if return_trajectory:
            result['trajectory'] = trajectory
        
        self.verification_history.append(result)
        
        print("\n" + "=" * 60)
        
        return result
    
    def _create_proof_state(self, lean_theorem: str) -> ProofState:
        """Create initial proof state from Lean theorem"""
        
        theorem_statement = self._extract_theorem_statement(lean_theorem)
        
        state = ProofState(
            theorem_statement=theorem_statement,
            proof_context=[],
            goals=[Goal(goal_id=0, target=theorem_statement)],
            available_tactics=[]
        )
        
        return state
    
    def _extract_theorem_statement(self, lean_code: str) -> str:
        """Extract theorem statement from Lean code"""
        
        for line in lean_code.split('\n'):
            if 'theorem' in line:
                if ':' in line:
                    parts = line.split(':')
                    if len(parts) > 1:
                        statement = parts[1].split(':=')[0].strip()
                        return statement
        
        return "∀ (n : ℤ), n = n"
    
    def _extract_proof_from_trajectory(self, trajectory) -> str:
        """Convert proof trajectory to Lean proof text"""
        
        proof_lines = []
        
        for state in trajectory.states:
            if state.proof_steps:
                for tactic in state.proof_steps:
                    proof_lines.append(f"  {tactic.to_lean()}")
        
        return '\n'.join(proof_lines) if proof_lines else "  rfl"
    
    def _combine_theorem_and_proof(self, theorem: str, proof: str) -> str:
        """Combine theorem and proof into complete Lean file"""
        
        if "import" not in theorem:
            complete_code = "import Mathlib.Tactic\n\n"
        else:
            complete_code = ""
        
        complete_code += theorem
        
        if ":= by" in theorem and "sorry" not in theorem:
            return complete_code
        
        if ":= by" in theorem:
            parts = theorem.split(":= by")
            complete_code = parts[0] + ":= by\n" + proof
        else:
            complete_code += "\n" + proof
        
        return complete_code
    
    def batch_verify(
        self,
        python_codes: list,
        specs: Optional[list] = None
    ) -> list:
        """Verify multiple functions"""
        
        results = []
        
        if specs is None:
            specs = [None] * len(python_codes)
        
        for i, (code, spec) in enumerate(zip(python_codes, specs)):
            print(f"\n{'='*60}")
            print(f"BATCH VERIFICATION [{i+1}/{len(python_codes)}]")
            print(f"{'='*60}")
            
            result = self.verify_code(code, spec)
            results.append(result)
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get verification statistics"""
        
        if not self.verification_history:
            return {"total_verifications": 0}
        
        total = len(self.verification_history)
        successful = sum(1 for r in self.verification_history if r['verified'])
        
        avg_steps = sum(r['proof_steps'] for r in self.verification_history) / total
        
        translation_methods = {}
        for r in self.verification_history:
            method = r.get('translation_method', 'unknown')
            translation_methods[method] = translation_methods.get(method, 0) + 1
        
        return {
            "total_verifications": total,
            "successful_verifications": successful,
            "success_rate": successful / total,
            "avg_proof_steps": avg_steps,
            "translation_methods": translation_methods,
            "translator_stats": self.translator.get_statistics(),
            "agent_stats": {
                "total_proofs_attempted": self.proof_agent.total_proofs_attempted,
                "successful_proofs": self.proof_agent.successful_proofs
            }
        }
    
    def save_checkpoint(self, filepath: str):
        """Save agent checkpoint"""
        self.proof_agent.save_checkpoint(filepath)
        print(f"✓ Checkpoint saved: {filepath}")
    
    def export_verification(self, result: Dict[str, Any], output_path: str):
        """Export verification result to file"""
        
        output_file = Path(output_path)
        
        with open(output_file, 'w') as f:
            f.write("-- Axiom Zero Verification Result\n")
            f.write(f"-- Status: {'✓ VERIFIED' if result['verified'] else '✗ FAILED'}\n")
            f.write(f"-- Proof steps: {result['proof_steps']}\n")
            f.write(f"-- Translation: {result['translation_method']}\n")
            f.write("\n")
            
            f.write("-- Original Python Code:\n")
            for line in result['python_code'].split('\n'):
                f.write(f"-- {line}\n")
            f.write("\n")
            
            if result['lean_code']:
                f.write(result['lean_code'])
                f.write("\n")
            
            if result['proof']:
                f.write("\n-- Proof:\n")
                f.write(result['proof'])
        
        print(f"✓ Verification exported to: {output_file}")
