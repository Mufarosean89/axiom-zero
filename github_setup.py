#!/usr/bin/env python3
"""
Automated GitHub setup script for Axiom Zero
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, cwd=None, check=True):
    """Run a shell command and return output"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=check
        )
        return result.stdout.strip(), result.returncode
    except subprocess.CalledProcessError as e:
        return e.stderr.strip(), e.returncode

def main():
    print("=" * 70)
    print("AXIOM ZERO - GitHub Setup")
    print("=" * 70)
    print()
    
    # Check if git is installed
    print("[1/6] Checking git installation...")
    output, code = run_command("git --version", check=False)
    if code != 0:
        print("✗ Git is not installed!")
        print("  Please install git: https://git-scm.com/downloads")
        return 1
    print(f"✓ {output}")
    print()
    
    # Get repository URL from user
    print("[2/6] GitHub repository setup")
    print()
    print("First, create a repository on GitHub:")
    print("  1. Go to https://github.com/new")
    print("  2. Create repository (do NOT initialize with README)")
    print("  3. Copy the repository URL")
    print()
    
    repo_url = input("Enter your GitHub repository URL: ").strip()
    
    if not repo_url:
        print("✗ No URL provided. Exiting.")
        return 1
    
    # Validate URL format
    if not ("github.com" in repo_url):
        print("✗ Invalid GitHub URL")
        return 1
    
    print(f"✓ Using repository: {repo_url}")
    print()
    
    # Initialize git repository
    print("[3/6] Initializing git repository...")
    
    # Check if already initialized
    if os.path.exists(".git"):
        print("  Git repository already initialized")
    else:
        output, code = run_command("git init")
        if code != 0:
            print(f"✗ Failed to initialize git: {output}")
            return 1
        print("✓ Git repository initialized")
    print()
    
    # Add all files
    print("[4/6] Adding files to git...")
    output, code = run_command("git add .")
    if code != 0:
        print(f"✗ Failed to add files: {output}")
        return 1
    
    # Check what will be committed
    output, _ = run_command("git status --short")
    file_count = len([l for l in output.split('\n') if l.strip()])
    print(f"✓ Added {file_count} files")
    print()
    
    # Create commit
    print("[5/6] Creating initial commit...")
    commit_message = "Initial commit: Axiom Zero v1.0.0 - Complete formal verification system"
    output, code = run_command(f'git commit -m "{commit_message}"', check=False)
    
    if code != 0:
        if "nothing to commit" in output:
            print("  No changes to commit (already committed)")
        else:
            print(f"  Note: {output}")
    else:
        print(f"✓ Created commit: {commit_message}")
    print()
    
    # Add remote and push
    print("[6/6] Pushing to GitHub...")
    
    # Check if remote exists
    output, code = run_command("git remote get-url origin", check=False)
    if code == 0:
        print(f"  Remote already exists: {output}")
        print("  Removing and re-adding...")
        run_command("git remote remove origin")
    
    # Add remote
    output, code = run_command(f'git remote add origin {repo_url}')
    if code != 0:
        print(f"✗ Failed to add remote: {output}")
        return 1
    
    print("  Pushing to main branch...")
    
    # Set branch to main and push
    run_command("git branch -M main")
    output, code = run_command("git push -u origin main", check=False)
    
    if code != 0:
        print()
        print("✗ Push failed. This usually means:")
        print("  1. Authentication required (use personal access token)")
        print("  2. Repository not empty (delete and recreate)")
        print("  3. Branch protection rules")
        print()
        print("Error details:")
        print(output)
        print()
        print("To push manually:")
        print(f"  git push -u origin main")
        return 1
    
    print("✓ Pushed to GitHub successfully!")
    print()
    
    # Success summary
    print("=" * 70)
    print("SUCCESS! Axiom Zero uploaded to GitHub")
    print("=" * 70)
    print()
    print(f"Repository URL: {repo_url}")
    print()
    print("Next steps:")
    print("  1. Visit your repository on GitHub")
    print("  2. Add description and topics (see GITHUB_SETUP.md)")
    print("  3. Star your repository ⭐")
    print("  4. Share with the community!")
    print()
    print("Files uploaded:")
    print("  - Complete source code (axiom_zero/)")
    print("  - Training scripts (train_*.py)")
    print("  - Verification scripts (verify*.py)")
    print("  - Examples and notebooks")
    print("  - Full documentation")
    print("  - Configuration files")
    print()
    print("=" * 70)
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n✗ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
