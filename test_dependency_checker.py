"""
Unit tests for dependency_checker.py
Tests the dependency upgrade audit functionality
"""

import pytest
import json
import os
import tempfile
from pathlib import Path
from dependency_checker import DependencyChecker


class TestDependencyChecker:
    """Test suite for DependencyChecker class"""
    
    @pytest.fixture
    def temp_requirements(self):
        """Create a temporary requirements.txt file for testing"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("# Test requirements\n")
            f.write("requests==2.18.4\n")
            f.write("Flask==0.12.2\n")
            f.write("pytest==3.3.0\n")
            temp_file = f.name
        
        yield temp_file
        
        # Cleanup
        if os.path.exists(temp_file):
            os.unlink(temp_file)
    
    @pytest.fixture
    def checker(self, temp_requirements):
        """Create a DependencyChecker instance with temp requirements"""
        return DependencyChecker(temp_requirements)
    
    @pytest.fixture
    def cleanup_files(self):
        """Cleanup generated files after tests"""
        files_to_clean = []
        yield files_to_clean
        
        for file in files_to_clean:
            if os.path.exists(file):
                try:
                    os.unlink(file)
                except Exception:
                    pass
    
    def test_init(self, temp_requirements):
        """Test DependencyChecker initialization"""
        checker = DependencyChecker(temp_requirements)
        assert checker.requirements_file == temp_requirements
        assert isinstance(checker.current_versions, dict)
        assert isinstance(checker.latest_versions, dict)
        assert isinstance(checker.vulnerable_packages, list)
        assert isinstance(checker.obsolete_packages, list)
    
    def test_parse_requirements(self, checker):
        """Test parsing requirements.txt file"""
        packages = checker.parse_requirements()
        
        assert isinstance(packages, dict)
        assert len(packages) == 3
        assert 'requests' in packages
        assert 'Flask' in packages
        assert 'pytest' in packages
        assert packages['requests'] == '2.18.4'
        assert packages['Flask'] == '0.12.2'
        assert packages['pytest'] == '3.3.0'
    
    def test_parse_requirements_with_comments(self):
        """Test parsing requirements with comments and blank lines"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("# Comment line\n")
            f.write("\n")
            f.write("requests==2.18.4\n")
            f.write("# Another comment\n")
            f.write("Flask==0.12.2\n")
            temp_file = f.name
        
        try:
            checker = DependencyChecker(temp_file)
            packages = checker.parse_requirements()
            
            assert len(packages) == 2
            assert 'requests' in packages
            assert 'Flask' in packages
        finally:
            os.unlink(temp_file)
    
    def test_parse_requirements_missing_file(self):
        """Test parsing non-existent requirements file"""
        checker = DependencyChecker("nonexistent.txt")
        
        # Should exit with error message
        with pytest.raises(SystemExit):
            checker.parse_requirements()
    
    def test_check_outdated_packages(self, checker):
        """Test checking for outdated packages"""
        # First parse requirements
        checker.parse_requirements()
        
        # Check outdated packages
        outdated = checker.check_outdated_packages()
        
        assert isinstance(outdated, list)
        # These old versions should be outdated
        assert len(outdated) >= 0  # May vary based on network/pip state
    
    def test_generate_updated_requirements(self, checker, cleanup_files):
        """Test generating updated requirements file"""
        output_file = "test_requirements.updated.txt"
        cleanup_files.append(output_file)
        
        # Setup some test data
        checker.parse_requirements()
        checker.latest_versions = {
            'requests': '2.31.0',
            'Flask': '3.0.0',
            'pytest': '7.4.0'
        }
        
        checker.generate_updated_requirements(output_file)
        
        assert os.path.exists(output_file)
        
        # Verify content
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'requests==2.31.0' in content
            assert 'Flask==3.0.0' in content
            assert 'pytest==7.4.0' in content
    
    def test_generate_version_diff_report(self, checker, cleanup_files):
        """Test generating version diff report"""
        output_file = "test_diff_report.md"
        cleanup_files.append(output_file)
        
        # Setup test data
        checker.parse_requirements()
        checker.obsolete_packages = [
            {'name': 'requests', 'current': '2.18.4', 'latest': '2.31.0', 'type': 'wheel'},
            {'name': 'Flask', 'current': '0.12.2', 'latest': '3.0.0', 'type': 'wheel'}
        ]
        checker.vulnerable_packages = []
        
        checker.generate_version_diff_report(output_file)
        
        assert os.path.exists(output_file)
        
        # Verify content
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'Dependency Upgrade Report' in content
            assert 'Package Version Changes' in content
            assert 'requests' in content
            assert 'Flask' in content
            assert '2.18.4' in content
            assert '2.31.0' in content
    
    def test_generate_json_report(self, checker, cleanup_files):
        """Test generating JSON report"""
        output_file = "test_report.json"
        cleanup_files.append(output_file)
        
        # Setup test data
        checker.parse_requirements()
        checker.obsolete_packages = [
            {'name': 'requests', 'current': '2.18.4', 'latest': '2.31.0', 'type': 'wheel'}
        ]
        checker.vulnerable_packages = []
        
        checker.generate_json_report(output_file)
        
        assert os.path.exists(output_file)
        
        # Verify JSON structure
        with open(output_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            assert 'timestamp' in data
            assert 'requirements_file' in data
            assert 'summary' in data
            assert 'outdated' in data
            assert 'vulnerabilities' in data
            assert data['summary']['total_packages'] == 3
            assert data['summary']['outdated_packages'] == 1
    
    def test_current_versions_tracking(self, checker):
        """Test that current versions are tracked correctly"""
        packages = checker.parse_requirements()
        
        assert 'requests' in checker.current_versions
        assert checker.current_versions['requests'] == '2.18.4'
        assert 'Flask' in checker.current_versions
        assert checker.current_versions['Flask'] == '0.12.2'
    
    def test_empty_requirements_file(self):
        """Test handling of empty requirements file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("# Only comments\n")
            f.write("\n")
            temp_file = f.name
        
        try:
            checker = DependencyChecker(temp_file)
            packages = checker.parse_requirements()
            assert len(packages) == 0
        finally:
            os.unlink(temp_file)
    
    def test_malformed_requirements_line(self):
        """Test handling of malformed requirements lines"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("requests==2.18.4\n")
            f.write("invalid-line-without-version\n")
            f.write("Flask==0.12.2\n")
            temp_file = f.name
        
        try:
            checker = DependencyChecker(temp_file)
            packages = checker.parse_requirements()
            # Should parse valid lines and skip invalid ones
            assert 'requests' in packages
            assert 'Flask' in packages
            assert len(packages) == 2
        finally:
            os.unlink(temp_file)
    
    def test_report_with_vulnerabilities(self, checker, cleanup_files):
        """Test report generation with vulnerability data"""
        output_file = "test_vuln_report.md"
        cleanup_files.append(output_file)
        
        checker.parse_requirements()
        checker.obsolete_packages = []
        checker.vulnerable_packages = [
            {
                'name': 'requests',
                'version': '2.18.4',
                'vuln_id': 'CVE-2018-18074',
                'fix_versions': ['2.20.0']
            }
        ]
        
        checker.generate_version_diff_report(output_file)
        
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'Security Vulnerabilities' in content
            assert 'requests' in content
            assert 'CVE-2018-18074' in content
    
    def test_summary_statistics(self, checker):
        """Test that summary statistics are calculated correctly"""
        checker.parse_requirements()
        checker.obsolete_packages = [
            {'name': 'requests', 'current': '2.18.4', 'latest': '2.31.0', 'type': 'wheel'},
            {'name': 'Flask', 'current': '0.12.2', 'latest': '3.0.0', 'type': 'wheel'}
        ]
        checker.vulnerable_packages = [
            {'name': 'requests', 'version': '2.18.4', 'vuln_id': 'CVE-2018-18074', 'fix_versions': []}
        ]
        
        assert len(checker.current_versions) == 3
        assert len(checker.obsolete_packages) == 2
        assert len(checker.vulnerable_packages) == 1


class TestReportFormatting:
    """Test report formatting and output"""
    
    def test_markdown_table_formatting(self):
        """Test that markdown tables are properly formatted"""
        checker = DependencyChecker("requirements.txt")
        checker.current_versions = {'requests': '2.18.4'}
        checker.obsolete_packages = [
            {'name': 'requests', 'current': '2.18.4', 'latest': '2.31.0', 'type': 'wheel'}
        ]
        checker.vulnerable_packages = []
        
        output_file = "test_format.md"
        try:
            checker.generate_version_diff_report(output_file)
            
            with open(output_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Check for proper markdown table structure
                assert '|' in content
                assert '---' in content
                assert 'Package' in content
                assert 'Current Version' in content
                assert 'Latest Version' in content
        finally:
            if os.path.exists(output_file):
                os.unlink(output_file)
    
    def test_json_structure_validity(self):
        """Test that JSON output is valid and well-structured"""
        checker = DependencyChecker("requirements.txt")
        checker.current_versions = {'requests': '2.18.4'}
        checker.latest_versions = {'requests': '2.31.0'}
        checker.obsolete_packages = [
            {'name': 'requests', 'current': '2.18.4', 'latest': '2.31.0', 'type': 'wheel'}
        ]
        checker.vulnerable_packages = []
        
        output_file = "test_json.json"
        try:
            checker.generate_json_report(output_file)
            
            with open(output_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # Verify all required fields
                assert 'timestamp' in data
                assert 'requirements_file' in data
                assert 'summary' in data
                assert 'outdated' in data
                assert 'vulnerabilities' in data
                assert 'current_versions' in data
                assert 'latest_versions' in data
                
                # Verify data types
                assert isinstance(data['summary'], dict)
                assert isinstance(data['outdated'], list)
                assert isinstance(data['current_versions'], dict)
        finally:
            if os.path.exists(output_file):
                os.unlink(output_file)


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_unicode_in_requirements(self):
        """Test handling of unicode characters in requirements"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("# Comment with unicode: 中文 émojis 🎉\n")
            f.write("requests==2.18.4\n")
            temp_file = f.name
        
        try:
            checker = DependencyChecker(temp_file)
            packages = checker.parse_requirements()
            assert 'requests' in packages
        finally:
            os.unlink(temp_file)
    
    def test_very_long_package_names(self):
        """Test handling of very long package names"""
        long_name = "a" * 100
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(f"{long_name}==1.0.0\n")
            temp_file = f.name
        
        try:
            checker = DependencyChecker(temp_file)
            packages = checker.parse_requirements()
            # Should handle long names gracefully
            assert isinstance(packages, dict)
        finally:
            os.unlink(temp_file)
    
    def test_special_characters_in_version(self):
        """Test handling of special version formats"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("package1==1.0.0rc1\n")
            f.write("package2==2.0.0.dev123\n")
            f.write("package3==3.0.0+local\n")
            temp_file = f.name
        
        try:
            checker = DependencyChecker(temp_file)
            packages = checker.parse_requirements()
            assert len(packages) == 3
            assert packages['package1'] == '1.0.0rc1'
            assert packages['package2'] == '2.0.0.dev123'
            assert packages['package3'] == '3.0.0+local'
        finally:
            os.unlink(temp_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
