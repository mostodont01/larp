"""Fake data: IPs, scans, logs, processes and a very boring boss screen.

Everything takes a random.Random, so tests can use a fixed seed.
"""

import random

SERVICES = [
    (22, "ssh", "OpenSSH 9.6p1"),
    (80, "http", "nginx 1.27.2"),
    (443, "https", "nginx 1.27.2"),
    (1337, "waste", "l33t-daemon 0.6.7"),
    (3306, "mysql", "MySQL 8.4.3"),
    (5432, "postgresql", "PostgreSQL 17.2"),
    (6667, "irc", "UnrealIRCd 6.1"),
    (8080, "http-proxy", "Jetty 12.0"),
    (8443, "https-alt", "Mainframe Gateway 2.3"),
    (31337, "elite", "BackOrifice?"),
]

MODULES = [
    "quantum_bruteforce", "firewall_melter", "neural_keylogger", "packet_sniffer_9000",
    "zero_day_toolkit", "mainframe_ripper", "cvrcek_payload", "satellite_uplink",
    "proxy_chain (x7)", "vpn_inside_a_vpn",
]

PASSWORDS = ["hunter2", "password67", "letmein!", "admin123", "robocars4ever",
             "correcthorsebattery", "sixseven67", "qwerty", "iloveyou", "trustno1"]

SECRETS = [
    "the cake is a lie",
    "robocars v1 wins on 2026-12-18",
    "there is no spoon",
    "six seven",
    "admin password is on a sticky note",
    "it's always DNS",
]

CITIES = [
    ("Prague", "CZ", 50.1, 14.4), ("Reykjavik", "IS", 64.1, -21.9),
    ("New York", "US", 40.7, -74.0), ("Los Angeles", "US", 34.0, -118.2),
    ("Anchorage", "US", 61.2, -149.9), ("Sao Paulo", "BR", -23.5, -46.6),
    ("Buenos Aires", "AR", -34.6, -58.4), ("Lagos", "NG", 6.5, 3.4),
    ("Cape Town", "ZA", -33.9, 18.4), ("Moscow", "RU", 55.8, 37.6),
    ("Mumbai", "IN", 19.0, 72.8), ("Singapore", "SG", 1.3, 103.8),
    ("Tokyo", "JP", 35.7, 139.7), ("Sydney", "AU", -33.9, 151.2),
    ("Wellington", "NZ", -41.3, 174.8), ("Helsinki", "FI", 60.2, 24.9),
]

LOG_MESSAGES = [
    ("INFO", "handshake with {ip} complete"),
    ("INFO", "routing through proxy {ip}"),
    ("INFO", "decrypting block {hex} ... ok"),
    ("INFO", "uploading payload chunk {n}/67"),
    (" OK ", "firewall rule {n} disabled"),
    (" OK ", "session key rotated ({hex})"),
    ("WARN", "intrusion detection ping from {ip}, spoofing reply"),
    ("WARN", "packet loss {n}% on satellite uplink"),
    ("INFO", "keylogger buffer flushed ({n} keys)"),
    ("FAIL", "honeypot detected at {ip}, rerouting"),
    ("INFO", "mainframe sector {hex} mapped"),
    (" OK ", "backdoor installed on {ip}"),
]

PROCESSES = [
    "mainframe_breach", "quantum_decrypt --qubits 4096", "neural_firewall",
    "satellite_uplink -d", "cvrcek --dance breakdance", "67 --forever",
    "matrix -f", "proxy_chain x7", "keylogger.exe (wine)", "sl",
    "bitcoin_miner --stealth", "packet_sniffer_9000", "trace_route --global",
]

BOSS_PACKAGES = [
    ("numpy", "2.3.4", "16.6 MB"), ("pandas", "2.3.3", "12.4 MB"),
    ("requests", "2.32.5", "64 kB"), ("urllib3", "2.5.0", "129 kB"),
    ("pydantic", "2.12.3", "462 kB"), ("pydantic-core", "2.41.4", "2.1 MB"),
    ("matplotlib", "3.10.7", "8.7 MB"), ("pillow", "12.0.0", "7.0 MB"),
    ("scipy", "1.16.3", "35.7 MB"), ("pytest", "8.4.2", "365 kB"),
    ("click", "8.3.0", "107 kB"), ("typing-extensions", "4.15.0", "44 kB"),
]

BOSS_SOURCES = ["parser", "lexer", "ast", "codegen", "runtime", "scheduler", "io",
                "config", "util", "main", "graph", "nodes", "settings"]


def fake_ip(rng: random.Random) -> str:
    return f"{rng.randint(11, 223)}.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}"


def fake_hex(rng: random.Random, n: int = 8) -> str:
    return "".join(rng.choice("0123456789abcdef") for _ in range(n))


def hex_dump(rng: random.Random, lines: int) -> list[str]:
    out = []
    addr = rng.randrange(0, 0xFFFF00, 16)
    for i in range(lines):
        data = [rng.randrange(256) for _ in range(16)]
        hexes = " ".join(f"{b:02x}" for b in data)
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in data)
        out.append(f"0x{addr + 16 * i:08x}  {hexes}  |{text}|")
    return out


def scan_report(rng: random.Random, ip: str) -> list[str]:
    ports = sorted(rng.sample(SERVICES, rng.randint(4, 7)))
    out = [f"Nmap scan report for {ip}", "PORT       STATE  SERVICE      VERSION"]
    for port, name, version in ports:
        out.append(f"{str(port) + '/tcp':<10} open   {name:<12} {version}")
    out.append(f"Nmap done: 1 IP address (1 host up) scanned in {rng.uniform(1, 9):.2f} seconds")
    return out


def log_line(rng: random.Random, clock: str) -> tuple[str, str]:
    level, msg = rng.choice(LOG_MESSAGES)
    msg = msg.format(ip=fake_ip(rng), hex=fake_hex(rng), n=rng.randint(1, 99))
    return level, f"{clock} [{level}] {msg}"


def trace_route(rng: random.Random, hops: int = 6) -> list[tuple[str, str, float, float, str, int]]:
    """Random hops around the world: (city, country, lat, lon, ip, ms)."""
    picks = rng.sample(CITIES, hops)
    ms = 0
    out = []
    for city, cc, lat, lon in picks:
        ms += rng.randint(8, 90)
        out.append((city, cc, lat, lon, fake_ip(rng), ms))
    return out


def processes(rng: random.Random, n: int) -> list[tuple[int, str, float, float, str]]:
    """Fake top rows: (pid, user, cpu %, mem %, command), busiest first."""
    rows = []
    for name in rng.sample(PROCESSES, min(n, len(PROCESSES))):
        user = rng.choice(["root", "root", "neo", "larp"])
        rows.append((rng.randint(300, 67000), user, rng.uniform(0, 400), rng.uniform(0, 30), name))
    return sorted(rows, key=lambda r: -r[2])


def boss_lines(rng: random.Random):
    """Endless, convincing, boring build output. Yields lines."""
    while True:
        yield "$ pip install -r requirements.txt"
        for name, ver, size in rng.sample(BOSS_PACKAGES, rng.randint(5, 9)):
            yield f"Collecting {name}=={ver}"
            yield f"  Downloading {name.replace('-', '_')}-{ver}-py3-none-any.whl ({size})"
            yield f"     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ {size} {rng.uniform(2, 30):.1f} MB/s eta 0:00:00"
        yield "Installing collected packages: ..."
        yield "Successfully installed all packages"
        yield "$ cmake --build build -j8"
        srcs = rng.sample(BOSS_SOURCES, rng.randint(6, len(BOSS_SOURCES)))
        for i, src in enumerate(srcs):
            pct = int(100 * (i + 1) / (len(srcs) + 1))
            yield f"[{pct:3d}%] Building CXX object src/CMakeFiles/core.dir/{src}.cpp.o"
        yield "[100%] Linking CXX executable app"
        yield "[100%] Built target app"
        yield "$ python -m pytest -q"
        dots = rng.randint(80, 200)
        for _ in range(dots // 60):
            yield "." * 60
        yield f"{dots} passed in {rng.uniform(3, 40):.2f}s"
