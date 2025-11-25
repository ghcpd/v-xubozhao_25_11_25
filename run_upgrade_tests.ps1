Param()

$VenvDir = '.venv-upgrade'
if (Test-Path $VenvDir) { Remove-Item -Recurse -Force $VenvDir }
python -m venv $VenvDir
& "$VenvDir\Scripts\Activate.ps1"
python -m pip install --upgrade pip

Write-Host "Installing conservative upgraded requirements (best-effort)"
pip install -r requirements-updated-conservative.txt -q -v || Write-Host "Some install steps failed (expected for older sources needing compilers)"

Write-Host "Running pip-audit on the upgraded environment"
pip-audit > pip_audit_upgrade.log || Write-Host "pip-audit produced output"

Write-Host "Outputs: pip_audit_upgrade.log"
