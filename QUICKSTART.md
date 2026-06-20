# 🚀 LINGUAAI - QUICKSTART GUIDE

## ✅ WHAT'S BEEN BUILT

### Backend (70% Complete)
- ✅ FastAPI with async/await
- ✅ PostgreSQL + SQLAlchemy ORM
- ✅ JWT authentication + refresh tokens
- ✅ Repository pattern
- ✅ Redis caching layer
- ✅ Rate limiting middleware
- ✅ Input validation & sanitization
- ✅ File upload validation
- ✅ Pagination helpers
- ✅ Gemini AI service
- ✅ Translation service
- ✅ Database migrations
- ⏳ Speech-to-text (needs implementation)
- ⏳ Text-to-speech (needs implementation)
- ⏳ OCR/Vision (needs implementation)
- ⏳ WebSocket for real-time (needs implementation)
- ⏳ Complete Celery tasks (needs implementation)

### Frontend (40% Complete)
- ✅ Next.js 15 + React 19
- ✅ TypeScript
- ✅ Tailwind CSS + shadcn/ui
- ✅ Framer Motion
- ✅ Dark/Light theme
- ✅ Basic routing structure
- ⏳ Component library (needs expansion)
- ⏳ API integration layer (needs completion)
- ⏳ State management (needs implementation)
- ⏳ All feature pages (needs implementation)

---

## 🏃 QUICK START (5 MINUTES)

### Prerequisites:
- Docker & Docker Compose
- Node.js 18+
- Python 3.11+

### 1. Clone & Setup
```bash
cd LinguaAI

# Start services (Postgres + Redis)
docker-compose up -d postgres redis

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload

# (New terminal) Start Celery worker
celery -A app.worker.celery_app worker --loglevel=info

# Frontend setup (new terminal)
cd ../frontend
npm install
npm run dev
```

### 2. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/v1/docs

### 3. Create First User
```bash
# Using API docs or curl:
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@linguaai.com",
    "password": "Demo@2026!",
    "full_name": "Demo User"
  }'
```

---

## 📋 CONFIGURATION

### Backend `.env` File
Create `backend/.env`:

```env
# App
PROJECT_NAME=LinguaAI
VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

# Security
SECRET_KEY=your-super-secret-key-change-in-production
RATE_LIMIT_ENABLED=True
RATE_LIMIT_PER_MINUTE=100

# Database
DATABASE_URL=postgresql+asyncpg://linguaai:linguaai_password@localhost:5432/linguaai_db

# Redis
REDIS_URL=redis://localhost:6379/0

# AI Services (Set to False when you have real API keys)
MOCK_AI_SERVICES=True
GEMINI_API_KEY=your-gemini-api-key-here
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_CLOUD_PROJECT_ID=your-project-id

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# File Upload
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE_MB=50
MAX_AUDIO_SIZE_MB=100
```

### Frontend `.env.local`
Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
```

---

## 🧪 TEST THE API

### 1. Register User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "Test@123!", "full_name": "Test User"}'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=Test@123!"
```

### 3. Quick Translation
```bash
TOKEN="your-access-token"
curl -X POST http://localhost:8000/api/v1/translate/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, how are you?",
    "target_language": "es",
    "include_analysis": true
  }'
```

### 4. Create Conversation
```bash
curl -X POST http://localhost:8000/api/v1/chat/conversations \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My First Conversation",
    "source_lang": "en",
    "target_lang": "fr"
  }'
```

---

## 🎯 CURRENT STATUS & NEXT STEPS

### ✅ FULLY WORKING NOW:
1. User registration & authentication
2. Quick translation endpoint
3. Conversation management
4. Message translation with AI analysis
5. File upload (meetings, documents)
6. Analytics dashboard endpoint
7. Caching & rate limiting

### 🔧 NEEDS COMPLETION:
1. **AI Services**:
   - Speech-to-text implementation
   - Text-to-speech implementation
   - Vision/OCR implementation

2. **Real-time Features**:
   - WebSocket implementation
   - Interpreter mode
   - Live translation

3. **Background Processing**:
   - Complete Celery tasks
   - Meeting transcription
   - Document processing

4. **Frontend**:
   - Complete component library
   - Build all feature pages
   - API integration
   - State management

---

## 📁 PROJECT STRUCTURE

```
LinguaAI/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API endpoints
│   │   ├── core/            # Config, security, caching
│   │   ├── db/              # Database models
│   │   ├── repositories/    # Data access layer
│   │   ├── services/        # Business logic
│   │   │   └── ai/          # AI services
│   │   ├── utils/           # Utilities
│   │   ├── worker/          # Celery tasks
│   │   └── main.py          # App entry point
│   ├── alembic/             # Database migrations
│   ├── tests/               # Tests
│   └── requirements.txt     # Dependencies
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js pages
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities, API client
│   │   ├── hooks/           # Custom hooks
│   │   └── store/           # State management
│   └── package.json         # Dependencies
└── docker-compose.yml       # Services orchestration
```

---

## 🐛 TROUBLESHOOTING

### Database Connection Error
```bash
# Check if Postgres is running
docker ps | grep postgres

# Restart Postgres
docker-compose restart postgres
```

### Redis Connection Error
```bash
# Check if Redis is running
docker ps | grep redis

# Restart Redis
docker-compose restart redis
```

### Alembic Migration Error
```bash
# Reset database (CAUTION: Deletes all data)
docker-compose down -v
docker-compose up -d postgres redis
alembic upgrade head
```

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

---

## 📚 API DOCUMENTATION

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

---

## 🎨 DESIGN SYSTEM

### Colors:
- Primary: Blue (#3B82F6)
- Secondary: Purple (#8B5CF6)
- Success: Green (#10B981)
- Warning: Yellow (#F59E0B)
- Error: Red (#EF4444)

### Typography:
- Font: Inter (sans-serif)
- Headings: Bold, large
- Body: Regular, readable

### Spacing:
- Scale: 4px base (4, 8, 12, 16, 20, 24, 32, 40, 48, 64)

---

## 🚀 DEPLOYMENT (When Ready)

### Backend (Railway):
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and init
railway login
railway init
railway up
```

### Frontend (Vercel):
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel
```

---

## 📞 SUPPORT & RESOURCES

- **Backend Docs**: See `backend/IMPLEMENTATION_GUIDE.md`
- **API Reference**: http://localhost:8000/api/v1/docs
- **Component Library**: See `frontend/src/components/`
- **Architecture**: See `ARCHITECTURE.md` (when created)

---

## 💡 DEVELOPMENT TIPS

1. **Enable Hot Reload**:
   - Backend: `uvicorn app.main:app --reload`
   - Frontend: `npm run dev` (enabled by default)

2. **Debug Mode**:
   - Set `DEBUG=True` in backend `.env`
   - Check logs in terminal

3. **Database GUI**:
   - Use pgAdmin, DBeaver, or TablePlus
   - Connect to `localhost:5432`

4. **Redis GUI**:
   - Use RedisInsight or redis-cli
   - Connect to `localhost:6379`

5. **Test with Postman**:
   - Import OpenAPI spec from `/api/v1/openapi.json`
   - Set up environment variables

---

## 🎯 NEXT PRIORITIES

1. ✅ **Phase 1 Complete**: Core infrastructure
2. 🔧 **Phase 2 Ongoing**: Complete AI services
3. ⏳ **Phase 3 Next**: Real-time features
4. ⏳ **Phase 4**: Background processing
5. ⏳ **Phase 5-8**: Frontend implementation
6. ⏳ **Phase 9**: Testing & security
7. ⏳ **Phase 10**: Deployment

---

**Status**: Development in progress | **Version**: 1.0.0 | **Last Updated**: 2026-06-20
