Param()
Write-Host "Running test orchestration (PowerShell)"

$VenvDir = '.venv-audit'
if (-not (Test-Path $VenvDir)) {
    Write-Host "Virtualenv not present — running setup.ps1"
    ./setup.ps1 -VenvDir $VenvDir
}

& "$VenvDir\Scripts\Activate.ps1"
python -m pip install --upgrade pip

Write-Host "Installing project requirements into venv"
pip install -r requirements.txt

Write-Host "Gathering outdated list"
pip list --outdated --format=json > pip_outdated.json

Write-Host "Generating requirements-updated.txt and version-diff.md"
python .\scripts\audit_and_suggest.py --pip-json pip_outdated.json --requirements requirements.txt

Write-Host "Running pip-audit"
pip-audit > pip_audit.log

if (Get-Command safety -ErrorAction SilentlyContinue) {
    Write-Host "Running safety check"
    safety check -r requirements.txt --json > safety_report.json
}

Write-Host "==== VERSION DIFF ===="
Get-Content version-diff.md

Write-Host "Completed - outputs: requirements-updated.txt, version-diff.md, pip_outdated.json, pip_audit.log"
