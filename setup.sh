#!/usr/bin/env bash
set -euo pipefail

VENV_PATH=${VENV_PATH:-.venv}

echo "[setup] Creating virtual environment at ${VENV_PATH} if missing..."
if [ ! -d "${VENV_PATH}" ]; then
  python3 -m venv "${VENV_PATH}"
fi

# shellcheck source=/dev/null
source "${VENV_PATH}/bin/activate"

echo "[setup] Upgrading pip..."
python -m pip install --upgrade pip

echo "[setup] Installing tooling (pip-audit, safety, packaging, setuptools, wheel)..."
python -m pip install pip-audit safety packaging setuptools wheel

echo "[setup] Installing project requirements from requirements.txt..."
python -m pip install -r requirements.txt

echo "[setup] Done. To activate later, run:\n\n    source ${VENV_PATH}/bin/activate\n"