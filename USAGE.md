# Axiom Zero Usage Guide

## Installation

```bash
pip install -r requirements.txt
```

For Lean 4 verification, install Lean 4:

```bash
curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh
```

## Quick Start

### 1. Verify a Simple Python Function

Create a Python file `my_function.py`:

```python
def add(a: int, b: int) -> int:
    return a + b
```

Run verification:

```bash
python verify.py --input my_function.py
```

This will:

- Parse the Python code
- Generate Lean 4 definitions
- Create a default specification
- Output the generated Lean code

### 2. Verify with Custom Specification

Create a Lean spec file `my_spec.lean`:

```lean
import Mathlib.Tactic

theorem add_commutative : ∀ (x y : ℤ), add x y = add y x := by
  sorry
```

Run verification with spec:

```bash
python verify.py --input my_function.py --spec my_spec.lean
```

### 3. Train the RL Agent

Start training with default configuration:

```bash
python train.py
```

Train with custom config:

```bash
python train.py --config configs/production.yaml --episodes 5000
```

Monitor training progress:

```bash
tensorboard --logdir checkpoints/
```

### 4. Use Trained Agent for Proof Search

```bash
python verify.py --input my_function.py --use-agent --agent-checkpoint checkpoints/agent_final.pt
```

## Examples

### Example 1: Integer Addition

**Python** (`examples/simple_add.py`):

```python
def add(a: int, b: int) -> int:
    return a + b
```

**Specification** (`examples/simple_add_spec.lean`):

```lean
theorem add_commutative : ∀ (x y : ℤ), add x y = add y x := by
  intro x y
  simp [add]
  ring
```

Run:

```bash
python verify.py --input examples/simple_add.py --spec examples/simple_add_spec.lean
```

### Example 2: Matrix Multiplication

**Python** (`examples/matrix_multiply.py`):

```python
import torch

def matrix_multiply(A: torch.Tensor, B: torch.Tensor) -> torch.Tensor:
    return torch.matmul(A, B)
```

**Specification** (`examples/matrix_multiply_spec.lean`):

```lean
theorem matrix_multiply_assoc :
  ∀ (A B C : Matrix ℝ),
  matrix_multiply (matrix_multiply A B) C =
  matrix_multiply A (matrix_multiply B C) := by
  intro A B C
  simp [matrix_multiply]
  rw [Matrix.mul_assoc]
```

Run:

```bash
python verify.py --input examples/matrix_multiply.py --spec examples/matrix_multiply_spec.lean
```

### Example 3: Neural Network Layer

**Python** (`examples/neural_network.py`):

```python
import torch
import torch.nn.functional as F

def relu(x: torch.Tensor) -> torch.Tensor:
    return F.relu(x)

def linear_layer(x: torch.Tensor, weight: torch.Tensor, bias: torch.Tensor) -> torch.Tensor:
    return torch.matmul(x, weight) + bias
```

Run:

```bash
python verify.py --input examples/neural_network.py
```

## Configuration

### Training Configuration (`configs/default.yaml`)

```yaml
state_dim: 256 # State vector dimension
action_dim: 50 # Number of available tactics
hidden_dim: 256 # Neural network hidden dimension
num_residual_blocks: 10 # ResNet blocks

num_simulations: 800 # MCTS simulations per move
c_puct: 1.4 # UCB exploration constant
learning_rate: 0.001 # Optimizer learning rate
batch_size: 256 # Training batch size

num_episodes: 1000 # Total training episodes
max_steps: 50 # Max steps per episode
```

### Production Configuration (`configs/production.yaml`)

For production deployments with actual Lean verification:

- Larger networks (512 hidden dim, 20 residual blocks)
- More MCTS simulations (1600)
- Longer training (10,000 episodes)
- Real Lean verifier (not mock)

## Advanced Usage

### Custom Tactics

Add custom tactics in `axiom_zero/generator/proof_tactics.py`:

```python
@staticmethod
def custom_tactic(arg: str) -> 'ProofTactic':
    return ProofTactic(TacticType.APPLY, [f"MyTheorem {arg}"])
```

### Custom Reward Function

Modify reward computation in `axiom_zero/environment/verification_env.py`:

```python
def _compute_reward_and_done(self) -> Tuple[float, bool]:
    # Custom reward logic
    if is_valid:
        custom_reward = base_reward * difficulty_multiplier
        return custom_reward, True
    return -0.1, False
```

### Distributed Training

Use Ray for distributed training:

```python
import ray
from ray import tune

ray.init()

tune.run(
    AxiomZeroTrainer,
    config={
        "num_episodes": 10000,
        "num_workers": 8
    }
)
```

## Testing

Run all tests:

```bash
python -m pytest tests/
```

Run specific test:

```bash
python -m pytest tests/test_parser.py -v
```

Test with coverage:

```bash
python -m pytest tests/ --cov=axiom_zero --cov-report=html
```

## Troubleshooting

### Lean Not Found

If you get "Lean executable not found":

1. Install Lean 4: `curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh`
2. Add to PATH: `export PATH=$PATH:~/.elan/bin`
3. Or use mock verifier: `use_mock_verifier: true` in config

### Out of Memory

If training runs out of memory:

- Reduce `batch_size` in config
- Reduce `state_dim` and `hidden_dim`
- Use gradient accumulation
- Enable mixed precision training

### Proof Search Times Out

If proof search is too slow:

- Reduce `num_simulations` in MCTS
- Use simpler proof goals initially
- Enable mock verifier for training
- Implement proof caching

### Training Not Converging

If agent doesn't learn:

- Increase `num_episodes`
- Adjust `learning_rate`
- Tune `c_puct` exploration parameter
- Add reward shaping
- Use curriculum learning (start with simple proofs)

## Performance Metrics

Track these metrics during training:

- **Success Rate**: % of proofs completed successfully
- **Average Reward**: Mean episode reward
- **Proof Length**: Average number of tactics used
- **Policy Loss**: Policy network training loss
- **Value Loss**: Value network training loss

## Best Practices

1. **Start Simple**: Begin with basic arithmetic proofs
2. **Curriculum Learning**: Gradually increase proof complexity
3. **Mock Training**: Use mock verifier for initial training
4. **Checkpoint Often**: Save every 100 episodes
5. **Monitor Metrics**: Use TensorBoard for visualization
6. **Test Regularly**: Validate on held-out proof examples
7. **Tune Hyperparameters**: Experiment with MCTS simulations, learning rate
8. **Use Production Config**: Switch to production.yaml for final deployment

## Resources

- Lean 4 Documentation: https://leanprover.github.io/lean4/doc/
- Mathlib Documentation: https://leanprover-community.github.io/mathlib4_docs/
- AlphaZero Paper: https://arxiv.org/abs/1712.01815
- Formal Verification Resources: https://www.cs.cmu.edu/~emc/

## Support

For issues, questions, or contributions, please see the project repository.
