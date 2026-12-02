"""The curses side: drawing, the scene clock, global keys and external commands.

Global keys in every scene:
  Esc       boss key: instant boring build log (Esc again = back, q = quit)
  6 then 7  six seven (runs the `67` command if installed)
  q         quit (not in typer mode, where q is just typed)
"""

import curses
import os
import random
import shutil
import subprocess
import sys
import time

from . import fake, font

GREEN, DIM, RED, YELLOW, CYAN, WHITE, MAGENTA, GRAY = range(1, 9)
_COLORS = {
    GREEN: curses.COLOR_GREEN, DIM: curses.COLOR_GREEN, RED: curses.COLOR_RED,
    YELLOW: curses.COLOR_YELLOW, CYAN: curses.COLOR_CYAN, WHITE: curses.COLOR_WHITE,
    MAGENTA: curses.COLOR_MAGENTA, GRAY: curses.COLOR_WHITE,
}
_BOLD = {GREEN, RED, YELLOW, CYAN, MAGENTA}

ESC = 27
FPS = 30


class Quit(Exception):
    pass


def find_command(name: str) -> str | None:
    """A command on PATH (or in /usr/games, where Debian puts sl)."""
    return shutil.which(name) or shutil.which(name, path="/usr/games")


class Stage:
    def __init__(self, scr, speed: float = 1.0, external: bool = True, seed=None):
        self.scr = scr
        self.speed = speed
        self.external = external
        self.rng = random.Random(seed)
        self.t = 0.0  # scene clock in seconds (sped up by `speed`, paused in the boss screen)
        self._last = time.monotonic()
        self._six = False
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        scr.nodelay(True)
        scr.keypad(True)
        if hasattr(curses, "set_escdelay"):
            curses.set_escdelay(25)
        self.attr = self._init_colors()
        self.block = "█" if "utf" in (os.environ.get("LC_ALL", "") + os.environ.get("LC_CTYPE", "")
                                      + os.environ.get("LANG", "")).lower() else "#"

    # --- drawing -------------------------------------------------------------

    def _init_colors(self) -> dict[int, int]:
        attrs = {c: (curses.A_BOLD if c in _BOLD else 0) for c in _COLORS}
        attrs[DIM] = curses.A_DIM
        if not curses.has_colors():
            return attrs
        curses.start_color()
        try:
            curses.use_default_colors()
            bg = -1
        except curses.error:
            bg = curses.COLOR_BLACK
        for c, fg in _COLORS.items():
            curses.init_pair(c, fg, bg)
            extra = curses.A_BOLD if c in _BOLD else (curses.A_DIM if c in (DIM, GRAY) else 0)
            attrs[c] = curses.color_pair(c) | extra
        return attrs

    def size(self) -> tuple[int, int]:
        return self.scr.getmaxyx()

    def erase(self) -> None:
        self.scr.erase()

    def put(self, y: int, x: int, text: str, color: int = GREEN, extra: int = 0) -> None:
        h, w = self.scr.getmaxyx()
        if y < 0 or y >= h:
            return
        if x < 0:
            text, x = text[-x:], 0
        text = text[: max(0, w - x - (1 if y == h - 1 else 0))]
        if text:
            try:
                self.scr.addstr(y, x, text, self.attr[color] | extra)
            except curses.error:
                pass

    def banner(self, text: str, color: int = GREEN, extra: int = 0, box: bool = False) -> None:
        """Big centred text, optionally in a box."""
        h, w = self.size()
        rows = font.render_fit(text, w - 6, self.block)
        bw = max(len(r) for r in rows)
        top = (h - len(rows)) // 2
        left = (w - bw) // 2
        if box:
            for y in range(top - 2, top + len(rows) + 2):
                self.put(y, left - 3, " " * (bw + 6), color, extra)
            self.put(top - 2, left - 3, "+" + "-" * (bw + 4) + "+", color, extra)
            self.put(top + len(rows) + 1, left - 3, "+" + "-" * (bw + 4) + "+", color, extra)
            for y in range(top - 1, top + len(rows) + 1):
                self.put(y, left - 3, "|", color, extra)
                self.put(y, left + bw + 2, "|", color, extra)
        for i, r in enumerate(rows):
            self.put(top + i, left, r, color, extra)

    # --- time + keys ---------------------------------------------------------

    def tick(self, typing: bool = False) -> list[int]:
        """Show the frame, wait for the next one, handle global keys.

        Returns the other keys pressed (for typer mode).
        """
        self.scr.refresh()
        time.sleep(1 / FPS)
        keys = []
        while (k := self.scr.getch()) != -1:
            if k == ESC:
                self.boss()
                continue
            if k == ord("7") and self._six:
                self._six = False
                self.six_seven()
                continue
            self._six = k == ord("6")
            if k == ord("q") and not typing:
                raise Quit
            keys.append(k)
        now = time.monotonic()
        self.t += min(0.1, now - self._last) * self.speed
        self._last = now
        return keys

    def wait(self, seconds: float) -> None:
        """Keep the current frame for a while (scene time)."""
        end = self.t + seconds
        while self.t < end:
            self.tick()

    # --- interruptions -------------------------------------------------------

    def boss(self) -> None:
        """The boss key: a boring build log until Esc (back) or q (quit)."""
        rng = random.Random()
        lines: list[str] = []
        gen = fake.boss_lines(rng)
        next_at = 0.0
        start = time.monotonic()
        while True:
            k = self.scr.getch()
            if k == ESC:
                break
            if k == ord("q"):
                raise Quit
            now = time.monotonic() - start
            if now >= next_at:
                lines.append(next(gen))
                next_at = now + rng.choice([0.03, 0.05, 0.1, 0.2, 0.4, 0.9])
            h, w = self.size()
            self.erase()
            for i, line in enumerate(lines[-(h - 1):]):
                self.put(i, 0, line, WHITE)
            self.scr.refresh()
            time.sleep(1 / FPS)
        self.erase()
        self._last = time.monotonic()

    def six_seven(self) -> None:
        """Easter egg: typing 6 then 7 anywhere."""
        if self.external and self.run_external(["67", "-d", "4"]):
            return
        end = time.monotonic() + 2.5
        colors = [MAGENTA, CYAN, GREEN, YELLOW, RED]
        i = 0
        while time.monotonic() < end:
            self.erase()
            self.banner("6 7", colors[i % len(colors)])
            h, w = self.size()
            self.put(h - 2, (w - 9) // 2, "SIX SEVEN", WHITE)
            self.scr.refresh()
            time.sleep(0.15)
            i += 1
        self.erase()
        self._last = time.monotonic()

    def run_external(self, cmd: list[str], timeout: float | None = None) -> bool:
        """Run another terminal toy full-screen, then come back.

        Returns False if the command isn't installed.
        """
        path = find_command(cmd[0])
        if not path:
            return False
        curses.def_prog_mode()
        curses.endwin()
        try:
            p = subprocess.Popen([path, *cmd[1:]])
            try:
                p.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                p.terminate()
                p.wait()
            except KeyboardInterrupt:
                p.terminate()
                p.wait()
                raise Quit
        finally:
            sys.stdout.write("\033[0m\033[2J")
            sys.stdout.flush()
            curses.reset_prog_mode()
            try:
                curses.curs_set(0)
            except curses.error:
                pass
            self.scr.clear()
            self.scr.refresh()
            self._last = time.monotonic()
        return True
