"""Run the real program in a pseudo-terminal."""

import os
import re
import pty
import select
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LARP = ROOT / "bin" / "larp"
pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="needs a pty")


def plain(out: bytes) -> bytes:
    """Screen output without escape codes. curses only redraws what changed,
    so words can arrive in pieces with cursor moves in between."""
    text = re.sub(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][0-9A-Za-z]|\x1b[=>]", b"", out)
    return text.replace("█".encode(), b"").replace(b"\x08", b"")


def run_in_pty(args, keys=(), timeout=20.0, path_prefix=None):
    """keys: list of (seconds, bytes) to type."""
    pid, fd = pty.fork()
    if pid == 0:
        env = dict(os.environ, TERM="xterm-256color", LANG="C.UTF-8", LC_ALL="C.UTF-8",
                   LINES="24", COLUMNS="80")
        if path_prefix:
            env["PATH"] = f"{path_prefix}:{env['PATH']}"
        os.execve(sys.executable, [sys.executable, str(LARP), *args], env)
    out, start = b"", time.monotonic()
    pending = list(keys)
    while time.monotonic() - start < timeout:
        if pending and time.monotonic() - start > pending[0][0]:
            os.write(fd, pending.pop(0)[1])
        r, _, _ = select.select([fd], [], [], 0.05)
        if r:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            out += chunk
    done, status = os.waitpid(pid, os.WNOHANG)
    if not done:
        os.kill(pid, 9)
        os.waitpid(pid, 0)
        return out, None
    return out, os.waitstatus_to_exitcode(status)


def test_hack_runs_start_to_finish():
    out, code = run_in_pty(["hack", "--no-external", "-s", "20", "-t", "TESTBOX", "--seed", "1"])
    assert code == 0
    assert b"TESTBOX" in plain(out)
    assert b"TARGET LOCATED" in plain(out)
    assert b"access granted" in plain(out)
    assert b"no traces left behind" in out


def test_default_command_is_hack():
    out, code = run_in_pty(["--no-external", "-s", "20", "-t", "DEFAULTBOX"])
    assert code == 0 and b"DEFAULTBOX" in plain(out)


def test_boss_key_and_quit():
    out, code = run_in_pty(["top", "--no-external"],
                           keys=[(1.0, b"\x1b"), (2.5, b"q")])
    assert code == 0
    assert b"larp-top" in plain(out)
    assert b"pip install" in plain(out)


def test_six_seven_easter_egg_runs_67(tmp_path):
    fake67 = tmp_path / "67"
    fake67.write_text("#!/bin/sh\necho SIXSEVEN-RAN \"$@\"\n")
    fake67.chmod(0o755)
    out, code = run_in_pty(["logs"], keys=[(1.0, b"6"), (1.1, b"7"), (2.5, b"q")],
                           path_prefix=str(tmp_path))
    assert code == 0
    assert b"SIXSEVEN-RAN -d 4" in plain(out)


def test_six_seven_fallback_without_67():
    out, code = run_in_pty(["logs", "--no-external"], keys=[(1.0, b"67"), (4.5, b"q")])
    assert code == 0
    assert b"SIX SEVEN" in plain(out)


def test_typer_types_your_code(tmp_path):
    (tmp_path / "secret.py").write_text("def hack_the_planet():\n    return 1337\n")
    out, code = run_in_pty(["type", str(tmp_path)],
                           keys=[(1.0 + i * 0.03, b"asdf") for i in range(40)] + [(3.5, b"\x03")])
    assert code == 0
    assert b"hack_the_planet" in plain(out)


@pytest.mark.skipif(not shutil.which("tmux"), reason="needs tmux")
def test_cockpit_creates_four_panes():
    env = dict(os.environ, LARP_TMUX_SOCKET=f"larp-test-{os.getpid()}")
    r = subprocess.run([sys.executable, str(LARP), "cockpit", "--no-attach"],
                       capture_output=True, text=True, env=env, timeout=20)
    assert r.returncode == 0, r.stderr
    session = r.stdout.strip()
    try:
        panes = subprocess.run(["tmux", "-L", env["LARP_TMUX_SOCKET"], "list-panes", "-t", session],
                               capture_output=True, text=True).stdout
        assert len(panes.strip().splitlines()) == 4
    finally:
        subprocess.run(["tmux", "-L", env["LARP_TMUX_SOCKET"], "kill-server"])
