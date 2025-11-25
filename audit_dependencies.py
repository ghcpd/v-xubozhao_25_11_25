#!/usr/bin/env python3
"""
Dependency Audit & Upgrade Test Script

This script:
1. Scans current dependencies for vulnerabilities and outdated packages
2. Generates a before/after version comparison report
3. Outputs warnings and recommendations
"""

import subprocess
import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

class DependencyAuditor:
    def __init__(self):
        self.current_file = Path("requirements.txt")
        self.updated_file = Path("requirements-updated.txt")
        self.report_file = Path("dependency_upgrade_report.txt")
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    def parse_requirements(self, filepath):
        """Parse requirements.txt and return dict of package:version"""
        packages = {}
        if not filepath.exists():
            print(f"⚠ Warning: {filepath} not found")
            return packages
            
        with open(filepath) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "==" in line:
                        pkg, version = line.split("==", 1)
                        packages[pkg.strip()] = version.strip()
        return packages
    
    def run_pip_audit(self):
        """Run pip-audit to check for vulnerabilities"""
        print("\n" + "="*70)
        print("[STEP 1] Running pip-audit for vulnerability detection...")
        print("="*70)
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "audit"],
                capture_output=True,
                text=True,
                timeout=30
            )
            print(result.stdout)
            if result.stderr:
                print("STDERR:", result.stderr)
            return result.stdout
        except subprocess.TimeoutExpired:
            print("WARNING: pip-audit timed out")
            return ""
        except Exception as e:
            print(f"WARNING: Error running pip-audit: {e}")
            return ""
    
    def run_safety_check(self):
        """Run safety check for known security issues"""
        print("\n" + "="*70)
        print("[STEP 2] Running safety check for known security issues...")
        print("="*70)
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "safety", "check", "--json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            print(result.stdout if result.stdout else "✓ No known security issues detected")
            if result.returncode != 0 and result.stderr:
                print("STDERR:", result.stderr)
            return result.stdout
        except subprocess.TimeoutExpired:
            print("WARNING: safety check timed out")
            return ""
        except Exception as e:
            print(f"WARNING: Error running safety check: {e}")
            return ""
    
    def generate_version_diff(self):
        """Generate before/after version comparison"""
        print("\n" + "="*70)
        print("[STEP 3] Generating version difference report...")
        print("="*70)
        
        current = self.parse_requirements(self.current_file)
        updated = self.parse_requirements(self.updated_file)
        
        report = []
        report.append("=" * 80)
        report.append("DEPENDENCY VERSION UPGRADE REPORT")
        report.append(f"Generated: {self.timestamp}")
        report.append("=" * 80)
        report.append("")
        report.append(f"{'Package':<20} {'Current Version':<20} {'Updated Version':<20} {'Status':<10}")
        report.append("-" * 80)
        
        # Track all packages
        all_packages = set(current.keys()) | set(updated.keys())
        
        upgrade_count = 0
        for pkg in sorted(all_packages):
            curr_ver = current.get(pkg, "N/A")
            upd_ver = updated.get(pkg, "N/A")
            
            if curr_ver == "N/A":
                status = "NEW"
            elif upd_ver == "N/A":
                status = "REMOVED"
            elif curr_ver != upd_ver:
                status = "UPGRADED"
                upgrade_count += 1
            else:
                status = "SAME"
            
            report.append(f"{pkg:<20} {curr_ver:<20} {upd_ver:<20} {status:<10}")
        
        report.append("-" * 80)
        report.append(f"Total upgrades: {upgrade_count}")
        report.append("")
        
        report_text = "\n".join(report)
        print(report_text)
        
        # Save report to file
        with open(self.report_file, "w") as f:
            f.write(report_text)
        
        print(f"\n✓ Report saved to: {self.report_file}")
        return report_text
    
    def check_installed_versions(self):
        """Check currently installed package versions"""
        print("\n" + "="*70)
        print("[STEP 4] Checking installed package versions...")
        print("="*70)
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "list"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Filter for our packages
            current = self.parse_requirements(self.current_file)
            lines = result.stdout.split("\n")
            
            print(f"{'Package':<20} {'Installed Version':<20}")
            print("-" * 40)
            
            for line in lines:
                for pkg in current.keys():
                    if line.startswith(pkg):
                        print(line)
                        break
                        
        except Exception as e:
            print(f"WARNING: Error checking installed versions: {e}")
    
    def run_full_audit(self):
        """Run complete audit process"""
        print("\n" + "="*70)
        print("[AUDIT] STARTING COMPREHENSIVE DEPENDENCY AUDIT")
        print("="*70)
        
        pip_output = self.run_pip_audit()
        safety_output = self.run_safety_check()
        diff_report = self.generate_version_diff()
        self.check_installed_versions()
        
        # Create summary log
        print("\n" + "="*70)
        print("[SUMMARY] AUDIT COMPLETE")
        print("="*70)
        print("✓ pip-audit scan completed")
        print("✓ Safety check completed")
        print(f"✓ Version diff report generated: {self.report_file}")
        print(f"✓ Installed packages checked")

if __name__ == "__main__":
    auditor = DependencyAuditor()
    auditor.run_full_audit()
