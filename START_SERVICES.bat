@echo off
echo ========================================
echo Starting LinguaAI Services
echo ========================================
echo.

echo [1/2] Starting Docker services (Postgres + Redis)...
docker-compose up -d postgres redis

echo.
echo [2/2] Waiting for services to be ready...
timeout /t 5 /nobreak > nul

echo.
echo ========================================
echo Services Status:
echo ========================================
docker-compose ps

echo.
echo ✅ Services are ready!
echo.
echo Next steps:
echo 1. Run START_BACKEND.bat to start the API server
echo 2. Run START_FRONTEND.bat to start the web interface
echo.
pause
