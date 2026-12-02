"""`larp cockpit`: four panes of hacking in a private tmux server."""

import os
import shlex
import subprocess
import sys
from pathlib import Path

from .stage import find_command

SOCKET = os.environ.get("LARP_TMUX_SOCKET", "larp")


def self_command() -> str:
    """How to start larp again inside a pane."""
    argv0 = Path(sys.argv[0]).resolve()
    if argv0.name == "larp" and os.access(argv0, os.X_OK):
        return shlex.quote(str(argv0))
    pkg_parent = Path(__file__).resolve().parent.parent
    return f"PYTHONPATH={shlex.quote(str(pkg_parent))} {shlex.quote(sys.executable)} -m larp"


def pane_commands(me: str) -> list[str]:
    """Top-left, top-right, bottom-left, bottom-right."""
    tl = "matrix -f -c" if find_command("matrix") else f"{me} logs"
    return [tl, f"{me} globe", f"{me} logs", f"{me} top"]


def tmux_script(session: str, cmds: list[str]) -> list[list[str]]:
    t = ["tmux", "-L", SOCKET]
    tl, tr, bl, br = cmds
    return [
        [*t, "new-session", "-d", "-s", session, "-x", "200", "-y", "50", tl],
        [*t, "split-window", "-h", "-t", f"{session}:0.0", tr],
        [*t, "split-window", "-v", "-t", f"{session}:0.0", bl],
        [*t, "split-window", "-v", "-t", f"{session}:0.2", br],
        [*t, "set-option", "-t", session, "status", "off"],
        [*t, "set-option", "-t", session, "pane-border-style", "fg=green"],
        [*t, "set-option", "-t", session, "pane-active-border-style", "fg=green"],
        [*t, "bind-key", "-n", "C-q", "kill-session"],
    ]


def run(attach: bool = True) -> int:
    if not find_command("tmux"):
        print("larp cockpit needs tmux (sudo apt install tmux)", file=sys.stderr)
        return 1
    session = f"larp-{os.getpid()}"
    for cmd in tmux_script(session, pane_commands(self_command())):
        subprocess.run(cmd, check=True)
    if not attach:
        print(session)
        return 0
    env = {k: v for k, v in os.environ.items() if k != "TMUX"}
    print("larp cockpit: Ctrl+Q to leave", flush=True)
    code = subprocess.run(["tmux", "-L", SOCKET, "attach", "-t", session], env=env).returncode
    # detached (Ctrl+B d) or Ctrl+Q: don't leave hacking running in the background
    subprocess.run(["tmux", "-L", SOCKET, "kill-session", "-t", session], stderr=subprocess.DEVNULL)
    return code
