@echo off
echo ========================================
echo Starting LinguaAI Backend
echo ========================================
echo.

cd backend

echo [1/4] Activating virtual environment...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
)

echo.
echo [2/4] Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo [3/4] Running database migrations...
alembic upgrade head

echo.
echo [4/4] Starting server...
echo.
echo ========================================
echo Backend running at: http://localhost:8000
echo API Docs: http://localhost:8000/api/v1/docs
echo ========================================
echo.

python run.py
