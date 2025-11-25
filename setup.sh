#!/usr/bin/env bash
# Setup script for Linux/macOS environments

set -e

echo "=== Dependency Upgrade Test Environment Setup (Linux/macOS) ==="

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip -q

# Install security audit tools
echo "Installing security audit tools (pip-audit, safety)..."
pip install pip-audit safety packaging -q

# Install original (outdated) dependencies
echo "Installing outdated dependencies from requirements.txt..."
pip install -r requirements.txt -q

echo ""
echo "✓ Environment setup complete!"
echo "Virtual environment: ./venv"
echo "To activate: source venv/bin/activate"
