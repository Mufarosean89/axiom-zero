import os
import subprocess
import sys
from pathlib import Path

def run_command(cmd, cwd=None, shell=True):
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=shell, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return False
    print(f"Success: {result.stdout}")
    return True

def setup_lean4():
    print("=" * 60)
    print("AXIOM ZERO - LEAN 4 SETUP")
    print("=" * 60)
    
    home_dir = Path.home()
    
    print("\n[1/4] Installing Lean 4 via elan...")
    if sys.platform == "win32":
        print("Windows detected. Please install elan manually:")
        print("Download from: https://github.com/leanprover/elan/releases")
        print("Or use: curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh")
    else:
        elan_script = "curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y"
        if run_command(elan_script):
            print("✓ Lean 4 installed successfully")
            
            elan_bin = home_dir / ".elan" / "bin"
            if elan_bin.exists():
                os.environ["PATH"] = f"{elan_bin}:{os.environ.get('PATH', '')}"
                print(f"✓ Added {elan_bin} to PATH")
        else:
            print("✗ Lean 4 installation failed")
            return False
    
    print("\n[2/4] Verifying Lean installation...")
    if run_command("lean --version"):
        print("✓ Lean 4 is available")
    else:
        print("✗ Lean 4 not found in PATH")
        print("Add to PATH: export PATH=$PATH:~/.elan/bin")
        return False
    
    print("\n[3/4] Installing LeanDojo...")
    if run_command(f"{sys.executable} -m pip install lean-dojo"):
        print("✓ LeanDojo installed")
    else:
        print("✗ LeanDojo installation failed")
        return False
    
    print("\n[4/4] Setting up Mathlib4 (this may take a while)...")
    lean_workspace = Path("lean_workspace")
    lean_workspace.mkdir(exist_ok=True)
    
    mathlib_path = lean_workspace / "mathlib4"
    if not mathlib_path.exists():
        print("Cloning Mathlib4 repository...")
        if run_command("git clone https://github.com/leanprover-community/mathlib4", cwd=lean_workspace):
            print("✓ Mathlib4 cloned")
        else:
            print("✗ Mathlib4 clone failed")
            return False
    else:
        print("✓ Mathlib4 already exists")
    
    print("\nBuilding Mathlib4 (this will take 10-30 minutes)...")
    if run_command("lake build", cwd=mathlib_path):
        print("✓ Mathlib4 built successfully")
    else:
        print("⚠ Mathlib4 build failed or incomplete")
        print("You can continue but may have limited theorem availability")
    
    print("\n" + "=" * 60)
    print("LEAN 4 SETUP COMPLETE")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Run: python train.py --config configs/default.yaml")
    print("2. Or verify code: python verify.py --input examples/simple_add.py")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    success = setup_lean4()
    sys.exit(0 if success else 1)
