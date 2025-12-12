# Axiom Zero

**AlphaZero-style reinforcement learning system for automatic formal verification in Lean 4**

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)](https://pytorch.org/)
[![Lean](https://img.shields.io/badge/Lean-4.3.0-purple.svg)](https://leanprover.github.io/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Solving the formal verification talent bottleneck with deep reinforcement learning.

## 🚀 Quick Start

**Run in Google Colab** (no setup required):

- [Demo Notebook](Axiom_Zero_Colab.ipynb) - Interactive demos
- [Production Notebook](Axiom_Zero_Production.ipynb) - Full training pipeline

**Local installation**:

```bash
pip install -r requirements.txt
python START_HERE.py
```

See [QUICKSTART.md](QUICKSTART.md) for detailed guide.

## The Problem

Traditional formal verification requires rare expertise. Proving software correctness is slow, expensive, and limits adoption in critical infrastructure.

## The Solution

Axiom Zero treats proof generation as a game:

- **Input**: Python/PyTorch code + formal specification
- **Agent**: AlphaZero-style RL with Monte Carlo Tree Search
- **Win Condition**: Compiled, mathematically sound proof that code matches spec
- **Output**: Verified formal proof in Lean 4 or Coq

## Architecture

```
Python/PyTorch Code → AST Parser → Intermediate Representation
                                           ↓
                                    RL Agent (AlphaZero)
                                           ↓
                                    Proof Search (MCTS)
                                           ↓
                                    Lean 4 Generator
                                           ↓
                                    Verification Backend
                                           ↓
                                    Formal Proof ✓
```

## Components

1. **AST Parser** (`axiom_zero/parser/`): Parses Python/PyTorch into IR
2. **RL Agent** (`axiom_zero/agent/`): AlphaZero agent for proof search
3. **Proof Generator** (`axiom_zero/generator/`): Generates Lean 4 proofs
4. **Verification Backend** (`axiom_zero/verifier/`): Interfaces with Lean 4
5. **Training Environment** (`axiom_zero/environment/`): Gym environment for RL training

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Lean 4 + Mathlib4
python setup_lean4.py
```

## Quick Start

**End-to-End Verification:**

```bash
# Single function
python verify_e2e.py --input examples/safe_divide.py

# With trained models
python verify_e2e.py --input examples/safe_divide.py \
  --agent-checkpoint checkpoints_selfplay/agent_final.pt \
  --translator-model models/codet5_code2spec
```

**Training:**

```bash
# Train proof agent (AlphaZero-style)
python train_selfplay.py --config configs/selfplay.yaml

# Fine-tune translator (CodeT5)
python train_codet5.py --config configs/codet5_training.yaml
```

**Python API:**

```python
from axiom_zero import AxiomZero

axiom_zero = AxiomZero()
result = axiom_zero.verify_code(python_code)

if result['verified']:
    print("✓ Verified!")
```

See [END_TO_END_GUIDE.md](END_TO_END_GUIDE.md) for complete documentation.

## Use Cases

- **Nuclear Infrastructure**: Prove safety-critical control systems
- **Banking Systems**: Verify transaction correctness
- **International Treaties**: Provide provably safe code for treaties
- **High-Assurance Software**: Any system requiring mathematical guarantees

## Value Proposition

Axiom Zero solves the talent bottleneck by enabling traditional engineers to produce formally verified code without learning proof theory.
