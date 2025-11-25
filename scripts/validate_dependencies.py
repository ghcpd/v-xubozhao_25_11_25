#!/usr/bin/env python3
"""
Validate that installed dependencies match a requirements file.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from packaging.requirements import Requirement
except ImportError:
    print("[validate_dependencies] Missing dependency 'packaging'. Please install it first.", file=sys.stderr)
    raise

try:
    from importlib import metadata as importlib_metadata  # Python 3.8+
except ImportError:  # pragma: no cover
    import importlib_metadata  # type: ignore


def parse_requirements(path: Path):
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        req = Requirement(stripped)
        yield req


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate installed packages against a requirements file.")
    parser.add_argument("--requirements", type=Path, default=Path("requirements.updated.txt"))
    args = parser.parse_args()

    if not args.requirements.exists():
        print(f"Requirements file not found: {args.requirements}", file=sys.stderr)
        return 1

    mismatches = []
    for req in parse_requirements(args.requirements):
        name = req.name
        try:
            installed_version = importlib_metadata.version(name)
        except importlib_metadata.PackageNotFoundError:
            mismatches.append((name, "<not installed>", str(req.specifier)))
            continue
        expected = str(req.specifier)
        if expected and installed_version not in expected:
            mismatches.append((name, installed_version, expected))

    if mismatches:
        print("[validate_dependencies] Version mismatches detected:")
        for name, installed, expected in mismatches:
            print(f" - {name}: installed {installed}, expected {expected}")
        return 1

    print("[validate_dependencies] All dependencies match the expected versions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
