#!/usr/bin/env bash
set -euo pipefail
VENV_PATH=${VENV_PATH:-.venv}

echo "[run_tests] Running setup..."
"$(dirname "$0")/setup.sh"

# shellcheck source=/dev/null
source "${VENV_PATH}/bin/activate"

echo "[run_tests] Auditing dependencies..."
python scripts/dependency_audit.py --requirements requirements.txt --updated requirements.updated.txt --diff reports/dependency_diff.md

echo "[run_tests] Upgrading installed packages to updated requirements..."
python -m pip install -r requirements.updated.txt

echo "[run_tests] Validating installed versions..."
python scripts/validate_dependencies.py --requirements requirements.updated.txt

echo "[run_tests] Completed. Reports in reports/ and logs/."