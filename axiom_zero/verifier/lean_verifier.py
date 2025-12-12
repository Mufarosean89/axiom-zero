import subprocess
import tempfile
import os
from typing import Tuple, Optional, Dict, Any
from pathlib import Path

class LeanVerifier:
    
    def __init__(self, lean_executable: str = "lean", timeout: int = 30):
        self.lean_executable = lean_executable
        self.timeout = timeout
        self.verification_cache: Dict[str, bool] = {}
    
    def verify(self, lean_code: str) -> Tuple[bool, str]:
        code_hash = hash(lean_code)
        
        if code_hash in self.verification_cache:
            return self.verification_cache[code_hash], "Cached result"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            lean_file = Path(tmpdir) / "proof.lean"
            
            with open(lean_file, 'w') as f:
                f.write(lean_code)
            
            result = self._run_lean_checker(lean_file)
            
            self.verification_cache[code_hash] = result[0]
            
            return result
    
    def _run_lean_checker(self, filepath: Path) -> Tuple[bool, str]:
        try:
            result = subprocess.run(
                [self.lean_executable, filepath],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=filepath.parent
            )
            
            if result.returncode == 0:
                return True, "Verification successful"
            else:
                error_msg = result.stderr if result.stderr else result.stdout
                return False, f"Verification failed: {error_msg}"
        
        except subprocess.TimeoutExpired:
            return False, f"Verification timeout after {self.timeout} seconds"
        
        except FileNotFoundError:
            return False, f"Lean executable '{self.lean_executable}' not found"
        
        except Exception as e:
            return False, f"Verification error: {str(e)}"
    
    def verify_theorem(self, theorem_code: str, context: str = "") -> Tuple[bool, str]:
        full_code = f"{context}\n\n{theorem_code}"
        return self.verify(full_code)
    
    def check_syntax(self, lean_code: str) -> Tuple[bool, str]:
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.lean', delete=False) as f:
                f.write(lean_code)
                temp_file = f.name
            
            result = subprocess.run(
                [self.lean_executable, "--only-parse", temp_file],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            os.unlink(temp_file)
            
            if result.returncode == 0:
                return True, "Syntax is valid"
            else:
                return False, f"Syntax error: {result.stderr}"
        
        except Exception as e:
            return False, f"Syntax check error: {str(e)}"
    
    def get_proof_obligations(self, lean_code: str) -> list:
        obligations = []
        
        lines = lean_code.split('\n')
        for i, line in enumerate(lines):
            if 'sorry' in line or 'admit' in line:
                obligations.append({
                    'line': i + 1,
                    'content': line.strip()
                })
        
        return obligations
    
    def compute_reward(self, verification_result: Tuple[bool, str]) -> float:
        is_valid, message = verification_result
        
        if is_valid:
            return 1.0
        
        if "timeout" in message.lower():
            return -0.5
        
        if "syntax error" in message.lower():
            return -0.8
        
        return -1.0

class MockLeanVerifier(LeanVerifier):
    
    def __init__(self):
        super().__init__()
        self.mock_mode = True
    
    def verify(self, lean_code: str) -> Tuple[bool, str]:
        if "sorry" in lean_code or "admit" in lean_code:
            return False, "Proof contains sorry/admit"
        
        if "theorem" in lean_code and ":= by" in lean_code:
            lines = lean_code.split('\n')
            tactic_count = sum(1 for line in lines if any(
                tactic in line for tactic in ["intro", "simp", "ring", "omega", "refl"]
            ))
            
            if tactic_count > 0:
                return True, "Mock verification successful"
        
        if "def " in lean_code:
            return True, "Mock function definition valid"
        
        return False, "Mock verification failed: incomplete proof"
