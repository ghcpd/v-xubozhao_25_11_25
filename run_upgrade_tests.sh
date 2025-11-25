#!/usr/bin/env bash
set -euo pipefail

UP_VENV=".venv-upgrade"
PY=${PY:-python3}

echo "Creating upgrade-check venv ${UP_VENV}"
$PY -m venv "${UP_VENV}"
source "${UP_VENV}/bin/activate"
python -m pip install --upgrade pip

echo "Attempting to install conservative upgraded requirements"
pip install -r requirements-updated-conservative.txt || true

echo "Run pip-audit against upgraded set"
pip-audit > pip_audit_upgrade.log || true

echo "Outputs: pip_audit_upgrade.log"
