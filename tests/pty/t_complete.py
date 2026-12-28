#!/usr/bin/env python3
"""Interactive readline completion tests."""

import sys

from pty_harness import BASH, Session


def scenario(shell, setup, keys):
    session = Session(shell)
    try:
        for line in setup:
            session.command(line)
        session.send(keys)
        out = session.expect_prompt()
        status = session.exit(0)
        return out, status
    finally:
        session.cleanup()


CASES = [
    ([], "ech\t hi\n"),
    (["foo=bar"], "echo $fo\t\n"),
    (["longvar=abc"], "echo ${lo\t}\n"),
    (["touch 'my file'"], "printf '<%s>\\n' my\t\n"),
    (["touch 'my file'"], "printf '<%s>\\n' \"my\t\n"),
    (
        ["mycmd() { printf '[%s]\\n' \"$1\"; }",
         "complete -W 'alpha beta' mycmd"],
        "mycmd al\t\n",
    ),
    (
        ["mycmd() { printf '[%s]\\n' \"$1\"; }",
         "complete -W 'alpha beta' -P pre -S suf mycmd"],
        "mycmd al\t\n",
    ),
    (
        ["mycmd() { printf '[%s]\\n' \"$1\"; }",
         "complete -W 'alpha beta' -o nospace mycmd"],
        "mycmd al\tX\n",
    ),
    (
        ["mycmd() { printf '[%s]\\n' \"$1\"; }",
         "complete -D -W 'alpha beta'"],
        "mycmd be\t\n",
    ),
    (
        ["iword() { printf '[%s]\\n' \"$1\"; }",
         "complete -I -W 'iword'"],
        "iw\t\n",
    ),
    (
        ["eword() { printf '[%s]\\n' \"$1\"; }",
         "complete -E -W 'eword'"],
        "\t\n",
    ),
    (
        ["touch 'my file'"],
        "cat my\t\n",
    ),
    (
        ["_f() { COMPREPLY=('my file'); }",
         "mycmd() { printf '[%s]\\n' \"$1\"; }",
         "complete -o filenames -F _f mycmd"],
        "mycmd my\t\n",
    ),
    (
        ["_f() { COMPREPLY=(hello); }",
         "mycmd() { printf '[%s]\\n' \"$1\"; }",
         "complete -F _f mycmd"],
        "mycmd he\t\n",
    ),
    (
        ["mkdir -p dir/sub",
         "_f() { COMPREPLY=(); }",
         "complete -o dirnames -F _f foo",
         "foo() { printf '[%s]\\n' \"$1\"; }"],
        "foo dir/s\t\n",
    ),
    (
        ["mycmd() { printf '[%s]\\n' \"$1\"; }",
         "_f() { compopt -o nospace; COMPREPLY=(abc); }",
         "complete -F _f mycmd"],
        "mycmd a\tX\n",
    ),
    (
        ["mycmd() { printf '[%s]\\n' \"$1\"; }",
         "_f() { COMPREPLY=(); }",
         "complete -F _f mycmd",
         "mycmd2() { printf '[%s]\\n' \"$1\"; }",
         "complete -o default -W nomatch mycmd2",
         "touch target"],
        "mycmd2 tar\t\n",
    ),
]


def main():
    if len(sys.argv) != 2:
        return 2
    for i, (setup, keys) in enumerate(CASES):
        bash_result = scenario(BASH, setup, keys)
        evil_result = scenario(sys.argv[1], setup, keys)
        if bash_result != evil_result:
            print(f"FAIL t_complete.py case {i}: setup={setup!r} keys={keys!r}")
            print(f"  bash: {bash_result!r}")
            print(f"  evil: {evil_result!r}")
            return 1
    print("PASS t_complete.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
