import torch
import numpy as np
from typing import List, Tuple, Dict, Any, Optional
from collections import deque
import random

from axiom_zero.agent.mcts import MCTS
from axiom_zero.agent.neural_network import ProofNetwork

class ReplayBuffer:
    
    def __init__(self, capacity: int = 100000):
        self.buffer = deque(maxlen=capacity)
    
    def add(self, state: np.ndarray, policy: np.ndarray, value: float):
        self.buffer.append((state, policy, value))
    
    def sample(self, batch_size: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        batch = random.sample(self.buffer, min(batch_size, len(self.buffer)))
        
        states, policies, values = zip(*batch)
        
        return (
            np.array(states),
            np.array(policies),
            np.array(values)
        )
    
    def __len__(self) -> int:
        return len(self.buffer)

class AlphaZeroAgent:
    
    def __init__(
        self,
        state_dim: int,
        action_dim: int,
        hidden_dim: int = 256,
        num_residual_blocks: int = 10,
        num_simulations: int = 800,
        c_puct: float = 1.4,
        learning_rate: float = 0.001,
        batch_size: int = 256,
        replay_buffer_size: int = 100000
    ):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.batch_size = batch_size
        
        self.network = ProofNetwork(
            state_dim=state_dim,
            action_dim=action_dim,
            hidden_dim=hidden_dim,
            num_residual_blocks=num_residual_blocks
        )
        
        self.mcts = MCTS(
            neural_network=self.network,
            num_simulations=num_simulations,
            c_puct=c_puct
        )
        
        self.optimizer = torch.optim.Adam(
            self.network.parameters(),
            lr=learning_rate,
            weight_decay=1e-4
        )
        
        self.replay_buffer = ReplayBuffer(capacity=replay_buffer_size)
        
        self.training_step = 0
    
    def select_action(self, state: np.ndarray, environment, temperature: float = 1.0) -> Tuple[Any, List[float]]:
        self.mcts.temperature = temperature
        
        action, action_probs = self.mcts.search(state, environment)
        
        return action, action_probs
    
    def store_game_data(self, state: np.ndarray, policy: np.ndarray, value: float):
        self.replay_buffer.add(state, policy, value)
    
    def train(self, num_iterations: int = 1) -> Dict[str, float]:
        if len(self.replay_buffer) < self.batch_size:
            return {"total_loss": 0.0, "policy_loss": 0.0, "value_loss": 0.0}
        
        total_loss_sum = 0.0
        policy_loss_sum = 0.0
        value_loss_sum = 0.0
        
        for _ in range(num_iterations):
            states, policies, values = self.replay_buffer.sample(self.batch_size)
            
            total_loss, policy_loss, value_loss = self.network.train_step(
                states, policies, values, self.optimizer
            )
            
            total_loss_sum += total_loss
            policy_loss_sum += policy_loss
            value_loss_sum += value_loss
            
            self.training_step += 1
        
        return {
            "total_loss": total_loss_sum / num_iterations,
            "policy_loss": policy_loss_sum / num_iterations,
            "value_loss": value_loss_sum / num_iterations
        }
    
    def save_checkpoint(self, filepath: str):
        checkpoint = {
            "network_state_dict": self.network.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "training_step": self.training_step,
            "config": {
                "state_dim": self.state_dim,
                "action_dim": self.action_dim
            }
        }
        torch.save(checkpoint, filepath)
    
    def load_checkpoint(self, filepath: str):
        checkpoint = torch.load(filepath, map_location=self.network.device)
        self.network.load_state_dict(checkpoint["network_state_dict"])
        self.optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
        self.training_step = checkpoint["training_step"]
    
    def evaluate(self, state: np.ndarray) -> Tuple[np.ndarray, float]:
        return self.network.predict(state)
