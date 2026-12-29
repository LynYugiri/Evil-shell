#!/usr/bin/env python3
"""Ctrl-C at the readline prompt aborts the line and sets $?=130."""

import sys
import time

from pty_harness import BASH, Session


def scenario(shell):
    session = Session(shell)
    try:
        session.send("echo abc")
        time.sleep(0.1)
        session.send("\x03")
        raw1 = session.expect_prompt()
        status1 = session.marked_output("echo ${PTY_BEGIN}st=$?${PTY_END}")
        session.sendline("if true; then")
        session.expect_cont()
        session.send("echo hi")
        time.sleep(0.1)
        session.send("\x03")
        raw2 = session.expect_prompt()
        status2 = session.marked_output("echo ${PTY_BEGIN}st=$?${PTY_END}")
        return [raw1, status1.strip(), raw2, status2.strip()]
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print("FAIL t_sigint.py")
        print(f"  bash: {bash_result!r}")
        print(f"  evil: {evil_result!r}")
        return 1
    print("PASS t_sigint.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
