# Backend Setup - Complete Guide

## 🎯 The Problem

Your installation failed because:
1. **Python 3.14 is too new** - Most packages only support up to Python 3.13
2. **Corrupted virtual environment** - Old venv references wrong Python path
3. **Build tool incompatibilities** - Native extensions can't compile with Python 3.14

Packages that fail with Python 3.14:
- `tiktoken` (OpenAI tokenizer)
- `pydantic-core` (validation library)
- `psycopg2-binary` (PostgreSQL driver)
- `asyncpg` (async PostgreSQL)

---

## ✅ The Solution

**Install Python 3.12** and recreate your environment.

---

## 🚀 Quick Start (Recommended)

### 1. Check your Python versions
```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\backend"
.\check_python.ps1
```

This will tell you exactly what Python versions you have and which are compatible.

### 2. Install Python 3.12 (if needed)
- Download: https://www.python.org/downloads/release/python-31214/
- Get: **Windows installer (64-bit)**
- Install to: `C:\Python312`
- ✅ Check "Add Python to PATH"

### 3. Run automated setup
```powershell
.\setup.ps1
```

This script will:
- Remove old broken venv
- Create new venv with Python 3.12
- Install all dependencies
- Setup configuration files
- Give you next steps

### 4. Start the server
```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

---

## 📖 Files You Should Read

| File | Purpose |
|------|---------|
| `QUICKSTART.md` (root) | Step-by-step beginner guide |
| `SETUP_FIX.md` | Detailed troubleshooting |
| `check_python.ps1` | Check your Python versions |
| `setup.ps1` | Automated setup script |
| `requirements-minimal.txt` | Lightweight version (if full install fails) |

---

## 🔧 Manual Setup

If automated setup doesn't work:

### Step 1: Remove old environment
```powershell
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue
```

### Step 2: Create new venv with Python 3.12
```powershell
# Option A: If Python 3.12 is in your PATH
python -m venv venv

# Option B: Use direct path
C:\Python312\python.exe -m venv venv
```

### Step 3: Activate and upgrade pip
```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### Step 4: Install dependencies
```powershell
# Try full installation first
pip install -r requirements.txt

# If that fails, try minimal version
pip install -r requirements-minimal.txt
```

### Step 5: Configure environment
```powershell
Copy-Item .env.example .env
# Edit .env and add your API keys
```

### Step 6: Run migrations (if using PostgreSQL)
```powershell
alembic upgrade head
```

### Step 7: Start server
```powershell
uvicorn app.main:app --reload --port 8000
```

---

## 🐳 Docker Alternative

Don't want to deal with Python versions? Use Docker:

```powershell
cd ..  # Go to project root
docker-compose up -d --build
```

Docker uses the correct Python version automatically.

---

## 🔍 Verification

After setup, verify everything works:

```powershell
# Check Python version (should be 3.10-3.13)
python --version

# Check you're in venv (should show venv path)
where python

# Test import
python -c "import fastapi; print('FastAPI OK')"

# Check server starts
uvicorn app.main:app --reload --port 8000
# Visit: http://localhost:8000/docs
```

---

## ⚠️ Common Issues

### Issue: "Python 3.14 not supported"
**Cause:** Package dependencies don't support Python 3.14 yet  
**Solution:** Install Python 3.12 (see Quick Start above)

### Issue: "pip install" fails with compiler errors
**Cause:** Missing build tools  
**Solutions:**
1. Install Visual Studio Build Tools
2. Use pre-compiled wheels: `pip install --only-binary :all: -r requirements.txt`
3. Use minimal version: `pip install -r requirements-minimal.txt`

### Issue: "execution policy" error when running scripts
**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: psycopg2-binary fails to install
**Solutions:**
1. Use SQLite instead (change in .env): `DATABASE_URL=sqlite+aiosqlite:///./ai_assistant.db`
2. Skip PostgreSQL packages: `pip install -r requirements-minimal.txt`

### Issue: tiktoken fails to install
**Cause:** Python 3.14 not supported  
**Solution:** Use Python 3.12

### Issue: Virtual environment not activating
**Solutions:**
```powershell
# Make sure you're in backend directory
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\backend"

# Use full path
.\venv\Scripts\Activate.ps1

# Or
& ".\venv\Scripts\Activate.ps1"
```

---

## 📊 Installation Options

### Full Installation (Recommended)
```powershell
pip install -r requirements.txt
```
**Includes:**
- ✅ All AI providers
- ✅ RAG document chat
- ✅ PostgreSQL support
- ✅ Redis caching
- ✅ Advanced features

### Minimal Installation
```powershell
pip install -r requirements-minimal.txt
```
**Includes:**
- ✅ Core chat functionality
- ✅ OpenAI & Anthropic providers
- ✅ SQLite (no PostgreSQL)
- ✅ Basic authentication
- ❌ No RAG features
- ❌ No Redis
- ❌ No LangChain

---

## 🎓 Learning Resources

### Understanding the Error Messages

**"Python 3.14 is newer than PyO3's maximum supported version (3.13)"**
- PyO3 is used to build Python extensions from Rust
- Not updated for Python 3.14 yet
- Solution: Use Python 3.12 or 3.13

**"Failed building wheel for psycopg2-binary"**
- PostgreSQL driver needs to compile native code
- May fail without build tools
- Solution: Use SQLite or install Visual Studio Build Tools

**"Fatal error in launcher: Unable to create process"**
- Virtual environment has wrong Python path
- Old venv created with different Python version
- Solution: Delete venv and recreate with correct Python

---

## 🆘 Still Stuck?

1. **Run the checker:**
   ```powershell
   .\check_python.ps1
   ```

2. **Try Docker:**
   ```powershell
   cd ..
   docker-compose up -d --build
   ```

3. **Read detailed guides:**
   - `QUICKSTART.md` - Step-by-step for beginners
   - `SETUP_FIX.md` - Detailed troubleshooting
   - Main `README.md` - Project overview

4. **Get help:**
   - Open GitHub issue with your error messages
   - Include Python version: `python --version`
   - Include what you've tried

---

## 📝 Summary

1. **Install Python 3.12** from python.org
2. **Run `.\check_python.ps1`** to verify
3. **Run `.\setup.ps1`** for automated setup
4. **Edit `.env`** with your API keys
5. **Start server:** `uvicorn app.main:app --reload --port 8000`

**That's it!** 🎉

---

## 🔗 Quick Links

- Python 3.12 Download: https://www.python.org/downloads/release/python-31214/
- Free Groq API: https://console.groq.com/
- Project GitHub: https://github.com/RupendraAlariya/ai-assistant-platform
- FastAPI Docs: https://fastapi.tiangolo.com/
