import torch
import torch.nn.functional as F

def relu(x: torch.Tensor) -> torch.Tensor:
    return F.relu(x)

def linear_layer(x: torch.Tensor, weight: torch.Tensor, bias: torch.Tensor) -> torch.Tensor:
    return torch.matmul(x, weight) + bias

def simple_forward(x: torch.Tensor, w1: torch.Tensor, b1: torch.Tensor) -> torch.Tensor:
    h = linear_layer(x, w1, b1)
    return relu(h)
