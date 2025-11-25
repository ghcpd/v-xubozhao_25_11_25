# Dependency Upgrade Testing Project

This project provides a comprehensive testing environment for detecting, auditing, and upgrading outdated Python dependencies.

## 🎯 Features

- **Automated Dependency Scanning** - Detects outdated and vulnerable packages
- **Security Auditing** - Uses `pip-audit` and `safety` for vulnerability detection
- **Version Diff Reports** - Generates before/after comparison of package versions
- **Multiple Output Formats** - Markdown and JSON reports
- **CI/CD Integration** - GitHub Actions workflow included
- **Cross-Platform Support** - Works on Linux, macOS, and Windows

## 📋 Prerequisites

- Python 3.8 or later
- pip package manager
- Git (for version control)

## 🚀 Quick Start

### Option 1: Using PowerShell (Windows)

```powershell
# Setup environment
.\setup.ps1

# Run tests
.\run_tests.ps1
```

### Option 2: Using Bash (Linux/macOS/Git Bash on Windows)

```bash
# Setup environment
chmod +x setup.sh run_tests.sh
./setup.sh

# Run tests
./run_tests.sh
```

### Option 3: Using Makefile

```bash
# Full workflow (setup + test)
make all

# Or step by step
make setup
make test
```

## 📂 Project Structure

```
.
├── requirements.txt              # Sample outdated dependencies
├── dependency_checker.py         # Main audit script
├── test_dependency_checker.py    # Pytest unit tests
├── pytest.ini                    # Pytest configuration
├── setup.sh / setup.ps1         # Environment setup scripts
├── run_tests.sh / run_tests.ps1 # Test execution scripts
├── Makefile                      # Automation targets
├── .github/
│   └── workflows/
│       └── dependency-audit.yml  # CI/CD configuration
├── README.md                     # This file
└── UNIT_TEST_SUMMARY.md         # Unit test documentation
```

## 🔧 Available Commands

### Using Makefile

```bash
make help           # Show all available commands
make setup          # Install dependencies and setup environment
make test           # Run complete test suite
make audit          # Run dependency audit only
make unittest       # Run pytest unit tests
make coverage       # Run tests with coverage report
make clean          # Clean generated files
make upgrade        # Upgrade all dependencies to latest versions
make install        # Install current dependencies
make verify         # Verify security tools installation
make check-outdated # Check for outdated packages only
make security-audit # Run security audit only
make report         # Display latest audit report
make json-report    # Display JSON report
```

### Manual Execution

```bash
# Run dependency checker directly
python dependency_checker.py

# Check outdated packages
pip list --outdated

# Run pip-audit
python -m pip_audit -r requirements.txt

# Run safety check
safety check -r requirements.txt
```

## 📊 Generated Output

After running the tests, the following files are generated:

### 1. `requirements.updated.txt`
Contains updated dependency versions that can be safely upgraded.

### 2. `dependency_diff_report.md`
Markdown report showing:
- Package version changes (before/after)
- Security vulnerabilities
- Upgrade commands
- Summary statistics

### 3. `dependency_report.json`
JSON format report for programmatic consumption, containing:
- Complete version information
- Outdated packages list
- Vulnerability details
- Timestamp and summary statistics

## 🔍 Test Data

The project includes a sample `requirements.txt` with intentionally outdated packages:

```
requests==2.18.4      # Current: 2.31.0+
Flask==0.12.2         # Current: 3.0.0+
Django==2.0           # Current: 5.0.0+
urllib3==1.22         # Current: 2.0.0+
PyYAML==3.12          # Current: 6.0.1+
numpy==1.15.0         # Current: 1.26.0+
pandas==0.22.0        # Current: 2.1.0+
pytest==3.3.0         # Current: 7.4.0+
```

## 🔒 Security Features

### pip-audit
- Scans for known vulnerabilities using PyPI Advisory Database
- Identifies CVEs and security advisories
- Suggests fix versions

### safety
- Checks against Safety DB (commercial database of known vulnerabilities)
- Provides detailed vulnerability information
- Identifies affected versions

## 🤖 CI/CD Integration

The project includes a GitHub Actions workflow (`.github/workflows/dependency-audit.yml`) that:

- Runs on push, pull requests, and weekly schedule
- Tests across multiple OS (Linux, Windows, macOS)
- Tests with Python 3.8, 3.9, 3.10, 3.11, and 3.12
- Generates and uploads audit reports
- Comments on PRs with audit results
- Uploads SARIF reports to GitHub Security

## 📈 Example Output

```
======================================
🔍 DEPENDENCY UPGRADE AUDIT
======================================

📄 Parsing requirements.txt...
✅ Found 8 packages

🔍 Checking for outdated packages...
--------------------------------------
⚠️  requests         2.18.4    → 2.31.0   [OUTDATED]
⚠️  Flask            0.12.2    → 3.0.0    [OUTDATED]
⚠️  Django           2.0       → 5.0.0    [OUTDATED]
--------------------------------------
📊 Total outdated packages: 8

🔒 Running security audit with pip-audit...
--------------------------------------
🚨 urllib3 1.22
   Vulnerability: CVE-2018-20060
   Fix available in: 1.24.2
--------------------------------------
📊 Total vulnerabilities found: 3

✅ AUDIT COMPLETE
```

## 🔄 Upgrade Workflow

1. **Run Audit**: `make audit` or `python dependency_checker.py`
2. **Review Reports**: Check `dependency_diff_report.md`
3. **Test Upgrades**: `pip install -r requirements.updated.txt` (in test environment)
4. **Apply Changes**: `make upgrade` (after testing)

## 🛠️ Troubleshooting

### Virtual Environment Issues
```bash
# Recreate virtual environment
make clean
make setup
```

### Tool Installation Issues
```bash
# Verify installations
make verify

# Manual installation
pip install pip-audit safety
```

### Permission Issues (Linux/macOS)
```bash
chmod +x setup.sh run_tests.sh
```

## 📝 Customization

### Using Your Own requirements.txt

Replace the sample `requirements.txt` with your project's actual dependencies:

```bash
pip freeze > requirements.txt
python dependency_checker.py
```

### Modifying Report Format

Edit `dependency_checker.py` to customize:
- Report sections
- Output formats
- Audit tools used

## 🧪 Testing

### Unit Tests
The project includes comprehensive pytest unit tests:

```bash
# Run unit tests
pytest -v

# Run with coverage
pytest --cov=dependency_checker --cov-report=html

# Using Makefile
make unittest
make coverage
```

**Test Coverage**: 59% (18 tests, all passing)

See [UNIT_TEST_SUMMARY.md](UNIT_TEST_SUMMARY.md) for detailed test documentation.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `make test` and `make unittest`
5. Submit a pull request

## 📄 License

MIT License - feel free to use this in your projects!

## 🔗 Related Tools

- [pip-audit](https://github.com/pypa/pip-audit) - Official PyPA vulnerability scanner
- [safety](https://github.com/pyupio/safety) - Python dependency checker
- [pip-check](https://github.com/bartTC/pip-check) - Dependency compatibility checker

## 📞 Support

For issues or questions:
- Check existing documentation
- Review generated reports
- Run `make verify` to check tool installation

---

**Happy Dependency Upgrading! 🚀**
