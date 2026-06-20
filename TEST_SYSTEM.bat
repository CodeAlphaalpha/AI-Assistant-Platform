@echo off
echo ========================================
echo Testing LinguaAI System
echo ========================================
echo.

echo [1/3] Checking Docker services...
docker-compose ps
echo.

echo [2/3] Testing API health...
curl -s http://localhost:8000/health
echo.
echo.

echo [3/3] Running API tests...
cd backend
python test_api.py

echo.
echo ========================================
echo Test Complete!
echo ========================================
pause
