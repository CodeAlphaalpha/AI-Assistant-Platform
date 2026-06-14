# 🚨 SETUP INSTRUCTIONS - READ THIS FIRST

## Problem Identified

Your backend setup failed because **you have Python 3.14 installed**, which is too new for this project.

### Why Python 3.14 Doesn't Work
- `tiktoken` (OpenAI's tokenizer) → max Python 3.13
- `pydantic-core` (validation) → max Python 3.13  
- `psycopg2-binary` (PostgreSQL) → build fails on 3.14
- Many other packages haven't been updated for 3.14 yet

**Solution: Install Python 3.12** ✅

---

## 🎯 Choose Your Path

### Path A: Automated Setup (Recommended) ⭐

1. **Install Python 3.12**
   - Download: https://www.python.org/downloads/release/python-31214/
   - Get: Windows installer (64-bit)
   - Install to: `C:\Python312`

2. **Run Setup Script**
   ```powershell
   cd backend
   .\check_python.ps1    # Check your Python versions
   .\setup.ps1          # Automated setup
   ```

3. **Start Backend**
   ```powershell
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --port 8000
   ```

**Time: 10-15 minutes**

---

### Path B: Docker (Easiest) 🐳

If you have Docker installed:

```powershell
docker-compose up -d --build
```

**Time: 5 minutes**  
**No Python version issues!**

---

### Path C: Manual Setup (Full Control) 🔧

See: `backend/README_SETUP.md` for detailed step-by-step instructions

**Time: 15-20 minutes**

---

## 📚 Documentation Guide

| File | When to Read It |
|------|-----------------|
| **`QUICKSTART.md`** | ⭐ Start here - beginner-friendly guide |
| `backend/SETUP_FIX.md` | Detailed Python version troubleshooting |
| `backend/README_SETUP.md` | Complete setup reference |
| `backend/check_python.ps1` | Run this to check Python versions |
| `backend/setup.ps1` | Automated setup script |
| `README.md` | Project overview and features |

---

## ⚡ Quick Commands

### Check Your Python Version
```powershell
cd backend
.\check_python.ps1
```

### Automated Setup
```powershell
cd backend
.\setup.ps1
```

### Manual Setup
```powershell
cd backend
Remove-Item -Recurse -Force venv
C:\Python312\python.exe -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Start Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

### Start Frontend
```powershell
cd frontend
npm install
npm run dev
```

---

## ✅ Verification Checklist

After setup, verify:

- [ ] Python 3.12 installed: `C:\Python312\python.exe --version`
- [ ] Virtual environment created: `backend/venv/` folder exists
- [ ] Dependencies installed: `.\venv\Scripts\pip.exe list`
- [ ] Environment configured: `backend/.env` file exists with API keys
- [ ] Backend starts: `uvicorn app.main:app --reload --port 8000`
- [ ] API docs work: Visit http://localhost:8000/docs
- [ ] Frontend starts: `npm run dev` in frontend folder
- [ ] App loads: Visit http://localhost:3000

---

## 🆘 Troubleshooting

### "Python 3.14 not supported"
→ Install Python 3.12 from python.org

### "pip install fails"
→ Try: `pip install -r requirements-minimal.txt`

### "Can't activate venv"
→ Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### "Module not found"
→ Make sure venv is activated (you should see `(venv)` in prompt)

### More help needed?
→ See `backend/SETUP_FIX.md` for detailed troubleshooting

---

## 🚀 Getting Started After Setup

1. **Configure API Keys** (in `backend/.env`):
   ```env
   # Free & Fast (Recommended for testing)
   GROQ_API_KEY=your_key_here
   
   # Or OpenAI
   OPENAI_API_KEY=your_key_here
   
   # Required secrets (generate random 32+ char strings)
   JWT_SECRET_KEY=generate-a-random-secret-here
   SESSION_SECRET_KEY=another-random-secret-here
   ```

2. **Start Backend:**
   ```powershell
   cd backend
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --port 8000
   ```

3. **Start Frontend** (new terminal):
   ```powershell
   cd frontend
   npm run dev
   ```

4. **Open App:** http://localhost:3000

---

## 📖 Next Steps

1. ✅ Read `QUICKSTART.md` for detailed setup
2. ✅ Get API keys:
   - Free Groq: https://console.groq.com/
   - OpenAI: https://platform.openai.com/
3. ✅ Configure `.env` file
4. ✅ Start backend and frontend
5. ✅ Test the app!

---

## 💡 Tips

- **Use Groq** for free testing (very fast!)
- **SQLite** works fine for development (no PostgreSQL needed)
- **Redis** is optional (auto-fallback to memory)
- **Docker** avoids all Python version issues

---

## 🎓 Understanding the Project

```
AI Assistant Platform
├── backend/           # FastAPI Python backend
│   ├── app/          # Main application code
│   ├── venv/         # Virtual environment (Python 3.12)
│   ├── .env          # Configuration (API keys, secrets)
│   └── requirements.txt  # Python dependencies
│
├── frontend/         # React TypeScript frontend
│   ├── src/          # Source code
│   └── package.json  # Node dependencies
│
└── docker-compose.yml  # Docker setup (alternative)
```

---

## 🔗 Resources

- **Python 3.12:** https://www.python.org/downloads/release/python-31214/
- **Free Groq API:** https://console.groq.com/
- **OpenAI API:** https://platform.openai.com/
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **React Docs:** https://react.dev/

---

## 📞 Need Help?

1. Check your Python version: `.\check_python.ps1`
2. Read `QUICKSTART.md` for step-by-step guide
3. Try Docker: `docker-compose up -d --build`
4. Open GitHub issue with error details

---

**Remember:** The key issue is Python version. Install Python 3.12, and everything else will work! 🎉
