#!/bin/bash

# Test runner script for Dependency Upgrade Testing
# Executes complete audit workflow and validates results

set -e

echo "========================================"
echo "🧪 DEPENDENCY UPGRADE TEST SUITE"
echo "========================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "🔌 Activating virtual environment..."
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        source venv/Scripts/activate 2>/dev/null || . venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    echo -e "${GREEN}✅ Virtual environment activated${NC}"
    echo ""
fi

# Clean previous test results
echo "🧹 Cleaning previous test results..."
rm -f requirements.updated.txt dependency_diff_report.md dependency_report.json
echo -e "${GREEN}✅ Cleaned${NC}"
echo ""

# Run dependency checker
echo "========================================"
echo "📊 RUNNING DEPENDENCY AUDIT"
echo "========================================"
echo ""

python3 dependency_checker.py

echo ""
echo "========================================"
echo "📋 VALIDATING TEST RESULTS"
echo "========================================"
echo ""

# Validate generated files
EXPECTED_FILES=("requirements.updated.txt" "dependency_diff_report.md" "dependency_report.json")
MISSING_FILES=0

for file in "${EXPECTED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✅ $file${NC}"
    else
        echo -e "${RED}❌ $file (missing)${NC}"
        MISSING_FILES=$((MISSING_FILES + 1))
    fi
done

echo ""

# Display report summary
if [ -f "dependency_report.json" ]; then
    echo "========================================"
    echo "📈 AUDIT SUMMARY"
    echo "========================================"
    echo ""
    
    # Parse JSON report (requires jq, or use python fallback)
    if command -v jq &> /dev/null; then
        TOTAL=$(jq -r '.summary.total_packages' dependency_report.json)
        OUTDATED=$(jq -r '.summary.outdated_packages' dependency_report.json)
        VULNERABLE=$(jq -r '.summary.vulnerable_packages' dependency_report.json)
    else
        # Python fallback
        TOTAL=$(python3 -c "import json; print(json.load(open('dependency_report.json'))['summary']['total_packages'])")
        OUTDATED=$(python3 -c "import json; print(json.load(open('dependency_report.json'))['summary']['outdated_packages'])")
        VULNERABLE=$(python3 -c "import json; print(json.load(open('dependency_report.json'))['summary']['vulnerable_packages'])")
    fi
    
    echo "📦 Total packages: $TOTAL"
    echo "⚠️  Outdated packages: $OUTDATED"
    echo "🚨 Vulnerable packages: $VULNERABLE"
    echo ""
fi

# Display diff preview
if [ -f "dependency_diff_report.md" ]; then
    echo "========================================"
    echo "📄 VERSION DIFF PREVIEW"
    echo "========================================"
    echo ""
    head -n 20 dependency_diff_report.md
    echo ""
    echo "(See dependency_diff_report.md for full report)"
    echo ""
fi

# Final test result
echo "========================================"
if [ $MISSING_FILES -eq 0 ]; then
    echo -e "${GREEN}✅ ALL TESTS PASSED${NC}"
else
    echo -e "${RED}❌ TESTS FAILED - $MISSING_FILES file(s) missing${NC}"
fi
echo "========================================"
echo ""

# List generated artifacts
echo "📁 Generated artifacts:"
ls -lh requirements.updated.txt dependency_diff_report.md dependency_report.json 2>/dev/null || true
echo ""

exit $MISSING_FILES
