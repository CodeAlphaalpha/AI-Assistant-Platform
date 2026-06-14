# Python Version Checker for AI Assistant Platform
# This script checks if you have the correct Python version

Write-Host "`n🔍 Checking Python Installation...`n" -ForegroundColor Cyan

# Function to check a Python installation
function Test-PythonVersion {
    param($pythonPath, $name)
    
    if (Test-Path $pythonPath) {
        try {
            $version = & $pythonPath --version 2>&1
            $versionMatch = $version -match "Python (\d+)\.(\d+)\.(\d+)"
            
            if ($versionMatch) {
                $major = [int]$Matches[1]
                $minor = [int]$Matches[2]
                $patch = [int]$Matches[3]
                
                Write-Host "✅ Found $name at: $pythonPath" -ForegroundColor Green
                Write-Host "   Version: $version" -ForegroundColor Gray
                
                if ($major -eq 3 -and $minor -eq 12) {
                    Write-Host "   ✅ COMPATIBLE - Perfect for this project!" -ForegroundColor Green
                    return @{ Compatible = $true; Path = $pythonPath; Version = $version }
                }
                elseif ($major -eq 3 -and ($minor -ge 10 -and $minor -le 13)) {
                    Write-Host "   ✅ COMPATIBLE - Should work fine" -ForegroundColor Green
                    return @{ Compatible = $true; Path = $pythonPath; Version = $version }
                }
                elseif ($major -eq 3 -and $minor -ge 14) {
                    Write-Host "   ❌ TOO NEW - Python 3.$minor not supported yet" -ForegroundColor Red
                    Write-Host "   Many packages don't support 3.14+" -ForegroundColor Yellow
                    return @{ Compatible = $false; Path = $pythonPath; Version = $version }
                }
                else {
                    Write-Host "   ❌ TOO OLD - Need Python 3.10+" -ForegroundColor Red
                    return @{ Compatible = $false; Path = $pythonPath; Version = $version }
                }
            }
        }
        catch {
            Write-Host "⚠️  Found but can't check version: $pythonPath" -ForegroundColor Yellow
        }
    }
    return $null
}

# Check common Python installation locations
$pythonLocations = @(
    @{ Path = "python"; Name = "Python (in PATH)" },
    @{ Path = "python3"; Name = "Python3 (in PATH)" },
    @{ Path = "C:\Python312\python.exe"; Name = "Python 3.12 (standard location)" },
    @{ Path = "C:\Python311\python.exe"; Name = "Python 3.11 (standard location)" },
    @{ Path = "C:\Python310\python.exe"; Name = "Python 3.10 (standard location)" },
    @{ Path = "C:\Program Files\Python312\python.exe"; Name = "Python 3.12 (Program Files)" },
    @{ Path = "C:\Program Files\Python311\python.exe"; Name = "Python 3.11 (Program Files)" },
    @{ Path = "$env:USERPROFILE\AppData\Local\Programs\Python\Python312\python.exe"; Name = "Python 3.12 (User)" },
    @{ Path = "$env:USERPROFILE\AppData\Local\Programs\Python\Python311\python.exe"; Name = "Python 3.11 (User)" }
)

$foundCompatible = @()
$foundIncompatible = @()

foreach ($location in $pythonLocations) {
    $result = Test-PythonVersion -pythonPath $location.Path -name $location.Name
    
    if ($result) {
        if ($result.Compatible) {
            $foundCompatible += $result
        }
        else {
            $foundIncompatible += $result
        }
    }
    Write-Host ""
}

# Check current venv if it exists
if (Test-Path "venv\Scripts\python.exe") {
    Write-Host "📦 Checking existing virtual environment..." -ForegroundColor Cyan
    $venvResult = Test-PythonVersion -pythonPath "venv\Scripts\python.exe" -name "Current venv"
    Write-Host ""
}

# Summary
Write-Host ("="*70) -ForegroundColor Cyan
Write-Host "📊 SUMMARY" -ForegroundColor Cyan
Write-Host ("="*70) -ForegroundColor Cyan

if ($foundCompatible.Count -gt 0) {
    Write-Host "`n✅ Found $($foundCompatible.Count) compatible Python installation(s):`n" -ForegroundColor Green
    
    foreach ($python in $foundCompatible) {
        Write-Host "   • $($python.Version)" -ForegroundColor Green
        Write-Host "     Path: $($python.Path)" -ForegroundColor Gray
    }
    
    Write-Host "`n💡 Recommended next steps:" -ForegroundColor Yellow
    $bestPython = $foundCompatible[0].Path
    Write-Host "   1. Use this Python: $bestPython" -ForegroundColor White
    Write-Host "   2. Create venv: $bestPython -m venv venv" -ForegroundColor White
    Write-Host "   3. Run setup: .\setup.ps1" -ForegroundColor White
}
else {
    Write-Host "`n❌ No compatible Python found!" -ForegroundColor Red
    Write-Host "`n📥 You need to install Python 3.12:" -ForegroundColor Yellow
    Write-Host "   Download: https://www.python.org/downloads/release/python-31214/" -ForegroundColor Cyan
    Write-Host "   Choose: Windows installer (64-bit)" -ForegroundColor White
    Write-Host "   Install to: C:\Python312" -ForegroundColor White
}

if ($foundIncompatible.Count -gt 0) {
    Write-Host "`n⚠️  Found $($foundIncompatible.Count) incompatible Python version(s):" -ForegroundColor Yellow
    
    foreach ($python in $foundIncompatible) {
        Write-Host "   • $($python.Version) - NOT COMPATIBLE" -ForegroundColor Red
        Write-Host "     Path: $($python.Path)" -ForegroundColor Gray
    }
}

Write-Host "`n" + ("="*70) -ForegroundColor Cyan
Write-Host "`n📖 For more help, see SETUP_FIX.md or QUICKSTART.md`n" -ForegroundColor Gray
