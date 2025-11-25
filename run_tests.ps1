#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Main test runner script for the dependency upgrade process.
    
.DESCRIPTION
    Orchestrates the complete test:
    1. Setup environment
    2. Run dependency audit
    3. Perform upgrade
    4. Generate reports
#>

Write-Host @"
╔════════════════════════════════════════════════════════════════════════╗
║                 DEPENDENCY UPGRADE TEST SUITE                          ║
║                                                                        ║
║  This test will:                                                       ║
║  • Setup a Python virtual environment                                  ║
║  • Audit current dependencies for vulnerabilities                      ║
║  • Upgrade to secure versions                                          ║
║  • Generate before/after reports                                       ║
╚════════════════════════════════════════════════════════════════════════╝
"@ -ForegroundColor Cyan

$ErrorActionPreference = "Stop"

# Check if Python is available
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Error "Python not found. Please install Python 3.7 or later."
    exit 1
}

# Step 1: Setup environment
Write-Host "`n" + "="*70 -ForegroundColor Cyan
Write-Host "STEP 1: Setting up environment" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Cyan

if (-not (Test-Path "venv")) {
    & .\setup.ps1
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
    & ".\venv\Scripts\Activate.ps1"
}

# Step 2: Run audit
Write-Host "`n" + "="*70 -ForegroundColor Cyan
Write-Host "STEP 2: Auditing current dependencies" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Cyan

python audit_dependencies.py

# Step 3: Upgrade dependencies
Write-Host "`n" + "="*70 -ForegroundColor Cyan
Write-Host "STEP 3: Upgrading dependencies" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Cyan

python upgrade_dependencies.py

# Step 4: Generate final report
Write-Host "`n" + "="*70 -ForegroundColor Cyan
Write-Host "STEP 4: Generating final report" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Cyan

Write-Host "`nTest execution completed!" -ForegroundColor Green
Write-Host "`nGenerated files:" -ForegroundColor Yellow
Get-Item -Path "dependency_upgrade_report.txt" -ErrorAction SilentlyContinue | ForEach-Object {
    Write-Host "  • $($_.Name)" -ForegroundColor Gray
}

Write-Host "`nKey results:" -ForegroundColor Yellow
Write-Host "  • requirements.txt (original, outdated)" -ForegroundColor Gray
Write-Host "  • requirements-updated.txt (upgraded versions)" -ForegroundColor Gray
Write-Host "  • dependency_upgrade_report.txt (detailed diff)" -ForegroundColor Gray

Write-Host "`n" + "="*70 -ForegroundColor Cyan
Write-Host "✅ TEST COMPLETE" -ForegroundColor Green
Write-Host "="*70 -ForegroundColor Cyan
