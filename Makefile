VENV?=.venv
PYTHON?=$(VENV)/bin/python
PIP?=$(PYTHON) -m pip

# Detect Windows paths
ifeq ($(OS),Windows_NT)
	PYTHON=$(VENV)/Scripts/python.exe
	PIP=$(PYTHON) -m pip
endif

.PHONY: setup audit upgrade validate test clean

setup:
	@echo "[make] setup"
	python -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install pip-audit safety packaging
	$(PIP) install -r requirements.txt

audit:
	@echo "[make] audit"
	$(PYTHON) scripts/dependency_audit.py --requirements requirements.txt --updated requirements.updated.txt --diff reports/dependency_diff.md

upgrade:
	@echo "[make] upgrade"
	$(PIP) install -r requirements.updated.txt

validate:
	@echo "[make] validate"
	$(PYTHON) scripts/validate_dependencies.py --requirements requirements.updated.txt

# Full pipeline
test: setup audit upgrade validate

clean:
	@echo "[make] clean"
	rm -rf $(VENV) requirements.updated.txt reports/*.md reports/*.json logs/*.log
