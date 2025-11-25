# PowerShell setup script - Windows environment
param(
    [string]$Python = "python"
)

$venv = ".venv"
$venvUpdated = ".venv-updated"

Write-Output "Creating virtual environment: $venv"
$Python -m venv $venv
Write-Output "Installing tools into $venv"
& "$venv/Scripts/Activate.ps1"
python -m pip install --upgrade pip setuptools wheel
pip install requests packaging pip-audit
pip install -r dev-requirements.txt
pip install -r sample-requirements.txt

Write-Output "Creating updated environment: $venvUpdated"
$Python -m venv $venvUpdated
& "$venvUpdated/Scripts/Activate.ps1"
python -m pip install --upgrade pip setuptools wheel
pip install requests packaging pip-audit

Write-Output "Setup complete. To activate use: .\$venv\Scripts\Activate.ps1"
