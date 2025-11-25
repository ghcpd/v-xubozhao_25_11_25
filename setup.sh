#!/usr/bin/env bash
set -euo pipefail

# Setup script for Unix-like shells. Creates virtual envs and installs required tools.
VENV_DIR=".venv"
VENV_UPDATED_DIR=".venv-updated"
PYTHON=${PYTHON:-python3}

$PYTHON -m venv "$VENV_DIR"
. "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip setuptools wheel
# Tools we need for auditing and script requirements
pip install requests packaging pip-audit
pip install -r dev-requirements.txt

# Install the sample requirements to simulate an existing environment
pip install -r sample-requirements.txt

# Prepare a separate environment for the updated requirements
$PYTHON -m venv "$VENV_UPDATED_DIR"
. "$VENV_UPDATED_DIR/bin/activate"
python -m pip install --upgrade pip setuptools wheel
pip install requests packaging pip-audit

# Keep the base env clean; leaving the updated env's installation to the test pipeline

echo "Setup complete. Activate with: source $VENV_DIR/bin/activate" 
