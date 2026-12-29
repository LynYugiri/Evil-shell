#!/usr/bin/env python3
"""Subshells/command substitutions must not use job control pgrps."""

import sys

from pty_harness import BASH, Session, extract_marked


def scenario(shell):
    session = Session(shell)
    try:
        cmd = (
            'echo "${PTY_BEGIN}$(sleep 0.1 & p=$!; '
            'a=$(ps -o pgid= -p $p); b=$(ps -o pgid= -p $$); '
            '[ "$a" = "$b" ] && echo same || echo diff; wait)${PTY_END}"'
        )
        return extract_marked(session.command(cmd)).strip()
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <evil-binary>", file=sys.stderr)
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print("FAIL t_jobsub.py")
        print(f"  bash: {bash_result!r}")
        print(f"  evil: {evil_result!r}")
        return 1
    print(f"PASS t_jobsub.py {evil_result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
