#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Setup script to initialize the dependency upgrade test environment.
    
.DESCRIPTION
    - Creates a Python virtual environment
    - Installs pip-audit and safety tools for vulnerability scanning
    - Installs current (outdated) dependencies from requirements.txt
    - Sets up the test environment
#>

Write-Host "=== Dependency Upgrade Test Environment Setup ===" -ForegroundColor Cyan

# Create virtual environment
Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
python -m venv venv
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to create virtual environment"
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip -q

# Install security audit tools
Write-Host "Installing security audit tools (pip-audit, safety)..." -ForegroundColor Yellow
pip install pip-audit safety -q

# Install original (outdated) dependencies
Write-Host "Installing outdated dependencies from requirements.txt..." -ForegroundColor Yellow
pip install -r requirements.txt -q

Write-Host "`n✓ Environment setup complete!" -ForegroundColor Green
Write-Host "Virtual environment: .\venv" -ForegroundColor Gray
Write-Host "To activate: .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
