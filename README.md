# 🌐 LinguaAI - AI-Powered Multilingual Communication Platform

> Break language barriers with AI-powered translation, real-time voice communication, document analysis, and meeting transcription.

[![Next.js](https://img.shields.io/badge/Next.js-15-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.14+-blue)](https://www.python.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-blue)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ Features

### 🗣️ Communication
- **Quick Translation** - Instant text translation with AI insights (summary, intent, tone, suggested replies)
- **Voice Translation** - Record or upload audio for speech-to-text and translation
- **Real-time WebSocket** - Live bidirectional translation for conversations
- **AI Chat Assistant** - Multilingual conversations with context-aware analysis

### 📄 Document Processing
- **Document Translation** - Upload PDF, DOCX, TXT files for translation and analysis
- **OCR Scanner** - Extract text from images (menus, signs, documents) and translate
- **Meeting Assistant** - Upload recordings for transcription, summarization, action items extraction

### 📊 Analytics & Management
- **Analytics Dashboard** - Track translation usage, language distribution, activity
- **Settings** - Manage profile, preferred languages, account preferences
- **Multi-language Support** - 10+ languages including EN, ES, FR, DE, HI, JA, KO, ZH, AR, PT

## 🏗️ Architecture

### Frontend (Next.js 15 + React 19)
- **Framework**: Next.js 15 with App Router
- **UI**: shadcn/ui components with Tailwind CSS
- **State**: Zustand + TanStack Query for server state
- **Animations**: Framer Motion
- **Real-time**: WebSocket hooks for live translation
- **Voice**: Web Audio API with MediaRecorder

### Backend (FastAPI + Python)
- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache**: Redis for session and data caching
- **Queue**: Celery for background tasks
- **Auth**: JWT tokens with refresh mechanism
- **AI Services**: Google Cloud (Translate, Speech, Vision), Google Gemini

### AI Integration
- **Translation**: Google Cloud Translation API
- **Speech-to-Text**: Google Cloud Speech-to-Text
- **Text-to-Speech**: Google Cloud Text-to-Speech
- **OCR**: Google Cloud Vision API
- **Analysis**: Google Gemini for summaries, intent, tone
- **Mock Mode**: Development mode without API keys

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.10+
- PostgreSQL 15+
- Redis (optional for dev)

### 1. Clone Repository
```bash
git clone https://github.com/RupendraAlariya/ai-assistant-platform.git
cd ai-assistant-platform
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings (MOCK_AI_SERVICES=True for dev)

# Run migrations
alembic upgrade head

# Start API server
uvicorn app.main:app --reload --port 8000
```

### 3. Celery Worker (Optional)
```bash
# In a new terminal
cd backend
celery -A app.worker.celery_app worker --loglevel=info
```

### 4. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 5. Access Application
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/api/v1/docs
- **API**: http://localhost:8000

## 🔧 Configuration

### Mock Mode (Default)
Perfect for development without API keys:
```env
MOCK_AI_SERVICES=True
```

### Production Mode
Set up Google Cloud credentials:
```env
MOCK_AI_SERVICES=False
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_CLOUD_PROJECT_ID=your-project-id
GEMINI_API_KEY=your-gemini-api-key
```

## 📁 Project Structure

```
LinguaAI/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Config, security, logging
│   │   ├── db/             # Database models
│   │   ├── repositories/   # Data access layer
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   │   └── ai/        # AI service integrations
│   │   ├── utils/          # Utilities
│   │   └── worker/         # Celery tasks
│   ├── alembic/            # Database migrations
│   ├── tests/              # Unit tests
│   ├── requirements.txt
│   └── .env
│
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # App Router pages
│   │   │   ├── (app)/    # Protected routes
│   │   │   └── login/    # Public routes
│   │   ├── components/    # React components
│   │   │   ├── ui/       # shadcn/ui components
│   │   │   └── layout/   # Layout components
│   │   ├── hooks/         # Custom React hooks
│   │   ├── lib/           # Utilities, API client
│   │   └── styles/        # Global styles
│   ├── package.json
│   └── .env.local
│
├── docker-compose.yml      # Docker setup
├── README.md
└── .gitignore
```

## 🎯 Key Features Implementation

### Authentication
- JWT access tokens (8-day expiry)
- Refresh tokens (30-day expiry)
- Automatic token refresh on 401
- Password hashing with bcrypt

### Translation
- Real-time translation with caching
- AI-powered context analysis
- Summary, intent, and tone detection
- Suggested reply generation

### Voice Processing
- Browser-based recording with visualization
- File upload support (MP3, WAV, M4A)
- Speech-to-text with word-level timing
- Text-to-speech with multiple voices

### Document Processing
- PDF, DOCX, TXT, and image support
- OCR for image text extraction
- Async processing with Celery
- Status polling for long-running tasks

### Meeting Assistant
- Audio/video file upload
- Automatic transcription
- Meeting summarization
- Action items extraction
- Follow-up email generation

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📊 API Documentation

Interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc

## 🐳 Docker Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Rupendra Alariya**
- GitHub: [@RupendraAlariya](https://github.com/RupendraAlariya)
- Email: r44050.rupendra@jnujaipur.ac.in

## 🙏 Acknowledgments

- Google Cloud AI Platform
- FastAPI framework
- Next.js and Vercel
- shadcn/ui component library
- All open-source contributors

## 📸 Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Translation
![Translation](docs/screenshots/translation.png)

### Voice Mode
![Voice Mode](docs/screenshots/voice.png)

---

⭐ **Star this repo if you find it helpful!**
