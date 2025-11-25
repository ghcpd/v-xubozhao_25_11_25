"""
Test suite for test_dependencies functionality
"""
import pytest
import json
import os
import sys
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, str(Path(__file__).parent))

from test_dependencies import DependencyTester


class TestDependencyTester:
    """Tests for DependencyTester class"""
    
    @pytest.fixture
    def setup_files(self, tmp_path):
        """Create test requirements file"""
        requirements_file = tmp_path / "requirements-updated.txt"
        requirements_file.write_text(
            "requests==2.31.0\n"
            "Flask==3.0.0\n"
        )
        return tmp_path
    
    @pytest.fixture
    def tester(self, setup_files):
        """Create tester instance"""
        requirements_file = setup_files / "requirements-updated.txt"
        os.chdir(setup_files)
        return DependencyTester(str(requirements_file))
    
    def test_parse_requirements(self, tester):
        """Test parsing requirements file"""
        packages = tester.parse_requirements()
        
        assert len(packages) == 2
        assert ('requests', '2.31.0') in packages
        assert ('Flask', '3.0.0') in packages
    
    def test_parse_requirements_with_comments(self, tmp_path):
        """Test parsing with comments"""
        requirements_file = tmp_path / "requirements-updated.txt"
        requirements_file.write_text(
            "# Comment\n"
            "requests==2.31.0\n"
            "\n"
            "Flask==3.0.0\n"
        )
        
        os.chdir(tmp_path)
        tester = DependencyTester(str(requirements_file))
        packages = tester.parse_requirements()
        
        assert len(packages) == 2
    
    def test_get_installed_version(self, tester):
        """Test getting installed version of a package"""
        # Test with pip (should be installed)
        version = tester.get_installed_version('pip')
        
        # Should return a version string or None
        assert version is None or isinstance(version, str)
    
    def test_get_installed_version_not_installed(self, tester):
        """Test getting version of non-installed package"""
        version = tester.get_installed_version('nonexistent-package-xyz')
        
        assert version is None
    
    def test_test_package_version_pass(self, tester, monkeypatch):
        """Test version checking when versions match"""
        def mock_get_version(pkg):
            return "2.31.0"
        
        monkeypatch.setattr(tester, 'get_installed_version', mock_get_version)
        
        result = tester.test_package_version('requests', '2.31.0')
        
        assert result is True
        assert len(tester.test_results) == 1
        assert tester.test_results[0]['status'] == 'PASS'
    
    def test_test_package_version_fail_not_installed(self, tester, monkeypatch):
        """Test version checking when package not installed"""
        def mock_get_version(pkg):
            return None
        
        monkeypatch.setattr(tester, 'get_installed_version', mock_get_version)
        
        result = tester.test_package_version('requests', '2.31.0')
        
        assert result is False
        assert tester.test_results[0]['status'] == 'FAIL'
    
    def test_test_package_version_mismatch(self, tester, monkeypatch):
        """Test version checking when versions don't match"""
        def mock_get_version(pkg):
            return "2.25.0"
        
        monkeypatch.setattr(tester, 'get_installed_version', mock_get_version)
        
        result = tester.test_package_version('requests', '2.31.0')
        
        assert result is False
        assert tester.test_results[0]['status'] == 'VERSION_MISMATCH'
        assert tester.test_results[0]['installed'] == '2.25.0'
        assert tester.test_results[0]['expected'] == '2.31.0'
    
    def test_generate_test_report(self, tester, setup_files):
        """Test report generation"""
        # Add some test results
        tester.test_results = [
            {'package': 'requests', 'expected': '2.31.0', 'installed': '2.31.0', 'status': 'PASS'},
            {'package': 'Flask', 'expected': '3.0.0', 'installed': None, 'status': 'FAIL'},
            {'package': 'urllib3', 'expected': '2.0.0', 'installed': '1.26.5', 'status': 'VERSION_MISMATCH'}
        ]
        
        tester.generate_test_report()
        
        # Verify report file
        report_file = setup_files / "test_report.json"
        assert report_file.exists()
        
        with open(report_file, 'r') as f:
            report = json.load(f)
        
        assert report['total_tests'] == 3
        assert report['passed'] == 1
        assert report['failed'] == 1
        assert report['version_mismatches'] == 1
    
    def test_generate_test_report_all_pass(self, tester, setup_files, capsys):
        """Test report with all tests passing"""
        tester.test_results = [
            {'package': 'requests', 'expected': '2.31.0', 'installed': '2.31.0', 'status': 'PASS'},
            {'package': 'Flask', 'expected': '3.0.0', 'installed': '3.0.0', 'status': 'PASS'}
        ]
        
        tester.generate_test_report()
        
        captured = capsys.readouterr()
        assert "TEST SUMMARY" in captured.out
        assert "Total tests: 2" in captured.out
        assert "Passed: 2" in captured.out


class TestDependencyTesterIntegration:
    """Integration tests for dependency tester"""
    
    def test_full_test_workflow(self, tmp_path, monkeypatch):
        """Test complete testing workflow"""
        # Create requirements file
        requirements_file = tmp_path / "requirements-updated.txt"
        requirements_file.write_text("requests==2.31.0\nFlask==3.0.0\n")
        
        os.chdir(tmp_path)
        
        # Create tester
        tester = DependencyTester(str(requirements_file))
        
        # Mock get_installed_version to return matching versions
        def mock_get_version(pkg):
            versions = {'requests': '2.31.0', 'Flask': '3.0.0'}
            return versions.get(pkg)
        
        monkeypatch.setattr(tester, 'get_installed_version', mock_get_version)
        
        # Parse requirements
        packages = tester.parse_requirements()
        assert len(packages) == 2
        
        # Test versions
        for pkg_name, version in packages:
            tester.test_package_version(pkg_name, version)
        
        # Generate report
        tester.generate_test_report()
        
        # Verify
        assert len(tester.test_results) == 2
        assert all(r['status'] == 'PASS' for r in tester.test_results)
        assert (tmp_path / "test_report.json").exists()


class TestEdgeCases:
    """Test edge cases for dependency tester"""
    
    def test_empty_requirements(self, tmp_path):
        """Test with empty requirements file"""
        requirements_file = tmp_path / "requirements-updated.txt"
        requirements_file.write_text("")
        
        os.chdir(tmp_path)
        tester = DependencyTester(str(requirements_file))
        packages = tester.parse_requirements()
        
        assert len(packages) == 0
    
    def test_requirements_not_found(self, tmp_path):
        """Test with non-existent requirements file"""
        os.chdir(tmp_path)
        tester = DependencyTester("nonexistent.txt")
        
        with pytest.raises(SystemExit):
            tester.parse_requirements()
    
    def test_malformed_requirements(self, tmp_path):
        """Test with malformed requirements"""
        requirements_file = tmp_path / "requirements-updated.txt"
        requirements_file.write_text(
            "requests==2.31.0\n"
            "bad-line\n"
            "Flask==3.0.0\n"
        )
        
        os.chdir(tmp_path)
        tester = DependencyTester(str(requirements_file))
        packages = tester.parse_requirements()
        
        # Should only parse valid lines
        assert len(packages) == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
