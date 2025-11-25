import json
from pathlib import Path

import scripts.dependency_audit as da


def test_load_requirements_parses_pinned_only(tmp_path: Path):
    reqs = tmp_path / "reqs.txt"
    reqs.write_text("""
# comment
requests==2.0.0
Flask==1.0.0
"""
    )
    entries = da.load_requirements(reqs)
    # Expect blank/comment rows preserved, plus two deps
    assert entries[1] == ("# comment", "", "")
    assert entries[2][:2] == ("requests==2.0.0", "requests")
    assert entries[2][2] == "2.0.0"


def test_build_updated_requirements_updates_outdated_entries():
    entries = [
        ("requests==2.0.0", "requests", "2.0.0"),
        ("Flask==1.0.0", "Flask", "1.0.0"),
    ]
    outdated_map = {
        "requests": {"latest_version": "2.31.0"},
        "flask": {"latest_version": "3.0.0"},
    }
    updated = da.build_updated_requirements(entries, outdated_map)
    assert updated == ["requests==2.31.0", "Flask==3.0.0"]


def test_generate_diff_contains_expected_lines():
    old = ["requests==1", "Flask==1"]
    new = ["requests==2", "Flask==1"]
    diff = da.generate_diff(old, new)
    # ndiff prefixes: '- ' for removed, '+ ' for added
    assert "- requests==1" in diff
    assert "+ requests==2" in diff


def test_run_pip_audit_parsing_handles_string_entries(monkeypatch, tmp_path: Path):
    # Ensure parsing logic doesn't crash if pip-audit returns list of strings
    def fake_run(*_, **__):
        class Proc:
            returncode = 0
            stdout = json.dumps(["string-entry"])
            stderr = ""
        return Proc()

    monkeypatch.setattr(da, "run", fake_run)
    da.run_pip_audit(tmp_path / "audit.json", tmp_path / "audit.log")
    assert (tmp_path / "audit.json").exists()
