#!/usr/bin/env python3
"""bind -x shell command can exit the shell (ble.sh relies on this)."""

import sys

import pexpect

from pty_harness import BASH, Session


def scenario(shell):
    session = Session(shell)
    try:
        session.command("bind -x '\"\\C-y\": exit 7'")
        session.send("\x19")
        session.child.expect(pexpect.EOF, timeout=3)
        status = session.child.exitstatus
        return status
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print("FAIL t_bind_exit.py")
        print(f"  bash: {bash_result!r}")
        print(f"  evil: {evil_result!r}")
        return 1
    print("PASS t_bind_exit.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
