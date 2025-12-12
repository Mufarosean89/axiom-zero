from enum import Enum
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

class TacticType(Enum):
    INTRO = "intro"
    APPLY = "apply"
    EXACT = "exact"
    REWRITE = "rewrite"
    SIMP = "simp"
    RING = "ring"
    OMEGA = "omega"
    INDUCTION = "induction"
    CASES = "cases"
    SPLIT = "split"
    CONSTRUCTOR = "constructor"
    ASSUMPTION = "assumption"
    REFLEXIVITY = "refl"
    SYMMETRY = "symm"
    TRANSITIVITY = "trans"
    CONTRADICTION = "contradiction"
    TRIVIAL = "trivial"

@dataclass
class ProofTactic:
    tactic_type: TacticType
    arguments: List[str] = None
    
    def __post_init__(self):
        if self.arguments is None:
            self.arguments = []
    
    def to_lean(self) -> str:
        tactic_str = self.tactic_type.value
        
        if self.arguments:
            args_str = " ".join(self.arguments)
            return f"{tactic_str} {args_str}"
        
        return tactic_str
    
    @staticmethod
    def intro(var_name: Optional[str] = None) -> 'ProofTactic':
        args = [var_name] if var_name else []
        return ProofTactic(TacticType.INTRO, args)
    
    @staticmethod
    def apply(theorem: str) -> 'ProofTactic':
        return ProofTactic(TacticType.APPLY, [theorem])
    
    @staticmethod
    def exact(term: str) -> 'ProofTactic':
        return ProofTactic(TacticType.EXACT, [term])
    
    @staticmethod
    def rewrite(equations: List[str]) -> 'ProofTactic':
        return ProofTactic(TacticType.REWRITE, equations)
    
    @staticmethod
    def simp(theorems: Optional[List[str]] = None) -> 'ProofTactic':
        args = theorems if theorems else []
        return ProofTactic(TacticType.SIMP, args)
    
    @staticmethod
    def ring() -> 'ProofTactic':
        return ProofTactic(TacticType.RING)
    
    @staticmethod
    def omega() -> 'ProofTactic':
        return ProofTactic(TacticType.OMEGA)
    
    @staticmethod
    def induction(var: str) -> 'ProofTactic':
        return ProofTactic(TacticType.INDUCTION, [var])
    
    @staticmethod
    def cases(var: str) -> 'ProofTactic':
        return ProofTactic(TacticType.CASES, [var])
    
    @staticmethod
    def reflexivity() -> 'ProofTactic':
        return ProofTactic(TacticType.REFLEXIVITY)

class TacticLibrary:
    
    @staticmethod
    def get_tactics_for_goal(goal_type: str) -> List[ProofTactic]:
        tactics_map = {
            "equality": [
                ProofTactic.reflexivity(),
                ProofTactic.ring(),
                ProofTactic.simp(),
            ],
            "arithmetic": [
                ProofTactic.omega(),
                ProofTactic.ring(),
                ProofTactic.simp(["Nat.add_comm", "Nat.mul_comm"]),
            ],
            "implication": [
                ProofTactic.intro(),
                ProofTactic.apply(""),
            ],
            "conjunction": [
                ProofTactic(TacticType.CONSTRUCTOR),
                ProofTactic(TacticType.SPLIT),
            ],
            "disjunction": [
                ProofTactic.cases(""),
            ],
            "inductive": [
                ProofTactic.induction(""),
            ]
        }
        
        return tactics_map.get(goal_type, [ProofTactic.simp()])
    
    @staticmethod
    def get_all_basic_tactics() -> List[ProofTactic]:
        return [
            ProofTactic(TacticType.INTRO),
            ProofTactic(TacticType.SIMP),
            ProofTactic(TacticType.REFLEXIVITY),
            ProofTactic(TacticType.RING),
            ProofTactic(TacticType.OMEGA),
            ProofTactic(TacticType.ASSUMPTION),
            ProofTactic(TacticType.CONSTRUCTOR),
            ProofTactic(TacticType.TRIVIAL),
        ]
