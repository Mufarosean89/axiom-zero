# Upload Axiom Zero to GitHub

## Quick Setup (5 minutes)

### Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `axiom-zero` (or your choice)
3. Description: "AlphaZero-style RL system for automatic formal verification"
4. Choose: **Public** (recommended) or Private
5. **DO NOT** initialize with README, .gitignore, or license (we have these)
6. Click **Create repository**

### Step 2: Run Setup Script

Open terminal in the project folder and run:

```bash
python github_setup.py
```

This will:

- Initialize git repository
- Add all files
- Create initial commit
- Connect to your GitHub repository
- Push everything

### Step 3: Verify

Visit your GitHub repository URL to see all files uploaded!

---

## Manual Setup (Alternative)

If you prefer to do it manually:

```bash
# Initialize git
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: Axiom Zero v1.0.0 - Complete implementation"

# Connect to GitHub (replace with your URL)
git remote add origin https://github.com/YOUR_USERNAME/axiom-zero.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## What Will Be Uploaded

### Core Implementation

- `axiom_zero/` - Complete source code
- All phase implementations (parser, agent, verifier, translation)
- Trained model support

### Training Scripts

- `train_selfplay.py` - RL agent training
- `train_codet5.py` - Neural translator training
- `train_with_leandojo.py` - LeanDojo integration

### Verification Scripts

- `verify_e2e.py` - End-to-end verification CLI
- `verify.py` - Basic verification

### Examples

- `examples/` - Demo files (safe_divide, etc.)

### Notebooks

- `Axiom_Zero_Colab.ipynb` - Demo notebook
- `Axiom_Zero_Production.ipynb` - Full training notebook

### Documentation

- `README.md` - Overview
- `END_TO_END_GUIDE.md` - Complete guide
- `ARCHITECTURE.md` - System design
- `USAGE.md` - Detailed usage
- `QUICKSTART.md` - Getting started
- `IMPLEMENTATION_STATUS.md` - Phase completion
- `COMPLETE_IMPLEMENTATION.md` - Verification

### Configuration

- `configs/` - Training configurations
- `requirements.txt` - Dependencies
- `setup.py` - Package setup

### Utilities

- `setup_lean4.py` - Lean 4 installation
- `START_HERE.py` - Quick demo
- `.gitignore` - Ignore patterns
- `LICENSE` - MIT license

**Total**: ~50+ files, complete production-ready system

---

## After Upload

### Add Badges to README

```markdown
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)
![Lean](https://img.shields.io/badge/Lean-4.3.0-purple.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
```

### Set Repository Topics

Add these topics for discoverability:

- `formal-verification`
- `reinforcement-learning`
- `alphazero`
- `lean4`
- `theorem-proving`
- `deep-learning`
- `code-verification`
- `machine-learning`

### Enable GitHub Pages (Optional)

For documentation hosting:

1. Settings → Pages
2. Source: Deploy from branch
3. Branch: main / docs
4. Save

---

## Troubleshooting

**Large files error?**

```bash
# Remove large checkpoints from git
git rm --cached checkpoints_selfplay/*.pt
git rm --cached models/codet5_code2spec/*
```

**Authentication issues?**

- Use personal access token instead of password
- Or use SSH: `git remote set-url origin git@github.com:YOUR_USERNAME/axiom-zero.git`

**Need to ignore files?**
Already configured in `.gitignore`:

- `*.pt` (model checkpoints)
- `__pycache__/`
- `*.pyc`
- `data/` (datasets)
- Large temporary files

---

## Next Steps

After uploading:

1. **Star your repository** ⭐
2. **Add description and topics**
3. **Create releases** for versioning
4. **Share with community**
5. **Set up CI/CD** (optional)

Your production-ready formal verification system is now on GitHub! 🚀
