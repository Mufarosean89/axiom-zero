# Axiom Zero Architecture

## System Overview

Axiom Zero is an RL-based formal verification compiler that automatically translates Python/PyTorch code into formally verified proofs in Lean 4.

## Core Components

### 1. Parser (`axiom_zero/parser/`)

**Purpose**: Convert Python/PyTorch source code into an intermediate representation (IR)

**Key Files**:

- `python_parser.py`: AST-based parser for Python code
- `ir.py`: Intermediate representation data structures

**Flow**:

```
Python Code → AST → IR → [Functions, Variables, Operations]
```

**Features**:

- Handles Python functions, control flow (if/while/for), operations
- Detects PyTorch operations (matmul, relu, etc.)
- Type inference for basic data types
- Preserves semantic structure for proof generation

### 2. RL Agent (`axiom_zero/agent/`)

**Purpose**: AlphaZero-style agent that learns to generate formal proofs

**Key Files**:

- `alphazero_agent.py`: Main agent with training loop
- `mcts.py`: Monte Carlo Tree Search implementation
- `neural_network.py`: Policy-value network architectures

**Architecture**:

```
State → Neural Network → (Policy, Value)
        ↓
     MCTS Search → Best Action (Proof Tactic)
```

**Components**:

- **ProofNetwork**: ResNet-style architecture with policy and value heads
- **MCTS**: Tree search with UCB exploration
- **ReplayBuffer**: Experience storage for training

**Training Process**:

1. Agent explores proof space via MCTS
2. Stores (state, policy, value) tuples
3. Trains network on collected data
4. Iteratively improves proof generation

### 3. Proof Generator (`axiom_zero/generator/`)

**Purpose**: Generate Lean 4 proof code from IR and tactics

**Key Files**:

- `lean_generator.py`: Converts IR to Lean 4 definitions and theorems
- `proof_tactics.py`: Lean tactic library and abstractions

**Tactics Supported**:

- `intro`: Introduce hypothesis
- `simp`: Simplification
- `ring`: Ring arithmetic solver
- `omega`: Integer arithmetic solver
- `refl`: Reflexivity
- `induction`: Inductive proofs
- `cases`: Case analysis

**Generation Pipeline**:

```
IR → Lean Function Definitions → Theorem Statements → Proof Tactics → Complete Lean File
```

### 4. Verifier (`axiom_zero/verifier/`)

**Purpose**: Verify generated Lean proofs for correctness

**Key Files**:

- `lean_verifier.py`: Interface to Lean 4 compiler

**Modes**:

- **Production Mode**: Calls actual Lean 4 compiler
- **Mock Mode**: Fast simulation for training

**Verification Reward**:

- Valid proof: +1.0 (with bonuses for difficulty and efficiency)
- Invalid proof: -1.0
- Timeout: -0.5
- Syntax error: -0.8

### 5. Training Environment (`axiom_zero/environment/`)

**Purpose**: Gymnasium-compatible RL environment for proof search

**Key Files**:

- `verification_env.py`: Main environment implementation
- `proof_state.py`: State encoding and goal analysis

**Environment Dynamics**:

```
State: [goal, hypotheses, tactics_applied] → Encoded vector (256-dim)
Action: Index into tactic library
Reward: Based on proof validity and progress
Done: When proof is complete or max steps reached
```

**State Encoding**:

- Goal complexity metrics
- Hypothesis count
- Tactic history
- Completion status

**Reward Shaping**:

- Successful proof: Base reward + difficulty bonus + efficiency bonus
- Invalid tactic: Small negative reward
- Progress towards solution: Small positive reward

## Data Flow

```
┌──────────────────┐
│  Python Code     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Parser (AST)    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  IR + Spec       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Environment     │◄──────┐
│  (Proof State)   │       │
└────────┬─────────┘       │
         │                 │
         ▼                 │
┌──────────────────┐       │
│  RL Agent        │       │
│  (MCTS + NN)     │       │
└────────┬─────────┘       │
         │                 │
         ▼                 │
┌──────────────────┐       │
│  Proof Tactic    │───────┘
│  (Action)        │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Lean Generator  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Lean Verifier   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Reward Signal   │
└──────────────────┘
```

## Training Loop

```python
for episode in range(num_episodes):
    state = env.reset()

    while not done:
        # MCTS search for best action
        action = agent.select_action(state, env)

        # Execute tactic in environment
        next_state, reward, done = env.step(action)

        # Store experience
        agent.store_game_data(state, policy, value)

        state = next_state

    # Train neural network
    agent.train()
```

## Key Innovations

### 1. Game-Based Proof Search

Treats proof generation as a game where the win condition is a valid, compiled Lean proof. This reframes verification from a human-expert task to an RL optimization problem.

### 2. AlphaZero Adaptation

- **State**: Proof goals, hypotheses, tactic history
- **Actions**: Lean tactics (intro, simp, ring, etc.)
- **Reward**: Binary (proof valid/invalid) + continuous (efficiency, difficulty)
- **Policy Network**: Learns which tactics work for which goal types
- **Value Network**: Estimates probability of successful proof completion

### 3. Hierarchical Proof Search

MCTS explores tactic sequences while the neural network guides exploration toward promising branches.

### 4. Mock Verifier for Training

Fast simulation mode allows rapid iteration during training without waiting for actual Lean compilation.

## Scalability Considerations

### Current Implementation

- State dim: 256
- Action dim: 50 (basic tactics)
- MCTS simulations: 800
- Training episodes: 1,000-10,000

### Production Scaling

- Increase state dim to 512+ for complex proofs
- Expand action space to 100+ tactics
- More MCTS simulations (1600+)
- Distributed training with Ray
- Curriculum learning (simple → complex proofs)

## Future Enhancements

1. **Coq Support**: Add Coq backend alongside Lean 4
2. **Proof Library**: Learn from existing formal proofs
3. **Multi-Step Verification**: Break large proofs into subgoals
4. **Attention Mechanisms**: Use Transformer for better state encoding
5. **Proof Repair**: Fix broken proofs via reinforcement learning
6. **Interactive Mode**: Human-in-the-loop proof guidance

## Dependencies

**Core**:

- PyTorch (neural networks)
- Gymnasium (RL environment)
- Lean 4 (verification)

**Training**:

- Ray (distributed training)
- TensorBoard (monitoring)
- NumPy (numerical operations)

**Development**:

- pytest (testing)
- black (formatting)
- mypy (type checking)
