#!/usr/bin/env python3
"""
Dependency Auditor - Checks for outdated and vulnerable dependencies
"""
import json
import subprocess
import sys
from typing import Dict, List, Tuple
from datetime import datetime


class DependencyAuditor:
    def __init__(self, requirements_file='requirements.txt'):
        self.requirements_file = requirements_file
        self.outdated_packages = []
        self.vulnerable_packages = []
        
    def parse_requirements(self) -> List[Tuple[str, str]]:
        """Parse requirements.txt file"""
        packages = []
        try:
            with open(self.requirements_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if '==' in line:
                            name, version = line.split('==')
                            packages.append((name.strip(), version.strip()))
        except FileNotFoundError:
            print(f"❌ Error: {self.requirements_file} not found")
            sys.exit(1)
        return packages
    
    def check_outdated_packages(self) -> List[Dict]:
        """Check for outdated packages using pip"""
        print("\n🔍 Checking for outdated packages...")
        outdated = []
        
        try:
            # Run pip list --outdated in JSON format
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'list', '--outdated', '--format=json'],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                outdated_data = json.loads(result.stdout)
                for pkg in outdated_data:
                    outdated.append({
                        'name': pkg['name'],
                        'current': pkg['version'],
                        'latest': pkg['latest_version'],
                        'type': pkg.get('latest_filetype', 'wheel')
                    })
                    print(f"  ⚠️  {pkg['name']}: {pkg['version']} → {pkg['latest_version']}")
            else:
                print(f"  ℹ️  Note: {result.stderr}")
        except Exception as e:
            print(f"  ℹ️  Could not check outdated packages: {e}")
        
        self.outdated_packages = outdated
        return outdated
    
    def check_vulnerabilities(self) -> List[Dict]:
        """Check for security vulnerabilities using pip-audit"""
        print("\n🛡️  Checking for security vulnerabilities...")
        vulnerabilities = []
        
        try:
            # Check if pip-audit is available
            result = subprocess.run(
                [sys.executable, '-m', 'pip_audit', '--format=json', '-r', self.requirements_file],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0 or result.stdout:
                try:
                    vuln_data = json.loads(result.stdout)
                    for pkg_name, pkg_vulns in vuln_data.get('dependencies', {}).items():
                        for vuln in pkg_vulns.get('vulns', []):
                            vulnerabilities.append({
                                'package': pkg_name,
                                'vulnerability_id': vuln.get('id', 'Unknown'),
                                'description': vuln.get('description', ''),
                                'fixed_versions': vuln.get('fix_versions', [])
                            })
                            print(f"  🚨 {pkg_name}: {vuln.get('id', 'Unknown')}")
                except json.JSONDecodeError:
                    print("  ℹ️  No vulnerabilities detected or parsing failed")
            else:
                print("  ℹ️  pip-audit not available, installing...")
                subprocess.run([sys.executable, '-m', 'pip', 'install', 'pip-audit', '-q'])
                print("  ✅ pip-audit installed, run the script again for vulnerability checks")
        except FileNotFoundError:
            print("  ℹ️  pip-audit not installed")
        except Exception as e:
            print(f"  ℹ️  Vulnerability check skipped: {e}")
        
        self.vulnerable_packages = vulnerabilities
        return vulnerabilities
    
    def generate_upgrade_suggestions(self) -> Dict[str, str]:
        """Generate upgrade suggestions"""
        print("\n💡 Generating upgrade suggestions...")
        suggestions = {}
        
        packages = self.parse_requirements()
        for name, current_version in packages:
            # Check if package is in outdated list
            for outdated in self.outdated_packages:
                if outdated['name'].lower() == name.lower():
                    suggestions[name] = outdated['latest']
                    print(f"  📦 {name}: {current_version} → {outdated['latest']}")
                    break
        
        return suggestions
    
    def generate_report(self, output_file='audit_report.json'):
        """Generate comprehensive audit report"""
        print(f"\n📊 Generating audit report: {output_file}")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'requirements_file': self.requirements_file,
            'total_packages': len(self.parse_requirements()),
            'outdated_count': len(self.outdated_packages),
            'vulnerable_count': len(self.vulnerable_packages),
            'outdated_packages': self.outdated_packages,
            'vulnerabilities': self.vulnerable_packages
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"  ✅ Report saved to {output_file}")
        return report
    
    def print_summary(self):
        """Print audit summary"""
        print("\n" + "="*60)
        print("📋 DEPENDENCY AUDIT SUMMARY")
        print("="*60)
        print(f"Total packages: {len(self.parse_requirements())}")
        print(f"Outdated packages: {len(self.outdated_packages)}")
        print(f"Vulnerable packages: {len(self.vulnerable_packages)}")
        print("="*60 + "\n")


def main():
    auditor = DependencyAuditor('requirements.txt')
    
    print("🚀 Starting Dependency Audit...\n")
    
    # Parse requirements
    packages = auditor.parse_requirements()
    print(f"📦 Found {len(packages)} packages in requirements.txt")
    
    # Check for outdated packages
    outdated = auditor.check_outdated_packages()
    
    # Check for vulnerabilities
    vulnerabilities = auditor.check_vulnerabilities()
    
    # Generate upgrade suggestions
    suggestions = auditor.generate_upgrade_suggestions()
    
    # Generate report
    auditor.generate_report('audit_report.json')
    
    # Print summary
    auditor.print_summary()
    
    # Exit with error if vulnerabilities found
    if vulnerabilities:
        print("⚠️  WARNING: Security vulnerabilities detected!")
        return 1
    
    if outdated:
        print("ℹ️  Outdated packages detected. Consider upgrading.")
        return 0
    
    print("✅ All packages are up to date!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
