from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum

@dataclass
class Hypothesis:
    name: str
    type_expr: str
    
    def __str__(self) -> str:
        return f"{self.name} : {self.type_expr}"

@dataclass
class Goal:
    goal_id: int
    target: str
    hypotheses: List[Hypothesis] = field(default_factory=list)
    
    def __str__(self) -> str:
        hyps_str = "\n".join(str(h) for h in self.hypotheses)
        return f"Goal {self.goal_id}:\n{hyps_str}\n⊢ {self.target}"

@dataclass
class Tactic:
    name: str
    arguments: List[str] = field(default_factory=list)
    
    def to_lean(self) -> str:
        if self.arguments:
            args_str = " ".join(self.arguments)
            return f"{self.name} {args_str}"
        return self.name
    
    def __str__(self) -> str:
        return self.to_lean()

@dataclass
class ProofState:
    """Current state in proof search"""
    theorem_statement: str
    proof_context: List[Hypothesis] = field(default_factory=list)
    goals: List[Goal] = field(default_factory=list)
    available_tactics: List[Tactic] = field(default_factory=list)
    
    is_complete: bool = False
    proof_steps: List[Tactic] = field(default_factory=list)
    
    def add_hypothesis(self, name: str, type_expr: str):
        self.proof_context.append(Hypothesis(name, type_expr))
    
    def add_goal(self, goal_id: int, target: str, hypotheses: List[Hypothesis] = None):
        if hypotheses is None:
            hypotheses = self.proof_context.copy()
        self.goals.append(Goal(goal_id, target, hypotheses))
    
    def apply_tactic(self, tactic: Tactic) -> 'ProofState':
        new_state = ProofState(
            theorem_statement=self.theorem_statement,
            proof_context=self.proof_context.copy(),
            goals=self.goals.copy(),
            available_tactics=self.available_tactics.copy(),
            proof_steps=self.proof_steps.copy() + [tactic]
        )
        
        if tactic.name == "intro":
            if new_state.goals:
                goal = new_state.goals[0]
                var_name = tactic.arguments[0] if tactic.arguments else "h"
                new_state.add_hypothesis(var_name, "assumption")
        
        elif tactic.name in ["refl", "trivial", "rfl"]:
            if new_state.goals:
                new_state.goals.pop(0)
        
        if len(new_state.goals) == 0:
            new_state.is_complete = True
        
        return new_state
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "theorem_statement": self.theorem_statement,
            "proof_context": [str(h) for h in self.proof_context],
            "goals": [str(g) for g in self.goals],
            "available_tactics": [str(t) for t in self.available_tactics],
            "is_complete": self.is_complete,
            "proof_steps": [str(t) for t in self.proof_steps]
        }
    
    def __str__(self) -> str:
        lines = [f"Theorem: {self.theorem_statement}"]
        if self.proof_context:
            lines.append("Context:")
            lines.extend(f"  {h}" for h in self.proof_context)
        if self.goals:
            lines.append("Goals:")
            lines.extend(str(g) for g in self.goals)
        if self.is_complete:
            lines.append("✓ Proof Complete")
        return "\n".join(lines)

@dataclass
class ProofTrajectory:
    """Complete trajectory of a proof attempt"""
    initial_state: ProofState
    states: List[ProofState] = field(default_factory=list)
    actions: List[Tactic] = field(default_factory=list)
    rewards: List[float] = field(default_factory=list)
    success: bool = False
    
    def add_step(self, state: ProofState, action: Tactic, reward: float):
        self.states.append(state)
        self.actions.append(action)
        self.rewards.append(reward)
    
    def mark_success(self):
        self.success = True
        if self.rewards:
            self.rewards[-1] = 1.0
    
    def to_training_data(self) -> List[tuple]:
        training_examples = []
        
        for i, (state, action) in enumerate(zip(self.states, self.actions)):
            cumulative_reward = sum(self.rewards[i:])
            training_examples.append((state, action, cumulative_reward))
        
        return training_examples
