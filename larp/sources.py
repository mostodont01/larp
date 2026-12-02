"""Find real source code to 'type' in hacker-typer mode."""

import os
import random
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "build", "dist", "__pycache__",
             ".cache", "site-packages", ".pytest_cache", "third_party", "vendor", ".tox",
             "target", ".mypy_cache", "_deps"}
EXTS = {".py", ".c", ".cpp", ".h", ".hpp", ".qml", ".rs", ".js", ".go", ".sh"}
MAX_FILE = 200_000


def collect(roots: list[Path], rng: random.Random, limit: int = 40, scan_cap: int = 5000) -> list[Path]:
    """Up to `limit` random source files under the roots (skipping venvs, builds...)."""
    found: list[Path] = []
    for root in roots:
        if root.is_file():
            found.append(root)
            continue
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
            for f in files:
                p = Path(d) / f
                if p.suffix in EXTS:
                    try:
                        if 0 < p.stat().st_size <= MAX_FILE:
                            found.append(p)
                    except OSError:
                        pass
            if len(found) >= scan_cap:
                break
    rng.shuffle(found)
    return found[:limit]


def build_text(files: list[Path], base: Path | None = None) -> str:
    parts = []
    for p in files:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        try:
            name = p.relative_to(base) if base else p
        except ValueError:
            name = p
        parts.append(f"// ---- {name} ----\n{text.expandtabs(4)}\n")
    return "".join(parts)


def default_roots() -> list[Path]:
    projects = Path.home() / "Projects"
    if projects.is_dir():
        return [projects]
    return [Path(__file__).resolve().parent]
