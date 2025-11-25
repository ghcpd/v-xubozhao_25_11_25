# Dependency Upgrade Test Suite

A comprehensive test suite for detecting outdated dependencies, performing safe upgrades, and generating dependency version diff reports.

## 📋 Overview

This test validates the complete dependency upgrade workflow:
1. **Audit** - Scan dependencies for vulnerabilities and outdated packages
2. **Upgrade** - Update to secure versions
3. **Validate** - Verify installation and generate reports
4. **Report** - Create before/after comparison documentation

## 📁 File Structure

```
.
├── requirements.txt                 # Original outdated dependencies
├── requirements-updated.txt         # Updated secure dependencies
├── setup.ps1                        # Windows environment setup
├── setup.sh                         # Linux/macOS environment setup
├── run_tests.ps1                    # Windows test runner
├── Makefile                         # Cross-platform build automation
├── audit_dependencies.py            # Vulnerability scanning script
├── upgrade_dependencies.py          # Upgrade and validation script
├── dependency_upgrade_report.txt    # Generated diff report
└── README.md                        # This file
```

## 🚀 Quick Start

### Windows (PowerShell)
```powershell
# Run the complete test suite
.\run_tests.ps1
```

### Linux/macOS (Bash)
```bash
# Make setup script executable
chmod +x setup.sh run_tests.sh

# Run complete test
make test
```

### Cross-Platform (Make)
```bash
# View available commands
make help

# Setup environment
make setup

# Run audit only
make audit

# Run upgrade only
make upgrade

# Run complete test
make test

# Clean up
make clean
```

## 📊 Outdated Dependencies (Original)

| Package | Current Version | Issue |
|---------|-----------------|-------|
| requests | 2.18.4 | 5+ versions behind |
| Flask | 0.12.2 | Major version outdated |
| Django | 2.0 | Major version outdated |
| urllib3 | 1.22 | Security vulnerabilities |
| PyYAML | 3.12 | Known vulnerabilities |
| numpy | 1.15.0 | Very outdated |
| pandas | 0.22.0 | Very outdated |
| pytest | 3.3.0 | Major version outdated |

## ✅ Updated Dependencies (Secure)

| Package | Updated Version |
|---------|-----------------|
| requests | 2.32.3 |
| Flask | 3.0.0 |
| Django | 5.0.1 |
| urllib3 | 2.1.0 |
| PyYAML | 6.0.1 |
| numpy | 1.26.3 |
| pandas | 2.1.4 |
| pytest | 7.4.4 |

## 🔍 What the Test Does

### Phase 1: Environment Setup
- Creates isolated Python virtual environment
- Installs audit tools: `pip-audit`, `safety`
- Installs original (outdated) dependencies
- Verifies reproducibility

### Phase 2: Dependency Audit
- **pip-audit scan** - Detects known vulnerabilities in installed packages
- **Safety check** - Scans against known security issues database
- **Version analysis** - Identifies outdated and potentially insecure versions
- Generates warnings and recommendations

### Phase 3: Dependency Upgrade
- Installs updated versions from `requirements-updated.txt`
- Validates each package installation
- Verifies version compatibility
- Confirms successful upgrade

### Phase 4: Reporting
- Generates before/after version comparison
- Creates `dependency_upgrade_report.txt` with detailed diff
- Shows package version changes
- Documents upgrade status for each dependency

## 📈 Generated Reports

### dependency_upgrade_report.txt
```
================================================================================
DEPENDENCY VERSION UPGRADE REPORT
Generated: 2025-11-25 14:30:45
================================================================================

Package              Current Version      Updated Version      Status    
────────────────────────────────────────────────────────────────────────────
Django               2.0                  5.0.1                UPGRADED  
Flask                0.12.2               3.0.0                UPGRADED  
PyYAML               3.12                 6.0.1                UPGRADED  
numpy                1.15.0               1.26.3               UPGRADED  
pandas               0.22.0               2.1.4                UPGRADED  
pytest               3.3.0                7.4.4                UPGRADED  
requests             2.18.4               2.32.3               UPGRADED  
urllib3              1.22                 2.1.0                UPGRADED  
────────────────────────────────────────────────────────────────────────────
Total upgrades: 8
```

## 🛠️ Requirements

- Python 3.7+
- pip (included with Python)
- Virtual environment support
- Internet connection (for downloading packages)

### Optional Tools
- `make` (for cross-platform automation)
- PowerShell Core (for Windows scripts)
- Bash (for Linux/macOS scripts)

## 📝 Detailed Usage

### Windows Setup
```powershell
# Execute setup with execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\setup.ps1
```

### Manual Steps (Any Platform)
```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate

# 3. Install tools
pip install pip-audit safety packaging

# 4. Install outdated dependencies
pip install -r requirements.txt

# 5. Run audit
python audit_dependencies.py

# 6. Run upgrade
python upgrade_dependencies.py
```

## 🔐 Security Considerations

- Virtual environments isolate test from system Python
- Original dependencies are kept unchanged in `requirements.txt`
- Updated versions are tested in `requirements-updated.txt`
- Security audits check for known vulnerabilities
- All changes are reversible (clean up with `make clean`)

## 📊 Expected Output

The test suite will display:
1. ✓ Vulnerability scan results
2. ✓ Package version comparisons
3. ✓ Upgrade status for each package
4. ✓ Installation verification
5. ✓ Final summary report

## 🧪 Validation Checks

The test validates:
- ✓ All outdated packages are identified
- ✓ Updated versions are more recent (major/minor version bump)
- ✓ All packages install successfully
- ✓ Version mismatch detection works
- ✓ Reports generate without errors
- ✓ Environment is reproducible

## 🔄 Upgrade Strategy

The upgrade process follows these principles:
1. **Major version updates** - Flask 0.12→3.0, Django 2.0→5.0
2. **Security updates** - PyYAML, urllib3, requests prioritized
3. **Stability** - Stick with stable releases
4. **Compatibility** - Test with popular versions
5. **Documentation** - Log all changes

## 🚨 Troubleshooting

### Virtual environment not activating
```powershell
# Windows: Set execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### pip-audit not found
```bash
# Ensure venv is activated, then reinstall
pip install pip-audit --upgrade
```

### Package installation fails
```bash
# Update pip first
python -m pip install --upgrade pip
# Then retry
pip install -r requirements-updated.txt
```

### Permission denied on setup.sh
```bash
chmod +x setup.sh
./setup.sh
```

## 📖 Documentation

- `requirements.txt` - Original outdated package versions
- `requirements-updated.txt` - Target updated versions
- `audit_dependencies.py` - Detailed audit implementation
- `upgrade_dependencies.py` - Upgrade validation logic
- `dependency_upgrade_report.txt` - Generated comparison report

## ✨ Features

- ✅ Automated vulnerability detection
- ✅ Before/after version comparison
- ✅ Cross-platform support (Windows, Linux, macOS)
- ✅ Isolated virtual environment
- ✅ Comprehensive reporting
- ✅ Reproducible test environment
- ✅ Safety and pip-audit integration
- ✅ Automated upgrade validation

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Verify Python version: `python --version`
3. Check internet connection for package downloads
4. Review generated logs in terminal output

## 📄 License

This test suite is provided as-is for educational and testing purposes.

---

**Last Updated:** November 25, 2025
**Test Version:** 1.0
**Python Compatibility:** 3.7+
