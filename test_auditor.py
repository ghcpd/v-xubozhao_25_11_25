"""
Test suite for dependency auditor functionality
"""
import pytest
import json
import os
import sys
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, str(Path(__file__).parent))

from dependency_auditor import DependencyAuditor


class TestDependencyAuditor:
    """Tests for DependencyAuditor class"""
    
    @pytest.fixture
    def auditor(self, tmp_path):
        """Create a temporary requirements file and auditor instance"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text(
            "requests==2.25.0\n"
            "Flask==2.0.1\n"
            "urllib3==1.26.5\n"
        )
        return DependencyAuditor(str(requirements_file))
    
    def test_parse_requirements(self, auditor):
        """Test parsing requirements.txt file"""
        packages = auditor.parse_requirements()
        
        assert len(packages) == 3
        assert ('requests', '2.25.0') in packages
        assert ('Flask', '2.0.1') in packages
        assert ('urllib3', '1.26.5') in packages
    
    def test_parse_requirements_with_comments(self, tmp_path):
        """Test parsing requirements.txt with comments"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text(
            "# This is a comment\n"
            "requests==2.25.0\n"
            "\n"
            "# Another comment\n"
            "Flask==2.0.1\n"
        )
        
        auditor = DependencyAuditor(str(requirements_file))
        packages = auditor.parse_requirements()
        
        assert len(packages) == 2
        assert ('requests', '2.25.0') in packages
        assert ('Flask', '2.0.1') in packages
    
    def test_parse_requirements_file_not_found(self, tmp_path):
        """Test parsing non-existent requirements file"""
        auditor = DependencyAuditor(str(tmp_path / "nonexistent.txt"))
        
        with pytest.raises(SystemExit):
            auditor.parse_requirements()
    
    def test_check_outdated_packages(self, auditor):
        """Test checking for outdated packages"""
        outdated = auditor.check_outdated_packages()
        
        # Should return a list (may be empty or populated depending on pip state)
        assert isinstance(outdated, list)
        
        # If any outdated packages found, verify structure
        if outdated:
            pkg = outdated[0]
            assert 'name' in pkg
            assert 'current' in pkg
            assert 'latest' in pkg
    
    def test_check_vulnerabilities(self, auditor):
        """Test vulnerability checking"""
        vulnerabilities = auditor.check_vulnerabilities()
        
        # Should return a list
        assert isinstance(vulnerabilities, list)
    
    def test_generate_upgrade_suggestions(self, auditor):
        """Test upgrade suggestion generation"""
        # First run outdated check to populate data
        auditor.check_outdated_packages()
        
        suggestions = auditor.generate_upgrade_suggestions()
        
        # Should return a dictionary
        assert isinstance(suggestions, dict)
    
    def test_generate_report(self, auditor, tmp_path):
        """Test report generation"""
        output_file = tmp_path / "test_report.json"
        
        # Run checks first
        auditor.check_outdated_packages()
        auditor.check_vulnerabilities()
        
        # Generate report
        report = auditor.generate_report(str(output_file))
        
        # Verify report structure
        assert 'timestamp' in report
        assert 'requirements_file' in report
        assert 'total_packages' in report
        assert 'outdated_count' in report
        assert 'vulnerable_count' in report
        assert 'outdated_packages' in report
        assert 'vulnerabilities' in report
        
        # Verify file was created
        assert output_file.exists()
        
        # Verify file content
        with open(output_file, 'r') as f:
            saved_report = json.load(f)
        
        assert saved_report['total_packages'] == 3
    
    def test_print_summary(self, auditor, capsys):
        """Test summary printing"""
        auditor.check_outdated_packages()
        auditor.check_vulnerabilities()
        
        auditor.print_summary()
        
        captured = capsys.readouterr()
        assert "DEPENDENCY AUDIT SUMMARY" in captured.out
        assert "Total packages:" in captured.out


class TestDependencyAuditorIntegration:
    """Integration tests for full workflow"""
    
    def test_full_audit_workflow(self, tmp_path):
        """Test complete audit workflow"""
        # Create requirements file
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text(
            "requests==2.25.0\n"
            "Flask==2.0.1\n"
        )
        
        # Create auditor
        auditor = DependencyAuditor(str(requirements_file))
        
        # Run full workflow
        packages = auditor.parse_requirements()
        assert len(packages) == 2
        
        outdated = auditor.check_outdated_packages()
        assert isinstance(outdated, list)
        
        vulnerabilities = auditor.check_vulnerabilities()
        assert isinstance(vulnerabilities, list)
        
        suggestions = auditor.generate_upgrade_suggestions()
        assert isinstance(suggestions, dict)
        
        report_file = tmp_path / "report.json"
        report = auditor.generate_report(str(report_file))
        
        assert report['total_packages'] == 2
        assert report_file.exists()


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_requirements_file(self, tmp_path):
        """Test with empty requirements file"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text("")
        
        auditor = DependencyAuditor(str(requirements_file))
        packages = auditor.parse_requirements()
        
        assert len(packages) == 0
    
    def test_malformed_requirements(self, tmp_path):
        """Test with malformed requirements"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text(
            "requests==2.25.0\n"
            "bad-line-without-version\n"
            "Flask==2.0.1\n"
        )
        
        auditor = DependencyAuditor(str(requirements_file))
        packages = auditor.parse_requirements()
        
        # Should only parse valid lines
        assert len(packages) == 2
    
    def test_requirements_with_only_comments(self, tmp_path):
        """Test requirements file with only comments"""
        requirements_file = tmp_path / "requirements.txt"
        requirements_file.write_text(
            "# Comment 1\n"
            "# Comment 2\n"
            "\n"
        )
        
        auditor = DependencyAuditor(str(requirements_file))
        packages = auditor.parse_requirements()
        
        assert len(packages) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
