#!/usr/bin/env python3
"""checkwinsize updates LINES/COLUMNS after foreground commands/subshells."""

import sys

from pty_harness import BASH, Session, extract_marked


def scenario(shell):
    session = Session(shell)
    try:
        values = []
        cmds = [
            'unset LINES COLUMNS; shopt -u checkwinsize; (:); '
            'echo "${PTY_BEGIN}off:$LINES,$COLUMNS${PTY_END}"',
            'shopt -s checkwinsize; (:); '
            'echo "${PTY_BEGIN}on:$LINES,$COLUMNS${PTY_END}"',
            'unset LINES COLUMNS; /bin/true; '
            'echo "${PTY_BEGIN}cmd:$LINES,$COLUMNS${PTY_END}"',
        ]
        for cmd in cmds:
            values.append(extract_marked(session.command(cmd)).strip())
        return values
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <evil-binary>", file=sys.stderr)
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print("FAIL t_winsize.py")
        print(f"  bash: {bash_result!r}")
        print(f"  evil: {evil_result!r}")
        return 1
    print(f"PASS t_winsize.py {evil_result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
