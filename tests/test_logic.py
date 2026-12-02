import random
from pathlib import Path

from larp import cockpit, fake, font, globe, sources


def test_font_renders_five_rows():
    rows = font.render("ACCESS", "#")
    assert len(rows) == font.HEIGHT
    assert len({len(r) for r in rows}) == 1


def test_font_breaks_words_when_too_wide():
    rows = font.render_fit("ACCESS GRANTED", 50)
    assert len(rows) == 2 * font.HEIGHT + 1
    assert max(len(r) for r in rows) <= 50
    assert font.render_fit("ACCESS GRANTED", 10) == ["ACCESS GRANTED"]


def test_land_and_sea():
    assert globe.is_land(50.1, 14.4)  # Prague
    assert globe.is_land(-25, 135)  # Australia
    assert not globe.is_land(0, -140)  # Pacific
    assert not globe.is_land(30, -40)  # Atlantic


def test_projection_front_and_back():
    rx, ry = 20, 10
    front = globe.project(0, 14, 14, rx, ry)
    assert front is not None and abs(front[1]) <= 1
    assert globe.project(0, 14 + 180, 14, rx, ry) is None


def test_globe_fits_its_radius():
    rx, ry = globe.size_for(24, 40)
    cells = globe.render(rx, ry, 0)
    assert cells
    assert all(abs(dy) <= ry and abs(dx) <= rx for dy, dx, _, _ in cells)
    assert any(land for *_, land in cells) and not all(land for *_, land in cells)


def test_fake_data_is_seeded():
    a, b = random.Random(6), random.Random(6)
    assert fake.scan_report(a, "1.2.3.4") == fake.scan_report(b, "1.2.3.4")
    report = fake.scan_report(random.Random(1), "1.2.3.4")
    assert report[0].endswith("1.2.3.4") and "open" in report[2]
    hops = fake.trace_route(random.Random(1), 6)
    assert len(hops) == 6 and [h[5] for h in hops] == sorted(h[5] for h in hops)
    dump = fake.hex_dump(random.Random(1), 3)
    assert len(dump) == 3 and all(line.startswith("0x") for line in dump)


def test_boss_screen_looks_boring():
    gen = fake.boss_lines(random.Random(1))
    first = [next(gen) for _ in range(200)]
    assert first[0] == "$ pip install -r requirements.txt"
    assert any(line.startswith("Collecting ") for line in first)
    assert any("Built target" in line for line in first)


def test_sources_skip_junk(tmp_path):
    (tmp_path / "a.py").write_text("print('hi')\n")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "b.py").write_text("junk\n")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "c.js").write_text("junk\n")
    (tmp_path / "notes.txt").write_text("not code\n")
    files = sources.collect([tmp_path], random.Random(1))
    assert files == [tmp_path / "a.py"]
    text = sources.build_text(files, tmp_path)
    assert "// ---- a.py ----" in text and "print('hi')" in text


def test_cockpit_layout():
    cmds = cockpit.pane_commands("larp")
    assert len(cmds) == 4 and cmds[3] == "larp top"
    script = cockpit.tmux_script("s", cmds)
    assert script[0][3:5] == ["new-session", "-d"]
    assert sum(1 for c in script if "split-window" in c) == 3
