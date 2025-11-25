# PowerShell Setup Script for Dependency Upgrade Testing Environment

Write-Host "🚀 Setting up Dependency Upgrade Test Environment..." -ForegroundColor Green
Write-Host ""

# Check Python version
Write-Host "🐍 Checking Python version..." -ForegroundColor Cyan
python --version
Write-Host ""

# Create virtual environment if it doesn't exist
if (-Not (Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Cyan
    python -m venv venv
    Write-Host "  ✅ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "  ℹ️  Virtual environment already exists" -ForegroundColor Yellow
}
Write-Host ""

# Activate virtual environment
Write-Host "🔌 Activating virtual environment..." -ForegroundColor Cyan
& ".\venv\Scripts\Activate.ps1"
Write-Host "  ✅ Virtual environment activated" -ForegroundColor Green
Write-Host ""

# Upgrade pip
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip -q
Write-Host "  ✅ pip upgraded" -ForegroundColor Green
Write-Host ""

# Install outdated dependencies from requirements.txt
Write-Host "📥 Installing outdated dependencies from requirements.txt..." -ForegroundColor Cyan
pip install -r requirements.txt
Write-Host "  ✅ Outdated dependencies installed" -ForegroundColor Green
Write-Host ""

# Install audit tools
Write-Host "🛠️  Installing audit tools..." -ForegroundColor Cyan
pip install pip-audit safety -q
Write-Host "  ✅ Audit tools installed" -ForegroundColor Green
Write-Host ""

Write-Host "="*60 -ForegroundColor Green
Write-Host "✅ SETUP COMPLETE" -ForegroundColor Green
Write-Host "="*60 -ForegroundColor Green
Write-Host ""
Write-Host "📋 Environment ready for testing!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Run audit: .\run_tests.ps1 audit"
Write-Host "  2. Run upgrade: .\run_tests.ps1 upgrade"
Write-Host "  3. Run tests: .\run_tests.ps1 test"
Write-Host "  4. Or run all: .\run_tests.ps1 all"
Write-Host ""
Write-Host "Or use Makefile:"
Write-Host "  make setup    # (already done)"
Write-Host "  make audit    # Run dependency audit"
Write-Host "  make upgrade  # Upgrade dependencies"
Write-Host "  make test     # Test dependencies"
Write-Host "  make all      # Run complete workflow"
Write-Host ""
Write-Host "="*60 -ForegroundColor Green
