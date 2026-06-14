# 🚀 Quick Start Guide

## ⚠️ Important: Python Version Issue

**Your system has Python 3.14, but this project requires Python 3.12**

Most packages don't support Python 3.14 yet. You need to install Python 3.12.

---

## 📥 Step 1: Install Python 3.12

### Download & Install

1. Go to: **https://www.python.org/downloads/release/python-31214/**
2. Download: **Windows installer (64-bit)**
3. During installation:
   - ✅ Check "Add Python 3.12 to PATH"
   - Choose "Customize installation"
   - Install to: `C:\Python312`
4. Verify:
   ```powershell
   C:\Python312\python.exe --version
   # Should show: Python 3.12.14
   ```

---

## 🛠️ Step 2: Setup Backend (Automated)

Open PowerShell and run:

```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\backend"
.\setup.ps1
```

**If you get an execution policy error:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then run .\setup.ps1 again
```

The script will:
- ✅ Remove old broken virtual environment
- ✅ Create new venv with Python 3.12
- ✅ Install all dependencies
- ✅ Setup configuration files

---

## 🔧 Step 3: Manual Setup (Alternative)

If the automated script doesn't work:

### 3.1 Clean up and create venv
```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\backend"

# Remove old venv
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue

# Create new venv with Python 3.12
C:\Python312\python.exe -m venv venv
```

### 3.2 Activate and install
```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### 3.3 If full install fails
Try the minimal version (without RAG features):
```powershell
pip install -r requirements-minimal.txt
```

---

## ⚙️ Step 4: Configure Environment

1. **Copy environment template:**
   ```powershell
   Copy-Item .env.example .env
   ```

2. **Edit `.env` file** and add at least one API key:
   
   **Recommended for testing (Free):**
   ```env
   GROQ_API_KEY=your_groq_key_here
   ```
   Get free key at: https://console.groq.com/

   **Or use OpenAI:**
   ```env
   OPENAI_API_KEY=your_openai_key_here
   ```

   **Required (generate random secrets):**
   ```env
   JWT_SECRET_KEY=your-secret-key-here-at-least-32-chars
   SESSION_SECRET_KEY=another-secret-key-here-32-chars
   ```

   **Database (default SQLite - no setup needed):**
   ```env
   DATABASE_URL=sqlite+aiosqlite:///./ai_assistant.db
   ```

---

## 🚀 Step 5: Start Backend

```powershell
# Make sure venv is activated (you should see (venv) in prompt)
.\venv\Scripts\Activate.ps1

# Start the server
uvicorn app.main:app --reload --port 8000
```

**Backend runs at:** http://localhost:8000
**API Docs:** http://localhost:8000/docs

---

## 🎨 Step 6: Setup Frontend

Open a **new** PowerShell window:

```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant\frontend"

# Install dependencies
npm install

# Start dev server
npm run dev
```

**Frontend runs at:** http://localhost:3000

---

## 🐳 Alternative: Use Docker (Easiest)

If you have Docker installed:

```powershell
cd "C:\Users\rupen\Desktop\Project\kiro\LLM Chatbot Assistant"
docker-compose up -d --build
```

This handles Python version automatically.

---

## ❓ Troubleshooting

### Problem: "Python 3.14 not supported"
**Solution:** Install Python 3.12 as described in Step 1

### Problem: "pip install" fails with build errors
**Solutions:**
1. Make sure you're using Python 3.12
2. Try minimal install: `pip install -r requirements-minimal.txt`
3. Install Visual Studio Build Tools:
   https://visualstudio.microsoft.com/downloads/ (Build Tools for Visual Studio)

### Problem: Can't activate virtual environment
**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: "ModuleNotFoundError" when running uvicorn
**Solution:** Make sure venv is activated:
```powershell
.\venv\Scripts\Activate.ps1
# You should see (venv) in your prompt
```

### Problem: Database errors
**Solution:** Use SQLite (default):
```env
DATABASE_URL=sqlite+aiosqlite:///./ai_assistant.db
```

### Problem: Redis connection errors
**Solution:** The app works without Redis (auto fallback to memory)

---

## 📋 Quick Reference

### Start Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

### Start Frontend
```powershell
cd frontend
npm run dev
```

### Run Tests
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest tests/ -v
```

---

## 📚 Additional Resources

- **Full Setup Guide:** `backend/SETUP_FIX.md`
- **Project README:** `README.md`
- **Python 3.12 Download:** https://www.python.org/downloads/
- **Free Groq API Key:** https://console.groq.com/

---

## 🆘 Still Having Issues?

1. Check `backend/SETUP_FIX.md` for detailed troubleshooting
2. Make sure Python 3.12 is installed correctly
3. Try the minimal installation: `requirements-minimal.txt`
4. Use Docker if available

---

**Need Help?** Open an issue on GitHub with:
- Your Python version: `python --version`
- Error messages
- What you've tried
