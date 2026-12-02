"""larp: the ultimate hacker movie in your terminal."""

import argparse
import curses
import locale
import socket
import sys
from pathlib import Path

from . import __version__, cockpit, scenes, sources
from .stage import Quit, Stage


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        prog="larp",
        description="Hack the mainframe (not really). Esc = boss key, type 67 anywhere.")
    p.add_argument("-V", "--version", action="version", version=f"larp {__version__}")
    sub = p.add_subparsers(dest="cmd")

    def common(sp):
        sp.add_argument("-s", "--speed", type=float, default=1.0, help="speed multiplier")
        sp.add_argument("--no-external", action="store_true",
                        help="don't run matrix / cvrcek / sl / 67")
        sp.add_argument("--seed", type=int, help="random seed (same show every time)")

    h = sub.add_parser("hack", help="the full show: breach, trace, core, ACCESS GRANTED (default)")
    h.add_argument("-t", "--target", default=None, help="what you're 'hacking' (default: this computer)")
    common(h)
    c = sub.add_parser("cockpit", help="4 panes in tmux: matrix, globe, logs, top")
    c.add_argument("--no-attach", action="store_true", help="only create the tmux session")
    ty = sub.add_parser("type", help="hacker typer: mash keys, your real code appears")
    ty.add_argument("paths", nargs="*", type=Path, help="code to type (default ~/Projects)")
    common(ty)
    for name, helptext in (("logs", "endless scrolling attack log"),
                           ("top", "fake htop of a very busy hacker"),
                           ("globe", "spinning globe with breaches")):
        common(sub.add_parser(name, help=helptext))

    argv = list(sys.argv[1:] if argv is None else argv)
    # no subcommand = hack, so `larp -t mainframe` works
    if not set(argv) & (set(sub.choices) | {"-h", "--help", "-V", "--version"}):
        argv.insert(0, "hack")
    return p.parse_args(argv)


def _play(scr, args) -> None:
    st = Stage(scr, speed=args.speed, external=not args.no_external, seed=args.seed)
    if args.cmd == "hack":
        scenes.hack(st, args.target or socket.gethostname().upper())
    elif args.cmd == "type":
        scenes.typer(st, args.paths or sources.default_roots())
    elif args.cmd == "logs":
        scenes.logs(st)
    elif args.cmd == "top":
        scenes.top(st)
    elif args.cmd == "globe":
        scenes.spin_globe(st)


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.cmd == "cockpit":
        return cockpit.run(attach=not args.no_attach)
    locale.setlocale(locale.LC_ALL, "")
    try:
        curses.wrapper(_play, args)
    except (Quit, KeyboardInterrupt):
        pass
    if args.cmd == "hack":
        print("[larp] connection closed. no traces left behind.")
    return 0
