# Quick Start Guide - Dependency Upgrade Testing

Get started with dependency upgrade testing in under 5 minutes!

## 🚀 3-Step Quick Start

### Step 1: Setup Environment
```powershell
# Windows (PowerShell)
.\setup.ps1

# Linux/macOS/Git Bash
chmod +x setup.sh run_tests.sh
./setup.sh
```

### Step 2: Run Tests
```powershell
# Windows
.\run_tests.ps1

# Linux/macOS
./run_tests.sh

# Or use Make
make test
```

### Step 3: View Results
```powershell
# View markdown report
type dependency_diff_report.md

# View JSON report
python -m json.tool dependency_report.json

# Check updated versions
type requirements.updated.txt
```

---

## 📋 What Gets Tested?

The test suite scans these intentionally outdated packages:

| Package | Old Version | Current | Vulnerabilities |
|---------|------------|---------|-----------------|
| Django | 2.0 | 5.1+ | 54 CVEs |
| urllib3 | 1.22 | 2.2+ | 10 CVEs |
| numpy | 1.15.0 | 1.26+ | 5 CVEs |
| requests | 2.18.4 | 2.32+ | 4 CVEs |
| Flask | 0.12.2 | 3.0+ | 3 CVEs |
| PyYAML | 3.12 | 6.0+ | 3 CVEs |
| pandas | 0.22.0 | 2.1+ | Various |
| pytest | 3.3.0 | 8.0+ | Various |

---

## 🎯 What You Get

After running tests, you'll have:

### 1. requirements.updated.txt
```
requests==2.32.4
Flask==3.0.3
Django==5.1.3
urllib3==2.2.0
PyYAML==6.0.1
numpy==1.26.4
pandas==2.1.4
pytest==8.0.0
```

### 2. dependency_diff_report.md
```markdown
## 📦 Package Version Changes
| Package | Current | Latest | Status |
|---------|---------|--------|--------|
| Django  | 2.0     | 5.1.3  | ⚠️ OUTDATED |
...

## 🚨 Security Vulnerabilities
- Django 2.0: 54 CVEs found
- urllib3 1.22: 10 CVEs found
...
```

### 3. dependency_report.json
```json
{
  "timestamp": "2025-11-25T10:06:21",
  "summary": {
    "total_packages": 8,
    "outdated_packages": 8,
    "vulnerable_packages": 79
  },
  "outdated": [...],
  "vulnerabilities": [...]
}
```

---

## 🔧 Common Commands

### Using Makefile (Recommended)
```bash
make help           # Show all commands
make setup          # Setup environment
make test           # Run full test suite
make audit          # Run audit only
make clean          # Clean generated files
make upgrade        # Apply upgrades
make security-audit # Security check only
make report         # Display report
```

### Manual Commands
```bash
# Setup
python -m venv venv
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows
pip install pip-audit safety

# Install dependencies
pip install -r requirements.txt

# Run audit
python dependency_checker.py

# Check outdated
pip list --outdated

# Security scan
python -m pip_audit -r requirements.txt
safety check -r requirements.txt
```

---

## 📊 Understanding Output

### ✅ Success Indicators
```
✅ Python 3.x.x found
✅ pip upgraded
✅ Security tools installed
✅ Packages installed
✅ Report saved
✅ ALL TESTS PASSED
```

### ⚠️ Warning Indicators
```
⚠️ requests 2.18.4 → 2.32.4 [OUTDATED]
⚠️ Flask 0.12.2 → 3.0.3 [OUTDATED]
```

### 🚨 Security Alerts
```
🚨 Django 2.0
   Vulnerability: CVE-2020-7471
   Description: SQL Injection vulnerability
   Fix available in: 2.2.10, 3.0.3
```

---

## 🛠️ Troubleshooting

### Issue: Virtual Environment Not Activating
```powershell
# Windows - Enable script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Try again
.\setup.ps1
```

### Issue: pip-audit Not Found
```bash
# Install manually
pip install pip-audit safety

# Verify
python -m pip_audit --version
safety --version
```

### Issue: Old Packages Won't Install
This is **expected behavior**! Old packages (like numpy 1.15.0) have compatibility issues with modern Python. This demonstrates why upgrades are necessary.

### Issue: Permission Denied on Scripts
```bash
# Linux/macOS - Make scripts executable
chmod +x setup.sh run_tests.sh

# Then run
./setup.sh
./run_tests.sh
```

---

## 🎓 Next Steps

### 1. Use With Your Project
```bash
# Replace sample requirements
cp your-project/requirements.txt ./requirements.txt

# Run audit
python dependency_checker.py

# Review reports
cat dependency_diff_report.md
```

### 2. Integrate CI/CD
```bash
# Copy workflow to your repo
cp .github/workflows/dependency-audit.yml your-repo/.github/workflows/

# Push to GitHub
git add .github/workflows/dependency-audit.yml
git commit -m "Add dependency audit workflow"
git push
```

### 3. Schedule Regular Audits
```yaml
# In .github/workflows/dependency-audit.yml
on:
  schedule:
    - cron: '0 9 * * 1'  # Every Monday at 9 AM
```

---

## 📚 Additional Resources

### Documentation
- `README.md` - Complete project documentation
- `TEST_RESULTS.md` - Detailed test results
- `dependency_diff_report.md` - Generated audit report

### Tools Documentation
- [pip-audit](https://github.com/pypa/pip-audit) - PyPA vulnerability scanner
- [safety](https://github.com/pyupio/safety) - Python dependency checker
- [GitHub Actions](https://docs.github.com/en/actions) - CI/CD documentation

### Security Databases
- [PyPI Advisory Database](https://github.com/pypa/advisory-database)
- [Safety DB](https://data.safetycli.com/)
- [CVE Database](https://cve.mitre.org/)

---

## 💡 Pro Tips

### Tip 1: Use Virtual Environments
Always use virtual environments to avoid polluting your system Python:
```bash
python -m venv venv
source venv/bin/activate
```

### Tip 2: Run Regularly
Don't wait for issues - schedule regular dependency audits:
```bash
# Add to crontab for weekly checks
0 9 * * 1 cd /path/to/project && make audit
```

### Tip 3: Test Before Upgrading
Always test upgrades in a dev environment before production:
```bash
# Create test environment
python -m venv test-env
source test-env/bin/activate
pip install -r requirements.updated.txt

# Run your tests
pytest

# If successful, update production
```

### Tip 4: Track Changes
Keep a log of dependency upgrades:
```bash
echo "$(date): Upgraded dependencies" >> CHANGELOG.md
git diff requirements.txt >> upgrade-$(date +%Y%m%d).diff
```

---

## ✅ Success Checklist

- [ ] Environment setup completed
- [ ] Tests executed successfully
- [ ] Reports generated (3 files)
- [ ] Vulnerabilities identified
- [ ] Upgrade recommendations reviewed
- [ ] Documentation reviewed

---

## 🆘 Need Help?

### Quick Checks
1. ✅ Python 3.8+ installed?
2. ✅ pip working?
3. ✅ Virtual environment activated?
4. ✅ Scripts have execute permissions?

### Still Having Issues?
1. Check `README.md` for detailed docs
2. Review `TEST_RESULTS.md` for expected behavior
3. Run `make verify` to check tool installation
4. Try `make clean && make setup` for fresh start

---

## 🎉 You're Ready!

Your dependency upgrade testing environment is ready to use. Run your first audit now:

```bash
make test
```

**Happy Dependency Auditing! 🚀**
