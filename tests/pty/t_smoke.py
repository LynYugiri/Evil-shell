#!/usr/bin/env python3
"""Basic interactive smoke test: prompt, line editing, PS2 and exit status."""

import os
import sys

from pty_harness import BASH, extract_marked, Session


def prompt_scenario(shell):
    session = Session(shell)
    try:
        session.sendline("PROMPT_COMMAND='echo PC:$?'")
        session.expect_prompt()
        session.sendline("PS0='<PS0:$?>\\n'")
        session.expect_prompt()
        session.sendline("false")
        session.expect_prompt()
        session.sendline("echo hi")
        raw = session.expect_prompt()
        status = session.exit(0)
        return {"transcript": raw, "status": status}
    finally:
        session.cleanup()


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
    results = {}
    for name, fn in (("interactive", scenario), ("prompt", prompt_scenario)):
        bash_result = fn(BASH)
        evil_result = fn(sys.argv[1])
        if bash_result != evil_result:
            print(f"FAIL t_smoke.py/{name}\n  bash: {bash_result}\n  evil: {evil_result}")
            return 1
        results[name] = evil_result
    print(f"PASS t_smoke.py {results}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
