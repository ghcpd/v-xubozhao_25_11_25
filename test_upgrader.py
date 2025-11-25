"""
Test suite for dependency upgrader functionality
"""
import pytest
import json
import os
import sys
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, str(Path(__file__).parent))

from dependency_upgrader import DependencyUpgrader


class TestDependencyUpgrader:
    """Tests for DependencyUpgrader class"""
    
    @pytest.fixture
    def setup_files(self, tmp_path):
        """Create test files"""
        # Create requirements file
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text(
            "requests==2.25.0\n"
            "Flask==2.0.1\n"
            "urllib3==1.26.5\n"
        )
        
        # Create audit report
        audit_report = tmp_path / "audit_report.json"
        audit_data = {
            "timestamp": "2025-11-25T10:00:00",
            "total_packages": 3,
            "outdated_count": 3,
            "vulnerable_count": 0,
            "outdated_packages": [
                {"name": "requests", "current": "2.25.0", "latest": "2.31.0"},
                {"name": "Flask", "current": "2.0.1", "latest": "3.0.0"},
                {"name": "urllib3", "current": "1.26.5", "latest": "2.0.0"}
            ],
            "vulnerabilities": []
        }
        audit_report.write_text(json.dumps(audit_data))
        
        return tmp_path
    
    @pytest.fixture
    def upgrader(self, setup_files):
        """Create upgrader instance"""
        requirements_file = setup_files / "requirements.txt"
        audit_report = setup_files / "audit_report.json"
        
        # Change to temp directory for file operations
        os.chdir(setup_files)
        
        upgrader = DependencyUpgrader(
            str(requirements_file),
            str(audit_report)
        )
        upgrader.updated_file = str(setup_files / "requirements-updated.txt")
        upgrader.backup_file = str(setup_files / "requirements-backup.txt")
        
        return upgrader
    
    def test_load_audit_report(self, upgrader):
        """Test loading audit report"""
        report = upgrader.load_audit_report()
        
        assert report['total_packages'] == 3
        assert report['outdated_count'] == 3
        assert len(report['outdated_packages']) == 3
    
    def test_load_audit_report_not_found(self, tmp_path):
        """Test loading non-existent audit report"""
        upgrader = DependencyUpgrader(
            str(tmp_path / "requirements.txt"),
            str(tmp_path / "nonexistent.json")
        )
        
        with pytest.raises(SystemExit):
            upgrader.load_audit_report()
    
    def test_backup_requirements(self, upgrader, setup_files):
        """Test backing up requirements file"""
        upgrader.backup_requirements()
        
        backup_file = Path(upgrader.backup_file)
        assert backup_file.exists()
        
        # Verify content matches original
        original = Path(upgrader.requirements_file).read_text()
        backup = backup_file.read_text()
        assert original == backup
    
    def test_parse_requirements(self, upgrader):
        """Test parsing requirements file"""
        lines = upgrader.parse_requirements()
        
        assert len(lines) == 3
        assert "requests==2.25.0\n" in lines
        assert "Flask==2.0.1\n" in lines
    
    def test_upgrade_dependencies(self, upgrader, setup_files):
        """Test upgrading dependencies"""
        upgraded = upgrader.upgrade_dependencies()
        
        assert len(upgraded) == 3
        assert 'requests' in upgraded
        assert 'Flask' in upgraded
        assert 'urllib3' in upgraded
        
        # Verify versions
        assert upgraded['requests'] == ('2.25.0', '2.31.0')
        assert upgraded['Flask'] == ('2.0.1', '3.0.0')
        assert upgraded['urllib3'] == ('1.26.5', '2.0.0')
        
        # Verify updated file was created
        updated_file = Path(upgrader.updated_file)
        assert updated_file.exists()
        
        # Verify content
        content = updated_file.read_text()
        assert "requests==2.31.0" in content
        assert "Flask==3.0.0" in content
        assert "urllib3==2.0.0" in content
    
    def test_upgrade_preserves_comments(self, setup_files):
        """Test that upgrade preserves comments"""
        requirements_file = setup_files / "requirements.txt"
        requirements_file.write_text(
            "# Main dependencies\n"
            "requests==2.25.0\n"
            "# Web framework\n"
            "Flask==2.0.1\n"
        )
        
        audit_report = setup_files / "audit_report.json"
        audit_data = {
            "outdated_packages": [
                {"name": "requests", "current": "2.25.0", "latest": "2.31.0"},
                {"name": "Flask", "current": "2.0.1", "latest": "3.0.0"}
            ]
        }
        audit_report.write_text(json.dumps(audit_data))
        
        os.chdir(setup_files)
        upgrader = DependencyUpgrader(
            str(requirements_file),
            str(audit_report)
        )
        upgrader.updated_file = str(setup_files / "requirements-updated.txt")
        upgrader.backup_file = str(setup_files / "requirements-backup.txt")
        
        upgrader.upgrade_dependencies()
        
        content = Path(upgrader.updated_file).read_text()
        assert "# Main dependencies" in content
        assert "# Web framework" in content
    
    def test_generate_diff_report(self, upgrader, setup_files, capsys):
        """Test diff report generation"""
        upgraded = {
            'requests': ('2.25.0', '2.31.0'),
            'Flask': ('2.0.1', '3.0.0'),
            'urllib3': ('1.26.5', '2.0.0')
        }
        
        upgrader.generate_diff_report(upgraded)
        
        # Check report file was created
        report_file = setup_files / "upgrade_diff_report.json"
        assert report_file.exists()
        
        # Verify JSON content
        with open(report_file, 'r') as f:
            report = json.load(f)
        
        assert report['total_upgrades'] == 3
        assert len(report['upgrades']) == 3
        
        # Verify markdown report
        md_report = setup_files / "UPGRADE_REPORT.md"
        assert md_report.exists()
        
        content = md_report.read_text()
        assert "requests" in content
        assert "Flask" in content
        assert "urllib3" in content
    
    def test_change_type_detection(self, upgrader, setup_files):
        """Test detection of change types (major/minor/patch)"""
        upgraded = {
            'pkg_major': ('1.0.0', '2.0.0'),
            'pkg_minor': ('1.0.0', '1.1.0'),
            'pkg_patch': ('1.0.0', '1.0.1')
        }
        
        upgrader.generate_diff_report(upgraded)
        
        report_file = setup_files / "upgrade_diff_report.json"
        with open(report_file, 'r') as f:
            report = json.load(f)
        
        upgrades = {u['package']: u['change_type'] for u in report['upgrades']}
        
        assert upgrades['pkg_major'] == 'major'
        assert upgrades['pkg_minor'] == 'minor'
        assert upgrades['pkg_patch'] == 'patch'


class TestUpgraderIntegration:
    """Integration tests for upgrader workflow"""
    
    def test_full_upgrade_workflow(self, tmp_path):
        """Test complete upgrade workflow"""
        # Create requirements file
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text("requests==2.25.0\nFlask==2.0.1\n")
        
        # Create audit report
        audit_report = tmp_path / "audit_report.json"
        audit_data = {
            "outdated_packages": [
                {"name": "requests", "current": "2.25.0", "latest": "2.31.0"},
                {"name": "Flask", "current": "2.0.1", "latest": "3.0.0"}
            ]
        }
        audit_report.write_text(json.dumps(audit_data))
        
        os.chdir(tmp_path)
        
        # Create upgrader
        upgrader = DependencyUpgrader(
            str(requirements_file),
            str(audit_report)
        )
        upgrader.updated_file = str(tmp_path / "requirements-updated.txt")
        upgrader.backup_file = str(tmp_path / "requirements-backup.txt")
        
        # Run workflow
        upgrader.backup_requirements()
        upgraded = upgrader.upgrade_dependencies()
        upgrader.generate_diff_report(upgraded)
        
        # Verify all files created
        assert Path(upgrader.backup_file).exists()
        assert Path(upgrader.updated_file).exists()
        assert (tmp_path / "upgrade_diff_report.json").exists()
        assert (tmp_path / "UPGRADE_REPORT.md").exists()
        
        # Verify upgrade content
        assert len(upgraded) == 2


class TestEdgeCases:
    """Test edge cases for upgrader"""
    
    def test_no_outdated_packages(self, tmp_path):
        """Test when no packages need upgrading"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text("requests==2.31.0\n")
        
        audit_report = tmp_path / "audit_report.json"
        audit_data = {"outdated_packages": []}
        audit_report.write_text(json.dumps(audit_data))
        
        os.chdir(tmp_path)
        
        upgrader = DependencyUpgrader(
            str(requirements_file),
            str(audit_report)
        )
        upgrader.updated_file = str(tmp_path / "requirements-updated.txt")
        
        upgraded = upgrader.upgrade_dependencies()
        
        assert len(upgraded) == 0
    
    def test_empty_requirements(self, tmp_path):
        """Test with empty requirements file"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text("")
        
        audit_report = tmp_path / "audit_report.json"
        audit_data = {"outdated_packages": []}
        audit_report.write_text(json.dumps(audit_data))
        
        os.chdir(tmp_path)
        
        upgrader = DependencyUpgrader(
            str(requirements_file),
            str(audit_report)
        )
        upgrader.updated_file = str(tmp_path / "requirements-updated.txt")
        
        upgraded = upgrader.upgrade_dependencies()
        
        assert len(upgraded) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
