# Backend Setup Script for Python 3.12
# This script automates the backend setup process

Write-Host "`n🤖 AI Assistant Platform - Backend Setup`n" -ForegroundColor Cyan

# Check if Python 3.12 is available
$python312Paths = @(
    "C:\Python312\python.exe",
    "C:\Program Files\Python312\python.exe",
    "C:\Users\$env:USERNAME\AppData\Local\Programs\Python\Python312\python.exe"
)

$pythonExe = $null
foreach ($path in $python312Paths) {
    if (Test-Path $path) {
        $pythonExe = $path
        Write-Host "✅ Found Python 3.12 at: $path" -ForegroundColor Green
        break
    }
}

if (-not $pythonExe) {
    Write-Host "❌ Python 3.12 not found!" -ForegroundColor Red
    Write-Host "`nPlease install Python 3.12 from:" -ForegroundColor Yellow
    Write-Host "https://www.python.org/downloads/release/python-31214/`n" -ForegroundColor Yellow
    Write-Host "After installation, run this script again." -ForegroundColor Yellow
    exit 1
}

# Verify Python version
$pythonVersion = & $pythonExe --version 2>&1
Write-Host "Python version: $pythonVersion" -ForegroundColor Gray

if ($pythonVersion -notmatch "3\.12") {
    Write-Host "⚠️  Warning: Expected Python 3.12, but found: $pythonVersion" -ForegroundColor Yellow
    $continue = Read-Host "Continue anyway? (y/N)"
    if ($continue -ne "y") { exit 0 }
}

# Navigate to backend directory
$backendDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $backendDir
Write-Host "`n📁 Working directory: $backendDir`n" -ForegroundColor Gray

# Step 1: Remove old virtual environment
Write-Host "🗑️  Removing old virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue
    Write-Host "✅ Old venv removed" -ForegroundColor Green
} else {
    Write-Host "✅ No old venv found" -ForegroundColor Green
}

# Step 2: Create new virtual environment
Write-Host "`n🔧 Creating new virtual environment with Python 3.12..." -ForegroundColor Yellow
& $pythonExe -m venv venv

if (-not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "❌ Failed to create virtual environment!" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Virtual environment created" -ForegroundColor Green

# Step 3: Activate virtual environment and upgrade pip
Write-Host "`n⬆️  Upgrading pip..." -ForegroundColor Yellow
& ".\venv\Scripts\python.exe" -m pip install --upgrade pip --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️  pip upgrade had issues, but continuing..." -ForegroundColor Yellow
} else {
    Write-Host "✅ pip upgraded" -ForegroundColor Green
}

# Step 4: Install dependencies
Write-Host "`n📦 Installing dependencies (this may take 5-10 minutes)..." -ForegroundColor Yellow
Write-Host "    Installing packages..." -ForegroundColor Gray

& ".\venv\Scripts\pip.exe" install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n❌ Failed to install dependencies!" -ForegroundColor Red
    Write-Host "Please check the error messages above." -ForegroundColor Yellow
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  - Wrong Python version (need 3.12)" -ForegroundColor Yellow
    Write-Host "  - Missing build tools (install Visual Studio Build Tools)" -ForegroundColor Yellow
    Write-Host "  - Network issues (check internet connection)" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Dependencies installed successfully!" -ForegroundColor Green

# Step 5: Setup .env file
Write-Host "`n⚙️  Setting up environment configuration..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✅ Created .env file from .env.example" -ForegroundColor Green
        Write-Host "⚠️  IMPORTANT: Edit .env and add your API keys!" -ForegroundColor Yellow
    } else {
        Write-Host "⚠️  .env.example not found, skipping .env creation" -ForegroundColor Yellow
    }
} else {
    Write-Host "✅ .env file already exists" -ForegroundColor Green
}

# Step 6: Database setup (optional)
Write-Host "`n💾 Database setup..." -ForegroundColor Yellow
if (Test-Path ".env") {
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "DATABASE_URL.*sqlite") {
        Write-Host "✅ Using SQLite (no additional setup needed)" -ForegroundColor Green
    } elseif ($envContent -match "DATABASE_URL.*postgres") {
        Write-Host "⚠️  PostgreSQL detected - make sure it's running" -ForegroundColor Yellow
        $runMigrations = Read-Host "Run database migrations now? (y/N)"
        if ($runMigrations -eq "y") {
            & ".\venv\Scripts\alembic.exe" upgrade head
            if ($LASTEXITCODE -eq 0) {
                Write-Host "✅ Database migrations completed" -ForegroundColor Green
            } else {
                Write-Host "⚠️  Migration failed - you may need to run it manually" -ForegroundColor Yellow
            }
        }
    }
}

# Final summary
Write-Host "`n" + ("="*60) -ForegroundColor Cyan
Write-Host "✨ Setup Complete!" -ForegroundColor Green
Write-Host ("="*60) -ForegroundColor Cyan

Write-Host "`n📝 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Edit .env and add your API keys (at least one LLM provider)" -ForegroundColor White
Write-Host "   2. Activate the virtual environment:" -ForegroundColor White
Write-Host "      .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "   3. Start the backend server:" -ForegroundColor White
Write-Host "      uvicorn app.main:app --reload --port 8000" -ForegroundColor Cyan
Write-Host "   4. API docs will be at: http://localhost:8000/docs" -ForegroundColor White

Write-Host "`n🚀 Quick Start (run these commands):" -ForegroundColor Yellow
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "   uvicorn app.main:app --reload --port 8000" -ForegroundColor Cyan

Write-Host "`n💡 Tips:" -ForegroundColor Yellow
Write-Host "   - Use Groq API (free) for quick testing" -ForegroundColor White
Write-Host "   - SQLite works fine for development" -ForegroundColor White
Write-Host "   - Redis is optional (auto fallback to memory)" -ForegroundColor White

Write-Host "`n📖 For more help, see SETUP_FIX.md`n" -ForegroundColor Gray
