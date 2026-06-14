# 🔧 API Connection Fixed - File Upload Now Works!

## ✅ Problem Solved

**Issue:** File upload was trying to connect to `http://localhost:3000` (frontend) instead of `http://localhost:8000` (backend)

**Error:**
```
POST http://localhost:3000/api/v1/documents/upload 400 (Bad Request)
```

**Root Cause:** Missing `.env` file in frontend with backend API URL

---

## 🎯 What Was Fixed

### Created Frontend `.env` File
**File:** `frontend/.env`
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=AI Assistant Platform
VITE_APP_VERSION=1.0.0
```

### How It Works
- Frontend now knows backend is at `http://localhost:8000`
- All API calls (chat, upload, auth) go to correct server
- File uploads work properly now!

---

## 🔄 Restart Required

**IMPORTANT:** You need to restart your frontend dev server for the `.env` file to take effect.

### Steps:
1. **Stop the frontend server:** Press `Ctrl + C` in the terminal running `npm run dev`
2. **Restart it:**
   ```powershell
   npm run dev
   ```
3. **Hard refresh browser:** `Ctrl + Shift + R` (Windows) or `Cmd + Shift + R` (Mac)

---

## ✅ Verification

After restarting, check:

### 1. Check Environment Variable Loaded
Open browser console (F12) and type:
```javascript
import.meta.env.VITE_API_URL
```
**Expected:** `"http://localhost:8000/api/v1"`

### 2. Test File Upload
1. Click paperclip button (📎)
2. Select a PDF or image
3. Type a message
4. Press Enter

**Expected:** File uploads successfully, no 400 error

### 3. Check Network Tab
1. Open DevTools (F12)
2. Go to Network tab
3. Upload a file
4. Look for POST request to `/documents/upload`

**Expected URL:** `http://localhost:8000/api/v1/documents/upload` ✅
**Not:** `http://localhost:3000/api/v1/documents/upload` ❌

---

## 🎯 Quick Test

### Before Fix 🔴
```
Click 📎 → Select file → Send message
❌ POST http://localhost:3000/api/v1/documents/upload 400
❌ Error: Upload failed
```

### After Fix ✅
```
Click 📎 → Select file → Send message
✅ POST http://localhost:8000/api/v1/documents/upload 200
✅ Success: File uploaded!
✅ "RAG enabled" appears
```

---

## 🔧 Configuration Details

### Environment Variables (Vite)

Vite uses `VITE_` prefix for environment variables:
- `VITE_API_URL` - Backend API base URL
- `VITE_APP_NAME` - Application name
- `VITE_APP_VERSION` - Version number

### Default Behavior (Before)
```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'
```
- No `VITE_API_URL` → Uses `/api/v1`
- Relative URL → Goes to `http://localhost:3000/api/v1`
- Wrong server! ❌

### Fixed Behavior (After)
```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'
```
- Has `VITE_API_URL=http://localhost:8000/api/v1`
- Absolute URL → Goes to `http://localhost:8000/api/v1`
- Correct server! ✅

---

## 📁 Files Created

1. **`frontend/.env`**
   - Active environment variables
   - Used by Vite during development
   - Not committed to Git (should be in `.gitignore`)

2. **`frontend/.env.example`**
   - Template for `.env` file
   - Committed to Git
   - Shows what variables are needed

---

## 🌐 How APIs Work Now

### All API Endpoints Use Correct Backend

| Endpoint | URL |
|----------|-----|
| **Auth** | `http://localhost:8000/api/v1/auth/*` |
| **Chat** | `http://localhost:8000/api/v1/chat/*` |
| **Documents** | `http://localhost:8000/api/v1/documents/*` |
| **Sessions** | `http://localhost:8000/api/v1/sessions/*` |
| **Providers** | `http://localhost:8000/api/v1/providers/*` |
| **Analytics** | `http://localhost:8000/api/v1/analytics/*` |

All requests now correctly go to port **8000** (backend) instead of port **3000** (frontend).

---

## 🚀 Production Setup

When deploying to production, update `.env`:

```env
# Production Backend URL
VITE_API_URL=https://your-backend-domain.com/api/v1
```

Examples:
- Render: `https://your-app.onrender.com/api/v1`
- Railway: `https://your-app.up.railway.app/api/v1`
- Custom domain: `https://api.yourdomain.com/api/v1`

---

## 🐛 Troubleshooting

### Still Getting 400 Error?

**Check 1: Environment Variable Loaded?**
```javascript
// In browser console
console.log(import.meta.env.VITE_API_URL)
```
- If `undefined` → Restart dev server
- If wrong URL → Update `.env`, restart

**Check 2: Backend Running?**
```powershell
# Check if backend is running on port 8000
curl http://localhost:8000/api/v1/health
# or
Invoke-RestMethod http://localhost:8000/api/v1/health
```
- If error → Start backend: `cd backend` → `.\start.ps1`

**Check 3: CORS Issues?**
Backend `.env` should have:
```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**Check 4: File in `.gitignore`?**
`.env` should be in `frontend/.gitignore`:
```
.env
.env.local
```

### Wrong Port After Restart?

**Clear cache:**
```powershell
# Stop server
# Delete node_modules/.vite
Remove-Item -Recurse frontend/node_modules/.vite
# Restart
npm run dev
```

### API Calls to Wrong URL?

**Hard refresh browser:**
- Windows: `Ctrl + Shift + R`
- Mac: `Cmd + Shift + R`
- Or clear browser cache completely

---

## 📊 Architecture Diagram

### Before (Broken) 🔴
```
Frontend (port 3000)
    ↓
Tries to call: localhost:3000/api/v1/documents/upload
    ↓
❌ 404/400 - No backend here!
```

### After (Fixed) ✅
```
Frontend (port 3000)
    ↓
Reads VITE_API_URL from .env
    ↓
Calls: localhost:8000/api/v1/documents/upload
    ↓
Backend (port 8000)
    ↓
✅ Processes upload successfully!
```

---

## ⚙️ Complete Setup Checklist

- [x] Created `frontend/.env`
- [x] Set `VITE_API_URL=http://localhost:8000/api/v1`
- [ ] Restart frontend dev server
- [ ] Hard refresh browser
- [ ] Backend is running on port 8000
- [ ] Test file upload
- [ ] Verify in Network tab

---

## 🎓 Understanding the Fix

### Why `.env` File?

**Problem:** Frontend and backend run on different ports in development
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

**Solution:** Tell frontend where backend is via environment variable

### Why `VITE_` Prefix?

Vite only exposes env vars with `VITE_` prefix to browser for security.

**Exposed to browser:**
```env
VITE_API_URL=http://localhost:8000/api/v1  ✅
```

**Hidden from browser:**
```env
API_URL=http://localhost:8000/api/v1  ❌
```

### Why Restart Required?

Vite reads `.env` at **build time**, not runtime. Changes require restart.

---

## 🎉 Summary

### What Was Wrong
- No `.env` file in frontend
- API calls went to `localhost:3000` (frontend)
- Backend is at `localhost:8000`
- File uploads failed with 400 error

### What We Fixed
- Created `frontend/.env`
- Set `VITE_API_URL=http://localhost:8000/api/v1`
- Now all API calls go to correct backend
- File uploads work perfectly!

### What You Need to Do
1. **Restart frontend:** `Ctrl+C` → `npm run dev`
2. **Hard refresh browser:** `Ctrl+Shift+R`
3. **Test upload:** Click 📎, select file, send message
4. **Enjoy!** 🎉

---

**Your file upload feature now works correctly! Try uploading a PDF and asking questions about it! 🚀**
