# LinguaAI - Quick Start Guide

## ✅ Issue Fixed
The routing conflict has been resolved. The duplicate `/chat` route has been removed and the build cache cleared.

## 🚀 Starting the Application

### Prerequisites
- ✅ Python 3.14.6 (Installed)
- ✅ Node.js v24.13.0 (Installed)
- ✅ PostgreSQL (Running on port 5432)
- ⚠️ Redis (Optional - app will work without it in dev mode)

### 1. Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Run database migrations (first time only)
python -m alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Expected output:
# 🚀 Starting LinguaAI v1.0.0
# Environment: development
# Debug mode: True
# Mock AI: True
# ✅ Redis connected successfully (or ⚠️ warning if not running)
# INFO: Uvicorn running on http://0.0.0.0:8000
```

### 2. Celery Worker (Optional - for async tasks)

```powershell
# In a NEW terminal window
cd backend
celery -A app.worker.celery_app worker --loglevel=info --concurrency=2

# This enables:
# - Document processing (PDF, DOCX, images with OCR)
# - Meeting transcription and analysis
# - Background translation tasks
```

### 3. Frontend Setup

```powershell
# Navigate to frontend directory
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev

# Expected output:
# ▲ Next.js 15.x.x
# - Local: http://localhost:3000
# - Network: http://192.168.x.x:3000
# ✓ Ready in XXXms
```

## 🌐 Access the Application

**Frontend:** http://localhost:3000  
**Backend API:** http://localhost:8000  
**API Docs:** http://localhost:8000/api/v1/docs  

## 🧪 Testing Features

### 1. User Registration & Login
1. Go to http://localhost:3000
2. Click "Sign up" (if not redirected to login)
3. Register: `test@example.com` / `password123`
4. Login with the same credentials
5. ✅ Should redirect to /dashboard

### 2. Quick Translation
1. Navigate to **Translate** page
2. Enter text: "Hello, how are you?"
3. Select target language: Spanish
4. Click **Translate**
5. ✅ Should see translation + AI insights (summary, intent, tone, suggestions)

### 3. Analytics Dashboard
1. Navigate to **Dashboard**
2. ✅ Should see stats cards with real counts from database
3. ✅ Should see language usage breakdown (if you've done translations)

### 4. Voice Translation
1. Navigate to **Voice** page
2. **Tab 1 - Record:** Click microphone, allow browser permissions, speak, stop
3. **Tab 2 - Upload:** Upload an audio file (.mp3, .wav)
4. ✅ Should see transcription and translation

### 5. OCR Scanner
1. Navigate to **OCR** page
2. Select target language
3. Upload an image with text (menu, sign, document)
4. ✅ Should extract text and translate it

### 6. Document Translation
1. Navigate to **Documents** page
2. Drag & drop or select: PDF, DOCX, TXT, or image
3. Select target language
4. Click **Upload & Translate**
5. ✅ Status changes: pending → processing → completed
6. ✅ Click eye icon to view translation

### 7. Meeting Assistant
1. Navigate to **Meetings** page
2. Upload audio/video file (meeting recording)
3. ✅ Processing shows with status
4. ✅ Once complete, expand to see:
   - Meeting summary
   - Action items
   - Key decisions
   - Follow-up email draft

### 8. Settings
1. Navigate to **Settings** page
2. Update your name
3. Change preferred language
4. Click **Save Changes**
5. ✅ Should see success message

## 🔧 Configuration

### Mock Mode (Default)
By default, `MOCK_AI_SERVICES=True` in `.env`, so:
- ✅ No API keys needed
- ✅ All features work with simulated responses
- ✅ Perfect for development and testing

### Production Mode (Real AI)
To use real Google Cloud AI services:

1. Edit `backend/.env`:
```env
MOCK_AI_SERVICES=False
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_CLOUD_PROJECT_ID=your-project-id
GEMINI_API_KEY=your-gemini-api-key
```

2. Restart backend server

## 🐛 Troubleshooting

### Port Already in Use
```powershell
# Find and kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use different port
uvicorn app.main:app --reload --port 8001
```

### Frontend Build Errors
```powershell
# Clear cache and reinstall
cd frontend
rm -rf .next node_modules
npm install
npm run dev
```

### Database Connection Error
```powershell
# Check PostgreSQL is running
netstat -ano | findstr :5432

# Run migrations
cd backend
python -m alembic upgrade head
```

### Redis Warnings (Can ignore)
If you see:
```
⚠️ Redis connection failed: [Errno 10061] No connection could be made
```
This is OK! The app will work without Redis in development mode.

## 📊 System Status Check

```powershell
# Check running services
netstat -ano | findstr ":5432 :6379 :8000 :3000"

# Should show:
# 5432 - PostgreSQL ✅
# 6379 - Redis (optional)
# 8000 - Backend API ✅
# 3000 - Frontend ✅
```

## 🎯 Feature Status

| Feature | Backend | Frontend | Status |
|---------|---------|----------|--------|
| User Auth | ✅ | ✅ | Ready |
| Translation | ✅ | ✅ | Ready |
| AI Analysis | ✅ | ✅ | Ready |
| Voice | ✅ | ✅ | Ready |
| OCR | ✅ | ✅ | Ready |
| Documents | ✅ | ✅ | Needs Celery |
| Meetings | ✅ | ✅ | Needs Celery |
| Analytics | ✅ | ✅ | Ready |
| Settings | ✅ | ✅ | Ready |
| WebSocket | ✅ | ✅ | Ready |

## 📝 Notes

- **Mock Mode** is enabled by default - no API keys required
- **Celery** is optional - only needed for document/meeting processing
- **Redis** is optional - app works without it in dev mode
- All features have loading states and error handling
- Dark/light mode is supported throughout
- Mobile-responsive design

## 🎉 You're Ready!

The routing issue is fixed. Just start the services and test! 🚀
