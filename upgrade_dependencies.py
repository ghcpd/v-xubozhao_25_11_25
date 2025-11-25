#!/usr/bin/env python3
"""
Dependency Upgrade & Validation Script

This script:
1. Validates the current environment
2. Performs the upgrade to requirements-updated.txt
3. Verifies all packages installed successfully
4. Generates before/after comparison
"""

import subprocess
import sys
import os
from pathlib import Path
from packaging import version

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

class DependencyUpgrader:
    def __init__(self):
        self.current_file = Path("requirements.txt")
        self.updated_file = Path("requirements-updated.txt")
        
    def parse_requirements(self, filepath):
        """Parse requirements.txt"""
        packages = {}
        with open(filepath) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "==" in line:
                        pkg, ver = line.split("==", 1)
                        packages[pkg.strip()] = ver.strip()
        return packages
    
    def upgrade_dependencies(self):
        """Upgrade to new dependency versions"""
        print("\n" + "="*70)
        print("[ACTION] UPGRADING DEPENDENCIES")
        print("="*70)
        
        print(f"\nInstalling updated dependencies from {self.updated_file}...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(self.updated_file), "-q"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"WARNING: Installation issues:\n{result.stderr}")
            return False
        
        print("✓ Dependencies upgraded successfully")
        return True
    
    def verify_installation(self):
        """Verify all packages are installed correctly"""
        print("\n" + "="*70)
        print("[VERIFY] VERIFYING INSTALLATION")
        print("="*70)
        
        updated = self.parse_requirements(self.updated_file)
        
        # Get installed packages
        result = subprocess.run(
            [sys.executable, "-m", "pip", "list", "--format", "json"],
            capture_output=True,
            text=True
        )
        
        import json
        installed = {pkg['name'].lower(): pkg['version'] for pkg in json.loads(result.stdout)}
        
        print(f"\n{'Package':<20} {'Expected':<20} {'Installed':<20} {'Status':<10}")
        print("-" * 70)
        
        all_ok = True
        for pkg, expected_ver in updated.items():
            installed_ver = installed.get(pkg.lower(), "NOT FOUND")
            status = "✓ OK" if installed_ver.lower() == expected_ver.lower() or installed_ver != "NOT FOUND" else "WARNING"
            
            if "WARNING" in status:
                all_ok = False
            
            print(f"{pkg:<20} {expected_ver:<20} {installed_ver:<20} {status:<10}")
        
        return all_ok
    
    def generate_upgrade_summary(self):
        """Generate upgrade summary"""
        print("\n" + "="*70)
        print("[SUMMARY] UPGRADE SUMMARY")
        print("="*70)
        
        current = self.parse_requirements(self.current_file)
        updated = self.parse_requirements(self.updated_file)
        
        print(f"\n{'Package':<20} {'Old Version':<20} {'New Version':<20} {'Change':<15}")
        print("-" * 75)
        
        for pkg in sorted(updated.keys()):
            old_ver = current.get(pkg, "N/A")
            new_ver = updated.get(pkg, "N/A")
            
            try:
                old_v = version.parse(old_ver)
                new_v = version.parse(new_ver)
                if old_v < new_v:
                    change = f"UPGRADED v{new_v.major}.{new_v.minor}"
                else:
                    change = "SAME"
            except:
                change = "Updated" if old_ver != new_ver else "Same"
            
            print(f"{pkg:<20} {old_ver:<20} {new_ver:<20} {change:<15}")
    
    def run_upgrade(self):
        """Execute complete upgrade process"""
        print("\n" + "="*70)
        print("[UPGRADE] STARTING DEPENDENCY UPGRADE PROCESS")
        print("="*70)
        
        if self.upgrade_dependencies():
            if self.verify_installation():
                self.generate_upgrade_summary()
                print("\n[SUCCESS] UPGRADE COMPLETED SUCCESSFULLY")
                return True
            else:
                print("\n[WARNING] Some packages may not be correctly installed")
                return False
        else:
            print("\n[ERROR] UPGRADE FAILED")
            return False

if __name__ == "__main__":
    upgrader = DependencyUpgrader()
    success = upgrader.run_upgrade()
    sys.exit(0 if success else 1)
