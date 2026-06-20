"""LinguaAI — FastAPI Application Entry Point."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import register_exception_handlers
from app.api.v1 import auth, chat, meetings, documents, analytics, translate, voice, websocket

# Initialize logging before anything else
setup_logging()
logger = get_logger("main")


# ── Lifespan ─────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    logger.info(f"🚀 Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    logger.info(f"   Environment: {settings.ENVIRONMENT}")
    logger.info(f"   Debug mode:  {settings.DEBUG}")
    logger.info(f"   Mock AI:     {settings.MOCK_AI_SERVICES}")

    # Ensure upload directories exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "meetings"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "documents"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "audio"), exist_ok=True)
    
    # Initialize Redis connection
    from app.core.cache import get_redis_client
    try:
        redis_client = await get_redis_client()
        await redis_client.ping()
        logger.info("✅ Redis connected successfully")
    except Exception as e:
        logger.warning(f"⚠️  Redis connection failed: {e}")

    yield

    # Cleanup
    from app.core.cache import close_redis_client
    await close_redis_client()
    logger.info(f"🛑 Shutting down {settings.PROJECT_NAME}")


# ── App Factory ──────────────────────────────────────────────────

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-Powered Multilingual Communication & Meeting Assistant",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan,
)


# ── Middleware ────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if not settings.DEBUG:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*.linguaai.com", "localhost"])


# ── Exception Handlers ───────────────────────────────────────────

register_exception_handlers(app)


# ── Routers ──────────────────────────────────────────────────────

API = settings.API_V1_STR

app.include_router(auth.router,       prefix=f"{API}/auth",      tags=["Authentication"])
app.include_router(chat.router,       prefix=f"{API}/chat",      tags=["Chat & Conversations"])
app.include_router(translate.router,  prefix=f"{API}/translate", tags=["Translation"])
app.include_router(voice.router,      prefix=f"{API}/voice",     tags=["Voice"])
app.include_router(meetings.router,   prefix=f"{API}/meetings",  tags=["Meetings"])
app.include_router(documents.router,  prefix=f"{API}/documents", tags=["Documents & OCR"])
app.include_router(analytics.router,  prefix=f"{API}/analytics", tags=["Analytics"])
app.include_router(websocket.router,  prefix="",                 tags=["WebSocket"])


# ── Health Check ─────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "healthy",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check for monitoring and load balancers."""
    from sqlalchemy import text
    from app.db.database import engine
    from app.core.cache import get_redis_client

    checks = {"api": "ok", "database": "unknown", "redis": "unknown"}

    # Check database
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        checks["database"] = "error"

    # Check Redis
    try:
        redis_client = await get_redis_client()
        await redis_client.ping()
        checks["redis"] = "ok"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        checks["redis"] = "error"

    all_ok = all(v == "ok" for v in checks.values())
    return {
        "status": "healthy" if all_ok else "degraded",
        "checks": checks,
        "version": settings.VERSION,
    }
