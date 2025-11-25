# Dependency Upgrade Demo

This project demonstrates an automated workflow for detecting outdated dependencies, recommending safe upgrades, and producing a version diff and audit logs.

Files added/created:
- `sample-requirements.txt` — sample outdated dependency list (input)
- `requirements-updated.txt` — generated recommended upgrades (output)
- `scripts/audit_upgrade.py` — Python script that queries PyPI and recommends upgraded versions
- `scripts/generate_diff.py` — creates a human-readable diff report between before/after
- `scripts/validate_versions.py` — compares installed package versions to the `requirements-updated.txt`
- `setup.sh`, `setup.ps1` — environment setup scripts
- `run_tests.sh`, `run_tests.ps1` — run the full pipeline and create logs
- `Makefile` — easy commands for the workflow

Quick start (Linux/macOS):

1. Ensure Python 3 is available (recommend >=3.8).

2. Setup the environment:

```bash
./setup.sh
```

3. Run the audit + upgrade + diff pipeline:

```bash
./run_tests.sh
```

4. Results:
- `audit-before.log` / `audit-before.json` — vulnerability audit before upgrades
- `audit-after.log` / `audit-after.json` — vulnerability audit after upgrades
- `requirements-updated.txt` — recommended updated pinned dependencies
- `diff-report.txt` — version diff between before/after
- `validation.log` — validation of installed packages in the updated venv

Windows users (PowerShell):

1. Run setup:

```powershell
pwsh -File setup.ps1
```

2. Run tests:

```powershell
pwsh -File run_tests.ps1
```

Notes:
- The recommendation policy avoids major version bumps by default and picks the latest patch/minor release within the same major. You can change that behaviour with `--allow-major-bumps` when running `scripts/audit_upgrade.py`.
- `pip-audit` is used to surface known vulnerabilities in dependencies.
- The scripts require network access to PyPI and assume the sample requirements file is present.

If you'd like, I can now run the pipeline locally and present the results (diff + audit logs)."}