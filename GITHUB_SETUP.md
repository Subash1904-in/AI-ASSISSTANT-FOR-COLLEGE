# GitHub Setup Guide

## 📦 Upload Project to GitHub

### Step 1: Initialize Git Repository (Local)

```powershell
# Navigate to project directory
cd "c:\Users\ssuba\AI Assisstant for college\virtual-ai-receptionist"

# Initialize git repository
git init

# Add all files to staging
git add .

# Create initial commit
git commit -m "Initial commit: Virtual AI Receptionist backend complete

- Implemented complete FastAPI backend with 35+ endpoints
- AI/RAG pipeline with OpenAI + ChromaDB integration
- Complete CRUD for Faculty, Events, Timetable, Departments
- File upload service with S3/local storage support
- Navigation system with Dijkstra pathfinding
- JWT authentication with RBAC (admin/editor/viewer)
- Docker setup with 8 services (PostgreSQL, Redis, ChromaDB, etc.)
- Comprehensive documentation and quick start guides"
```

### Step 2: Create GitHub Repository

**Option A: Using GitHub Web Interface**

1. Go to https://github.com/new
2. Repository name: `virtual-ai-receptionist` or `college-ai-assistant`
3. Description: "AI-powered virtual receptionist for college campus - RAG-based Q&A, navigation, event management, and timetable system"
4. Choose **Public** or **Private**
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

**Option B: Using GitHub CLI**

```powershell
# Install GitHub CLI if not already installed
# Download from: https://cli.github.com/

# Login to GitHub
gh auth login

# Create repository
gh repo create virtual-ai-receptionist --public --source=. --remote=origin --description "AI-powered virtual receptionist for college campus"

# Or for private repo
gh repo create virtual-ai-receptionist --private --source=. --remote=origin --description "AI-powered virtual receptionist for college campus"
```

### Step 3: Connect Local Repository to GitHub

```powershell
# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/virtual-ai-receptionist.git

# Verify remote
git remote -v

# Push to GitHub (main branch)
git push -u origin main

# Or if using master branch
git branch -M main
git push -u origin main
```

### Step 4: Verify Upload

1. Go to your repository: `https://github.com/YOUR_USERNAME/virtual-ai-receptionist`
2. Check that all files are present
3. Verify README.md displays correctly
4. Check that sensitive files are NOT uploaded (verify .gitignore worked)

---

## 🔒 Security Checklist

### ✅ Files That Should NOT Be in GitHub

Make sure these are in `.gitignore` and NOT uploaded:

- ❌ `.env` - Contains API keys and secrets
- ❌ `*.pyc` - Python compiled files
- ❌ `__pycache__/` - Python cache
- ❌ `data/` - Local data files
- ❌ `uploads/` - Uploaded files
- ❌ `.pytest_cache/` - Test cache
- ❌ `venv/`, `env/` - Virtual environments

### ✅ Files That SHOULD Be in GitHub

- ✅ `.env.example` - Template (no real secrets)
- ✅ `requirements.txt` - Dependencies
- ✅ `docker-compose.yml` - Docker setup
- ✅ All `.py` source files
- ✅ All documentation (`.md` files)
- ✅ `.gitignore` itself

---

## 📝 Update README Badges (Optional)

Add these badges to the top of your `README.md`:

```markdown
# Virtual AI Receptionist

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://www.docker.com/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-purple.svg)](https://openai.com/)
```

---

## 🌿 Create Branches for Development

```powershell
# Create development branch
git checkout -b develop

# Create feature branches (examples)
git checkout -b feature/admin-dashboard
git checkout -b feature/kiosk-app
git checkout -b feature/web-scraper

# Switch back to main
git checkout main
```

---

## 📋 GitHub Repository Settings

### Recommended Settings:

1. **About Section**
   - Description: "AI-powered virtual receptionist for college campus with RAG-based Q&A, navigation, event management, and timetable system"
   - Website: Your deployed URL (when available)
   - Topics: `ai`, `fastapi`, `rag`, `openai`, `chromadb`, `college`, `chatbot`, `navigation`, `python`, `docker`

2. **Features**
   - ✅ Issues
   - ✅ Projects (for task tracking)
   - ✅ Wiki (for detailed docs)
   - ❌ Sponsorships (unless needed)

3. **Security**
   - Enable Dependabot alerts
   - Enable secret scanning
   - Add `.env.example` but never `.env`

4. **Actions**
   - Set up GitHub Actions for CI/CD (optional, Phase 2)

---

## 🔄 Regular Git Workflow

### Making Changes

```powershell
# Check status
git status

# Add specific files
git add backend/app/api/v1/endpoints/new_endpoint.py

# Or add all changes
git add .

# Commit with descriptive message
git commit -m "feat: Add new endpoint for XYZ functionality"

# Push to GitHub
git push origin main
```

### Commit Message Conventions

Use conventional commits:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting)
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `chore:` - Maintenance tasks

Examples:
```
feat: Add CSV import endpoint for timetable
fix: Resolve ChromaDB connection timeout issue
docs: Update API documentation with new endpoints
refactor: Optimize RAG pipeline query processing
test: Add integration tests for faculty endpoints
```

---

## 🏷️ Create Releases

### Tag a Release

```powershell
# Create annotated tag
git tag -a v1.0.0 -m "Release v1.0.0: Backend MVP complete

Features:
- Complete FastAPI backend with 35+ endpoints
- AI/RAG pipeline with OpenAI integration
- Full CRUD operations for all entities
- Docker setup with 8 services
- Comprehensive documentation"

# Push tag to GitHub
git push origin v1.0.0

# Or push all tags
git push --tags
```

### Create GitHub Release

1. Go to repository → Releases → "Create a new release"
2. Choose tag: `v1.0.0`
3. Release title: `v1.0.0 - Backend MVP Complete`
4. Description: List of features and changes
5. Click "Publish release"

---

## 🔐 Protect Sensitive Data

### If You Accidentally Committed Secrets

```powershell
# Remove file from Git history (be careful!)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# Force push (rewrites history)
git push origin --force --all

# Better: Use BFG Repo-Cleaner
# Download from: https://rtyley.github.io/bfg-repo-cleaner/
java -jar bfg.jar --delete-files .env
git reflog expire --expire=now --all && git gc --prune=now --aggressive
git push origin --force --all
```

**Important**: If secrets were exposed:
1. Immediately rotate all API keys
2. Change all passwords
3. Revoke compromised tokens
4. Check GitHub secret scanning alerts

---

## 📊 Add GitHub Actions CI/CD (Optional)

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        cd backend
        pytest
```

---

## 🎯 Next Steps After Upload

1. ✅ **Verify upload**: Check all files on GitHub
2. ✅ **Add collaborators**: Settings → Manage access
3. ✅ **Create issues**: For tasks and bug tracking
4. ✅ **Set up project board**: For kanban-style planning
5. ✅ **Write CONTRIBUTING.md**: Guidelines for contributors
6. ✅ **Add LICENSE**: Choose MIT, Apache, or GPL
7. ✅ **Enable GitHub Pages**: For documentation (optional)

---

## 📱 Clone on Another Machine

```powershell
# Clone repository
git clone https://github.com/YOUR_USERNAME/virtual-ai-receptionist.git

# Navigate to directory
cd virtual-ai-receptionist

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# Then follow QUICK_START.md or START_HERE.md
```

---

## 🆘 Troubleshooting

### Issue: "fatal: not a git repository"
```powershell
# Initialize git
git init
```

### Issue: "remote origin already exists"
```powershell
# Remove existing remote
git remote remove origin

# Add new remote
git remote add origin https://github.com/YOUR_USERNAME/virtual-ai-receptionist.git
```

### Issue: "failed to push some refs"
```powershell
# Pull first, then push
git pull origin main --rebase
git push origin main
```

### Issue: Large files rejected
```powershell
# GitHub has 100MB file size limit
# Use Git LFS for large files
git lfs install
git lfs track "*.mp4"
git add .gitattributes
git commit -m "Configure Git LFS"
```

---

## ✅ Checklist Before Pushing

- [ ] `.env` is in `.gitignore` and NOT staged
- [ ] No API keys or passwords in code
- [ ] `.env.example` has dummy values only
- [ ] All sensitive data removed
- [ ] README.md is clear and complete
- [ ] Documentation is up to date
- [ ] Code is tested and working
- [ ] Commit messages are descriptive

---

**Ready to push! Follow the steps above to upload your project to GitHub.** 🚀
