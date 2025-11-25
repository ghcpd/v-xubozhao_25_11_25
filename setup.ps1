# PowerShell Setup Script for Dependency Upgrade Testing Environment
# Installs required tools and dependencies for Windows

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🔧 DEPENDENCY UPGRADE ENVIRONMENT SETUP" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "📌 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion found" -ForegroundColor Green
} catch {
    Write-Host "❌ Python 3 is not installed!" -ForegroundColor Red
    Write-Host "Please install Python 3.8 or later from https://www.python.org/downloads/" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Check if pip is installed
Write-Host "📌 Checking pip installation..." -ForegroundColor Yellow
try {
    $pipVersion = python -m pip --version
    Write-Host "✅ $pipVersion found" -ForegroundColor Green
} catch {
    Write-Host "❌ pip is not installed!" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Upgrade pip
Write-Host "📦 Upgrading pip to latest version..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "✅ pip upgraded" -ForegroundColor Green
Write-Host ""

# Create virtual environment
Write-Host "🔨 Creating virtual environment..." -ForegroundColor Yellow
if (-Not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "⚠️  Virtual environment already exists" -ForegroundColor Yellow
}
Write-Host ""

# Activate virtual environment
Write-Host "🔌 Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
Write-Host "✅ Virtual environment activated" -ForegroundColor Green
Write-Host ""

# Install security audit tools
Write-Host "🔒 Installing security audit tools..." -ForegroundColor Yellow
Write-Host "   - pip-audit (vulnerability scanner)"
Write-Host "   - safety (security checker)"
python -m pip install pip-audit safety --quiet
Write-Host "✅ Security tools installed" -ForegroundColor Green
Write-Host ""

# Install packages from requirements.txt
Write-Host "📦 Installing packages from requirements.txt..." -ForegroundColor Yellow
if (Test-Path "requirements.txt") {
    python -m pip install -r requirements.txt --quiet
    Write-Host "✅ Packages installed" -ForegroundColor Green
} else {
    Write-Host "⚠️  requirements.txt not found" -ForegroundColor Yellow
}
Write-Host ""

# Verify installations
Write-Host "🔍 Verifying tool installations..." -ForegroundColor Yellow
Write-Host ""

# Check pip-audit
try {
    $auditVersion = python -m pip_audit --version 2>&1
    Write-Host "   ✅ pip-audit installed" -ForegroundColor Green
} catch {
    Write-Host "   ❌ pip-audit not found" -ForegroundColor Red
}

# Check safety
try {
    $safetyVersion = safety --version 2>&1
    Write-Host "   ✅ safety installed" -ForegroundColor Green
} catch {
    Write-Host "   ❌ safety not found" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ SETUP COMPLETE" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📋 Next steps:" -ForegroundColor Yellow
Write-Host "   1. Run tests: .\run_tests.ps1"
Write-Host "   2. Or use: make test"
Write-Host "   3. Check audit: python dependency_checker.py"
Write-Host ""
Write-Host "💡 To activate the virtual environment manually:" -ForegroundColor Cyan
Write-Host "   .\venv\Scripts\Activate.ps1"
Write-Host ""
