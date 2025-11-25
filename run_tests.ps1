# PowerShell runner for the test pipeline
param(
    [string]$Python = "python"
)

$VENV = ".venv"
$VENV_UPDATED = ".venv-updated"

if (-not (Test-Path $VENV)) {
    Write-Error "$VENV not found. Run .\setup.ps1 to prepare the environment."
    exit 1
}

Write-Output "Activating baseline env: $VENV"
& "$PWD\$VENV\Scripts\Activate.ps1"
python -V
pip -V

Write-Output "Running pip-audit before (sample-requirements)"
pip-audit -r sample-requirements.txt --format=json > audit-before.json
pip-audit -r sample-requirements.txt > audit-before.log

Write-Output "Generating upgrade suggestions"
python scripts\audit_upgrade.py sample-requirements.txt --output requirements-updated.txt

if (-not (Test-Path $VENV_UPDATED)) {
    Write-Error "$VENV_UPDATED not found. Run .\setup.ps1 to create updated env."
    exit 1
}
Write-Output "Activating updated env: $VENV_UPDATED"
& "$PWD\$VENV_UPDATED\Scripts\Activate.ps1"
python -m pip install -r requirements-updated.txt

Write-Output "Running pip-audit after (requirements-updated)"
pip-audit -r requirements-updated.txt --format=json > audit-after.json
pip-audit -r requirements-updated.txt > audit-after.log

Write-Output "Generating diff report"
python scripts\generate_diff.py --before sample-requirements.txt --after requirements-updated.txt --out diff-report.txt

Write-Output "Validating installed versions"
python scripts\validate_versions.py --req requirements-updated.txt --out validation.log

Write-Output "Summary:"
Get-Content diff-report.txt
Get-Content audit-before.log
Get-Content audit-after.log

Write-Output "Done."
