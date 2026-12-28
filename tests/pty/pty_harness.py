#!/usr/bin/env python3
"""Small PTY harness for differential interactive tests against bash."""

import os
import re
import shutil
import tempfile

import pexpect

BASH = "/usr/bin/bash"
PROMPT = "__EVIL_PTY_PROMPT__> "
CONT_PROMPT = "__EVIL_PTY_CONT__> "
MARK_BEGIN = "__EVIL_PTY_BEGIN__"
MARK_END = "__EVIL_PTY_END__"

ANSI_RE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|[()][A-Za-z0-9]|[=>])")


def strip_ansi(text):
    return ANSI_RE.sub("", text)


def extract_marked(raw, begin=MARK_BEGIN, end=MARK_END):
    text = strip_ansi(raw).replace("\r", "")
    match = re.search(re.escape(begin) + r"(.*?)" + re.escape(end), text, re.S)
    if not match:
        raise AssertionError(f"marker not found in output: {raw!r}")
    return match.group(1)


class Session:
    """An interactive shell running on a controlled PTY."""

    def __init__(self, shell, timeout=5, env_extra=None, prompt=None, cont_prompt=None):
        self.shell = os.path.abspath(shell)
        self.home = tempfile.mkdtemp(prefix="evil-pty-")
        self.timeout = timeout
        env = os.environ.copy()
        env.update(
            {
                "TERM": "xterm-256color",
                "PS1": PROMPT,
                "PS2": CONT_PROMPT,
                "HOME": self.home,
                "TMPDIR": self.home,
                "HISTFILE": os.path.join(self.home, "history"),
                "INPUTRC": "/dev/null",
                "BASH_ENV": "/dev/null",
                "ENV": "/dev/null",
                "LC_ALL": "C",
                "PTY_BEGIN": MARK_BEGIN,
                "PTY_END": MARK_END,
            }
        )
        for name in ("PROMPT_COMMAND", "PS0"):
            env.pop(name, None)
        if env_extra:
            env.update(env_extra)
        self.prompt = prompt if prompt is not None else env.get("PS1", PROMPT)
        self.cont_prompt = (cont_prompt if cont_prompt is not None
                            else env.get("PS2", CONT_PROMPT))
        self.child = pexpect.spawn(
            self.shell,
            ["--norc", "--noprofile", "-i"],
            env=env,
            cwd=self.home,
            encoding="utf-8",
            codec_errors="replace",
            timeout=timeout,
            dimensions=(24, 80),
        )
        self.expect_prompt()

    def expect_prompt(self, timeout=None):
        self.child.expect_exact(self.prompt, timeout=timeout or self.timeout)
        return self.child.before

    def expect_cont(self, timeout=None):
        self.child.expect_exact(self.cont_prompt, timeout=timeout or self.timeout)
        return self.child.before

    def send(self, data):
        self.child.send(data)

    def sendline(self, line):
        self.child.sendline(line)

    def command(self, line):
        self.sendline(line)
        return self.expect_prompt()

    def marked_output(self, line):
        return extract_marked(self.command(line))

    def exit(self, status=0):
        self.sendline(f"exit {status}")
        self.child.expect(pexpect.EOF)
        self.child.close()
        return self.child.exitstatus

    def cleanup(self):
        child = getattr(self, "child", None)
        if child is not None and child.isalive():
            child.close(force=True)
        shutil.rmtree(self.home, ignore_errors=True)
