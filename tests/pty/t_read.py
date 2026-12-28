#!/usr/bin/env python3
"""read -e / read -E readline editing tests."""

import sys

from pty_harness import BASH, Session


def scenario(shell):
    session = Session(shell)
    try:
        out = []
        session.command("RP='READ> '")
        session.command("touch alpha.txt")

        session.sendline("read -e -p \"$RP\" x")
        session.child.expect_exact("READ> ")
        session.child.sendline("hello")
        session.expect_prompt()
        out.append(session.command('echo "e1=<$x>"'))

        session.sendline("read -e -i foo -p \"$RP\" x")
        session.child.expect_exact("READ> ")
        session.child.sendline("bar")
        session.expect_prompt()
        out.append(session.command('echo "e2=<$x>"'))

        session.sendline("read -e -d : -p \"$RP\" x")
        session.child.expect_exact("READ> ")
        session.child.send("abc:")
        session.expect_prompt()
        out.append(session.command('echo "e3=<$x>"'))

        session.sendline("read -e -p \"$RP\" x")
        session.child.expect_exact("READ> ")
        session.child.send("al\t")
        session.child.sendline("")
        session.expect_prompt()
        out.append(session.command('echo "e4=<$x>"'))

        session.sendline("read -E -p \"$RP\" x")
        session.child.expect_exact("READ> ")
        session.child.send("al\t")
        session.child.sendline("")
        session.expect_prompt()
        out.append(session.command('echo "e5=<$x>"'))

        out.append(session.command('printf "piped\\n" | read -E y; echo "pipe=$?<$y>"'))

        session.sendline('read -e -t 0.1 -p "$RP" x; echo "to=$?<$x>"')
        session.child.expect_exact("READ> ")
        out.append(session.expect_prompt(timeout=3))

        status = session.exit(0)
        return out + [status]
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = scenario(BASH)
    evil_result = scenario(sys.argv[1])
    if bash_result != evil_result:
        for i, (b, e) in enumerate(zip(bash_result, evil_result)):
            if b != e:
                print(f"FAIL t_read.py step {i}\n  bash: {b!r}\n  evil: {e!r}")
                return 1
        print("FAIL t_read.py length mismatch")
        return 1
    print("PASS t_read.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
