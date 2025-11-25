#!/usr/bin/env python3
"""Generate a version diff between two requirements files.
"""
import argparse
import difflib


def parse_reqs(path):
    reqs = {}
    with open(path, 'r', encoding='utf-8') as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            # naive parsing: split on == or >= etc
            for sep in ['==', '>=', '<=', '~=']:
                if sep in line:
                    name, version = line.split(sep, 1)
                    reqs[name.strip()] = sep + version.strip()
                    break
            else:
                # no operator, store raw
                reqs[line] = ''
    return reqs


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--before', default='sample-requirements.txt')
    parser.add_argument('--after', default='requirements-updated.txt')
    parser.add_argument('--out', default='diff-report.txt')
    args = parser.parse_args(argv)

    before_reqs = parse_reqs(args.before)
    after_reqs = parse_reqs(args.after)

    pkg_names = sorted(set(list(before_reqs.keys()) + list(after_reqs.keys())))

    lines = []
    lines.append('# Dependency version diff report')
    lines.append('')
    lines.append('| Package | Before | After | Status |')
    lines.append('|---|---|---|---|')
    for pkg in pkg_names:
        b = before_reqs.get(pkg, '')
        a = after_reqs.get(pkg, '')
        status = 'Unchanged' if b == a else 'Updated' if b and a else 'Added' if not b else 'Removed'
        lines.append(f'| {pkg} | {b} | {a} | {status} |')

    out_text = '\n'.join(lines)
    with open(args.out, 'w', encoding='utf-8') as out:
        out.write(out_text)

    print(f'Wrote diff report to {args.out}')

if __name__ == '__main__':
    main()
