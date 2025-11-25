# Dependency Upgrade Test

This repository contains an automated test harness to detect outdated and insecure Python dependencies, suggest upgrades, and produce a before/after diff report.

Files added:

- `setup.sh` / `setup.ps1` — create a reproducible virtual environment and install audit tools (`pip-audit`, `safety`).
- `run_tests.sh` / `run_tests.ps1` — orchestration scripts that install the (old) requirements, find outdated packages, generate `requirements-updated.txt`, and run `pip-audit`/`safety`.
- `scripts/audit_and_suggest.py` — reads `pip list --outdated` JSON output and writes a pinned `requirements-updated.txt` and `version-diff.md`.
- `requirements.txt` — intentionally outdated sample dependencies (already present).

Quick usage (bash):

```bash
./setup.sh        # create venv and install audit tools
./run_tests.sh    # runs the audit flow, writes results
```

Quick usage (PowerShell):

```powershell
.\setup.ps1
.\run_tests.ps1
```

The test harness will produce:
- `requirements-updated.txt` - new pinned versions based on `pip list --outdated` detection
- `version-diff.md` - readable before/after comparison
- `pip_outdated.json` - raw pip list output
- `pip_audit.log` and `safety_report.json` (when `safety` is installed)
