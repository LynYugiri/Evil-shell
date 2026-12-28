#!/usr/bin/env python3
"""Prompt escapes, promptvars, PROMPT_COMMAND and PS0."""

import sys

from pty_harness import BASH, Session


def prompt_scenario(shell):
    session = Session(shell, env_extra={"PS1": "[\\W]$ ", "FOO": "bar"},
                      prompt="[~]$ ")
    try:
        session.sendline("echo hi")
        out1 = session.expect_prompt()
        session.sendline("PS1='${FOO:+<$FOO>}$ '")
        session.prompt = "<bar>$ "
        out2 = session.expect_prompt()
        session.sendline("echo bye")
        out3 = session.expect_prompt()
        session.sendline("PS0='<PS0:$?>\\n'")
        out4 = session.expect_prompt()
        session.sendline("false")
        out5 = session.expect_prompt()
        out2 = out2 + out3
        status = session.exit(0)
        return [out1, out2, out4, out5, status]
    finally:
        session.cleanup()


def main():
    if len(sys.argv) != 2:
        return 2
    bash_result = prompt_scenario(BASH)
    evil_result = prompt_scenario(sys.argv[1])
    if bash_result != evil_result:
        print(f"FAIL t_prompt.py\n  bash: {bash_result}\n  evil: {evil_result}")
        return 1
    print(f"PASS t_prompt.py {evil_result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
