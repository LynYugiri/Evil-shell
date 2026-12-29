#!/usr/bin/env python3
"""autocd: interactive directory commands run cd, with normal cd resolution."""

import sys

from pty_harness import BASH, Session, extract_marked, strip_ansi


def scenario(shell):
    session = Session(shell)
    try:
        session.command(
            "mkdir -p d1 d2/sub 'sp ace' bin; "
            "printf '#!/bin/sh\\necho SCRIPT\\n' > bin/d2; chmod +x bin/d2"
        )
        session.command("shopt -s autocd")
        out = []

        def run(cmd):
            raw = session.command(
                cmd + '; st=$?; echo "${PTY_BEGIN}${st}:${PWD#$HOME}${PTY_END}"'
            )
            echo = [
                strip_ansi(line).replace("\r", "").strip().replace(session.home, "$HOME")
                for line in raw.splitlines()
                if strip_ansi(line).replace("\r", "").strip().startswith("cd --")
            ]
            marked = extract_marked(raw).replace(session.home, "$HOME").strip()
            out.append((echo, marked))

        run('d1')
        run('builtin cd "$HOME"; d2/sub')
        run('builtin cd "$HOME"; "$HOME/d2"')
        run('builtin cd "$HOME"; "sp ace"')
        run('builtin cd "$HOME"; command d2/sub')
        run('builtin cd "$HOME"; d2 extra')
        run('builtin cd "$HOME"; d1(){ echo FUNC; }; d1; unset -f d1')
        run('builtin cd "$HOME"; PATH="$HOME/bin:$PATH"; d2')
        run('shopt -u autocd; builtin cd "$HOME"; d1')
        return out
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <evil-binary>", file=sys.stderr)
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        print("FAIL t_autocd.py")
        print(f"  bash: {bash_result!r}")
        print(f"  evil: {evil_result!r}")
        return 1
    print(f"PASS t_autocd.py {evil_result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
