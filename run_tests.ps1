# PowerShell Test Runner for Dependency Upgrade Testing
# Executes complete audit workflow and validates results for Windows

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🧪 DEPENDENCY UPGRADE TEST SUITE" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment if it exists
if (Test-Path "venv") {
    Write-Host "🔌 Activating virtual environment..." -ForegroundColor Yellow
    & .\venv\Scripts\Activate.ps1
    Write-Host "✅ Virtual environment activated" -ForegroundColor Green
    Write-Host ""
}

# Clean previous test results
Write-Host "🧹 Cleaning previous test results..." -ForegroundColor Yellow
Remove-Item -Path "requirements.updated.txt" -ErrorAction SilentlyContinue
Remove-Item -Path "dependency_diff_report.md" -ErrorAction SilentlyContinue
Remove-Item -Path "dependency_report.json" -ErrorAction SilentlyContinue
Write-Host "✅ Cleaned" -ForegroundColor Green
Write-Host ""

# Run dependency checker
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "📊 RUNNING DEPENDENCY AUDIT" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

python dependency_checker.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "📋 VALIDATING TEST RESULTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Validate generated files
$expectedFiles = @("requirements.updated.txt", "dependency_diff_report.md", "dependency_report.json")
$missingFiles = 0

foreach ($file in $expectedFiles) {
    if (Test-Path $file) {
        Write-Host "✅ $file" -ForegroundColor Green
    } else {
        Write-Host "❌ $file (missing)" -ForegroundColor Red
        $missingFiles++
    }
}

Write-Host ""

# Display report summary
if (Test-Path "dependency_report.json") {
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "📈 AUDIT SUMMARY" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    
    # Parse JSON report using Python
    $total = python -c "import json; print(json.load(open('dependency_report.json'))['summary']['total_packages'])"
    $outdated = python -c "import json; print(json.load(open('dependency_report.json'))['summary']['outdated_packages'])"
    $vulnerable = python -c "import json; print(json.load(open('dependency_report.json'))['summary']['vulnerable_packages'])"
    
    Write-Host "📦 Total packages: $total"
    Write-Host "⚠️  Outdated packages: $outdated"
    Write-Host "🚨 Vulnerable packages: $vulnerable"
    Write-Host ""
}

# Display diff preview
if (Test-Path "dependency_diff_report.md") {
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "📄 VERSION DIFF PREVIEW" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Get-Content "dependency_diff_report.md" -Head 20
    Write-Host ""
    Write-Host "(See dependency_diff_report.md for full report)"
    Write-Host ""
}

# Final test result
Write-Host "========================================" -ForegroundColor Cyan
if ($missingFiles -eq 0) {
    Write-Host "✅ ALL TESTS PASSED" -ForegroundColor Green
} else {
    Write-Host "❌ TESTS FAILED - $missingFiles file(s) missing" -ForegroundColor Red
}
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# List generated artifacts
Write-Host "📁 Generated artifacts:" -ForegroundColor Yellow
if (Test-Path "requirements.updated.txt") { Get-Item "requirements.updated.txt" | Select-Object Name, Length, LastWriteTime }
if (Test-Path "dependency_diff_report.md") { Get-Item "dependency_diff_report.md" | Select-Object Name, Length, LastWriteTime }
if (Test-Path "dependency_report.json") { Get-Item "dependency_report.json" | Select-Object Name, Length, LastWriteTime }
Write-Host ""

exit $missingFiles
