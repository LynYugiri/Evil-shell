#!/usr/bin/env python3
"""Basic interactive smoke test: prompt, line editing, PS2 and exit status."""

import os
import sys

from pty_harness import BASH, extract_marked, Session


def scenario(shell):
    session = Session(shell)
    try:
        simple = session.marked_output(
            "printf '%s%s%s\\n' \"$PTY_BEGIN\" smoke \"$PTY_END\""
        )

        # Type an extra character, remove it with backspace, then execute.
        session.send('echo "$PTY_BEGIN edit $PTY_END"Q')
        session.send("\x7f")
        session.sendline("")
        edited = extract_marked(session.expect_prompt())

        # Incomplete compound command must show PS2 until closed.
        session.sendline("if true; then")
        session.expect_cont()
        session.sendline("printf '%s%s%s\\n' \"$PTY_BEGIN\" cont \"$PTY_END\"")
        session.expect_cont()
        session.sendline("fi")
        cont = extract_marked(session.expect_prompt())

        status = session.exit(7)
        return {
            "simple": simple,
            "edited": edited,
            "cont": cont,
            "status": status,
        }
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <evil-binary>", file=sys.stderr)
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print(f"FAIL t_smoke.py\n  bash: {bash_result}\n  evil: {evil_result}")
        return 1
    print(f"PASS t_smoke.py {evil_result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
