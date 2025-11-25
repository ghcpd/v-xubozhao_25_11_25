param(
    [string]$VenvPath = ".venv"
)

$ErrorActionPreference = "Stop"

Write-Host "[setup] Creating virtual environment at $VenvPath if missing..."
if (-not (Test-Path $VenvPath)) {
    python -m venv $VenvPath
}

$venvActivate = Join-Path $VenvPath "Scripts/Activate.ps1"
if (-not (Test-Path $venvActivate)) {
    Write-Error "Could not find activation script at $venvActivate"
}

# Activate venv for the current session
. $venvActivate

Write-Host "[setup] Upgrading pip..."
python -m pip install --upgrade pip

Write-Host "[setup] Installing tooling (pip-audit, safety, packaging, setuptools, wheel)..."
python -m pip install pip-audit safety packaging setuptools wheel

Write-Host "[setup] Installing project requirements from requirements.txt..."
python -m pip install -r requirements.txt

Write-Host "[setup] Done. To activate later, run:`n`n    . $venvActivate`n"