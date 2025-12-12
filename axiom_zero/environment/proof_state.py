import numpy as np
from typing import List, Dict, Any, Tuple
from axiom_zero.generator.proof_tactics import ProofTactic, TacticType, TacticLibrary

class ProofStateEncoder:
    
    def __init__(self, max_tactics: int = 100, embedding_dim: int = 256):
        self.max_tactics = max_tactics
        self.embedding_dim = embedding_dim
        
        self.tactic_to_idx = {
            tactic_type: idx for idx, tactic_type in enumerate(TacticType)
        }
        
        self.vocab = {
            "goal": 0,
            "hypothesis": 1,
            "variable": 2,
            "theorem": 3,
            "type": 4,
            "nat": 5,
            "int": 6,
            "real": 7,
            "bool": 8,
            "eq": 9,
            "add": 10,
            "mul": 11,
            "sub": 12,
            "div": 13,
        }
    
    def encode(self, proof_state: Dict[str, Any]) -> np.ndarray:
        state_vector = np.zeros(self.embedding_dim, dtype=np.float32)
        
        goal = proof_state.get("goal", "")
        hypotheses = proof_state.get("hypotheses", [])
        tactics_applied = proof_state.get("tactics_applied", [])
        
        state_vector[0] = len(hypotheses)
        state_vector[1] = len(tactics_applied)
        state_vector[2] = 1.0 if proof_state.get("is_complete", False) else 0.0
        
        for i, word in enumerate(goal.lower().split()[:50]):
            if word in self.vocab:
                idx = 3 + i
                if idx < self.embedding_dim:
                    state_vector[idx] = self.vocab[word] / len(self.vocab)
        
        for i, tactic in enumerate(tactics_applied[-10:]):
            if hasattr(tactic, 'tactic_type'):
                tactic_idx = self.tactic_to_idx.get(tactic.tactic_type, 0)
                idx = 100 + i
                if idx < self.embedding_dim:
                    state_vector[idx] = tactic_idx / len(self.tactic_to_idx)
        
        complexity_score = len(goal) / 1000.0 + len(hypotheses) * 0.1
        state_vector[200] = min(complexity_score, 1.0)
        
        return state_vector
    
    def encode_batch(self, proof_states: List[Dict[str, Any]]) -> np.ndarray:
        return np.array([self.encode(state) for state in proof_states])

class ProofGoalAnalyzer:
    
    @staticmethod
    def classify_goal(goal: str) -> str:
        goal_lower = goal.lower()
        
        if "=" in goal or "≡" in goal:
            return "equality"
        
        if any(op in goal_lower for op in ["nat", "int", "+", "-", "*", "/"]):
            return "arithmetic"
        
        if "→" in goal or "->" in goal or "implies" in goal_lower:
            return "implication"
        
        if "∧" in goal or "and" in goal_lower:
            return "conjunction"
        
        if "∨" in goal or "or" in goal_lower:
            return "disjunction"
        
        if "∀" in goal or "forall" in goal_lower:
            return "universal"
        
        if "∃" in goal or "exists" in goal_lower:
            return "existential"
        
        return "unknown"
    
    @staticmethod
    def extract_subgoals(goal: str) -> List[str]:
        subgoals = []
        
        if "∧" in goal or " and " in goal.lower():
            parts = goal.split("∧") if "∧" in goal else goal.lower().split(" and ")
            subgoals.extend([p.strip() for p in parts])
        else:
            subgoals.append(goal)
        
        return subgoals
    
    @staticmethod
    def compute_goal_difficulty(goal: str, hypotheses: List[str]) -> float:
        difficulty = 0.0
        
        difficulty += len(goal) / 100.0
        
        difficulty += max(0, 10 - len(hypotheses)) * 0.1
        
        complexity_indicators = ["forall", "exists", "∀", "∃", "→", "∧", "∨"]
        difficulty += sum(1 for ind in complexity_indicators if ind in goal) * 0.2
        
        return min(difficulty, 1.0)
