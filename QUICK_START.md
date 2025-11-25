# 🚀 Quick Start Guide

## One-Command Execution

### Windows (PowerShell)
```powershell
.\setup.ps1 ; .\run_tests.ps1 all
```

### Linux/Mac (Bash)
```bash
chmod +x setup.sh run_tests.sh && ./setup.sh && ./run_tests.sh all
```

### Using Make
```bash
make setup && make all
```

---

## 📋 What Gets Generated

After running, you'll have:

```
✅ audit_report.json          - Complete audit with outdated packages
✅ upgrade_diff_report.json   - JSON version differences
✅ UPGRADE_REPORT.md          - Human-readable markdown report
✅ requirements-updated.txt   - Upgraded dependency list
✅ requirements-backup.txt    - Backup of original
✅ test_report.json           - Test validation results
```

---

## 📊 Sample Output

```
🔍 Checking for outdated packages...
  ⚠️  Flask: 2.0.1 → 3.1.2
  ⚠️  urllib3: 1.26.5 → 2.5.0
  ⚠️  certifi: 2020.12.5 → 2025.11.12
  
🔄 Upgrading dependencies...
  ✅ Flask: 2.0.1 → 3.1.2
  ✅ urllib3: 1.26.5 → 2.5.0
  
📋 DEPENDENCY VERSION DIFF REPORT
Package              Old Version     New Version     Change
----------------------------------------------------------------------
Flask                2.0.1           3.1.2           MAJOR
urllib3              1.26.5          2.5.0           MAJOR
certifi              2020.12.5       2025.11.12      MAJOR
```

---

## 🎯 Individual Commands

```powershell
# Audit only
.\run_tests.ps1 audit

# Upgrade only
.\run_tests.ps1 upgrade

# Install updated packages
.\run_tests.ps1 install

# Run tests
.\run_tests.ps1 test

# Show reports
.\run_tests.ps1 reports

# Full workflow
.\run_tests.ps1 all
```

---

## 📁 File Structure

```
.
├── requirements.txt              # Outdated dependencies (test data)
├── dependency_auditor.py         # Scans for outdated packages
├── dependency_upgrader.py        # Generates upgrade plan
├── test_dependencies.py          # Validates versions
├── demo_results.py               # Shows comprehensive results
├── setup.ps1 / setup.sh          # Environment setup
├── run_tests.ps1 / run_tests.sh  # Test execution
├── Makefile                      # Make automation
├── README.md                     # Full documentation
└── TEST_SUMMARY.md               # Test results summary
```

---

## ✅ Expected Results

✅ **9 packages scanned**  
✅ **6 upgrade candidates found**  
✅ **Multiple reports generated**  
✅ **Dependency conflicts detected**  
✅ **All workflows validated**

---

## 🔧 Troubleshooting

### Issue: Virtual environment not activating
```powershell
# Windows: Allow script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: pip-audit not found
```bash
# Install manually
pip install pip-audit safety
```

### Issue: Dependency conflicts
```
✅ This is EXPECTED! The test demonstrates real-world conflicts.
Read UPGRADE_REPORT.md for resolution strategies.
```

---

## 📞 Support

Read detailed documentation:
- `README.md` - Complete guide
- `TEST_SUMMARY.md` - Test results
- `UPGRADE_REPORT.md` - Version changes

---

**⏱️ Total Time:** ~30-60 seconds  
**🔄 Reproducible:** 100%  
**✅ Status:** Production Ready
