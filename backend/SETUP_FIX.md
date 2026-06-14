# Backend Setup Fix Guide

## Problem
You have Python 3.14 installed, which is too new for many packages:
- **tiktoken** doesn't support Python 3.14 (max 3.13)
- **pydantic-core** doesn't support Python 3.14 (max 3.13)  
- **psycopg2-binary** has compilation issues with Python 3.14

## Solution: Install Python 3.12

### Option 1: Download Python 3.12 (Recommended)

1. **Download Python 3.12** from:
   https://www.python.org/downloads/release/python-31214/
   
   Choose: **Windows installer (64-bit)**

2. **Install with these options:**
   - ✅ Add Python 3.12 to PATH
   - ✅ Install for all users (optional)
   - Choose "Custom installation"
   - Install to: `C:\Python312`

3. **Verify installation:**
   ```powershell
   C:\Python312\python.exe --version
   ```
   Should show: `Python 3.12.14`

### Option 2: Use pyenv-win (Advanced)

```powershell
# Install pyenv-win
Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/pyenv-win/pyenv-win/master/pyenv-win/install-pyenv-win.ps1" -OutFile "$env:TEMP\install-pyenv-win.ps1"; & "$env:TEMP\install-pyenv-win.ps1"

# Close and reopen PowerShell, then:
pyenv install 3.12.14
pyenv global 3.12.14
```

---

## Setup Steps After Installing Python 3.12

### 1. Remove old virtual environment
```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\backend"
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue
```

### 2. Create new venv with Python 3.12
```powershell
# Using direct path (Option 1)
C:\Python312\python.exe -m venv venv

# OR if Python 3.12 is in PATH
python -m venv venv
```

### 3. Activate and upgrade pip
```powershell
.\venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

python -m pip install --upgrade pip
```

### 4. Install dependencies
```powershell
pip install -r requirements.txt
```

### 5. Setup database
```powershell
# Copy environment file if not exists
if (!(Test-Path .env)) { Copy-Item .env.example .env }

# Run migrations (if using PostgreSQL)
alembic upgrade head
```

### 6. Start the server
```powershell
uvicorn app.main:app --reload --port 8000
```

---

## Quick Setup Script

Run this PowerShell script (after installing Python 3.12):

```powershell
# Navigate to backend
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\backend"

# Remove old venv
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue

# Create new venv with Python 3.12
C:\Python312\python.exe -m venv venv

# Activate
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Setup .env if needed
if (!(Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "⚠️  Please edit .env and add your API keys" -ForegroundColor Yellow
}

Write-Host "✅ Setup complete! Run: uvicorn app.main:app --reload --port 8000" -ForegroundColor Green
```

---

## Alternative: Use Docker (Easiest)

If you don't want to deal with Python versions:

```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant"
docker-compose up -d --build
```

This uses the correct Python version in containers.

---

## Troubleshooting

### Issue: "pip install" still fails
**Solution:** Make sure you're using Python 3.12:
```powershell
python --version  # Must show 3.12.x
which python      # Should point to Python312 or your venv
```

### Issue: Can't activate venv
**Solution:** Set execution policy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: PostgreSQL errors
**Solution:** Use SQLite for development (default in .env.example)

### Issue: Redis errors
The app works without Redis (falls back to in-memory storage)

---

## Summary

1. **Install Python 3.12** from python.org
2. **Delete old venv**: `Remove-Item -Recurse -Force venv`
3. **Create new venv**: `C:\Python312\python.exe -m venv venv`
4. **Activate**: `.\venv\Scripts\Activate.ps1`
5. **Install**: `pip install -r requirements.txt`
6. **Run**: `uvicorn app.main:app --reload --port 8000`

---

## Need Help?

- Python Downloads: https://www.python.org/downloads/
- Project README: ../README.md
- Report Issues: https://github.com/RupendraAlariya/ai-assistant-platform/issues
