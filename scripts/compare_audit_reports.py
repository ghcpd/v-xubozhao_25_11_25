#!/usr/bin/env python3
"""Compare safety JSON reports and summarize vulnerability improvements.
"""
import argparse
import json


def summarize(json_path):
    # Safety CLI sometimes prints warnings/headers before JSON; try to strip everything before the first '{'
    with open(json_path, 'r', encoding='utf8') as f:
        content = f.read()
    start = content.find('{')
    end = content.rfind('}')
    if start == -1 or end == -1:
        raise ValueError('No JSON object found in file: ' + json_path)
    content = content[start:end+1]
    data = json.loads(content)
    meta = data.get('report_meta', {})
    count = meta.get('vulnerabilities_found', 0)
    packages = meta.get('packages_found', 0)
    return packages, count


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--before', default='safety-before.json')
    parser.add_argument('--after', default='safety-after.json')
    parser.add_argument('--out', default='audit-summary.txt')
    args = parser.parse_args(argv)

    before_p, before_c = summarize(args.before)
    after_p, after_c = summarize(args.after)

    delta = before_c - after_c

    with open(args.out, 'w', encoding='utf8') as o:
        o.write(f"Vulnerabilities before: {before_c}\n")
        o.write(f"Vulnerabilities after:  {after_c}\n")
        o.write(f"Vulnerabilities reduced: {delta}\n")
        o.write('\n')
        o.write(f"Packages scanned before: {before_p}\n")
        o.write(f"Packages scanned after: {after_p}\n")

    print(f"Wrote summary to {args.out}. Reduced {delta} vulnerabilities")

if __name__ == '__main__':
    main()
