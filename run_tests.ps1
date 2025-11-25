# PowerShell Run Tests Script for Dependency Upgrade Workflow

param(
    [string]$Command = "all"
)

Write-Host "🚀 Running Dependency Upgrade Tests..." -ForegroundColor Green
Write-Host ""

function Run-Audit {
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host "📋 STEP 1: DEPENDENCY AUDIT" -ForegroundColor Cyan
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host ""
    python dependency_auditor.py
    Write-Host ""
}

function Run-Upgrade {
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host "🔄 STEP 2: DEPENDENCY UPGRADE" -ForegroundColor Cyan
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host ""
    python dependency_upgrader.py
    Write-Host ""
}

function Install-Updated {
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host "📥 STEP 3: INSTALL UPDATED DEPENDENCIES" -ForegroundColor Cyan
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host ""
    if (Test-Path "requirements-updated.txt") {
        Write-Host "Installing updated dependencies..." -ForegroundColor Yellow
        pip install -r requirements-updated.txt
        Write-Host "  ✅ Updated dependencies installed" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️  requirements-updated.txt not found" -ForegroundColor Yellow
        Write-Host "  Run upgrade step first!" -ForegroundColor Yellow
    }
    Write-Host ""
}

function Run-Tests {
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host "🧪 STEP 4: TEST DEPENDENCIES" -ForegroundColor Cyan
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host ""
    python test_dependencies.py
    Write-Host ""
}

function Show-Reports {
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host "📊 GENERATED REPORTS" -ForegroundColor Cyan
    Write-Host "="*60 -ForegroundColor Cyan
    Write-Host ""
    
    if (Test-Path "UPGRADE_REPORT.md") {
        Write-Host "📄 UPGRADE_REPORT.md" -ForegroundColor Yellow
        Write-Host ("-"*60)
        Get-Content "UPGRADE_REPORT.md"
        Write-Host ""
    }
    
    if (Test-Path "audit_report.json") {
        Write-Host "📄 audit_report.json - Summary:" -ForegroundColor Yellow
        python -c "import json; r=json.load(open('audit_report.json')); print(f'  Total packages: {r[''total_packages'']}\n  Outdated: {r[''outdated_count'']}\n  Vulnerable: {r[''vulnerable_count'']}')"
        Write-Host ""
    }
    
    if (Test-Path "upgrade_diff_report.json") {
        Write-Host "📄 upgrade_diff_report.json - Summary:" -ForegroundColor Yellow
        python -c "import json; r=json.load(open('upgrade_diff_report.json')); print(f'  Total upgrades: {r[''total_upgrades'']}')"
        Write-Host ""
    }
    
    if (Test-Path "test_report.json") {
        Write-Host "📄 test_report.json - Summary:" -ForegroundColor Yellow
        python -c "import json; r=json.load(open('test_report.json')); print(f'  Total tests: {r[''total_tests'']}\n  Passed: {r[''passed'']}\n  Failed: {r[''failed'']}')"
        Write-Host ""
    }
}

# Main workflow
switch ($Command.ToLower()) {
    "audit" {
        Run-Audit
    }
    "upgrade" {
        Run-Upgrade
    }
    "install" {
        Install-Updated
    }
    "test" {
        Run-Tests
    }
    "reports" {
        Show-Reports
    }
    "all" {
        Run-Audit
        Run-Upgrade
        Install-Updated
        Run-Tests
        Show-Reports
        
        Write-Host "="*60 -ForegroundColor Green
        Write-Host "✅ COMPLETE WORKFLOW FINISHED" -ForegroundColor Green
        Write-Host "="*60 -ForegroundColor Green
        Write-Host ""
        Write-Host "📁 Generated files:" -ForegroundColor Cyan
        Write-Host "  - audit_report.json"
        Write-Host "  - upgrade_diff_report.json"
        Write-Host "  - UPGRADE_REPORT.md"
        Write-Host "  - test_report.json"
        Write-Host "  - requirements-updated.txt"
        Write-Host "  - requirements-backup.txt"
        Write-Host ""
    }
    default {
        Write-Host "Usage: .\run_tests.ps1 {audit|upgrade|install|test|reports|all}" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Commands:"
        Write-Host "  audit    - Run dependency audit"
        Write-Host "  upgrade  - Upgrade dependencies"
        Write-Host "  install  - Install updated dependencies"
        Write-Host "  test     - Test dependencies"
        Write-Host "  reports  - Show all reports"
        Write-Host "  all      - Run complete workflow (default)"
        exit 1
    }
}

Write-Host "✅ Done!" -ForegroundColor Green
