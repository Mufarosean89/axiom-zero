# Axiom Zero - Quick Start Guide

## Installation (5 minutes)

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Install Lean 4 + Mathlib4

```bash
python setup_lean4.py
```

This will:

- Install Lean 4 via elan
- Clone Mathlib4 repository
- Build Mathlib4 (takes 10-30 minutes)

**Manual installation (if script fails):**

```bash
# Install Lean 4
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh

# Clone Mathlib4
mkdir lean_workspace
cd lean_workspace
git clone https://github.com/leanprover-community/mathlib4
cd mathlib4
lake build
```

## Usage

### Option 1: Quick Demo (Mock Verifier)

Train agent with fast mock verification:

```bash
python train.py --config configs/default.yaml --episodes 100
```

Verify Python code:

```bash
python verify.py --input examples/simple_add.py
```

### Option 2: Production Mode (Real Lean 4)

Train with actual Lean verification:

```bash
python train_with_leandojo.py --config configs/leandojo.yaml
```

Verify with trained agent:

```bash
python verify.py --input examples/simple_add.py --use-agent --agent-checkpoint checkpoints_leandojo/agent_final.pt
```

## Architecture

```
Python Code → Parser → IR → RL Agent (AlphaZero + MCTS)
                              ↓
                        Lean 4 Generator
                              ↓
                        LeanDojo Verifier
                              ↓
                         Reward Signal
```

## Key Differences: Mock vs LeanDojo

| Feature       | Mock Verifier     | LeanDojo Verifier      |
| ------------- | ----------------- | ---------------------- |
| Speed         | Fast (~1ms)       | Slower (~100ms-1s)     |
| Accuracy      | Approximate       | Exact                  |
| Lean Install  | Not needed        | Required               |
| Training Data | Synthetic         | Real Mathlib4 theorems |
| Use Case      | Development/Debug | Production             |

## Training Workflow

### Phase 1: Development (Mock)

```bash
# Fast iteration, verify system works
python train.py --episodes 500
```

### Phase 2: Production (LeanDojo)

```bash
# Real proofs, slower but accurate
python train_with_leandojo.py --episodes 5000
```

## Examples

### Example 1: Integer Addition

```python
# examples/simple_add.py
def add(a: int, b: int) -> int:
    return a + b
```

Verify:

```bash
python verify.py --input examples/simple_add.py
```

### Example 2: Matrix Operations

```python
# examples/matrix_multiply.py
import torch

def matmul(A: torch.Tensor, B: torch.Tensor) -> torch.Tensor:
    return torch.matmul(A, B)
```

Verify:

```bash
python verify.py --input examples/matrix_multiply.py --spec examples/matrix_multiply_spec.lean
```

## Troubleshooting

### "Lean not found"

```bash
export PATH="$HOME/.elan/bin:$PATH"
# Or add to ~/.bashrc or ~/.zshrc
```

### "LeanDojo import error"

```bash
pip install lean-dojo
```

### "Out of memory during training"

Edit config file:

```yaml
batch_size: 128 # Reduce from 256
hidden_dim: 128 # Reduce from 256
```

## Next Steps

1. **Verify system works**: Run quick demo with mock verifier
2. **Install Lean 4**: Run `python setup_lean4.py`
3. **Train on real proofs**: Run `python train_with_leandojo.py`
4. **Deploy**: Use trained agent for production verification

## Configuration Files

- `configs/default.yaml` - Mock verifier (fast development)
- `configs/leandojo.yaml` - Real Lean 4 (production)
- `configs/production.yaml` - Large-scale deployment

## Performance Expectations

| Mode            | Episodes | Time      | Success Rate |
| --------------- | -------- | --------- | ------------ |
| Mock (Dev)      | 500      | 30 min    | ~60%         |
| LeanDojo (Prod) | 1000     | 4-6 hours | ~40%         |
| Production      | 5000+    | 24+ hours | ~70%+        |

## Resources

- **Lean 4 Docs**: https://leanprover.github.io/lean4/doc/
- **LeanDojo**: https://leandojo.org
- **Mathlib4**: https://leanprover-community.github.io/mathlib4_docs/

## Support

Check `ARCHITECTURE.md` for system design details.
Check `USAGE.md` for comprehensive usage guide.
