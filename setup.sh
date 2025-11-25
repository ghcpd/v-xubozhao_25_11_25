#!/usr/bin/env bash
# Create a reproducible python venv, install audit tools and ensure pip is updated
set -euo pipefail

VENV_DIR=".venv-audit"
PYTHON=${PYTHON:-python3}

echo "Setting up virtualenv at ${VENV_DIR} using ${PYTHON}"
${PYTHON} -m venv "${VENV_DIR}"
source "${VENV_DIR}/bin/activate"
python -m pip install --upgrade pip setuptools wheel

echo "Installing audit & helper tools (pip-audit, safety)"
pip install pip-audit safety packaging

echo "Environment setup complete. Activate venv with: source ${VENV_DIR}/bin/activate"
