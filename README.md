# Dependency Upgrade Testing Suite

This project provides a comprehensive testing environment for detecting, analyzing, and upgrading outdated Python dependencies with security vulnerability detection.

## 📋 Overview

This suite includes:
- **Dependency Auditor**: Scans for outdated packages and security vulnerabilities
- **Dependency Upgrader**: Safely upgrades dependencies and generates diff reports
- **Test Suite**: Validates upgraded dependencies
- **Automated Scripts**: Complete workflow automation

## 🚀 Quick Start

### Windows (PowerShell)

```powershell
# Setup environment
.\setup.ps1

# Run complete workflow
.\run_tests.ps1 all

# Or run individual steps
.\run_tests.ps1 audit
.\run_tests.ps1 upgrade
.\run_tests.ps1 install
.\run_tests.ps1 test
```

### Linux/Mac (Bash)

```bash
# Setup environment
chmod +x setup.sh run_tests.sh
./setup.sh

# Run complete workflow
./run_tests.sh all

# Or run individual steps
./run_tests.sh audit
./run_tests.sh upgrade
./run_tests.sh install
./run_tests.sh test
```

### Using Makefile

```bash
make setup    # Set up environment
make audit    # Run audit
make upgrade  # Upgrade dependencies
make install  # Install updated packages
make test     # Test dependencies
make all      # Run complete workflow
make clean    # Clean up generated files
```

## 📁 Project Structure

```
.
├── requirements.txt              # Original outdated dependencies
├── requirements-updated.txt      # Generated upgraded dependencies
├── requirements-backup.txt       # Backup of original file
├── dependency_auditor.py         # Audit script
├── dependency_upgrader.py        # Upgrade script
├── test_dependencies.py          # Test validation script
├── setup.ps1 / setup.sh          # Environment setup scripts
├── run_tests.ps1 / run_tests.sh  # Test execution scripts
├── Makefile                      # Make automation
└── README.md                     # This file
```

## 🔍 Features

### 1. Dependency Auditor (`dependency_auditor.py`)

- Scans `requirements.txt` for outdated packages
- Checks for security vulnerabilities using `pip-audit`
- Generates comprehensive JSON audit report
- Displays warnings for obsolete dependencies

**Usage:**
```bash
python dependency_auditor.py
```

**Output:**
- `audit_report.json` - Detailed audit results

### 2. Dependency Upgrader (`dependency_upgrader.py`)

- Reads audit report and suggests upgrades
- Generates upgraded requirements file
- Creates before/after version diff report
- Verifies upgrade compatibility

**Usage:**
```bash
python dependency_upgrader.py
```

**Output:**
- `requirements-updated.txt` - Updated dependencies
- `upgrade_diff_report.json` - JSON diff report
- `UPGRADE_REPORT.md` - Human-readable markdown report
- `requirements-backup.txt` - Backup of original file

### 3. Test Dependencies (`test_dependencies.py`)

- Validates installed package versions
- Tests package imports
- Generates test report

**Usage:**
```bash
python test_dependencies.py
```

**Output:**
- `test_report.json` - Test results

## 📊 Generated Reports

### Audit Report (`audit_report.json`)
```json
{
  "timestamp": "2025-11-25T...",
  "total_packages": 8,
  "outdated_count": 8,
  "vulnerable_count": 3,
  "outdated_packages": [...],
  "vulnerabilities": [...]
}
```

### Upgrade Diff Report (`upgrade_diff_report.json`)
```json
{
  "timestamp": "2025-11-25T...",
  "total_upgrades": 8,
  "upgrades": [
    {
      "package": "requests",
      "old_version": "2.18.4",
      "new_version": "2.31.0",
      "change_type": "minor"
    },
    ...
  ]
}
```

### Markdown Report (`UPGRADE_REPORT.md`)

A human-readable report showing:
- Version changes table
- Change type explanations (MAJOR/MINOR/PATCH)
- Next steps recommendations

### Test Report (`test_report.json`)
```json
{
  "total_tests": 8,
  "passed": 8,
  "failed": 0,
  "version_mismatches": 0,
  "results": [...]
}
```

## 🔧 Workflow Details

### Complete Workflow

1. **Setup**: Create virtual environment and install outdated dependencies
2. **Audit**: Scan for outdated packages and vulnerabilities
3. **Upgrade**: Generate upgraded requirements and diff reports
4. **Install**: Install updated dependencies
5. **Test**: Validate versions and imports
6. **Reports**: Display all generated reports

### Manual Step-by-Step

```powershell
# 1. Setup environment
.\setup.ps1

# 2. Run audit
python dependency_auditor.py

# 3. Run upgrade
python dependency_upgrader.py

# 4. Install updated dependencies
pip install -r requirements-updated.txt

# 5. Run tests
python test_dependencies.py

# 6. View reports
Get-Content UPGRADE_REPORT.md
```

## 📦 Test Data

The included `requirements.txt` contains intentionally outdated packages:

```
requests==2.18.4      # Latest: 2.31.0
Flask==0.12.2         # Latest: 3.0.0
Django==2.0           # Latest: 5.0.0
urllib3==1.22         # Latest: 2.1.0
PyYAML==3.12          # Latest: 6.0.1 (Has security vulnerabilities!)
numpy==1.15.0         # Latest: 1.26.2
pandas==0.22.0        # Latest: 2.1.4
pytest==3.3.0         # Latest: 7.4.3
```

## 🛡️ Security Features

- **Vulnerability Detection**: Uses `pip-audit` to identify known CVEs
- **Safe Upgrades**: Validates compatibility before applying changes
- **Backup Creation**: Automatically backs up original requirements
- **Dry-run Testing**: Verifies upgrades without modifying environment

## ✅ Requirements

- Python 3.7+
- pip
- Virtual environment support

## 🎯 Expected Output

When running the complete workflow, you should see:

1. **Audit Phase**: List of outdated packages and vulnerabilities
2. **Upgrade Phase**: Version diff showing old → new versions
3. **Install Phase**: Successful installation of updated packages
4. **Test Phase**: Validation of installed versions
5. **Reports**: Multiple detailed reports in JSON and Markdown

## 🧪 Testing in Clean Environment

To test in a completely clean environment:

```powershell
# Clean up
make clean  # or manually delete venv/ and generated files

# Run complete workflow
.\setup.ps1
.\run_tests.ps1 all
```

## 📝 Notes

- The scripts are designed to be idempotent and safe
- All original files are backed up automatically
- The workflow can be run multiple times
- Generated reports are timestamped
- Virtual environment is used to avoid polluting system Python

## 🤝 Contributing

This is a testing suite. Modify `requirements.txt` to test with different packages.

## 📄 License

This is a testing/demonstration project.
