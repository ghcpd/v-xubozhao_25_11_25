Param(
    [string]$VenvDir = ".venv-audit",
    [string]$Python = "python"
)

Write-Host "Creating virtual environment '$VenvDir' using $Python"
& $Python -m venv $VenvDir

$Activate = Join-Path $VenvDir 'Scripts\Activate.ps1'
Write-Host "Activating: $Activate"
& $Activate

Write-Host "Upgrading pip and installing tools (pip-audit, safety, packaging)"
python -m pip install --upgrade pip setuptools wheel
pip install pip-audit safety packaging

Write-Host "Setup complete. To activate later: .\$VenvDir\Scripts\Activate.ps1"
