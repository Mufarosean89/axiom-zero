from typing import List, Dict, Any, Optional, Iterator
from pathlib import Path
import json
import random

from axiom_zero.core.proof_state import ProofState, Hypothesis, Goal, Tactic

try:
    from lean_dojo import LeanGitRepo, trace, Theorem
    LEANDOJO_AVAILABLE = True
except ImportError:
    LEANDOJO_AVAILABLE = False
    print("Warning: lean-dojo not installed")

class LeanDojoDataset:
    """
    Dataset loader for LeanDojo (150K+ theorems from Mathlib4)
    Source: https://leandojo.org/
    """
    
    def __init__(
        self,
        repo_path: Optional[str] = None,
        cache_path: str = "data/leandojo_cache.json",
        max_theorems: int = 150000
    ):
        if not LEANDOJO_AVAILABLE:
            raise RuntimeError("LeanDojo not installed. Run: pip install lean-dojo")
        
        self.repo_path = repo_path or "leanprover-community/mathlib4:lean-v4.3.0"
        self.cache_path = Path(cache_path)
        self.max_theorems = max_theorems
        
        self.theorems: List[Dict[str, Any]] = []
        self.loaded = False
    
    def load(self, force_reload: bool = False) -> int:
        """Load theorem dataset from LeanDojo"""
        
        if self.loaded and not force_reload:
            return len(self.theorems)
        
        if self.cache_path.exists() and not force_reload:
            print(f"Loading cached dataset from {self.cache_path}")
            with open(self.cache_path, 'r') as f:
                self.theorems = json.load(f)
            self.loaded = True
            return len(self.theorems)
        
        print(f"Loading LeanDojo dataset from {self.repo_path}")
        print("This may take several minutes...")
        
        try:
            repo = LeanGitRepo(self.repo_path)
            traced_repo = trace(repo)
            
            if traced_repo is None:
                print("Failed to trace repository")
                return 0
            
            all_theorems = traced_repo.get_traced_theorems()
            
            print(f"Found {len(all_theorems)} theorems, processing...")
            
            for i, thm in enumerate(all_theorems[:self.max_theorems]):
                theorem_data = {
                    "name": thm.theorem.full_name,
                    "statement": thm.theorem.statement,
                    "file_path": str(thm.theorem.file_path),
                    "is_completed": thm.is_completed(),
                    "tactics": self._extract_tactics(thm),
                    "difficulty": self._estimate_difficulty(thm)
                }
                self.theorems.append(theorem_data)
                
                if (i + 1) % 1000 == 0:
                    print(f"Processed {i + 1} theorems...")
            
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_path, 'w') as f:
                json.dump(self.theorems, f)
            
            print(f"✓ Loaded {len(self.theorems)} theorems")
            self.loaded = True
            
        except Exception as e:
            print(f"Error loading LeanDojo dataset: {e}")
            return 0
        
        return len(self.theorems)
    
    def _extract_tactics(self, traced_theorem) -> List[str]:
        """Extract tactics used in the proof"""
        tactics = []
        try:
            for step in traced_theorem.get_proof_steps():
                if hasattr(step, 'tactic'):
                    tactics.append(step.tactic)
        except:
            pass
        return tactics
    
    def _estimate_difficulty(self, traced_theorem) -> int:
        """Estimate theorem difficulty (1-5)"""
        tactics = self._extract_tactics(traced_theorem)
        
        if len(tactics) == 0:
            return 5
        elif len(tactics) <= 3:
            return 1
        elif len(tactics) <= 7:
            return 2
        elif len(tactics) <= 15:
            return 3
        elif len(tactics) <= 30:
            return 4
        else:
            return 5
    
    def get_theorem(self, index: int) -> Optional[Dict[str, Any]]:
        """Get theorem by index"""
        if not self.loaded:
            self.load()
        
        if 0 <= index < len(self.theorems):
            return self.theorems[index]
        return None
    
    def get_random_theorem(self) -> Optional[Dict[str, Any]]:
        """Get random theorem from dataset"""
        if not self.loaded:
            self.load()
        
        if self.theorems:
            return random.choice(self.theorems)
        return None
    
    def get_theorems_by_difficulty(self, difficulty: int) -> List[Dict[str, Any]]:
        """Get theorems of specific difficulty (1-5)"""
        if not self.loaded:
            self.load()
        
        return [thm for thm in self.theorems if thm["difficulty"] == difficulty]
    
    def to_proof_state(self, theorem_data: Dict[str, Any]) -> ProofState:
        """Convert theorem data to ProofState"""
        
        state = ProofState(
            theorem_statement=theorem_data["statement"],
            proof_context=[],
            goals=[Goal(goal_id=0, target=theorem_data["statement"])],
            available_tactics=[]
        )
        
        return state
    
    def __len__(self) -> int:
        return len(self.theorems)
    
    def __iter__(self) -> Iterator[Dict[str, Any]]:
        if not self.loaded:
            self.load()
        return iter(self.theorems)
    
    def __getitem__(self, index: int) -> Dict[str, Any]:
        return self.get_theorem(index)
    
    def get_curriculum_batches(self, batch_size: int = 100) -> List[List[Dict[str, Any]]]:
        """Get theorems organized by difficulty for curriculum learning"""
        if not self.loaded:
            self.load()
        
        batches = []
        
        for difficulty in range(1, 6):
            difficulty_theorems = self.get_theorems_by_difficulty(difficulty)
            
            for i in range(0, len(difficulty_theorems), batch_size):
                batch = difficulty_theorems[i:i + batch_size]
                batches.append(batch)
        
        return batches
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get dataset statistics"""
        if not self.loaded:
            self.load()
        
        completed = sum(1 for thm in self.theorems if thm["is_completed"])
        
        difficulty_counts = {i: 0 for i in range(1, 6)}
        for thm in self.theorems:
            difficulty_counts[thm["difficulty"]] += 1
        
        avg_tactics = sum(len(thm["tactics"]) for thm in self.theorems) / len(self.theorems) if self.theorems else 0
        
        return {
            "total_theorems": len(self.theorems),
            "completed_proofs": completed,
            "completion_rate": completed / len(self.theorems) if self.theorems else 0,
            "difficulty_distribution": difficulty_counts,
            "avg_tactics_per_proof": avg_tactics
        }
