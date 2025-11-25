#!/usr/bin/env python3
"""Validate installed package versions against a requirements file.
Writes a validation log showing mismatched packages.
"""
import argparse
import pkg_resources


def parse_req_file(path):
    reqs = {}
    with open(path, 'r', encoding='utf-8') as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            if '==' in line:
                name, version = line.split('==', 1)
                reqs[name.strip().lower()] = version.strip()
            else:
                name = line.split()[0]
                reqs[name.strip().lower()] = None
    return reqs


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--req', default='requirements-updated.txt')
    parser.add_argument('--out', default='validation.log')
    args = parser.parse_args(argv)

    reqs = parse_req_file(args.req)

    installed = {dist.key: dist.version for dist in pkg_resources.working_set}

    mismatches = []
    with open(args.out, 'w', encoding='utf-8') as out:
        out.write('Validation of installed packages vs requirements\n')
        out.write('\n')
        for name, req_version in reqs.items():
            inst_ver = installed.get(name)
            if not inst_ver:
                out.write(f'MISSING: {name} required {req_version} but not installed\n')
                mismatches.append((name, req_version, None))
            else:
                if req_version and inst_ver != req_version:
                    out.write(f'MISMATCH: {name} installed {inst_ver} required {req_version}\n')
                    mismatches.append((name, req_version, inst_ver))
                else:
                    out.write(f'OK: {name} installed {inst_ver} required {req_version}\n')

    if mismatches:
        print(f"Validation found {len(mismatches)} mismatches. See {args.out}")
    else:
        print("All installed packages satisfy requirements.")

if __name__ == '__main__':
    main()
