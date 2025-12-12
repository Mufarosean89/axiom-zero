import torch
import torch.nn as nn
import numpy as np
from typing import List, Tuple, Optional
from collections import deque
import random

from axiom_zero.core.proof_state import ProofState, Tactic, ProofTrajectory
from axiom_zero.agent.mcts import MCTS
from axiom_zero.agent.neural_network import ProofNetwork

class ReplayBuffer:
    """Experience replay buffer for storing proof trajectories"""
    
    def __init__(self, capacity: int = 100000):
        self.buffer = deque(maxlen=capacity)
        self.successful_proofs = deque(maxlen=capacity // 10)
    
    def add_trajectory(self, trajectory: ProofTrajectory):
        training_data = trajectory.to_training_data()
        
        for state, action, reward in training_data:
            self.buffer.append((state, action, reward))
        
        if trajectory.success:
            self.successful_proofs.append(trajectory)
    
    def sample(self, batch_size: int) -> Tuple[List, List, List]:
        if len(self.buffer) < batch_size:
            batch_size = len(self.buffer)
        
        batch = random.sample(list(self.buffer), batch_size)
        states, actions, rewards = zip(*batch)
        
        return list(states), list(actions), list(rewards)
    
    def get_successful_proofs(self) -> List[ProofTrajectory]:
        return list(self.successful_proofs)
    
    def __len__(self) -> int:
        return len(self.buffer)

class ProofAgent:
    """AlphaZero-style proof agent"""
    
    def __init__(
        self,
        state_dim: int = 256,
        action_dim: int = 100,
        hidden_dim: int = 512,
        num_residual_blocks: int = 20,
        num_simulations: int = 800,
        c_puct: float = 1.4,
        learning_rate: float = 0.001,
        batch_size: int = 256,
        replay_buffer_size: int = 100000
    ):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.batch_size = batch_size
        
        self.policy_network = ProofNetwork(
            state_dim=state_dim,
            action_dim=action_dim,
            hidden_dim=hidden_dim,
            num_residual_blocks=num_residual_blocks
        )
        
        self.value_network = self.policy_network
        
        self.mcts = MCTS(
            neural_network=self.policy_network,
            num_simulations=num_simulations,
            c_puct=c_puct
        )
        
        self.optimizer = torch.optim.Adam(
            self.policy_network.parameters(),
            lr=learning_rate,
            weight_decay=1e-4
        )
        
        self.replay_buffer = ReplayBuffer(capacity=replay_buffer_size)
        
        self.training_step = 0
        self.total_proofs_attempted = 0
        self.successful_proofs = 0
    
    def search_proof(
        self,
        initial_state: ProofState,
        lean_compiler,
        max_steps: int = 50,
        temperature: float = 1.0
    ) -> ProofTrajectory:
        """
        Search for a proof using MCTS with neural guidance
        
        Returns:
            ProofTrajectory with states, actions, rewards, and success flag
        """
        trajectory = ProofTrajectory(initial_state=initial_state)
        
        current_state = initial_state
        self.total_proofs_attempted += 1
        
        for step in range(max_steps):
            if current_state.is_complete:
                is_valid, message = lean_compiler.verify(
                    self._state_to_lean_code(current_state)
                )
                
                if is_valid:
                    reward = 1.0
                    trajectory.add_step(current_state, None, reward)
                    trajectory.mark_success()
                    self.successful_proofs += 1
                    break
                else:
                    reward = -0.5
                    trajectory.add_step(current_state, None, reward)
                    break
            
            available_tactics = self._get_available_tactics(current_state)
            
            if not available_tactics:
                trajectory.add_step(current_state, None, -1.0)
                break
            
            action = self._select_action_mcts(current_state, available_tactics, temperature)
            
            next_state = current_state.apply_tactic(action)
            
            intermediate_reward = self._compute_intermediate_reward(current_state, next_state)
            
            trajectory.add_step(current_state, action, intermediate_reward)
            
            current_state = next_state
        
        if not trajectory.success and len(trajectory.states) == max_steps:
            trajectory.rewards[-1] = -1.0
        
        return trajectory
    
    def _select_action_mcts(
        self,
        state: ProofState,
        available_tactics: List[Tactic],
        temperature: float = 1.0
    ) -> Tactic:
        """Use MCTS to select best tactic"""
        
        class MCTSEnvironment:
            def __init__(self, tactics):
                self.tactics = tactics
            
            def get_legal_actions(self, s):
                return list(range(len(self.tactics)))
            
            def get_next_state(self, s, action):
                if isinstance(s, ProofState):
                    return s.apply_tactic(self.tactics[action])
                return s
            
            def get_terminal_value(self, s):
                if isinstance(s, ProofState) and s.is_complete:
                    return 1.0
                return 0.0
            
            def action_to_index(self, action):
                return action
        
        env = MCTSEnvironment(available_tactics)
        
        self.mcts.temperature = temperature
        action_idx, _ = self.mcts.search(state, env)
        
        if action_idx is None or action_idx >= len(available_tactics):
            return random.choice(available_tactics)
        
        return available_tactics[action_idx]
    
    def _get_available_tactics(self, state: ProofState) -> List[Tactic]:
        """Get available tactics for current proof state"""
        
        if state.available_tactics:
            return state.available_tactics
        
        basic_tactics = [
            Tactic("intro"),
            Tactic("simp"),
            Tactic("refl"),
            Tactic("ring"),
            Tactic("omega"),
            Tactic("rw", ["h"]),
            Tactic("apply", ["h"]),
            Tactic("exact", ["h"]),
            Tactic("constructor"),
            Tactic("cases", ["h"]),
            Tactic("split"),
            Tactic("left"),
            Tactic("right"),
            Tactic("assumption"),
            Tactic("trivial")
        ]
        
        if state.goals:
            goal = state.goals[0]
            
            if "∀" in goal.target or "forall" in goal.target.lower():
                return [Tactic("intro")] + basic_tactics
            
            if "=" in goal.target or "≡" in goal.target:
                return [Tactic("refl"), Tactic("ring"), Tactic("simp")] + basic_tactics
            
            if "∧" in goal.target or " and " in goal.target.lower():
                return [Tactic("constructor"), Tactic("split")] + basic_tactics
        
        return basic_tactics
    
    def _compute_intermediate_reward(self, old_state: ProofState, new_state: ProofState) -> float:
        """Compute reward for intermediate steps"""
        
        if new_state.is_complete:
            return 0.5
        
        if len(new_state.goals) < len(old_state.goals):
            return 0.1
        
        return -0.01
    
    def _state_to_lean_code(self, state: ProofState) -> str:
        """Convert proof state to Lean code for verification"""
        lines = ["import Mathlib.Tactic", ""]
        lines.append(f"theorem test_theorem : {state.theorem_statement} := by")
        
        for tactic in state.proof_steps:
            lines.append(f"  {tactic.to_lean()}")
        
        return "\n".join(lines)
    
    def train(self, num_iterations: int = 1) -> dict:
        """Train the policy and value networks"""
        
        if len(self.replay_buffer) < self.batch_size:
            return {"total_loss": 0.0, "policy_loss": 0.0, "value_loss": 0.0}
        
        total_loss_sum = 0.0
        policy_loss_sum = 0.0
        value_loss_sum = 0.0
        
        for _ in range(num_iterations):
            states, actions, rewards = self.replay_buffer.sample(self.batch_size)
            
            state_encodings = self._encode_states(states)
            action_targets = self._encode_actions(actions)
            value_targets = np.array(rewards, dtype=np.float32)
            
            total_loss, policy_loss, value_loss = self.policy_network.train_step(
                state_encodings, action_targets, value_targets, self.optimizer
            )
            
            total_loss_sum += total_loss
            policy_loss_sum += policy_loss
            value_loss_sum += value_loss
            
            self.training_step += 1
        
        return {
            "total_loss": total_loss_sum / num_iterations,
            "policy_loss": policy_loss_sum / num_iterations,
            "value_loss": value_loss_sum / num_iterations,
            "success_rate": self.successful_proofs / max(1, self.total_proofs_attempted)
        }
    
    def _encode_states(self, states: List[ProofState]) -> np.ndarray:
        """Encode proof states as vectors"""
        encodings = []
        
        for state in states:
            encoding = np.zeros(self.state_dim, dtype=np.float32)
            
            encoding[0] = len(state.proof_context)
            encoding[1] = len(state.goals)
            encoding[2] = len(state.proof_steps)
            encoding[3] = 1.0 if state.is_complete else 0.0
            
            theorem_hash = hash(state.theorem_statement) % 1000
            encoding[4] = theorem_hash / 1000.0
            
            encodings.append(encoding)
        
        return np.array(encodings)
    
    def _encode_actions(self, actions: List[Tactic]) -> np.ndarray:
        """Encode tactics as one-hot vectors"""
        action_encodings = []
        
        tactic_map = {
            "intro": 0, "simp": 1, "refl": 2, "ring": 3, "omega": 4,
            "rw": 5, "apply": 6, "exact": 7, "constructor": 8, "cases": 9,
            "split": 10, "left": 11, "right": 12, "assumption": 13, "trivial": 14
        }
        
        for action in actions:
            encoding = np.zeros(self.action_dim, dtype=np.float32)
            
            tactic_idx = tactic_map.get(action.name, 0)
            encoding[tactic_idx] = 1.0
            
            action_encodings.append(encoding)
        
        return np.array(action_encodings)
    
    def save_checkpoint(self, filepath: str):
        """Save agent checkpoint"""
        checkpoint = {
            "policy_network_state_dict": self.policy_network.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "training_step": self.training_step,
            "total_proofs": self.total_proofs_attempted,
            "successful_proofs": self.successful_proofs,
            "config": {
                "state_dim": self.state_dim,
                "action_dim": self.action_dim
            }
        }
        torch.save(checkpoint, filepath)
    
    def load_checkpoint(self, filepath: str):
        """Load agent checkpoint"""
        checkpoint = torch.load(filepath, map_location=self.policy_network.device)
        self.policy_network.load_state_dict(checkpoint["policy_network_state_dict"])
        self.optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
        self.training_step = checkpoint["training_step"]
        self.total_proofs_attempted = checkpoint.get("total_proofs", 0)
        self.successful_proofs = checkpoint.get("successful_proofs", 0)
