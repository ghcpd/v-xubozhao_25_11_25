#!/usr/bin/env bash
set -euo pipefail

VENV_DIR=".venv-audit"
if [ ! -d "${VENV_DIR}" ]; then
  echo "Virtualenv not present. Running setup.sh"
  ./setup.sh
fi

source "${VENV_DIR}/bin/activate"
python -m pip install --upgrade pip

echo "Installing project requirements (old pins) into venv to check for outdated packages"
pip install -r requirements.txt

echo "Gathering list of outdated packages (pip list --outdated)"
pip list --outdated --format=json > pip_outdated.json

echo "Generating requirements-updated.txt and version-diff.md"
python scripts/audit_and_suggest.py --pip-json pip_outdated.json --requirements requirements.txt

echo "Running pip-audit to detect vulnerabilities"
pip-audit > pip_audit.log || true

echo "Running safety check (best-effort)"
if command -v safety >/dev/null 2>&1; then
  safety check -r requirements.txt --json > safety_report.json || true
else
  echo "safety is not installed in this environment"
fi

echo "==== VERSION DIFF ===="
cat version-diff.md || true

echo "==== PIP-AUDIT LOG (last 100 lines) ===="
tail -n 100 pip_audit.log || true

echo "==== SAFETY OUTPUT (if available) ===="
if [ -f safety_report.json ]; then
  cat safety_report.json
fi

echo "Completed. Generated: requirements-updated.txt, version-diff.md, pip_outdated.json, pip_audit.log"
