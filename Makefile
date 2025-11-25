# Makefile for dependency audit/upgrade workflow
.PHONY: setup setup-windows audit upgrade diff validate all

setup:
	./setup.sh

setup-windows:
	pwsh -File setup.ps1

audit:
	./run_tests.sh

audit-windows:
	pwsh -File run_tests.ps1

upgrade:
	python scripts/audit_upgrade.py sample-requirements.txt --output requirements-updated.txt

diff:
	python scripts/generate_diff.py --before sample-requirements.txt --after requirements-updated.txt --out diff-report.txt

validate:
	python scripts/validate_versions.py --req requirements-updated.txt --out validation.log

all: setup upgrade audit diff validate
