#!/bin/bash

# Setup script for Dependency Upgrade Testing Environment
# Installs required tools and dependencies

set -e

echo "========================================"
echo "🔧 DEPENDENCY UPGRADE ENVIRONMENT SETUP"
echo "========================================"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
echo "📌 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed!${NC}"
    echo "Please install Python 3.8 or later."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✅ Python ${PYTHON_VERSION} found${NC}"
echo ""

# Check if pip is installed
echo "📌 Checking pip installation..."
if ! python3 -m pip --version &> /dev/null; then
    echo -e "${RED}❌ pip is not installed!${NC}"
    exit 1
fi

PIP_VERSION=$(python3 -m pip --version | cut -d' ' -f2)
echo -e "${GREEN}✅ pip ${PIP_VERSION} found${NC}"
echo ""

# Upgrade pip
echo "📦 Upgrading pip to latest version..."
python3 -m pip install --upgrade pip --quiet
echo -e "${GREEN}✅ pip upgraded${NC}"
echo ""

# Create virtual environment (optional but recommended)
echo "🔨 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows
    source venv/Scripts/activate 2>/dev/null || . venv/Scripts/activate
else
    # Unix-like systems
    source venv/bin/activate
fi
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo ""

# Install security audit tools
echo "🔒 Installing security audit tools..."
echo "   - pip-audit (vulnerability scanner)"
echo "   - safety (security checker)"
python3 -m pip install pip-audit safety --quiet
echo -e "${GREEN}✅ Security tools installed${NC}"
echo ""

# Install outdated package from requirements.txt
echo "📦 Installing packages from requirements.txt..."
if [ -f "requirements.txt" ]; then
    python3 -m pip install -r requirements.txt --quiet
    echo -e "${GREEN}✅ Packages installed${NC}"
else
    echo -e "${YELLOW}⚠️  requirements.txt not found${NC}"
fi
echo ""

# Verify installations
echo "🔍 Verifying tool installations..."
echo ""

# Check pip-audit
if python3 -m pip_audit --version &> /dev/null; then
    AUDIT_VERSION=$(python3 -m pip_audit --version | cut -d' ' -f2)
    echo -e "   ${GREEN}✅ pip-audit ${AUDIT_VERSION}${NC}"
else
    echo -e "   ${RED}❌ pip-audit not found${NC}"
fi

# Check safety
if safety --version &> /dev/null; then
    SAFETY_VERSION=$(safety --version | cut -d' ' -f3)
    echo -e "   ${GREEN}✅ safety ${SAFETY_VERSION}${NC}"
else
    echo -e "   ${RED}❌ safety not found${NC}"
fi

echo ""
echo "========================================"
echo "✅ SETUP COMPLETE"
echo "========================================"
echo ""
echo "📋 Next steps:"
echo "   1. Run tests: ./run_tests.sh"
echo "   2. Or use: make test"
echo "   3. Check audit: python3 dependency_checker.py"
echo ""
echo "💡 To activate the virtual environment manually:"
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "   source venv/Scripts/activate"
else
    echo "   source venv/bin/activate"
fi
echo ""
