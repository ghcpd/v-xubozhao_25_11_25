#!/usr/bin/env python3
"""
Test Dependencies - Validates dependency versions and installation
"""
import json
import subprocess
import sys
from typing import Dict, List, Tuple


class DependencyTester:
    def __init__(self, requirements_file='requirements-updated.txt'):
        self.requirements_file = requirements_file
        self.test_results = []
        
    def parse_requirements(self) -> List[Tuple[str, str]]:
        """Parse requirements file"""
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
    
    def get_installed_version(self, package_name: str) -> str:
        """Get installed version of a package"""
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'show', package_name],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if line.startswith('Version:'):
                        return line.split(':', 1)[1].strip()
        except Exception:
            pass
        return None
    
    def test_package_version(self, package_name: str, expected_version: str) -> bool:
        """Test if package is installed with correct version"""
        installed = self.get_installed_version(package_name)
        
        if installed is None:
            print(f"  ❌ {package_name}: NOT INSTALLED")
            self.test_results.append({
                'package': package_name,
                'expected': expected_version,
                'installed': None,
                'status': 'FAIL'
            })
            return False
        elif installed == expected_version:
            print(f"  ✅ {package_name}: {installed}")
            self.test_results.append({
                'package': package_name,
                'expected': expected_version,
                'installed': installed,
                'status': 'PASS'
            })
            return True
        else:
            print(f"  ⚠️  {package_name}: Expected {expected_version}, got {installed}")
            self.test_results.append({
                'package': package_name,
                'expected': expected_version,
                'installed': installed,
                'status': 'VERSION_MISMATCH'
            })
            return False
    
    def test_imports(self) -> bool:
        """Test if packages can be imported"""
        print("\n🧪 Testing package imports...")
        
        import_map = {
            'Flask': 'flask',
            'Django': 'django',
            'requests': 'requests',
            'urllib3': 'urllib3',
            'PyYAML': 'yaml',
            'numpy': 'numpy',
            'pandas': 'pandas',
            'pytest': 'pytest'
        }
        
        packages = self.parse_requirements()
        all_passed = True
        
        for pkg_name, _ in packages:
            module_name = import_map.get(pkg_name, pkg_name.lower())
            try:
                __import__(module_name)
                print(f"  ✅ {pkg_name}: Import successful")
            except ImportError as e:
                print(f"  ❌ {pkg_name}: Import failed - {e}")
                all_passed = False
        
        return all_passed
    
    def run_tests(self) -> bool:
        """Run all dependency tests"""
        print("🚀 Starting Dependency Tests...\n")
        
        print("📦 Testing package versions...")
        packages = self.parse_requirements()
        all_passed = True
        
        for pkg_name, version in packages:
            if not self.test_package_version(pkg_name, version):
                all_passed = False
        
        # Test imports
        import_passed = self.test_imports()
        
        return all_passed and import_passed
    
    def generate_test_report(self):
        """Generate test report"""
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')
        mismatched = sum(1 for r in self.test_results if r['status'] == 'VERSION_MISMATCH')
        
        report = {
            'total_tests': len(self.test_results),
            'passed': passed,
            'failed': failed,
            'version_mismatches': mismatched,
            'results': self.test_results
        }
        
        with open('test_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print("\n" + "="*60)
        print("📋 TEST SUMMARY")
        print("="*60)
        print(f"Total tests: {report['total_tests']}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Version mismatches: {mismatched}")
        print("="*60 + "\n")
        print(f"📊 Full report saved to test_report.json\n")


def main():
    tester = DependencyTester()
    
    success = tester.run_tests()
    tester.generate_test_report()
    
    if success:
        print("✅ All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1


if __name__ == '__main__':
    sys.exit(main())
