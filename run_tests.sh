#!/bin/bash
# Run tests script for dependency upgrade workflow

set -e  # Exit on error

COMMAND=${1:-all}

echo "🚀 Running Dependency Upgrade Tests..."
echo ""

# Function to run audit
run_audit() {
    echo "="*60
    echo "📋 STEP 1: DEPENDENCY AUDIT"
    echo "="*60
    echo ""
    python dependency_auditor.py
    echo ""
}

# Function to run upgrade
run_upgrade() {
    echo "="*60
    echo "🔄 STEP 2: DEPENDENCY UPGRADE"
    echo "="*60
    echo ""
    python dependency_upgrader.py
    echo ""
}

# Function to install updated dependencies
install_updated() {
    echo "="*60
    echo "📥 STEP 3: INSTALL UPDATED DEPENDENCIES"
    echo "="*60
    echo ""
    if [ -f "requirements-updated.txt" ]; then
        echo "Installing updated dependencies..."
        pip install -r requirements-updated.txt
        echo "  ✅ Updated dependencies installed"
    else
        echo "  ⚠️  requirements-updated.txt not found"
        echo "  Run upgrade step first!"
    fi
    echo ""
}

# Function to run tests
run_tests() {
    echo "="*60
    echo "🧪 STEP 4: TEST DEPENDENCIES"
    echo "="*60
    echo ""
    python test_dependencies.py
    echo ""
}

# Function to display reports
show_reports() {
    echo "="*60
    echo "📊 GENERATED REPORTS"
    echo "="*60
    echo ""
    
    if [ -f "UPGRADE_REPORT.md" ]; then
        echo "📄 UPGRADE_REPORT.md"
        echo "-"*60
        cat UPGRADE_REPORT.md
        echo ""
    fi
    
    if [ -f "audit_report.json" ]; then
        echo "📄 audit_report.json - Summary:"
        python -c "import json; r=json.load(open('audit_report.json')); print(f\"  Total packages: {r['total_packages']}\n  Outdated: {r['outdated_count']}\n  Vulnerable: {r['vulnerable_count']}\")"
        echo ""
    fi
    
    if [ -f "upgrade_diff_report.json" ]; then
        echo "📄 upgrade_diff_report.json - Summary:"
        python -c "import json; r=json.load(open('upgrade_diff_report.json')); print(f\"  Total upgrades: {r['total_upgrades']}\")"
        echo ""
    fi
    
    if [ -f "test_report.json" ]; then
        echo "📄 test_report.json - Summary:"
        python -c "import json; r=json.load(open('test_report.json')); print(f\"  Total tests: {r['total_tests']}\n  Passed: {r['passed']}\n  Failed: {r['failed']}\")"
        echo ""
    fi
}

# Main workflow
case $COMMAND in
    audit)
        run_audit
        ;;
    upgrade)
        run_upgrade
        ;;
    install)
        install_updated
        ;;
    test)
        run_tests
        ;;
    reports)
        show_reports
        ;;
    all)
        run_audit
        run_upgrade
        install_updated
        run_tests
        show_reports
        echo "="*60
        echo "✅ COMPLETE WORKFLOW FINISHED"
        echo "="*60
        echo ""
        echo "📁 Generated files:"
        echo "  - audit_report.json"
        echo "  - upgrade_diff_report.json"
        echo "  - UPGRADE_REPORT.md"
        echo "  - test_report.json"
        echo "  - requirements-updated.txt"
        echo "  - requirements-backup.txt"
        echo ""
        ;;
    *)
        echo "Usage: $0 {audit|upgrade|install|test|reports|all}"
        echo ""
        echo "Commands:"
        echo "  audit    - Run dependency audit"
        echo "  upgrade  - Upgrade dependencies"
        echo "  install  - Install updated dependencies"
        echo "  test     - Test dependencies"
        echo "  reports  - Show all reports"
        echo "  all      - Run complete workflow (default)"
        exit 1
        ;;
esac

echo "✅ Done!"
