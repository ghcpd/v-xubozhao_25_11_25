#!/usr/bin/env bash
set -euo pipefail

# Run the full audit/upgrade/diff pipeline in a reproducible way.
VENV_DIR=".venv"
VENV_UPDATED_DIR=".venv-updated"

if [ ! -d "$VENV_DIR" ]; then
  echo "Virtual env $VENV_DIR not found. Run ./setup.sh first."
  exit 1
fi

# Activate baseline env and run pip-audit against sample reqs
. "$VENV_DIR/bin/activate"
python -V
pip -V

pip-audit -r sample-requirements.txt --format=json > audit-before.json || true
pip-audit -r sample-requirements.txt > audit-before.log || true

# Generate upgrade suggestions
python scripts/audit_upgrade.py sample-requirements.txt --output requirements-updated.txt

# Run pip-audit on updated requirements using updated venv
if [ ! -d "$VENV_UPDATED_DIR" ]; then
  echo "Virtual env $VENV_UPDATED_DIR not found. Run ./setup.sh first."
  exit 1
fi

. "$VENV_UPDATED_DIR/bin/activate"
python -m pip install -r requirements-updated.txt
pip-audit -r requirements-updated.txt --format=json > audit-after.json || true
pip-audit -r requirements-updated.txt > audit-after.log || true

# Generate diff report
python scripts/generate_diff.py --before sample-requirements.txt --after requirements-updated.txt --out diff-report.txt

# Validate installed versions
python scripts/validate_versions.py --req requirements-updated.txt --out validation.log

# Print a short summary
echo "Audit before saved to audit-before.log (and .json)"
echo "Audit after saved to audit-after.log (and .json)"
echo "Generated diff report at diff-report.txt"
echo "Validation written to validation.log"

cat diff-report.txt

exit 0
