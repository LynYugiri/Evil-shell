#!/usr/bin/env python3
"""Interactive history, history builtin, expansion and fc."""

import sys

from pty_harness import BASH, Session


def history_scenario(shell):
    session = Session(shell)
    try:
        out = []

        def cmd(line):
            session.sendline(line)
            out.append(session.expect_prompt())

        for line in (
            "echo a",
            "echo b",
            "history",
            'history -s "echo s"',
            "history",
            "fc -l",
            "fc -nl",
            "echo aa ab ac",
            "fc -s a=x",
            "history",
            "echo b",
            "fc -e cat -1",
            "history -d 1",
            "history",
            "history -a",
            'cat "$HISTFILE"',
            "history -c",
            "history",
        ):
            cmd(line)
        status = session.exit(0)
        return out + [status]
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = history_scenario(BASH)
    evil_result = history_scenario(sys.argv[1])
    if bash_result != evil_result:
        for i, (b, e) in enumerate(zip(bash_result, evil_result)):
            if b != e:
                print(f"FAIL t_history.py step {i}\n  bash: {b!r}\n  evil: {e!r}")
                return 1
        print("FAIL t_history.py length mismatch")
        return 1
    print("PASS t_history.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
