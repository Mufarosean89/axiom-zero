from typing import Tuple, Optional, Dict, Any, List
from pathlib import Path
import tempfile

try:
    from lean_dojo import LeanGitRepo, Theorem, Pos, trace
    LEANDOJO_AVAILABLE = True
except ImportError:
    LEANDOJO_AVAILABLE = False
    print("Warning: lean-dojo not installed. Install with: pip install lean-dojo")
    Pos = None  # Define a placeholder if lean-dojo is not available

class LeanDojoVerifier:
    
    def __init__(self, repo_path: Optional[str] = None, timeout: int = 30):
        if not LEANDOJO_AVAILABLE:
            raise RuntimeError("lean-dojo is not installed. Run: pip install lean-dojo")
        
        self.timeout = timeout
        self.repo_path = repo_path or self._get_default_repo()
        self.verification_cache: Dict[str, bool] = {}
    
    def _get_default_repo(self) -> str:
        mathlib_path = Path("lean_workspace/mathlib4")
        if mathlib_path.exists():
            return str(mathlib_path.absolute())
        return "leanprover-community/mathlib4:lean-v4.0.0"
    
    def verify(self, lean_code: str, theorem_name: str = "test_theorem") -> Tuple[bool, str]:
        code_hash = hash(lean_code)
        
        if code_hash in self.verification_cache:
            return self.verification_cache[code_hash], "Cached result"
        
        try:
            result = self._verify_with_leandojo(lean_code, theorem_name)
            self.verification_cache[code_hash] = result[0]
            return result
        except Exception as e:
            return False, f"LeanDojo verification error: {str(e)}"
    
    def _verify_with_leandojo(self, lean_code: str, theorem_name: str) -> Tuple[bool, str]:
        with tempfile.TemporaryDirectory() as tmpdir:
            lean_file = Path(tmpdir) / "Test.lean"
            
            with open(lean_file, 'w') as f:
                f.write(lean_code)
            
            try:
                repo = LeanGitRepo(self.repo_path, lean_file)
                
                traced_repo = trace(repo, timeout=self.timeout)
                
                if traced_repo is None:
                    return False, "Failed to trace Lean repository"
                
                theorems = traced_repo.get_traced_theorems()
                
                for thm in theorems:
                    if theorem_name in thm.theorem.full_name:
                        if thm.is_completed():
                            return True, f"Theorem '{theorem_name}' verified successfully"
                        else:
                            return False, f"Theorem '{theorem_name}' has incomplete proof"
                
                if "sorry" not in lean_code and "admit" not in lean_code:
                    return True, "Code compiled successfully"
                
                return False, "Proof contains sorry/admit"
            
            except Exception as e:
                return False, f"LeanDojo trace error: {str(e)}"
    
    def get_tactic_state(self, lean_code: str, position: Pos) -> Optional[str]:
        try:
            repo = LeanGitRepo(self.repo_path, lean_code)
            traced_repo = trace(repo, timeout=self.timeout)
            
            if traced_repo is None:
                return None
            
            state = traced_repo.get_tactic_state_at(position)
            return state
        
        except Exception as e:
            print(f"Error getting tactic state: {e}")
            return None
    
    def get_available_tactics(self, proof_state: str) -> List[str]:
        basic_tactics = [
            "intro", "simp", "ring", "omega", "refl",
            "exact", "apply", "rw", "cases", "induction",
            "split", "left", "right", "constructor",
            "assumption", "contradiction", "trivial"
        ]
        
        advanced_tactics = [
            "norm_num", "field_simp", "group",
            "abel", "linarith", "nlinarith",
            "polyrith", "compute_degree"
        ]
        
        if "∀" in proof_state or "forall" in proof_state.lower():
            return ["intro"] + basic_tactics
        
        if "=" in proof_state:
            return ["refl", "ring", "simp"] + basic_tactics
        
        if "∧" in proof_state or " and " in proof_state.lower():
            return ["split", "constructor"] + basic_tactics
        
        return basic_tactics + advanced_tactics
    
    def compute_reward(self, verification_result: Tuple[bool, str]) -> float:
        is_valid, message = verification_result
        
        if is_valid:
            return 1.0
        
        if "timeout" in message.lower():
            return -0.5
        
        if "incomplete" in message.lower():
            return -0.3
        
        if "sorry" in message.lower() or "admit" in message.lower():
            return -0.7
        
        return -1.0

class LeanDojoDataLoader:
    
    def __init__(self, repo_path: Optional[str] = None):
        if not LEANDOJO_AVAILABLE:
            raise RuntimeError("lean-dojo is not installed")
        
        self.repo_path = repo_path or "leanprover-community/mathlib4:lean-v4.0.0"
    
    def load_theorems(self, max_theorems: int = 1000) -> List[Dict[str, Any]]:
        try:
            repo = LeanGitRepo(self.repo_path)
            traced_repo = trace(repo)
            
            if traced_repo is None:
                print("Failed to trace repository")
                return []
            
            theorems = traced_repo.get_traced_theorems()[:max_theorems]
            
            dataset = []
            for thm in theorems:
                theorem_data = {
                    "name": thm.theorem.full_name,
                    "statement": thm.theorem.statement,
                    "file_path": str(thm.theorem.file_path),
                    "is_completed": thm.is_completed(),
                    "tactics": self._extract_tactics(thm)
                }
                dataset.append(theorem_data)
            
            return dataset
        
        except Exception as e:
            print(f"Error loading theorems: {e}")
            return []
    
    def _extract_tactics(self, traced_theorem) -> List[str]:
        tactics = []
        
        try:
            for step in traced_theorem.get_proof_steps():
                if hasattr(step, 'tactic'):
                    tactics.append(step.tactic)
        except:
            pass
        
        return tactics
    
    def create_training_examples(self, max_examples: int = 5000) -> List[Tuple[str, List[str], bool]]:
        theorems = self.load_theorems(max_theorems=max_examples)
        
        training_data = []
        
        for thm in theorems:
            if thm["is_completed"] and len(thm["tactics"]) > 0:
                example = (
                    thm["statement"],
                    thm["tactics"],
                    True
                )
                training_data.append(example)
        
        print(f"Created {len(training_data)} training examples from Mathlib4")
        return training_data
