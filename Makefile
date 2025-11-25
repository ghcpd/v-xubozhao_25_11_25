.PHONY: help setup test audit clean upgrade install verify all unittest coverage

# Color output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)========================================$(NC)"
	@echo "$(BLUE)📦 Dependency Upgrade Test Suite$(NC)"
	@echo "$(BLUE)========================================$(NC)"
	@echo ""
	@echo "Available targets:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2}'
	@echo ""

setup: ## Install dependencies and setup environment
	@echo "$(YELLOW)🔧 Setting up environment...$(NC)"
	@chmod +x setup.sh run_tests.sh
	@./setup.sh

test: ## Run complete dependency audit test suite
	@echo "$(YELLOW)🧪 Running tests...$(NC)"
	@chmod +x run_tests.sh
	@./run_tests.sh

audit: ## Run dependency audit only
	@echo "$(YELLOW)🔍 Running dependency audit...$(NC)"
	@python3 dependency_checker.py

clean: ## Clean generated files
	@echo "$(YELLOW)🧹 Cleaning generated files...$(NC)"
	@rm -f requirements.updated.txt
	@rm -f dependency_diff_report.md
	@rm -f dependency_report.json
	@rm -rf venv
	@rm -rf __pycache__
	@echo "$(GREEN)✅ Cleaned$(NC)"

upgrade: ## Upgrade all dependencies to latest versions
	@echo "$(YELLOW)⬆️  Upgrading dependencies...$(NC)"
	@if [ -f requirements.updated.txt ]; then \
		pip install -r requirements.updated.txt; \
		cp requirements.updated.txt requirements.txt; \
		echo "$(GREEN)✅ Dependencies upgraded$(NC)"; \
	else \
		echo "$(RED)❌ Error: requirements.updated.txt not found. Run 'make audit' first.$(NC)"; \
		exit 1; \
	fi

install: ## Install current dependencies
	@echo "$(YELLOW)📦 Installing dependencies...$(NC)"
	@pip install -r requirements.txt
	@echo "$(GREEN)✅ Dependencies installed$(NC)"

verify: ## Verify security tools installation
	@echo "$(YELLOW)🔍 Verifying installations...$(NC)"
	@echo ""
	@python3 --version || echo "$(RED)❌ Python not found$(NC)"
	@pip --version || echo "$(RED)❌ pip not found$(NC)"
	@python3 -m pip_audit --version || echo "$(RED)❌ pip-audit not found$(NC)"
	@safety --version || echo "$(RED)❌ safety not found$(NC)"
	@echo ""

all: clean setup test ## Run full workflow: clean, setup, and test
	@echo "$(GREEN)========================================$(NC)"
	@echo "$(GREEN)✅ Full workflow completed$(NC)"
	@echo "$(GREEN)========================================$(NC)"

quick-audit: ## Quick audit without security checks
	@echo "$(YELLOW)⚡ Running quick audit...$(NC)"
	@python3 -c "from dependency_checker import DependencyChecker; c = DependencyChecker(); c.parse_requirements(); c.check_outdated_packages(); c.generate_version_diff_report()"

check-outdated: ## Check for outdated packages only
	@echo "$(YELLOW)🔍 Checking for outdated packages...$(NC)"
	@pip list --outdated

security-audit: ## Run security audit only
	@echo "$(YELLOW)🔒 Running security audit...$(NC)"
	@python3 -m pip_audit -r requirements.txt || true
	@safety check -r requirements.txt || true

report: ## Display latest audit report
	@if [ -f dependency_diff_report.md ]; then \
		cat dependency_diff_report.md; \
	else \
		echo "$(RED)❌ No report found. Run 'make audit' first.$(NC)"; \
	fi

json-report: ## Display JSON report
	@if [ -f dependency_report.json ]; then \
		python3 -m json.tool dependency_report.json; \
	else \
		echo "$(RED)❌ No JSON report found. Run 'make audit' first.$(NC)"; \
	fi

unittest: ## Run pytest unit tests
	@echo "$(YELLOW)🧪 Running pytest unit tests...$(NC)"
	@pytest -v test_dependency_checker.py
	@echo "$(GREEN)✅ Unit tests completed$(NC)"

coverage: ## Run tests with coverage report
	@echo "$(YELLOW)📊 Running tests with coverage...$(NC)"
	@pytest --cov=dependency_checker --cov-report=term --cov-report=html test_dependency_checker.py
	@echo "$(GREEN)✅ Coverage report generated in htmlcov/$(NC)"
