# Start Backend Server Script
# This script activates the venv and starts the FastAPI server

Write-Host "`n🚀 Starting AI Assistant Backend...`n" -ForegroundColor Cyan

# Check if venv exists
if (!(Test-Path "venv\Scripts\python.exe")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first." -ForegroundColor Yellow
    exit 1
}

# Check if .env exists
if (!(Test-Path ".env")) {
    Write-Host "⚠️  Warning: .env file not found!" -ForegroundColor Yellow
    if (Test-Path ".env.example") {
        $create = Read-Host "Create .env from .env.example? (y/N)"
        if ($create -eq "y") {
            Copy-Item ".env.example" ".env"
            Write-Host "✅ Created .env file" -ForegroundColor Green
            Write-Host "⚠️  Please edit .env and add your API keys before starting!" -ForegroundColor Yellow
            exit 0
        }
    }
}

# Create data directory if it doesn't exist
if (!(Test-Path "data")) {
    New-Item -ItemType Directory -Path "data" | Out-Null
    Write-Host "✅ Created data directory" -ForegroundColor Green
}

# Activate venv and start server
Write-Host "📦 Using virtual environment: .\venv" -ForegroundColor Gray
Write-Host "🌐 Starting server on http://127.0.0.1:8000" -ForegroundColor Gray
Write-Host "📚 API docs will be at http://127.0.0.1:8000/docs" -ForegroundColor Gray
Write-Host "`nPress CTRL+C to stop the server`n" -ForegroundColor Yellow

# Start uvicorn
& ".\venv\Scripts\uvicorn.exe" app.main:app --reload --port 8000
