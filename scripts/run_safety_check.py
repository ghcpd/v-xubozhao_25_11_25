#!/usr/bin/env python3
"""Run a safety audit (pyup-safety) programmatically and write JSON output.
"""
import argparse
import json
import subprocess


def run_safety(reqfile: str, out_json: str):
    # Use the CLI since the package API has changed across versions and isn't stable.
    cmd = ["python", "-m", "safety", "check", "-r", reqfile, "--json"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 and not res.stdout:
        print("Safety returned an error:", res.stderr)
    with open(out_json, 'w', encoding='utf8') as out:
        out.write(res.stdout)
    print(f"Wrote safety report to {out_json}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--req', default='sample-requirements.txt')
    parser.add_argument('--out', default='safety-report.json')
    args = parser.parse_args()
    run_safety(args.req, args.out)
