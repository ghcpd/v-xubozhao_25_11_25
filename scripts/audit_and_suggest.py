#!/usr/bin/env python3
"""
Read an installed-outdated JSON payload from `pip list --outdated --format=json` and the project's
`requirements.txt`, then produce an upgraded `requirements-updated.txt` and a version diff report.

Usage:
  python scripts/audit_and_suggest.py --pip-json pip_outdated.json --requirements requirements.txt

Outputs:
  - requirements-updated.txt
  - version-diff.md

"""
import argparse
import json
import urllib.request
import urllib.error
import re
from pathlib import Path


def parse_requirements(path: Path):
    entries = []
    with path.open('r', encoding='utf8') as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('#'):
                continue
            # crude parse for name==version or name>= etc
            m = re.match(r"^([A-Za-z0-9_.+-]+)\s*(?:==|>=|<=|~=)?\s*([A-Za-z0-9_.+-]+)$", s)
            if m:
                entries.append((m.group(1), m.group(2)))
            else:
                # keep raw if not matched
                parts = s.split()
                entries.append((parts[0], None))
    return entries


def load_pip_outdated(path: Path):
    data = json.loads(path.read_text(encoding='utf8'))
    # pip outdated entry: {"name": "requests", "version": "2.18.4", "latest_version": "2.31.0", ...}
    return {item['name'].lower(): item for item in data}


def get_latest_from_pypi(name: str):
    url = f"https://pypi.org/pypi/{name}/json"
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.load(r)
            return data.get('info', {}).get('version')
    except urllib.error.HTTPError as e:
        print(f"PyPI lookup failed for {name}: HTTP {e.code}")
    except Exception as e:
        print(f"PyPI lookup failed for {name}: {e}")
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pip-json', type=Path, required=True)
    p.add_argument('--requirements', type=Path, default=Path('requirements.txt'))
    args = p.parse_args()

    reqs = parse_requirements(args.requirements)
    outdated = load_pip_outdated(args.pip_json)

    out_lines = []
    diffs = []
    for name, version in reqs:
        key = name.lower()
        if key in outdated:
            latest = outdated[key].get('latest_version')
            current = outdated[key].get('version') or version
        else:
            # If pip --outdated didn't report the package, try PyPI lookup
            latest = get_latest_from_pypi(name)
            current = version

        # If we have a candidate latest version and it differs from current, suggest it
        if latest and current and latest != current:
            out_lines.append(f"{name}=={latest}")
            diffs.append((name, current, latest))
        else:
            if version:
                out_lines.append(f"{name}=={version}")
            else:
                out_lines.append(name)

    Path('requirements-updated.txt').write_text('\n'.join(out_lines) + '\n', encoding='utf8')

    # Write a markdown diff report
    md = [
        '# Dependency Version Diff Report',
        '',
        '| Package | Current | Suggested |',
        '|---|---:|---:|'
    ]
    for name, cur, new in diffs:
        md.append(f'| {name} | {cur} | {new} |')

    if not diffs:
        md.append('\nAll packages are up-to-date.')

    Path('version-diff.md').write_text('\n'.join(md) + '\n', encoding='utf8')
    print('Wrote requirements-updated.txt and version-diff.md')


if __name__ == '__main__':
    main()
