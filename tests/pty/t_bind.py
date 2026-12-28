#!/usr/bin/env python3
"""bind builtin: keymap/input binding, query, dumper, bind -x and vi mode."""

import sys

from pty_harness import BASH, Session


def bind_scenario(shell):
    session = Session(shell)
    try:
        out = []
        def cmd(line):
            session.sendline(line)
            out.append(session.expect_prompt())

        cmd('bind -q history-search-backward; echo st=$?')
        cmd('bind \'"\\e[A": history-search-backward\'; echo st=$?')
        cmd('bind -q history-search-backward; echo st=$?')
        cmd('bind -x \'"\\C-y": READLINE_LINE="echo bind-ok"; READLINE_POINT=11\'; echo st=$?')
        cmd('bind -X; echo st=$?')
        cmd('set -o vi; bind -v | head -5; set -o emacs; bind -v | head -5')
        cmd('bind -p | grep -F "\\C-y"')
        session.send("\x19")
        session.sendline("")
        out.append(session.expect_prompt())
        status = session.exit(0)
        return out + [status]
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = bind_scenario(BASH)
    evil_result = bind_scenario(sys.argv[1])
    if bash_result != evil_result:
        for i, (b, e) in enumerate(zip(bash_result, evil_result)):
            if b != e:
                print(f"FAIL t_bind.py step {i}\n  bash: {b!r}\n  evil: {e!r}")
                return 1
        print("FAIL t_bind.py length mismatch")
        return 1
    print("PASS t_bind.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
