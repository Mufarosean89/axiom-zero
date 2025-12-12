# Axiom Zero: End-to-End Usage Guide

## Complete Pipeline Overview

Axiom Zero provides a fully automated pipeline for formal verification:

```
Python Code → Translation → Proof Search → Verification → ✓ Proven Safe
```

## Quick Start

### 1. Basic Usage

```python
from axiom_zero import AxiomZero

# Initialize
axiom_zero = AxiomZero()

# Verify Python function
code = """
def add(a: int, b: int) -> int:
    return a + b
"""

result = axiom_zero.verify_code(code)

if result['verified']:
    print("✓ Code verified!")
    print(result['lean_code'])
    print(result['proof'])
else:
    print("✗ Verification failed:", result['message'])
```

### 2. Command-Line Interface

```bash
# Verify a Python file
python verify_e2e.py --input examples/safe_divide.py

# With custom specification
python verify_e2e.py --input examples/safe_divide.py --spec examples/safe_divide_spec.lean

# With trained agent
python verify_e2e.py --input examples/safe_divide.py --agent-checkpoint checkpoints_selfplay/agent_final.pt

# With fine-tuned translator
python verify_e2e.py --input examples/safe_divide.py --translator-model models/codet5_code2spec
```

## Complete Example: Safe Division

### Python Code

```python
from typing import Optional

def safe_divide(x: int, y: int) -> Optional[int]:
    """Returns x/y if y != 0, else None"""
    if y == 0:
        return None
    return x // y
```

### Generated Lean Specification

```lean
import Mathlib.Tactic

def safe_divide (x y : ℤ) : Option ℤ :=
  if y = 0 then none else some (x / y)

theorem safe_divide_correct (x y : ℤ) :
  (y ≠ 0 → safe_divide x y = some (x / y)) ∧
  (y = 0 → safe_divide x y = none) := by
  constructor
  · intro h_nonzero
    simp [safe_divide]
    rw [if_neg h_nonzero]
  · intro h_zero
    simp [safe_divide]
    rw [if_pos h_zero]
```

### Run Verification

```bash
python verify_e2e.py --input examples/safe_divide.py --spec examples/safe_divide_spec.lean
```

**Output:**

```
============================================================
AXIOM ZERO - INITIALIZING
============================================================

[1/3] Loading translator...
✓ Translator ready

[2/3] Loading proof agent...
✓ Using untrained agent

[3/3] Loading verifier...
✓ Using LeanDojo verifier (production)

============================================================
AXIOM ZERO READY
============================================================

============================================================
VERIFICATION PIPELINE
============================================================

[Step 1] Translating Python → Lean...
✓ Using provided specification

[Step 2] Searching for proof (RL agent)...
✓ Proof found in 8 steps

[Step 3] Verifying with Lean compiler...
✓ VERIFICATION SUCCESSFUL

============================================================

============================================================
VERIFICATION RESULT
============================================================
Status: ✓ VERIFIED
Message: Verification successful
Proof steps: 8
Translation: provided
============================================================
```

## API Reference

### AxiomZero Class

```python
class AxiomZero:
    def __init__(
        self,
        translator_model_path: Optional[str] = None,
        proof_agent_checkpoint: Optional[str] = None,
        use_mock_verifier: bool = False,
        state_dim: int = 256,
        action_dim: int = 100
    )

    def verify_code(
        self,
        python_code: str,
        spec: Optional[str] = None,
        max_proof_steps: int = 50,
        return_trajectory: bool = False
    ) -> Dict[str, Any]

    def batch_verify(
        self,
        python_codes: list,
        specs: Optional[list] = None
    ) -> list

    def get_statistics(self) -> Dict[str, Any]

    def save_checkpoint(self, filepath: str)

    def export_verification(
        self,
        result: Dict[str, Any],
        output_path: str
    )
```

## Advanced Usage

### Batch Verification

```python
from axiom_zero import AxiomZero

axiom_zero = AxiomZero()

codes = [
    "def add(a, b): return a + b",
    "def mul(a, b): return a * b",
    "def max_val(a, b): return max(a, b)"
]

results = axiom_zero.batch_verify(codes)

for i, result in enumerate(results):
    print(f"Function {i+1}: {'✓' if result['verified'] else '✗'}")
```

### With Trained Models

```python
axiom_zero = AxiomZero(
    translator_model_path="models/codet5_code2spec",
    proof_agent_checkpoint="checkpoints_selfplay/agent_final.pt",
    use_mock_verifier=False
)

result = axiom_zero.verify_code(complex_code)
```

### Export Results

```python
result = axiom_zero.verify_code(code)

axiom_zero.export_verification(result, "verification_output.lean")
```

### Get Statistics

```python
stats = axiom_zero.get_statistics()

print(f"Success rate: {stats['success_rate']:.1%}")
print(f"Average proof steps: {stats['avg_proof_steps']:.1f}")
print(f"Translator stats: {stats['translator_stats']}")
```

## Pipeline Details

### Phase 1: Translation

**Methods:**

1. **Rule-based**: Fast, deterministic (simple patterns)
2. **Neural (CodeT5)**: Flexible, learned (complex cases)
3. **Hybrid**: Tries rule-based first, falls back to neural

**Result:** Lean specification with theorem statement

### Phase 2: Proof Search

**Algorithm:** AlphaZero-style RL with MCTS

**Process:**

1. Start with theorem goal
2. MCTS explores tactic sequences
3. Neural network guides search
4. Find valid proof or timeout

**Result:** Sequence of tactics forming complete proof

### Phase 3: Verification

**Verifier:** Lean 4 compiler (via LeanDojo)

**Win Condition:**

- Proof compiles without errors
- All goals discharged
- Theorem statement proven

**Result:** Boolean verification + compiled Lean code

## Command-Line Options

```bash
python verify_e2e.py [OPTIONS]

Required:
  --input PATH              Python file to verify

Optional:
  --spec PATH               Lean specification file
  --agent-checkpoint PATH   Trained agent checkpoint
  --translator-model PATH   Fine-tuned translator model
  --output PATH             Export verification result
  --max-steps N             Maximum proof search steps (default: 50)
  --mock-verifier           Use mock verifier (fast, for dev)
  --show-trajectory         Show proof search trajectory
  --stats                   Show verification statistics
```

## Examples

See `examples/` directory:

1. **safe_divide.py** - Division by zero safety
2. **complete_examples.py** - 10 common patterns:
   - Arithmetic operations
   - Conditional logic
   - List operations
   - Recursive functions
   - Safety checks

## Troubleshooting

### Translation Fails

**Issue:** "Translation failed"

**Solutions:**

1. Simplify code (remove complex constructs)
2. Add docstring explaining function purpose
3. Use custom specification with `--spec`
4. Fine-tune translator on similar examples

### Proof Search Fails

**Issue:** "Proof search failed after N steps"

**Solutions:**

1. Increase `--max-steps`
2. Use trained agent checkpoint
3. Simplify specification
4. Break into smaller theorems

### Verification Fails

**Issue:** "Verification failed: [Lean error]"

**Solutions:**

1. Check Lean syntax in specification
2. Ensure imports are correct
3. Verify tactics are valid for goal
4. Use mock verifier to debug

## Performance Tips

### Speed Up Verification

1. **Use mock verifier** for development:

   ```python
   axiom_zero = AxiomZero(use_mock_verifier=True)
   ```

2. **Reduce proof search steps** for simple functions:

   ```python
   result = axiom_zero.verify_code(code, max_proof_steps=20)
   ```

3. **Use rule-based translation** when possible (automatic)

### Improve Success Rate

1. **Train agent** on domain-specific examples:

   ```bash
   python train_selfplay.py --config configs/selfplay.yaml
   ```

2. **Fine-tune translator** on your codebase:

   ```bash
   python train_codet5.py --data-source file --data-file my_examples.json
   ```

3. **Provide specifications** for complex functions

## Integration with CI/CD

### GitHub Actions Example

```yaml
name: Formal Verification

on: [push]

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: "3.10"

      - name: Install Axiom Zero
        run: |
          pip install -r requirements.txt
          python setup_lean4.py

      - name: Verify Code
        run: |
          python verify_e2e.py --input src/critical_function.py
```

## Best Practices

1. **Start Simple**: Test on basic functions first
2. **Iterate**: Gradually increase complexity
3. **Document**: Add docstrings to aid translation
4. **Validate**: Use mock verifier for rapid iteration
5. **Train**: Fine-tune on your domain
6. **Batch**: Process multiple functions together
7. **Export**: Save proofs for documentation
8. **Monitor**: Track success rates and adjust

## Next Steps

1. Verify examples: `python verify_e2e.py --input examples/complete_examples.py`
2. Train agent: `python train_selfplay.py`
3. Fine-tune translator: `python train_codet5.py`
4. Integrate into your workflow
5. Scale to production codebase

---

For detailed architecture, see [ARCHITECTURE.md](ARCHITECTURE.md)

For implementation status, see [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)
