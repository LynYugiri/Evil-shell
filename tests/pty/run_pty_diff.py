#!/usr/bin/env python3
"""Run PTY differential tests against an evil binary."""

import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 2:
        print(f"usage: {sys.argv[0]} <evil-binary> [test.py ...]", file=sys.stderr)
        return 2
    evil = os.path.abspath(sys.argv[1])
    if len(sys.argv) > 2:
        tests = [os.path.abspath(t) for t in sys.argv[2:]]
    else:
        tests = sorted(glob.glob(os.path.join(HERE, "t_*.py")))
    if not tests:
        print("no PTY tests found", file=sys.stderr)
        return 1
    failed = 0
    for test in tests:
        name = os.path.basename(test)
        try:
            result = subprocess.run(
                [sys.executable, test, evil],
                timeout=60,
            )
        except subprocess.TimeoutExpired:
            print(f"FAIL {name} (timeout)")
            failed = 1
            continue
        if result.returncode != 0:
            print(f"FAIL {name} (status {result.returncode})")
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main())
