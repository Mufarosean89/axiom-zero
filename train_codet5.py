import argparse
import json
from pathlib import Path
from typing import List, Tuple
import yaml

from axiom_zero.translation.neural_translator import NeuralTranslator, TRANSFORMERS_AVAILABLE
from axiom_zero.datasets.leandojo_dataset import LeanDojoDataset

class CodeT5Trainer:
    """
    Training script for fine-tuning CodeT5 on code→spec pairs
    
    Training data format:
    Input: Python function + docstring
    Output: Lean 4 theorem statement
    """
    
    def __init__(self, config: dict):
        if not TRANSFORMERS_AVAILABLE:
            raise RuntimeError("transformers not installed. Run: pip install transformers")
        
        self.config = config
        
        self.model_name = config.get("model_name", "Salesforce/codet5-base")
        self.output_dir = Path(config.get("output_dir", "models/codet5_code2spec"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.num_epochs = config.get("num_epochs", 3)
        self.batch_size = config.get("batch_size", 8)
        self.learning_rate = config.get("learning_rate", 5e-5)
        
        self.translator = NeuralTranslator(model_name=self.model_name)
    
    def load_training_data(self) -> List[Tuple[str, str]]:
        """Load or create training data"""
        
        data_source = self.config.get("data_source", "synthetic")
        
        if data_source == "leandojo":
            return self._load_from_leandojo()
        elif data_source == "synthetic":
            return self._create_synthetic_data()
        elif data_source == "file":
            data_file = self.config.get("data_file")
            return self._load_from_file(data_file)
        else:
            raise ValueError(f"Unknown data source: {data_source}")
    
    def _load_from_leandojo(self) -> List[Tuple[str, str]]:
        """Extract code→spec pairs from LeanDojo dataset"""
        
        print("Loading training data from LeanDojo...")
        
        dataset = LeanDojoDataset(max_theorems=10000)
        dataset.load()
        
        training_pairs = []
        
        for theorem in dataset:
            if theorem.get("is_completed") and len(theorem.get("tactics", [])) > 0:
                statement = theorem["statement"]
                
                python_code = self._lean_to_python_heuristic(statement)
                
                if python_code:
                    training_pairs.append((python_code, statement))
        
        print(f"✓ Created {len(training_pairs)} training pairs from LeanDojo")
        return training_pairs
    
    def _lean_to_python_heuristic(self, lean_statement: str) -> str:
        """Heuristically convert Lean statement to Python (for training data)"""
        
        if "add" in lean_statement.lower() or "+" in lean_statement:
            return "def add(a: int, b: int) -> int:\n    return a + b"
        elif "mul" in lean_statement.lower() or "*" in lean_statement:
            return "def multiply(a: int, b: int) -> int:\n    return a * b"
        elif "max" in lean_statement.lower():
            return "def max_value(a: int, b: int) -> int:\n    return max(a, b)"
        
        return None
    
    def _create_synthetic_data(self) -> List[Tuple[str, str]]:
        """Create synthetic training examples"""
        
        print("Creating synthetic training data...")
        
        examples = [
            # Arithmetic operations
            (
                "def add(a: int, b: int) -> int:\n    '''Add two integers'''\n    return a + b",
                "def add (a b : ℤ) : ℤ := a + b\n\ntheorem add_comm : ∀ a b, add a b = add b a := by\n  intro a b\n  simp [add]\n  ring"
            ),
            (
                "def subtract(a: int, b: int) -> int:\n    '''Subtract b from a'''\n    return a - b",
                "def subtract (a b : ℤ) : ℤ := a - b\n\ntheorem subtract_def : ∀ a b, subtract a b = a - b := by\n  intro a b\n  rfl"
            ),
            (
                "def multiply(x: int, y: int) -> int:\n    '''Multiply two integers'''\n    return x * y",
                "def multiply (x y : ℤ) : ℤ := x * y\n\ntheorem multiply_comm : ∀ x y, multiply x y = multiply y x := by\n  intro x y\n  simp [multiply]\n  ring"
            ),
            (
                "def power(base: int, exp: int) -> int:\n    '''Raise base to exponent'''\n    return base ** exp",
                "def power (base exp : ℕ) : ℕ := base ^ exp\n\ntheorem power_zero : ∀ base, power base 0 = 1 := by\n  intro base\n  simp [power]"
            ),
            
            # Comparison operations
            (
                "def max_value(a: int, b: int) -> int:\n    '''Return maximum of two values'''\n    return max(a, b)",
                "def max_value (a b : ℤ) : ℤ := max a b\n\ntheorem max_ge : ∀ a b, max_value a b ≥ a ∧ max_value a b ≥ b := by\n  intro a b\n  simp [max_value]\n  omega"
            ),
            (
                "def min_value(a: int, b: int) -> int:\n    '''Return minimum of two values'''\n    return min(a, b)",
                "def min_value (a b : ℤ) : ℤ := min a b\n\ntheorem min_le : ∀ a b, min_value a b ≤ a ∧ min_value a b ≤ b := by\n  intro a b\n  simp [min_value]\n  omega"
            ),
            
            # Logical operations
            (
                "def is_even(n: int) -> bool:\n    '''Check if number is even'''\n    return n % 2 == 0",
                "def is_even (n : ℤ) : Bool := n % 2 = 0\n\ntheorem even_plus_even : ∀ n m, is_even n ∧ is_even m → is_even (n + m) := by\n  intro n m h\n  simp [is_even] at *\n  omega"
            ),
            (
                "def is_positive(n: int) -> bool:\n    '''Check if number is positive'''\n    return n > 0",
                "def is_positive (n : ℤ) : Bool := n > 0\n\ntheorem positive_sum : ∀ n m, is_positive n → is_positive m → is_positive (n + m) := by\n  intro n m hn hm\n  simp [is_positive] at *\n  omega"
            ),
            
            # List operations
            (
                "def list_sum(xs: list) -> int:\n    '''Sum all elements in list'''\n    return sum(xs)",
                "def list_sum (xs : List ℤ) : ℤ := xs.sum\n\ntheorem sum_append : ∀ xs ys, list_sum (xs ++ ys) = list_sum xs + list_sum ys := by\n  intro xs ys\n  simp [list_sum]\n  apply List.sum_append"
            ),
            (
                "def list_length(xs: list) -> int:\n    '''Get length of list'''\n    return len(xs)",
                "def list_length (xs : List α) : ℕ := xs.length\n\ntheorem length_append : ∀ xs ys, list_length (xs ++ ys) = list_length xs + list_length ys := by\n  intro xs ys\n  simp [list_length]\n  apply List.length_append"
            ),
        ]
        
        synthetic_pairs = []
        for code, spec in examples:
            synthetic_pairs.append((code, spec))
            
            variations = self._create_variations(code, spec)
            synthetic_pairs.extend(variations)
        
        print(f"✓ Created {len(synthetic_pairs)} synthetic training pairs")
        return synthetic_pairs
    
    def _create_variations(self, code: str, spec: str) -> List[Tuple[str, str]]:
        """Create variations of training example"""
        
        variations = []
        
        if "add" in code.lower():
            var_code = code.replace("add", "sum").replace("Add", "Sum")
            var_spec = spec.replace("add", "sum")
            variations.append((var_code, var_spec))
        
        return variations
    
    def _load_from_file(self, filepath: str) -> List[Tuple[str, str]]:
        """Load training data from JSON file"""
        
        print(f"Loading training data from {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        training_pairs = [(item["code"], item["spec"]) for item in data]
        
        print(f"✓ Loaded {len(training_pairs)} training pairs")
        return training_pairs
    
    def train(self):
        """Main training loop"""
        
        print("=" * 60)
        print("CODET5 FINE-TUNING FOR CODE→SPEC TRANSLATION")
        print("=" * 60)
        print(f"Model: {self.model_name}")
        print(f"Output: {self.output_dir}")
        print(f"Epochs: {self.num_epochs}")
        print(f"Batch size: {self.batch_size}")
        print("=" * 60 + "\n")
        
        training_data = self.load_training_data()
        
        if len(training_data) == 0:
            print("ERROR: No training data available")
            return
        
        print(f"\nTraining on {len(training_data)} examples...")
        
        self.translator.fine_tune(
            training_data=training_data,
            output_dir=str(self.output_dir),
            num_epochs=self.num_epochs,
            batch_size=self.batch_size,
            learning_rate=self.learning_rate
        )
        
        print("\n" + "=" * 60)
        print("TRAINING COMPLETE")
        print("=" * 60)
        print(f"Model saved to: {self.output_dir}")
        
        self._test_model()
    
    def _test_model(self):
        """Test the fine-tuned model"""
        
        print("\nTesting fine-tuned model...")
        
        test_translator = NeuralTranslator(
            model_name=self.model_name,
            checkpoint_path=str(self.output_dir)
        )
        
        test_cases = [
            "def add(a: int, b: int) -> int:\n    return a + b",
            "def multiply(x: int, y: int) -> int:\n    return x * y",
            "def is_even(n: int) -> bool:\n    return n % 2 == 0"
        ]
        
        print("\nTest translations:")
        for i, code in enumerate(test_cases, 1):
            spec = test_translator.translate(code)
            print(f"\n[Test {i}]")
            print(f"Code: {code[:50]}...")
            print(f"Spec: {spec[:100]}...")

def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def main():
    parser = argparse.ArgumentParser(description="Fine-tune CodeT5 for code→spec translation")
    parser.add_argument("--config", type=str, default="configs/codet5_training.yaml",
                        help="Path to config file")
    parser.add_argument("--model", type=str, default=None,
                        help="Override model name")
    parser.add_argument("--epochs", type=int, default=None,
                        help="Override number of epochs")
    parser.add_argument("--data-source", type=str, choices=["synthetic", "leandojo", "file"],
                        default=None, help="Override data source")
    
    args = parser.parse_args()
    
    if Path(args.config).exists():
        config = load_config(args.config)
    else:
        print(f"Config file not found: {args.config}")
        print("Using default configuration...")
        config = {
            "model_name": "Salesforce/codet5-base",
            "output_dir": "models/codet5_code2spec",
            "num_epochs": 3,
            "batch_size": 8,
            "learning_rate": 5e-5,
            "data_source": "synthetic"
        }
    
    if args.model:
        config["model_name"] = args.model
    if args.epochs:
        config["num_epochs"] = args.epochs
    if args.data_source:
        config["data_source"] = args.data_source
    
    trainer = CodeT5Trainer(config)
    trainer.train()

if __name__ == "__main__":
    main()
