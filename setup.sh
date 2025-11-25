#!/bin/bash
# Setup script for dependency upgrade testing environment

set -e  # Exit on error

echo "🚀 Setting up Dependency Upgrade Test Environment..."
echo ""

# Check Python version
echo "🐍 Checking Python version..."
python --version || python3 --version
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv || python3 -m venv venv
    echo "  ✅ Virtual environment created"
else
    echo "  ℹ️  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    echo "  ⚠️  Could not find activation script"
fi
echo "  ✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
python -m pip install --upgrade pip -q
echo "  ✅ pip upgraded"
echo ""

# Install outdated dependencies from requirements.txt
echo "📥 Installing outdated dependencies from requirements.txt..."
pip install -r requirements.txt
echo "  ✅ Outdated dependencies installed"
echo ""

# Install audit tools
echo "🛠️  Installing audit tools..."
pip install pip-audit safety -q
echo "  ✅ Audit tools installed"
echo ""

echo "="*60
echo "✅ SETUP COMPLETE"
echo "="*60
echo ""
echo "📋 Environment ready for testing!"
echo ""
echo "Next steps:"
echo "  1. Run audit: ./run_tests.sh audit"
echo "  2. Run upgrade: ./run_tests.sh upgrade"
echo "  3. Run tests: ./run_tests.sh test"
echo "  4. Or run all: ./run_tests.sh all"
echo ""
echo "Or use Makefile:"
echo "  make setup    # (already done)"
echo "  make audit    # Run dependency audit"
echo "  make upgrade  # Upgrade dependencies"
echo "  make test     # Test dependencies"
echo "  make all      # Run complete workflow"
echo ""
echo "="*60
