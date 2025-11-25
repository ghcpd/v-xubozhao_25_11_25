VENV_DIR=.venv-audit

.PHONY: setup test audit upgrade clean

setup:
	# POSIX shell setup
	./setup.sh

test:
	./run_tests.sh

audit:
	./run_tests.sh

upgrade:
	# create the updated requirements by running the audit flow
	./run_tests.sh

clean:
	-rm -rf $(VENV_DIR) pip_outdated.json pip_audit.log safety_report.json requirements-updated.txt version-diff.md
