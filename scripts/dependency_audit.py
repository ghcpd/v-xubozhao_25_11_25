#!/usr/bin/env python3
"""
Dependency audit and upgrade helper.

- Detects outdated packages installed from requirements.txt
- Generates an updated requirements file with safe upgrades (latest versions)
- Emits a Markdown diff report and optional pip-audit/safety reports
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

try:
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name
except ImportError as exc:
    print("[dependency_audit] Missing dependency 'packaging'. Please install it first.", file=sys.stderr)
    raise


def run(cmd: List[str], cwd: Path | None = None, capture: bool = True, check: bool = False) -> subprocess.CompletedProcess:
    """Run a subprocess and return the CompletedProcess."""
    kwargs = {
        "cwd": cwd,
        "text": True,
    }
    if capture:
        kwargs.update({"stdout": subprocess.PIPE, "stderr": subprocess.PIPE})
    return subprocess.run(cmd, check=check, **kwargs)


def load_requirements(path: Path) -> List[Tuple[str, str, str]]:
    """Parse requirements file into tuples of (raw_line, name, pinned_version).

    Only pinned requirements (==) are considered. Comments and blank lines are preserved
    in the raw_line field but skipped from processing.
    """
    rows: List[Tuple[str, str, str]] = []
    for line in path.read_text().splitlines():
        raw = line.rstrip("\n")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            rows.append((raw, "", ""))
            continue
        req = Requirement(stripped)
        if not req.specifier:
            raise ValueError(f"Requirement '{stripped}' is not pinned; please pin versions (==).")
        # Take the first specifier
        spec = next(iter(req.specifier))
        if spec.operator != "==":
            raise ValueError(f"Requirement '{stripped}' must use '==', found '{spec.operator}'.")
        rows.append((raw, req.name, spec.version))
    return rows


def build_updated_requirements(
    entries: List[Tuple[str, str, str]], outdated_map: Dict[str, Dict[str, str]]
) -> List[str]:
    """Return updated requirement lines based on outdated_map."""
    updated_lines: List[str] = []
    for raw, name, version in entries:
        if not name:
            updated_lines.append(raw)
            continue
        key = canonicalize_name(name)
        if key in outdated_map:
            latest_version = outdated_map[key]["latest_version"]
            updated_lines.append(f"{name}=={latest_version}")
        else:
            updated_lines.append(raw)
    return updated_lines


def generate_diff(old_lines: List[str], new_lines: List[str]) -> str:
    import difflib

    diff = difflib.ndiff(old_lines, new_lines)
    return "\n".join(diff)


def ensure_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def run_pip_outdated() -> List[Dict[str, str]]:
    """Return pip list --outdated JSON data. If pip returns non-zero, returns []."""
    try:
        proc = run([sys.executable, "-m", "pip", "list", "--outdated", "--format", "json"], capture=True)
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            return []
        return json.loads(proc.stdout)
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] Failed to run pip list --outdated: {exc}", file=sys.stderr)
        return []


def run_pip_audit(report_json: Path, log_txt: Path) -> None:
    """Run pip-audit if available and write reports."""
    try:
        proc = run([sys.executable, "-m", "pip_audit", "-f", "json"], capture=True)
    except FileNotFoundError:
        print("[dependency_audit] pip-audit not installed; skipping.")
        return
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] pip-audit failed to start: {exc}")
        return
    if proc.returncode != 0:
        print("[dependency_audit] pip-audit exited with non-zero status; output recorded anyway.")
    ensure_dir(report_json)
    ensure_dir(log_txt)
    try:
        report_json.write_text(proc.stdout or "")
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] Failed to write pip-audit JSON: {exc}")
    try:
        log_txt.write_text(proc.stderr or "")
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] Failed to write pip-audit log: {exc}")
    # Also echo findings if any
    if proc.stdout:
        try:
            findings = json.loads(proc.stdout)
            if findings:
                print("[pip-audit] Vulnerabilities found:")
                if isinstance(findings, dict):
                    findings_iter = findings.get("dependencies", []) or []
                else:
                    findings_iter = findings
                for finding in findings_iter:
                    if isinstance(finding, dict):
                        dep = finding.get("name")
                        vulns = finding.get("vulns") or finding.get("advisories") or []
                        vid = None
                        if isinstance(vulns, list) and vulns:
                            first = vulns[0]
                            if isinstance(first, dict):
                                vid = first.get("id") or first.get("advisory")
                        fix = finding.get("fix_versions", [])
                        print(f" - {dep}: {vid or ''} fix_versions={fix}")
                    else:
                        print(f" - {finding}")
        except json.JSONDecodeError:
            print("[pip-audit] Non-JSON output received; see logs.")


def run_safety(report_json: Path, log_txt: Path) -> None:
    """Fallback safety check if pip-audit is not present."""
    try:
        proc = run([sys.executable, "-m", "safety", "check", "--json"], capture=True)
    except FileNotFoundError:
        print("[dependency_audit] safety not installed; skipping.")
        return
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] safety failed to start: {exc}")
        return
    if proc.returncode not in (0, 1):
        print("[dependency_audit] safety returned unexpected exit code; output recorded anyway.")
    ensure_dir(report_json)
    ensure_dir(log_txt)
    try:
        report_json.write_text(proc.stdout or "")
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] Failed to write safety JSON: {exc}")
    try:
        log_txt.write_text(proc.stderr or "")
    except Exception as exc:  # noqa: BLE001
        print(f"[dependency_audit] Failed to write safety log: {exc}")
    if proc.stdout:
        try:
            findings = json.loads(proc.stdout)
            if findings:
                print("[safety] Vulnerabilities found:")
                for finding in findings:
                    dep = finding.get("package_name")
                    vid = finding.get("vulnerability_id")
                    spec = finding.get("spec")
                    print(f" - {dep} {spec}: {vid}")
        except json.JSONDecodeError:
            print("[safety] Non-JSON output received; see logs.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit dependencies and generate an updated requirements file.")
    parser.add_argument("--requirements", type=Path, default=Path("requirements.txt"))
    parser.add_argument("--updated", type=Path, default=Path("requirements.updated.txt"))
    parser.add_argument("--diff", type=Path, default=Path("reports")/"dependency_diff.md")
    parser.add_argument("--audit-json", type=Path, default=Path("reports")/"pip_audit.json")
    parser.add_argument("--audit-log", type=Path, default=Path("logs")/"pip_audit.log")
    parser.add_argument("--safety-json", type=Path, default=Path("reports")/"safety_report.json")
    parser.add_argument("--safety-log", type=Path, default=Path("logs")/"safety.log")
    args = parser.parse_args()

    print(f"[dependency_audit] Using requirements file: {args.requirements}")
    if not args.requirements.exists():
        print(f"Requirements file not found: {args.requirements}", file=sys.stderr)
        return 1

    entries = load_requirements(args.requirements)
    old_lines = [r for r, _, _ in entries]

    # pip list --outdated
    outdated = run_pip_outdated()
    outdated_map = {canonicalize_name(item["name"]): item for item in outdated}
    if not outdated:
        print("[dependency_audit] No outdated packages reported by pip.")
    else:
        print("[dependency_audit] Outdated packages detected:")
        for item in outdated:
            print(f" - {item['name']} {item['version']} -> {item['latest_version']}")

    updated_lines = build_updated_requirements(entries, outdated_map)
    ensure_dir(args.updated)
    args.updated.write_text("\n".join(updated_lines) + "\n")
    print(f"[dependency_audit] Wrote updated requirements: {args.updated}")

    # Generate diff report
    diff_text = generate_diff(old_lines, updated_lines)
    table_lines = ["| Package | Old | New | Status |", "|---|---|---|---|"]
    for raw, name, version in entries:
        if not name:
            continue
        key = canonicalize_name(name)
        latest = outdated_map.get(key, {}).get("latest_version", version)
        status = "updated" if latest != version else "unchanged"
        table_lines.append(f"| {name} | {version} | {latest} | {status} |")

    ensure_dir(args.diff)
    args.diff.write_text(
        "# Dependency Version Diff\n\n" +
        "## Summary Table\n" + "\n".join(table_lines) + "\n\n" +
        "## Unified Diff\n" + "\n````diff\n" + diff_text + "\n````\n"
    )
    print(f"[dependency_audit] Wrote diff report: {args.diff}")

    # Run pip-audit and safety
    run_pip_audit(args.audit_json, args.audit_log)
    run_safety(args.safety_json, args.safety_log)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
