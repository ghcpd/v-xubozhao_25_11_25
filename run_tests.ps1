param(
    [string]$VenvPath = ".venv"
)

$ErrorActionPreference = "Stop"

Write-Host "[run_tests] Running setup..."
& "$PSScriptRoot/setup.ps1" -VenvPath $VenvPath

$venvActivate = Join-Path $VenvPath "Scripts/Activate.ps1"
. $venvActivate

Write-Host "[run_tests] Auditing dependencies..."
python scripts/dependency_audit.py --requirements requirements.txt --updated requirements.updated.txt --diff reports/dependency_diff.md

Write-Host "[run_tests] Upgrading installed packages to updated requirements..."
python -m pip install -r requirements.updated.txt

Write-Host "[run_tests] Validating installed versions..."
python scripts/validate_dependencies.py --requirements requirements.updated.txt

Write-Host "[run_tests] Completed. Reports in reports/ and logs/."