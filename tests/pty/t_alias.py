#!/usr/bin/env python3
"""Interactive alias expansion tests."""

import sys

from pty_harness import BASH, Session


def scenario(shell):
    session = Session(shell)
    try:
        out = [
            session.command("shopt -q expand_aliases; echo $?"),
            session.command("alias hi='echo hello'"),
            session.command("alias"),
            session.command("hi"),
            session.command("alias spaced='echo X '"),
            session.command("spaced hi"),
            session.command("alias hi='echo bye'"),
            session.command("hi"),
        ]
        status = session.exit(0)
        return out, status
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print("FAIL t_alias.py")
        print(f"  bash: {bash_result!r}")
        print(f"  evil: {evil_result!r}")
        return 1
    print("PASS t_alias.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
