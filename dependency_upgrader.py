#!/usr/bin/env python3
"""
Dependency Upgrader - Safely upgrades dependencies with compatibility checks
"""
import json
import subprocess
import sys
import shutil
from typing import Dict, List, Tuple
from datetime import datetime


class DependencyUpgrader:
    def __init__(self, requirements_file='requirements.txt', audit_report='audit_report.json'):
        self.requirements_file = requirements_file
        self.audit_report = audit_report
        self.updated_file = 'requirements-updated.txt'
        self.backup_file = 'requirements-backup.txt'
        
    def load_audit_report(self) -> Dict:
        """Load the audit report"""
        try:
            with open(self.audit_report, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ Error: Audit report {self.audit_report} not found")
            print("   Run dependency_auditor.py first!")
            sys.exit(1)
    
    def backup_requirements(self):
        """Backup current requirements file"""
        print(f"\n💾 Backing up {self.requirements_file} to {self.backup_file}...")
        shutil.copy(self.requirements_file, self.backup_file)
        print("  ✅ Backup created")
    
    def parse_requirements(self) -> List[str]:
        """Parse requirements.txt file preserving comments"""
        with open(self.requirements_file, 'r') as f:
            return f.readlines()
    
    def upgrade_dependencies(self, auto_upgrade=False) -> Dict[str, Tuple[str, str]]:
        """Upgrade dependencies based on audit report"""
        print("\n🔄 Upgrading dependencies...\n")
        
        report = self.load_audit_report()
        outdated = {pkg['name'].lower(): pkg for pkg in report.get('outdated_packages', [])}
        
        if not outdated:
            print("  ℹ️  No outdated packages found in audit report")
            return {}
        
        lines = self.parse_requirements()
        upgraded = {}
        updated_lines = []
        
        for line in lines:
            stripped = line.strip()
            
            # Preserve comments and empty lines
            if not stripped or stripped.startswith('#'):
                updated_lines.append(line)
                continue
            
            # Parse package name and version
            if '==' in stripped:
                pkg_name, old_version = stripped.split('==')
                pkg_name = pkg_name.strip()
                old_version = old_version.strip()
                
                # Check if package needs upgrade
                if pkg_name.lower() in outdated:
                    new_version = outdated[pkg_name.lower()]['latest']
                    upgraded[pkg_name] = (old_version, new_version)
                    updated_lines.append(f"{pkg_name}=={new_version}\n")
                    print(f"  ✅ {pkg_name}: {old_version} → {new_version}")
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
        
        # Write updated requirements
        with open(self.updated_file, 'w') as f:
            f.writelines(updated_lines)
        
        print(f"\n  📝 Updated requirements written to {self.updated_file}")
        return upgraded
    
    def generate_diff_report(self, upgraded: Dict[str, Tuple[str, str]]):
        """Generate before-after version diff report"""
        print("\n📊 Generating version diff report...\n")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'upgrades': [],
            'total_upgrades': len(upgraded)
        }
        
        print("="*70)
        print("📋 DEPENDENCY VERSION DIFF REPORT")
        print("="*70)
        print(f"{'Package':<20} {'Old Version':<15} {'New Version':<15} {'Change':<10}")
        print("-"*70)
        
        for pkg_name, (old_ver, new_ver) in upgraded.items():
            # Determine change type
            old_parts = [int(x) for x in old_ver.split('.') if x.isdigit()]
            new_parts = [int(x) for x in new_ver.split('.') if x.isdigit()]
            
            change_type = 'patch'
            if len(old_parts) >= 2 and len(new_parts) >= 2:
                if old_parts[0] != new_parts[0]:
                    change_type = 'major'
                elif old_parts[1] != new_parts[1]:
                    change_type = 'minor'
            
            print(f"{pkg_name:<20} {old_ver:<15} {new_ver:<15} {change_type:<10}")
            
            report['upgrades'].append({
                'package': pkg_name,
                'old_version': old_ver,
                'new_version': new_ver,
                'change_type': change_type
            })
        
        print("="*70 + "\n")
        
        # Save JSON report
        with open('upgrade_diff_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print("  ✅ Diff report saved to upgrade_diff_report.json")
        
        # Create human-readable markdown report
        self.generate_markdown_report(report)
    
    def generate_markdown_report(self, report: Dict):
        """Generate markdown diff report"""
        markdown = f"""# Dependency Upgrade Report

**Generated:** {report['timestamp']}  
**Total Upgrades:** {report['total_upgrades']}

## Version Changes

| Package | Old Version | New Version | Change Type |
|---------|-------------|-------------|-------------|
"""
        for upgrade in report['upgrades']:
            markdown += f"| {upgrade['package']} | {upgrade['old_version']} | {upgrade['new_version']} | {upgrade['change_type'].upper()} |\n"
        
        markdown += """
## Change Types Explained

- **MAJOR**: Breaking changes may be present (X.0.0)
- **MINOR**: New features, backward compatible (0.X.0)
- **PATCH**: Bug fixes, backward compatible (0.0.X)

## Next Steps

1. Review the changes above
2. Test your application with updated dependencies
3. Run test suite: `python test_dependencies.py`
4. If tests pass, replace `requirements.txt` with `requirements-updated.txt`
"""
        
        with open('UPGRADE_REPORT.md', 'w') as f:
            f.write(markdown)
        
        print("  ✅ Markdown report saved to UPGRADE_REPORT.md\n")
    
    def verify_upgrades(self) -> bool:
        """Verify that upgraded dependencies can be installed"""
        print("\n🧪 Verifying upgraded dependencies...")
        print("  (This is a dry-run installation check)\n")
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '--dry-run', '-r', self.updated_file],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                print("  ✅ All upgraded dependencies are compatible!")
                return True
            else:
                print(f"  ⚠️  Warning: Some dependencies may have conflicts")
                print(f"  {result.stderr}")
                return False
        except Exception as e:
            print(f"  ⚠️  Verification failed: {e}")
            return False


def main():
    upgrader = DependencyUpgrader()
    
    print("🚀 Starting Dependency Upgrade Process...\n")
    
    # Backup current requirements
    upgrader.backup_requirements()
    
    # Upgrade dependencies
    upgraded = upgrader.upgrade_dependencies()
    
    if not upgraded:
        print("\n✅ No upgrades needed!")
        return 0
    
    # Generate diff report
    upgrader.generate_diff_report(upgraded)
    
    # Verify upgrades
    upgrader.verify_upgrades()
    
    print("\n" + "="*70)
    print("✅ UPGRADE PROCESS COMPLETE")
    print("="*70)
    print(f"📝 Old requirements backed up to: {upgrader.backup_file}")
    print(f"📝 New requirements saved to: {upgrader.updated_file}")
    print(f"📊 Reports generated:")
    print(f"   - upgrade_diff_report.json")
    print(f"   - UPGRADE_REPORT.md")
    print("\n💡 Next steps:")
    print(f"   1. Review UPGRADE_REPORT.md")
    print(f"   2. Test with: python test_dependencies.py")
    print(f"   3. If tests pass: cp {upgrader.updated_file} {upgrader.requirements_file}")
    print("="*70 + "\n")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
