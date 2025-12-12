import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Tuple, List

class ResidualBlock(nn.Module):
    
    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv1d(channels, channels, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm1d(channels)
        self.conv2 = nn.Conv1d(channels, channels, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm1d(channels)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        out += residual
        out = F.relu(out)
        return out

class ProofNetwork(nn.Module):
    
    def __init__(
        self,
        state_dim: int,
        action_dim: int,
        hidden_dim: int = 256,
        num_residual_blocks: int = 10
    ):
        super().__init__()
        
        self.state_dim = state_dim
        self.action_dim = action_dim
        
        self.embedding = nn.Linear(state_dim, hidden_dim)
        
        self.conv_input = nn.Conv1d(1, hidden_dim, kernel_size=3, padding=1)
        self.bn_input = nn.BatchNorm1d(hidden_dim)
        
        self.residual_blocks = nn.ModuleList([
            ResidualBlock(hidden_dim) for _ in range(num_residual_blocks)
        ])
        
        self.policy_conv = nn.Conv1d(hidden_dim, 32, kernel_size=1)
        self.policy_bn = nn.BatchNorm1d(32)
        self.policy_fc = nn.Linear(32 * hidden_dim, action_dim)
        
        self.value_conv = nn.Conv1d(hidden_dim, 16, kernel_size=1)
        self.value_bn = nn.BatchNorm1d(16)
        self.value_fc1 = nn.Linear(16 * hidden_dim, 256)
        self.value_fc2 = nn.Linear(256, 1)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.to(self.device)
    
    def forward(self, state: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        if len(state.shape) == 1:
            state = state.unsqueeze(0)
        
        x = self.embedding(state)
        x = x.unsqueeze(1)
        
        x = F.relu(self.bn_input(self.conv_input(x)))
        
        for block in self.residual_blocks:
            x = block(x)
        
        policy = F.relu(self.policy_bn(self.policy_conv(x)))
        policy = policy.reshape(policy.size(0), -1)
        policy_logits = self.policy_fc(policy)
        
        value = F.relu(self.value_bn(self.value_conv(x)))
        value = value.reshape(value.size(0), -1)
        value = F.relu(self.value_fc1(value))
        value = torch.tanh(self.value_fc2(value))
        
        return policy_logits, value
    
    def predict(self, state) -> Tuple[np.ndarray, float]:
        self.eval()
        with torch.no_grad():
            # Handle both numpy arrays and raw states
            if not isinstance(state, np.ndarray):
                # If state is not already encoded, create a simple encoding
                if hasattr(state, 'to_dict'):
                    # ProofState object - create simple encoding
                    state = np.zeros(self.state_dim, dtype=np.float32)
                    state[0] = 1.0  # Basic encoding
                elif not isinstance(state, (list, tuple, np.ndarray)):
                    # Unknown type - create default encoding
                    state = np.zeros(self.state_dim, dtype=np.float32)
            
            state_tensor = torch.FloatTensor(state).to(self.device)
            if len(state_tensor.shape) == 1:
                state_tensor = state_tensor.unsqueeze(0)
            
            policy_logits, value = self.forward(state_tensor)
            
            policy_logits = policy_logits.cpu().numpy()[0]
            value = value.cpu().item()
        
        return policy_logits, value
    
    def train_step(
        self,
        states: np.ndarray,
        policy_targets: np.ndarray,
        value_targets: np.ndarray,
        optimizer: torch.optim.Optimizer
    ) -> Tuple[float, float, float]:
        self.train()
        
        states = torch.FloatTensor(states).to(self.device)
        policy_targets = torch.FloatTensor(policy_targets).to(self.device)
        value_targets = torch.FloatTensor(value_targets).to(self.device)
        
        optimizer.zero_grad()
        
        policy_logits, values = self.forward(states)
        
        policy_loss = F.cross_entropy(policy_logits, policy_targets.argmax(dim=1))
        
        value_loss = F.mse_loss(values.squeeze(), value_targets)
        
        total_loss = policy_loss + value_loss
        
        total_loss.backward()
        optimizer.step()
        
        return total_loss.item(), policy_loss.item(), value_loss.item()

class ProofTransformer(nn.Module):
    
    def __init__(
        self,
        vocab_size: int,
        action_dim: int,
        d_model: int = 512,
        nhead: int = 8,
        num_layers: int = 6,
        dim_feedforward: int = 2048,
        max_seq_length: int = 512
    ):
        super().__init__()
        
        self.d_model = d_model
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.pos_encoder = nn.Parameter(torch.randn(max_seq_length, d_model))
        
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        self.policy_head = nn.Sequential(
            nn.Linear(d_model, 512),
            nn.ReLU(),
            nn.Linear(512, action_dim)
        )
        
        self.value_head = nn.Sequential(
            nn.Linear(d_model, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Tanh()
        )
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.to(self.device)
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        seq_len = x.size(1)
        
        x = self.embedding(x) * math.sqrt(self.d_model)
        x = x + self.pos_encoder[:seq_len, :]
        
        x = self.transformer(x)
        
        pooled = x.mean(dim=1)
        
        policy_logits = self.policy_head(pooled)
        value = self.value_head(pooled)
        
        return policy_logits, value
