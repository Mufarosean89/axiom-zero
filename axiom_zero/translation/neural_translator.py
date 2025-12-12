from typing import Optional, List
import torch
from pathlib import Path

try:
    from transformers import T5ForConditionalGeneration, T5Tokenizer, AutoTokenizer, AutoModelForSeq2SeqLM
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Warning: transformers not installed. Run: pip install transformers")

class NeuralTranslator:
    """
    Neural translator using CodeT5/GPT for complex code→spec translation
    Fine-tuned on (Python function + docstring) → Lean 4 theorem pairs
    """
    
    def __init__(
        self,
        model_name: str = "Salesforce/codet5-base",
        checkpoint_path: Optional[str] = None,
        device: str = "auto"
    ):
        if not TRANSFORMERS_AVAILABLE:
            raise RuntimeError("transformers not installed. Run: pip install transformers")
        
        self.model_name = model_name
        self.checkpoint_path = checkpoint_path
        
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        self._load_model()
    
    def _load_model(self):
        """Load pre-trained or fine-tuned model"""
        
        print(f"Loading neural translator: {self.model_name}")
        
        try:
            if self.checkpoint_path and Path(self.checkpoint_path).exists():
                print(f"Loading fine-tuned checkpoint from {self.checkpoint_path}")
                self.model = T5ForConditionalGeneration.from_pretrained(self.checkpoint_path)
                self.tokenizer = T5Tokenizer.from_pretrained(self.checkpoint_path)
            else:
                print(f"Loading base model: {self.model_name}")
                self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            self.model.to(self.device)
            self.model.eval()
            
            print(f"✓ Model loaded on {self.device}")
        
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def translate(
        self,
        code: str,
        max_length: int = 512,
        num_beams: int = 5,
        temperature: float = 0.7
    ) -> str:
        """
        Translate Python code to Lean spec using neural model
        
        Args:
            code: Python function as string
            max_length: Maximum output length
            num_beams: Beam search width
            temperature: Sampling temperature
            
        Returns:
            Generated Lean theorem statement
        """
        
        prompt = self._prepare_prompt(code)
        
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            max_length=512,
            truncation=True,
            padding=True
        ).to(self.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=max_length,
                num_beams=num_beams,
                temperature=temperature,
                early_stopping=True,
                do_sample=False
            )
        
        lean_spec = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return self._postprocess_spec(lean_spec)
    
    def _prepare_prompt(self, code: str) -> str:
        """Prepare input prompt for model"""
        
        prompt = f"translate Python to Lean: {code}"
        
        return prompt
    
    def _postprocess_spec(self, spec: str) -> str:
        """Clean up generated specification"""
        
        spec = spec.strip()
        
        if not spec.startswith("import"):
            spec = "import Mathlib.Tactic\n\n" + spec
        
        return spec
    
    def batch_translate(
        self,
        codes: List[str],
        batch_size: int = 8,
        **kwargs
    ) -> List[str]:
        """Translate multiple functions in batches"""
        
        results = []
        
        for i in range(0, len(codes), batch_size):
            batch = codes[i:i + batch_size]
            
            for code in batch:
                spec = self.translate(code, **kwargs)
                results.append(spec)
        
        return results
    
    def fine_tune(
        self,
        training_data: List[tuple],
        output_dir: str = "models/codet5_finetuned",
        num_epochs: int = 3,
        batch_size: int = 8,
        learning_rate: float = 5e-5
    ):
        """
        Fine-tune model on code→spec pairs
        
        Args:
            training_data: List of (python_code, lean_spec) tuples
            output_dir: Where to save fine-tuned model
            num_epochs: Number of training epochs
            batch_size: Training batch size
            learning_rate: Optimizer learning rate
        """
        
        print(f"Fine-tuning {self.model_name} on {len(training_data)} examples")
        
        try:
            from torch.utils.data import Dataset, DataLoader
            from transformers import AdamW, get_linear_schedule_with_warmup
            
            class CodeSpecDataset(Dataset):
                def __init__(self, data, tokenizer):
                    self.data = data
                    self.tokenizer = tokenizer
                
                def __len__(self):
                    return len(self.data)
                
                def __getitem__(self, idx):
                    code, spec = self.data[idx]
                    
                    inputs = self.tokenizer(
                        f"translate Python to Lean: {code}",
                        max_length=512,
                        truncation=True,
                        padding="max_length",
                        return_tensors="pt"
                    )
                    
                    targets = self.tokenizer(
                        spec,
                        max_length=512,
                        truncation=True,
                        padding="max_length",
                        return_tensors="pt"
                    )
                    
                    return {
                        "input_ids": inputs["input_ids"].squeeze(),
                        "attention_mask": inputs["attention_mask"].squeeze(),
                        "labels": targets["input_ids"].squeeze()
                    }
            
            dataset = CodeSpecDataset(training_data, self.tokenizer)
            dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
            
            self.model.train()
            
            optimizer = AdamW(self.model.parameters(), lr=learning_rate)
            total_steps = len(dataloader) * num_epochs
            scheduler = get_linear_schedule_with_warmup(
                optimizer,
                num_warmup_steps=total_steps // 10,
                num_training_steps=total_steps
            )
            
            for epoch in range(num_epochs):
                print(f"\nEpoch {epoch + 1}/{num_epochs}")
                total_loss = 0
                
                for batch_idx, batch in enumerate(dataloader):
                    batch = {k: v.to(self.device) for k, v in batch.items()}
                    
                    outputs = self.model(**batch)
                    loss = outputs.loss
                    
                    loss.backward()
                    optimizer.step()
                    scheduler.step()
                    optimizer.zero_grad()
                    
                    total_loss += loss.item()
                    
                    if (batch_idx + 1) % 10 == 0:
                        avg_loss = total_loss / (batch_idx + 1)
                        print(f"  Batch {batch_idx + 1}/{len(dataloader)}, Loss: {avg_loss:.4f}")
                
                avg_epoch_loss = total_loss / len(dataloader)
                print(f"  Epoch {epoch + 1} avg loss: {avg_epoch_loss:.4f}")
            
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            self.model.save_pretrained(output_dir)
            self.tokenizer.save_pretrained(output_dir)
            
            print(f"\n✓ Fine-tuned model saved to {output_dir}")
            
        except Exception as e:
            print(f"Error during fine-tuning: {e}")
            raise
    
    @staticmethod
    def create_training_data_from_examples() -> List[tuple]:
        """Create training examples for fine-tuning"""
        
        examples = [
            (
                "def add(a: int, b: int) -> int:\n    return a + b",
                "def add (a b : ℤ) : ℤ := a + b\n\ntheorem add_comm : ∀ a b, add a b = add b a := by\n  intro a b\n  simp [add]\n  ring"
            ),
            (
                "def multiply(x: int, y: int) -> int:\n    return x * y",
                "def multiply (x y : ℤ) : ℤ := x * y\n\ntheorem multiply_comm : ∀ x y, multiply x y = multiply y x := by\n  intro x y\n  simp [multiply]\n  ring"
            ),
            (
                "def max_val(a: int, b: int) -> int:\n    return a if a > b else b",
                "def max_val (a b : ℤ) : ℤ := if a > b then a else b\n\ntheorem max_val_ge : ∀ a b, max_val a b ≥ a ∧ max_val a b ≥ b := by\n  intro a b\n  simp [max_val]\n  split <;> omega"
            )
        ]
        
        return examples
