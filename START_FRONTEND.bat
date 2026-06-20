@echo off
echo ========================================
echo Starting LinguaAI Frontend
echo ========================================
echo.

cd frontend

echo [1/2] Installing dependencies...
if not exist node_modules (
    npm install
) else (
    echo Dependencies already installed.
)

echo.
echo [2/2] Starting development server...
echo.
echo ========================================
echo Frontend running at: http://localhost:3000
echo ========================================
echo.

npm run dev
