.PHONY: help setup audit upgrade install test reports all clean

help:
	@echo "Dependency Upgrade Testing Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  setup    - Set up the testing environment"
	@echo "  audit    - Run dependency audit"
	@echo "  upgrade  - Upgrade dependencies"
	@echo "  install  - Install updated dependencies"
	@echo "  test     - Test dependencies"
	@echo "  reports  - Display all reports"
	@echo "  all      - Run complete workflow"
	@echo "  clean    - Clean up generated files"
	@echo ""

setup:
	@echo "🚀 Setting up environment..."
	@python -m venv venv || python3 -m venv venv
	@.\venv\Scripts\activate.ps1 ; python -m pip install --upgrade pip -q
	@.\venv\Scripts\activate.ps1 ; pip install -r requirements.txt
	@.\venv\Scripts\activate.ps1 ; pip install pip-audit safety -q
	@echo "✅ Setup complete"

audit:
	@echo "📋 Running dependency audit..."
	@.\venv\Scripts\activate.ps1 ; python dependency_auditor.py

upgrade:
	@echo "🔄 Upgrading dependencies..."
	@.\venv\Scripts\activate.ps1 ; python dependency_upgrader.py

install:
	@echo "📥 Installing updated dependencies..."
	@.\venv\Scripts\activate.ps1 ; pip install -r requirements-updated.txt

test:
	@echo "🧪 Testing dependencies..."
	@.\venv\Scripts\activate.ps1 ; python test_dependencies.py

reports:
	@echo "📊 Displaying reports..."
	@if exist UPGRADE_REPORT.md type UPGRADE_REPORT.md
	@echo ""
	@if exist audit_report.json python -c "import json; r=json.load(open('audit_report.json')); print(f'Audit: {r[\"outdated_count\"]} outdated, {r[\"vulnerable_count\"]} vulnerable')"
	@if exist upgrade_diff_report.json python -c "import json; r=json.load(open('upgrade_diff_report.json')); print(f'Upgrades: {r[\"total_upgrades\"]} packages')"
	@if exist test_report.json python -c "import json; r=json.load(open('test_report.json')); print(f'Tests: {r[\"passed\"]}/{r[\"total_tests\"]} passed')"

all: audit upgrade install test reports
	@echo ""
	@echo "="*60
	@echo "✅ Complete workflow finished!"
	@echo "="*60

clean:
	@echo "🧹 Cleaning up..."
	@if exist audit_report.json del audit_report.json
	@if exist upgrade_diff_report.json del upgrade_diff_report.json
	@if exist UPGRADE_REPORT.md del UPGRADE_REPORT.md
	@if exist test_report.json del test_report.json
	@if exist requirements-updated.txt del requirements-updated.txt
	@if exist requirements-backup.txt del requirements-backup.txt
	@if exist venv rmdir /s /q venv
	@echo "✅ Cleanup complete"
