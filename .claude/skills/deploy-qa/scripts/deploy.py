#!/usr/bin/env python3
"""Fixed deploy script (training version: writes a local record, touches no server).

Exit 0: ok, 2: bad arguments, 3: refused by policy.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ALLOWED = ("qa", "staging")
RECORD = Path("results/deployments.jsonl")


def check(env, version):
    if env not in ALLOWED:
        return f"environment '{env}' is not allowed, use one of: {', '.join(ALLOWED)}"
    if not re.fullmatch(r"v\d+\.\d+\.\d+", version):
        return f"version '{version}' is not valid, expected a tag such as v1.2.3"
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    reason = check(args.env, args.version)
    if reason:
        print(f"REFUSED: {reason}")
        return 3
    if args.dry_run:
        print(f"DRY RUN: would deploy {args.version} to {args.env}. Nothing changed.")
        return 0
    record = {"env": args.env, "version": args.version}
    done = [json.loads(line) for line in RECORD.read_text().splitlines()] if RECORD.exists() else []
    if done and record == done[-1]:
        print(f"NO CHANGE: {args.version} is already the last deployment on {args.env}.")
        return 0
    RECORD.parent.mkdir(exist_ok=True)
    with RECORD.open("a") as f:
        f.write(json.dumps(record) + "\n")
    print(f"DEPLOYED: {args.version} to {args.env}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
