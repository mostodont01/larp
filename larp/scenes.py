"""The scenes. Each one redraws everything every frame from its own state,
so the boss key and the 67 easter egg can interrupt anywhere."""

import math
import time
from pathlib import Path

from . import fake, globe, sources
from .stage import CYAN, DIM, GRAY, GREEN, MAGENTA, RED, WHITE, YELLOW, Stage

# --- scripted terminal output (the breach) -----------------------------------
# A step is a function(stage) -> generator. It yields the "live" lines while it
# runs and returns the finished lines for the log.


def typed(text, color=GREEN, cps=70):
    def step(st):
        t0 = st.t
        while (n := int((st.t - t0) * cps)) < len(text):
            yield [(text[:n] + "_", color)]
        return [(text, color)]
    return step


def lines(items, color=GREEN, every=0.08):
    def step(st):
        t0 = st.t
        while (n := int((st.t - t0) / every)) < len(items):
            yield [(s, color) for s in items[:n]]
        return [(s, color) for s in items]
    return step


def bar(label, duration, stall=False, width=30):
    def step(st):
        t0 = st.t
        while True:
            p = (st.t - t0) / duration
            if stall and 0.66 <= p < 1.0:
                p = 0.99  # the classic stall at 99 %
            if p >= 1.0:
                break
            k = int(p * width)
            yield [(f"{label:<26} [{'#' * k}{'.' * (width - k)}] {int(p * 100):3d}%", YELLOW)]
        return [(f"{label:<26} [{'#' * width}] 100%  OK", GREEN)]
    return step


def crack(label, final, duration=2.0, color=GREEN):
    """Random characters that lock in left to right."""
    def step(st):
        t0 = st.t
        while (p := (st.t - t0) / duration) < 1.0:
            locked = int(p * len(final))
            noise = "".join(st.rng.choice("abcdefghijklmnopqrstuvwxyz0123456789!@#$%&*")
                            for _ in range(len(final) - locked))
            yield [(f"{label}: {final[:locked]}{noise}", YELLOW)]
        return [(f"{label}: {final}", color)]
    return step


def pause(seconds):
    def step(st):
        t0 = st.t
        while st.t - t0 < seconds:
            yield []
        return []
    return step


def run_script(st: Stage, steps, header=None) -> None:
    log: list[tuple[str, int]] = []
    for make in steps:
        gen = make(st)
        while True:
            try:
                live = next(gen)
            except StopIteration as done:
                log.extend(done.value or [])
                break
            h, w = st.size()
            st.erase()
            top = 0
            if header:
                st.put(0, 0, header.ljust(w), MAGENTA, 0)
                top = 2
            shown = (log + live)[-(h - top):]
            for i, (text, color) in enumerate(shown):
                st.put(top + i, 0, text, color)
            st.tick()


# --- hack: the whole movie ---------------------------------------------------


def hack(st: Stage, target: str) -> None:
    rng = st.rng
    ip = fake.fake_ip(rng)
    if st.external:
        st.run_external(["matrix", "-d", f"{max(0.5, 3 / st.speed):.1f}"])
    breach(st, target, ip)
    trace(st, target, rng)
    core(st, target)
    granted(st)
    if st.external:
        st.run_external(["sl"])


def breach(st: Stage, target: str, ip: str) -> None:
    rng = st.rng
    mods = rng.sample(fake.MODULES, 5)
    run_script(st, [
        typed("larp v1.0 // offensive operations console", CYAN),
        typed(f"[*] target: {target} ({ip})"),
        typed("[*] loading exploit modules ..."),
        lines([f"    [+] {m}" for m in mods], GREEN, 0.15),
        typed(f"$ nmap -sS -sV -p- {ip}", WHITE),
        lines(fake.scan_report(rng, ip), GREEN, 0.07),
        bar("Bypassing firewall", 2.2, stall=True),
        lines(fake.hex_dump(rng, 10), DIM, 0.04),
        crack("[*] cracking root password", rng.choice(fake.PASSWORDS), 2.0),
        bar("Escalating privileges", 1.2),
        typed("[+] root shell obtained. we're in.", GREEN),
        pause(0.8),
    ], header=f" LARP // breach // {target} ")


def draw_globe(st: Stage, cy: int, cx: int, rx: int, ry: int, lon0: float,
               marks=(), current=None) -> None:
    for dy, dx, ch, land in globe.render(rx, ry, lon0):
        st.put(cy + dy, cx + dx, ch, GREEN if land else DIM)
    blink = int(st.t * 4) % 2 == 0
    for lat, lon in marks:
        pos = globe.project(lat, lon, lon0, rx, ry)
        if pos:
            st.put(cy + pos[0], cx + pos[1], "o", YELLOW)
    if current:
        pos = globe.project(*current, lon0, rx, ry)
        if pos and blink:
            st.put(cy + pos[0], cx + pos[1], "X", RED)


def _lerp_lon(a: float, b: float, p: float) -> float:
    d = (b - a + 180) % 360 - 180  # the short way round
    return a + d * p


def trace(st: Stage, target: str, rng, hop_time: float = 1.3) -> None:
    hops = fake.trace_route(rng, 6)
    t0 = st.t
    lon_from = hops[0][3] - 60
    end = len(hops) * hop_time + 1.5  # hold the result a moment
    shown_final = False  # a slow frame must not skip the result
    while True:
        e = st.t - t0
        if shown_final and e >= end:
            break
        i = min(int(e / hop_time), len(hops))
        h, w = st.size()
        st.erase()
        st.put(0, 0, f" LARP // trace // {target} ".ljust(w), MAGENTA)
        cur = min(i, len(hops) - 1)
        p = min(1.0, (e - cur * hop_time) / (hop_time * 0.7))
        prev_lon = hops[cur - 1][3] if cur else lon_from
        lon0 = _lerp_lon(prev_lon, hops[cur][3], p)
        gw = w // 2 if w >= 60 else w
        rx, ry = globe.size_for(h - 3, gw - 2)
        draw_globe(st, 2 + ry, gw // 2, rx, ry, lon0,
                   [(hp[2], hp[3]) for hp in hops[:cur]], (hops[cur][2], hops[cur][3]))
        px = gw + 1 if w >= 60 else 1
        py = 2 if w >= 60 else 2 * ry + 4
        st.put(py, px, "TRACING ROUTE ...", YELLOW)
        for k, (city, cc, lat, lon, hip, ms) in enumerate(hops[: cur + 1]):
            color = RED if k == cur and i < len(hops) else GREEN
            st.put(py + 2 + k, px, f"hop {k + 1}  {hip:<15}  {city}, {cc}  {ms} ms", color)
        if i >= len(hops):
            city, cc = hops[-1][0], hops[-1][1]
            st.put(py + 3 + len(hops), px, f"TARGET LOCATED: {city}, {cc}", RED)
            st.put(py + 4 + len(hops), px, "ENHANCE ... ENHANCE ... ok.", YELLOW)
            shown_final = True
        st.tick()


def core(st: Stage, target: str) -> None:
    rng = st.rng
    run_script(st, [
        typed("[*] decrypting core ..."),
        bar("Decrypting AES-4096", 1.5),
        typed("[!] WARNING: BUG DETECTED IN CORE", RED),
        pause(0.6),
    ], header=f" LARP // core // {target} ")
    if st.external:
        st.run_external(["cvrcek", "-l", "-c", "matrix", "-d", "breakdance"],
                        timeout=max(0.5, 4 / st.speed))
    run_script(st, [
        typed("[+] bug squashed. core decrypted:", GREEN),
        crack("    OWNER", target.upper(), 1.0),
        crack("    SECRET", rng.choice(fake.SECRETS), 1.4),
        crack("    TOKEN", fake.fake_hex(rng, 32), 1.0),
        pause(0.6),
    ], header=f" LARP // core // {target} ")


def granted(st: Stage, seconds: float = 2.5) -> None:
    import curses
    t0 = st.t
    while st.t - t0 < seconds:
        st.erase()
        flash = int((st.t - t0) * 4) % 2 == 0
        st.banner("ACCESS GRANTED", GREEN, curses.A_REVERSE if flash else 0, box=True)
        h, w = st.size()
        st.put(h - 1, 0, "access granted", DIM)
        st.tick()


# --- endless scenes for the cockpit ------------------------------------------


def logs(st: Stage) -> None:
    rng = st.rng
    out: list[tuple[str, str]] = []
    next_at = 0.0
    color = {"INFO": GREEN, " OK ": CYAN, "WARN": YELLOW, "FAIL": RED}
    while True:
        while st.t >= next_at:
            out.append(fake.log_line(rng, time.strftime("%H:%M:%S")))
            out = out[-500:]
            next_at = st.t + rng.choice([0.02, 0.05, 0.1, 0.2, 0.4])
        h, w = st.size()
        st.erase()
        for i, (level, text) in enumerate(out[-h:]):
            st.put(i, 0, text, color[level])
        st.tick()


def top(st: Stage) -> None:
    rng = st.rng
    cores = 16
    loads = [rng.uniform(20, 100) for _ in range(cores)]
    procs = fake.processes(rng, 13)
    next_procs = 0.0
    while True:
        h, w = st.size()
        loads = [max(5.0, min(100.0, v + rng.uniform(-15, 15))) for v in loads]
        if st.t >= next_procs:
            procs = fake.processes(rng, 13)
            next_procs = st.t + 1.0
        st.erase()
        st.put(0, 0, f"larp-top - {time.strftime('%H:%M:%S')} up 67 days, "
                     f"load average: 6.67, 6.70, 13.37", WHITE)
        half = max(1, (w - 2) // 2)
        bw = max(4, half - 14)
        n = min(cores, max(0, (h - 8) // 2 * 2))
        for i in range(n):
            y, x = 1 + i // 2, (i % 2) * half
            k = int(loads[i] / 100 * bw)
            st.put(y, x, f"{i:>3}[", CYAN)
            st.put(y, x + 4, "|" * k, RED if loads[i] > 85 else GREEN)
            st.put(y, x + 4 + bw, f"{loads[i]:5.1f}%]", CYAN)
        y = 1 + (n + 1) // 2
        mem = 31.2 + rng.uniform(0, 0.7)
        st.put(y, 0, f"Mem[{'|' * int(bw * mem / 32)}{' ' * (bw - int(bw * mem / 32))} {mem:.1f}G/32.0G]", CYAN)
        st.put(y + 1, 0, f"Tasks: 6767, 1337 thr; 67 running   Qubits: {rng.randint(4000, 4096)}/4096", WHITE)
        st.put(y + 3, 0, f"{'PID':>6} {'USER':<6} {'CPU%':>6} {'MEM%':>5}  COMMAND".ljust(w), GREEN, 0)
        for j, (pid, user, cpu, mem_p, cmd) in enumerate(procs):
            if y + 4 + j >= h:
                break
            st.put(y + 4 + j, 0, f"{pid:>6} {user:<6} {cpu:6.1f} {mem_p:5.1f}  {cmd}",
                   RED if cpu > 300 else WHITE)
        st.wait(0.4)


def spin_globe(st: Stage) -> None:
    rng = st.rng
    pings: list[tuple[float, tuple]] = []
    while True:
        h, w = st.size()
        lon0 = (st.t * 25) % 360 - 180
        if rng.random() < 0.05:
            pings.append((st.t, rng.choice(fake.CITIES)))
        pings = [(t, c) for t, c in pings if st.t - t < 2.0]
        st.erase()
        rx, ry = globe.size_for(h - 2, w - 2)
        cy, cx = h // 2, w // 2
        draw_globe(st, cy, cx, rx, ry, lon0)
        for t, (city, cc, lat, lon) in pings:
            pos = globe.project(lat, lon, lon0, rx, ry)
            if pos:
                st.put(cy + pos[0], cx + pos[1], "*", RED)
                st.put(cy + pos[0], cx + pos[1] + 2, f"{city.upper()} BREACHED", YELLOW)
        st.put(h - 1, 0, f"global uplink: {len(fake.CITIES)} nodes, {len(pings)} active", DIM)
        st.tick()


# --- type: hacker typer with your own code ------------------------------------


def typer(st: Stage, roots: list[Path]) -> None:
    import curses
    files = sources.collect(roots, st.rng)
    base = roots[0] if len(roots) == 1 and roots[0].is_dir() else None
    text = sources.build_text(files, base) or sources.build_text(
        sources.collect([Path(__file__).resolve().parent], st.rng))
    pos = 0
    overlay: tuple[str, int, float] | None = None
    while True:
        keys = st.tick(typing=True)
        for k in keys:
            if k == 9:  # Tab
                overlay = ("ACCESS GRANTED", GREEN, st.t)
            elif k in (curses.KEY_BACKSPACE, 127, 8):
                overlay = ("ACCESS DENIED", RED, st.t)
            else:
                pos += st.rng.randint(2, 5)
                if pos >= len(text):
                    pos = 0
        h, w = st.size()
        st.erase()
        shown = text[max(0, pos - 30000):pos].split("\n")[-h:]
        for i, line in enumerate(shown):
            st.put(i, 0, line, GREEN)
        if shown:
            st.put(len(shown) - 1, min(w - 2, len(shown[-1])), "█" if st.block == "█" else "#", GREEN)
        if overlay and st.t - overlay[2] < 1.5:
            st.banner(overlay[0], overlay[1], curses.A_REVERSE, box=True)
        if not pos:
            st.put(h - 1, 0, "start typing. Tab = granted, Backspace = denied, Esc = boss key, Ctrl+C = quit", GRAY)
