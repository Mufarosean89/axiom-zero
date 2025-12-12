import numpy as np
from typing import List, Tuple, Dict, Any, Optional
import gymnasium as gym
from gymnasium import spaces

from axiom_zero.generator.proof_tactics import ProofTactic, TacticLibrary, TacticType
from axiom_zero.generator.lean_generator import LeanGenerator, ProofState
from axiom_zero.verifier.lean_verifier import LeanVerifier, MockLeanVerifier
from axiom_zero.environment.proof_state import ProofStateEncoder, ProofGoalAnalyzer
from axiom_zero.parser.ir import IntermediateRepresentation

class VerificationEnvironment(gym.Env):
    
    def __init__(
        self,
        ir: Optional[IntermediateRepresentation] = None,
        spec: Optional[str] = None,
        max_steps: int = 50,
        use_mock_verifier: bool = True,
        state_dim: int = 256
    ):
        super().__init__()
        
        self.ir = ir
        self.spec = spec
        self.max_steps = max_steps
        self.state_dim = state_dim
        
        self.lean_generator = LeanGenerator()
        self.verifier = MockLeanVerifier() if use_mock_verifier else LeanVerifier()
        self.encoder = ProofStateEncoder(embedding_dim=state_dim)
        self.goal_analyzer = ProofGoalAnalyzer()
        
        self.available_tactics = TacticLibrary.get_all_basic_tactics()
        self.action_space = spaces.Discrete(len(self.available_tactics) + 10)
        self.observation_space = spaces.Box(
            low=-1.0, high=1.0, shape=(state_dim,), dtype=np.float32
        )
        
        self.current_proof_state: Optional[ProofState] = None
        self.tactics_applied: List[ProofTactic] = []
        self.step_count = 0
        self.episode_reward = 0.0
        
        self.goal = ""
        self.hypotheses: List[str] = []
    
    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[np.ndarray, dict]:
        super().reset(seed=seed)
        
        if self.ir and self.spec:
            self.goal = self.spec
        else:
            self.goal = "∀ (n : ℕ), n + 0 = n"
        
        self.hypotheses = []
        self.current_proof_state = ProofState(goal=self.goal, hypotheses=self.hypotheses)
        self.tactics_applied = []
        self.step_count = 0
        self.episode_reward = 0.0
        
        state = self._get_state_vector()
        info = self._get_info()
        
        return state, info
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, dict]:
        self.step_count += 1
        
        tactic = self._action_to_tactic(action)
        
        if tactic is None:
            reward = -0.1
            state = self._get_state_vector()
            info = self._get_info()
            return state, reward, False, False, info
        
        self.tactics_applied.append(tactic)
        
        self.current_proof_state = self.current_proof_state.apply_tactic(tactic)
        
        reward, done = self._compute_reward_and_done()
        
        self.episode_reward += reward
        
        state = self._get_state_vector()
        info = self._get_info()
        
        truncated = self.step_count >= self.max_steps
        
        return state, reward, done, truncated, info
    
    def get_legal_actions(self, state: Any) -> List[int]:
        if isinstance(state, np.ndarray):
            proof_state_dict = self._state_vector_to_dict(state)
            goal_type = self.goal_analyzer.classify_goal(proof_state_dict.get("goal", ""))
        else:
            goal_type = self.goal_analyzer.classify_goal(self.goal)
        
        relevant_tactics = TacticLibrary.get_tactics_for_goal(goal_type)
        
        legal_actions = list(range(len(self.available_tactics)))
        
        return legal_actions
    
    def get_next_state(self, state: Any, action: int) -> np.ndarray:
        tactic = self._action_to_tactic(action)
        
        if tactic is None:
            return state if isinstance(state, np.ndarray) else self._get_state_vector()
        
        temp_tactics = self.tactics_applied.copy()
        temp_tactics.append(tactic)
        
        new_state_dict = {
            "goal": self.goal,
            "hypotheses": self.hypotheses,
            "tactics_applied": temp_tactics,
            "is_complete": False
        }
        
        return self.encoder.encode(new_state_dict)
    
    def get_terminal_value(self, state: Any) -> float:
        if isinstance(state, dict) and state.get("is_complete", False):
            return 1.0
        return 0.0
    
    def action_to_index(self, action: Any) -> int:
        if isinstance(action, int):
            return action
        
        if isinstance(action, ProofTactic):
            for i, tactic in enumerate(self.available_tactics):
                if tactic.tactic_type == action.tactic_type:
                    return i
        
        return 0
    
    def _get_state_vector(self) -> np.ndarray:
        state_dict = {
            "goal": self.goal,
            "hypotheses": self.hypotheses,
            "tactics_applied": self.tactics_applied,
            "is_complete": self.current_proof_state.is_complete if self.current_proof_state else False
        }
        
        return self.encoder.encode(state_dict)
    
    def _state_vector_to_dict(self, state: np.ndarray) -> Dict[str, Any]:
        return {
            "goal": self.goal,
            "hypotheses": self.hypotheses,
            "tactics_applied": self.tactics_applied,
            "is_complete": state[2] > 0.5 if len(state) > 2 else False
        }
    
    def _action_to_tactic(self, action: int) -> Optional[ProofTactic]:
        if action < len(self.available_tactics):
            return self.available_tactics[action]
        
        return None
    
    def _compute_reward_and_done(self) -> Tuple[float, bool]:
        lean_code = self._generate_current_proof()
        
        is_valid, message = self.verifier.verify(lean_code)
        
        if is_valid:
            difficulty = self.goal_analyzer.compute_goal_difficulty(self.goal, self.hypotheses)
            efficiency_bonus = max(0, (self.max_steps - self.step_count) / self.max_steps)
            reward = 1.0 + difficulty * 0.5 + efficiency_bonus * 0.3
            return reward, True
        
        if self.current_proof_state and self.current_proof_state.is_complete:
            return 0.5, True
        
        progress_reward = -0.01
        
        if self.step_count > 0:
            last_tactic = self.tactics_applied[-1]
            if last_tactic.tactic_type in [TacticType.INTRO, TacticType.SIMP]:
                progress_reward += 0.05
        
        return progress_reward, False
    
    def _generate_current_proof(self) -> str:
        proof_lines = [
            "import Mathlib.Tactic",
            "",
            f"theorem test_theorem : {self.goal} := by"
        ]
        
        for tactic in self.tactics_applied:
            proof_lines.append(f"  {tactic.to_lean()}")
        
        return "\n".join(proof_lines)
    
    def _get_info(self) -> Dict[str, Any]:
        return {
            "step_count": self.step_count,
            "tactics_applied": len(self.tactics_applied),
            "episode_reward": self.episode_reward,
            "goal": self.goal,
            "is_complete": self.current_proof_state.is_complete if self.current_proof_state else False
        }
    
    def render(self, mode: str = "human"):
        if mode == "human":
            print(f"\n=== Proof State (Step {self.step_count}) ===")
            print(f"Goal: {self.goal}")
            print(f"Hypotheses: {self.hypotheses}")
            print(f"Tactics Applied: {[t.to_lean() for t in self.tactics_applied]}")
            print(f"Episode Reward: {self.episode_reward:.3f}")
            print("=" * 50)
