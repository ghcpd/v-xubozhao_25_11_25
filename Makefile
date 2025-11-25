.PHONY: setup audit upgrade test clean help

PYTHON := python
PIP := $(PYTHON) -m pip
VENV := venv
ACTIVATE := $(VENV)/Scripts/activate

help:
	@echo "Dependency Upgrade Test Suite"
	@echo "============================="
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  setup     - Create virtual environment and install dependencies"
	@echo "  audit     - Run security audit on current dependencies"
	@echo "  upgrade   - Upgrade to new dependency versions"
	@echo "  test      - Run complete test (setup -> audit -> upgrade)"
	@echo "  clean     - Remove virtual environment and generated files"
	@echo "  help      - Show this help message"

setup:
	@echo "Creating virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "Installing tools..."
	$(PIP) install --upgrade pip -q
	$(PIP) install pip-audit safety packaging -q
	@echo "Installing outdated dependencies..."
	$(PIP) install -r requirements.txt -q
	@echo "✓ Setup complete"

audit:
	@echo "Running dependency audit..."
	$(PYTHON) audit_dependencies.py

upgrade:
	@echo "Upgrading dependencies..."
	$(PYTHON) upgrade_dependencies.py

test: setup audit upgrade
	@echo ""
	@echo "=========================================="
	@echo "✅ TEST SUITE COMPLETED SUCCESSFULLY"
	@echo "=========================================="
	@echo ""
	@echo "Generated reports:"
	@[ -f dependency_upgrade_report.txt ] && echo "  ✓ dependency_upgrade_report.txt"

clean:
	@echo "Cleaning up..."
	rm -rf $(VENV)
	rm -f dependency_upgrade_report.txt
	@echo "✓ Cleanup complete"
