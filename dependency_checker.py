#!/usr/bin/env python3
"""
Dependency Upgrade Checker and Reporter
Scans outdated dependencies, suggests upgrades, and generates version diff reports.
"""

import subprocess
import sys
import json
import re
from datetime import datetime
from typing import Dict, List, Tuple
import os


class DependencyChecker:
    def __init__(self, requirements_file: str = "requirements.txt"):
        self.requirements_file = requirements_file
        self.current_versions = {}
        self.latest_versions = {}
        self.vulnerable_packages = []
        self.obsolete_packages = []
        
    def parse_requirements(self) -> Dict[str, str]:
        """Parse requirements.txt and extract package versions."""
        print(f"📄 Parsing {self.requirements_file}...")
        packages = {}
        
        try:
            with open(self.requirements_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Parse package==version format
                        match = re.match(r'^([a-zA-Z0-9_-]+)==(.+)$', line)
                        if match:
                            package, version = match.groups()
                            packages[package] = version
                            self.current_versions[package] = version
        except FileNotFoundError:
            print(f"❌ Error: {self.requirements_file} not found!")
            sys.exit(1)
            
        print(f"✅ Found {len(packages)} packages\n")
        return packages
    
    def check_outdated_packages(self) -> List[Dict]:
        """Check for outdated packages using pip list --outdated."""
        print("🔍 Checking for outdated packages...")
        print("-" * 70)
        
        try:
            # Run pip list --outdated with JSON format
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'list', '--outdated', '--format=json'],
                capture_output=True,
                text=True,
                check=True
            )
            
            outdated = json.loads(result.stdout)
            
            for package in outdated:
                name = package['name']
                current = package['version']
                latest = package['latest_version']
                self.latest_versions[name] = latest
                self.obsolete_packages.append({
                    'name': name,
                    'current': current,
                    'latest': latest,
                    'type': package.get('latest_filetype', 'wheel')
                })
                
                print(f"⚠️  {name:20} {current:15} → {latest:15} [OUTDATED]")
            
            print("-" * 70)
            print(f"📊 Total outdated packages: {len(outdated)}\n")
            return outdated
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error checking outdated packages: {e}")
            return []
        except json.JSONDecodeError:
            print("❌ Error parsing pip output")
            return []
    
    def run_pip_audit(self) -> List[Dict]:
        """Run pip-audit to check for vulnerabilities."""
        print("🔒 Running security audit with pip-audit...")
        print("-" * 70)
        
        vulnerabilities = []
        
        try:
            # Try to run pip-audit
            result = subprocess.run(
                [sys.executable, '-m', 'pip_audit', '--format=json', '-r', self.requirements_file],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✅ No vulnerabilities found!")
            else:
                try:
                    audit_data = json.loads(result.stdout)
                    vulnerabilities = audit_data.get('dependencies', [])
                    
                    for vuln in vulnerabilities:
                        pkg_name = vuln.get('name')
                        pkg_version = vuln.get('version')
                        vulns = vuln.get('vulns', [])
                        
                        for v in vulns:
                            vuln_id = v.get('id', 'N/A')
                            description = v.get('description', 'No description')
                            fix_versions = v.get('fix_versions', [])
                            
                            print(f"🚨 {pkg_name} {pkg_version}")
                            print(f"   Vulnerability: {vuln_id}")
                            print(f"   Description: {description[:100]}...")
                            if fix_versions:
                                print(f"   Fix available in: {', '.join(fix_versions)}")
                            print()
                            
                            self.vulnerable_packages.append({
                                'name': pkg_name,
                                'version': pkg_version,
                                'vuln_id': vuln_id,
                                'fix_versions': fix_versions
                            })
                except json.JSONDecodeError:
                    # Fallback to text output
                    if result.stdout:
                        print(result.stdout)
                        
        except FileNotFoundError:
            print("⚠️  pip-audit not installed. Run: pip install pip-audit")
        except Exception as e:
            print(f"⚠️  Error running pip-audit: {e}")
        
        print("-" * 70)
        print(f"📊 Total vulnerabilities found: {len(self.vulnerable_packages)}\n")
        return vulnerabilities
    
    def run_safety_check(self) -> None:
        """Run safety check for known security vulnerabilities."""
        print("🛡️  Running safety check...")
        print("-" * 70)
        
        try:
            result = subprocess.run(
                ['safety', 'check', '--json', '-r', self.requirements_file],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✅ Safety check passed - no known vulnerabilities!")
            else:
                # Parse and display safety output
                print(result.stdout if result.stdout else result.stderr)
                
        except FileNotFoundError:
            print("⚠️  safety not installed. Run: pip install safety")
        except Exception as e:
            print(f"⚠️  Error running safety: {e}")
        
        print("-" * 70 + "\n")
    
    def generate_updated_requirements(self, output_file: str = "requirements.updated.txt") -> None:
        """Generate updated requirements.txt with latest versions."""
        print(f"📝 Generating updated requirements file: {output_file}")
        
        try:
            with open(self.requirements_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            updated_lines = []
            for line in lines:
                stripped = line.strip()
                if stripped and not stripped.startswith('#'):
                    match = re.match(r'^([a-zA-Z0-9_-]+)==(.+)$', stripped)
                    if match:
                        package, old_version = match.groups()
                        new_version = self.latest_versions.get(package, old_version)
                        updated_lines.append(f"{package}=={new_version}\n")
                    else:
                        updated_lines.append(line)
                else:
                    updated_lines.append(line)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.writelines(updated_lines)
            
            print(f"✅ Updated requirements saved to {output_file}\n")
            
        except Exception as e:
            print(f"❌ Error generating updated requirements: {e}\n")
    
    def generate_version_diff_report(self, output_file: str = "dependency_diff_report.md") -> None:
        """Generate a markdown report showing before/after version differences."""
        print(f"📊 Generating version diff report: {output_file}")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        report_lines = [
            "# Dependency Upgrade Report\n\n",
            f"**Generated:** {timestamp}\n\n",
            "---\n\n",
            "## 📦 Package Version Changes\n\n",
            "| Package | Current Version | Latest Version | Status |\n",
            "|---------|----------------|----------------|--------|\n"
        ]
        
        for pkg in self.obsolete_packages:
            name = pkg['name']
            current = pkg['current']
            latest = pkg['latest']
            report_lines.append(f"| {name} | `{current}` | `{latest}` | ⚠️ OUTDATED |\n")
        
        report_lines.append("\n---\n\n")
        report_lines.append("## 🚨 Security Vulnerabilities\n\n")
        
        if self.vulnerable_packages:
            report_lines.append("| Package | Version | Vulnerability ID | Fix Versions |\n")
            report_lines.append("|---------|---------|------------------|-------------|\n")
            
            for vuln in self.vulnerable_packages:
                name = vuln['name']
                version = vuln['version']
                vuln_id = vuln['vuln_id']
                fix_versions = ', '.join(vuln.get('fix_versions', ['N/A']))
                report_lines.append(f"| {name} | `{version}` | {vuln_id} | {fix_versions} |\n")
        else:
            report_lines.append("✅ No known vulnerabilities detected.\n")
        
        report_lines.append("\n---\n\n")
        report_lines.append("## 📋 Summary\n\n")
        report_lines.append(f"- **Total packages scanned:** {len(self.current_versions)}\n")
        report_lines.append(f"- **Outdated packages:** {len(self.obsolete_packages)}\n")
        report_lines.append(f"- **Vulnerable packages:** {len(self.vulnerable_packages)}\n\n")
        
        report_lines.append("---\n\n")
        report_lines.append("## 🔄 Upgrade Commands\n\n")
        report_lines.append("To upgrade all packages to latest versions:\n\n")
        report_lines.append("```bash\n")
        report_lines.append("pip install -r requirements.updated.txt\n")
        report_lines.append("```\n\n")
        report_lines.append("Or upgrade individually:\n\n")
        report_lines.append("```bash\n")
        
        for pkg in self.obsolete_packages:
            report_lines.append(f"pip install --upgrade {pkg['name']}=={pkg['latest']}\n")
        
        report_lines.append("```\n")
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.writelines(report_lines)
            print(f"✅ Report saved to {output_file}\n")
        except Exception as e:
            print(f"❌ Error generating report: {e}\n")
    
    def generate_json_report(self, output_file: str = "dependency_report.json") -> None:
        """Generate JSON format report for programmatic consumption."""
        print(f"📄 Generating JSON report: {output_file}")
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "requirements_file": self.requirements_file,
            "summary": {
                "total_packages": len(self.current_versions),
                "outdated_packages": len(self.obsolete_packages),
                "vulnerable_packages": len(self.vulnerable_packages)
            },
            "outdated": self.obsolete_packages,
            "vulnerabilities": self.vulnerable_packages,
            "current_versions": self.current_versions,
            "latest_versions": self.latest_versions
        }
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2)
            print(f"✅ JSON report saved to {output_file}\n")
        except Exception as e:
            print(f"❌ Error generating JSON report: {e}\n")
    
    def run_full_audit(self) -> None:
        """Run complete dependency audit workflow."""
        print("=" * 70)
        print("🔍 DEPENDENCY UPGRADE AUDIT")
        print("=" * 70)
        print()
        
        # Parse current requirements
        self.parse_requirements()
        
        # Check for outdated packages
        self.check_outdated_packages()
        
        # Run security audits
        self.run_pip_audit()
        self.run_safety_check()
        
        # Generate reports
        self.generate_updated_requirements()
        self.generate_version_diff_report()
        self.generate_json_report()
        
        print("=" * 70)
        print("✅ AUDIT COMPLETE")
        print("=" * 70)
        print()
        print("📁 Generated files:")
        print("   - requirements.updated.txt")
        print("   - dependency_diff_report.md")
        print("   - dependency_report.json")
        print()


def main():
    """Main entry point."""
    checker = DependencyChecker()
    checker.run_full_audit()


if __name__ == "__main__":
    main()
