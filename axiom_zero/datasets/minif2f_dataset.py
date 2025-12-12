from typing import List, Dict, Any, Optional
from pathlib import Path
import json
import requests
from axiom_zero.core.proof_state import ProofState, Goal

class MiniF2FDataset:
    """
    Backup dataset: miniF2F (Formal-to-Formal benchmark)
    Lean 4 version with mathematical olympiad problems
    """
    
    def __init__(
        self,
        data_path: str = "data/minif2f",
        download_if_missing: bool = True
    ):
        self.data_path = Path(data_path)
        self.download_if_missing = download_if_missing
        
        self.theorems: List[Dict[str, Any]] = []
        self.loaded = False
    
    def load(self) -> int:
        """Load miniF2F dataset"""
        
        if self.loaded:
            return len(self.theorems)
        
        if not self.data_path.exists():
            if self.download_if_missing:
                print("miniF2F dataset not found, downloading...")
                self._download_dataset()
            else:
                print("miniF2F dataset not found and download disabled")
                return 0
        
        self._load_problems()
        self.loaded = True
        
        return len(self.theorems)
    
    def _download_dataset(self):
        """Download miniF2F dataset from GitHub"""
        
        self.data_path.mkdir(parents=True, exist_ok=True)
        
        base_url = "https://raw.githubusercontent.com/openai/miniF2F/main/lean4"
        
        problem_sets = ["valid", "test"]
        
        for problem_set in problem_sets:
            print(f"Downloading {problem_set} set...")
            
            try:
                response = requests.get(f"{base_url}/{problem_set}.jsonl")
                
                if response.status_code == 200:
                    output_path = self.data_path / f"{problem_set}.jsonl"
                    with open(output_path, 'w') as f:
                        f.write(response.text)
                    print(f"✓ Downloaded {problem_set} set")
                else:
                    print(f"✗ Failed to download {problem_set} set")
            
            except Exception as e:
                print(f"Error downloading {problem_set}: {e}")
    
    def _load_problems(self):
        """Load problems from downloaded files"""
        
        for jsonl_file in self.data_path.glob("*.jsonl"):
            try:
                with open(jsonl_file, 'r') as f:
                    for line in f:
                        if line.strip():
                            problem = json.loads(line)
                            
                            theorem_data = {
                                "name": problem.get("name", "unknown"),
                                "statement": problem.get("formal_statement", ""),
                                "informal_statement": problem.get("informal_statement", ""),
                                "source": problem.get("source", "miniF2F"),
                                "difficulty": self._estimate_difficulty(problem)
                            }
                            
                            self.theorems.append(theorem_data)
            
            except Exception as e:
                print(f"Error loading {jsonl_file}: {e}")
        
        print(f"✓ Loaded {len(self.theorems)} problems from miniF2F")
    
    def _estimate_difficulty(self, problem: Dict[str, Any]) -> int:
        """Estimate problem difficulty"""
        
        if "olympiad" in problem.get("source", "").lower():
            return 4
        elif "amc" in problem.get("source", "").lower():
            return 3
        elif "algebra" in problem.get("name", "").lower():
            return 2
        else:
            return 3
    
    def to_proof_state(self, theorem_data: Dict[str, Any]) -> ProofState:
        """Convert problem to ProofState"""
        
        state = ProofState(
            theorem_statement=theorem_data["statement"],
            proof_context=[],
            goals=[Goal(goal_id=0, target=theorem_data["statement"])],
            available_tactics=[]
        )
        
        return state
    
    def get_theorem(self, index: int) -> Optional[Dict[str, Any]]:
        """Get problem by index"""
        if not self.loaded:
            self.load()
        
        if 0 <= index < len(self.theorems):
            return self.theorems[index]
        return None
    
    def __len__(self) -> int:
        return len(self.theorems)
    
    def __iter__(self):
        if not self.loaded:
            self.load()
        return iter(self.theorems)
    
    def __getitem__(self, index: int) -> Dict[str, Any]:
        return self.get_theorem(index)
