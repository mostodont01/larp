"""A spinning ASCII Earth. Pure maths, no curses."""

import math

TILT = math.radians(20)  # north pole leans towards the viewer a bit

# Very rough continents as (lat_min, lat_max, lon_min, lon_max) boxes.
LAND = [
    (55, 72, -168, -140),  # Alaska
    (50, 75, -140, -60),  # Canada
    (60, 83, -55, -20),  # Greenland
    (63, 67, -24, -13),  # Iceland
    (30, 50, -125, -67),  # USA
    (25, 31, -100, -80),  # Gulf coast, Florida
    (15, 30, -115, -87),  # Mexico
    (8, 16, -92, -78),  # Central America
    (-5, 12, -80, -50),  # South America
    (-20, -5, -80, -35),
    (-35, -20, -72, -45),
    (-55, -35, -75, -62),
    (36, 44, -10, 3),  # Iberia
    (43, 55, -5, 30),  # Europe
    (55, 71, 5, 30),  # Scandinavia
    (50, 59, -6, 2),  # Britain
    (37, 46, 8, 28),  # Italy, Balkans
    (5, 37, -17, 35),  # North Africa
    (5, 12, 35, 51),  # Horn of Africa
    (-5, 5, 8, 42),  # Central Africa
    (-18, -5, 12, 40),
    (-35, -18, 15, 33),
    (-25, -12, 43, 50),  # Madagascar
    (12, 40, 35, 60),  # Middle East
    (35, 45, 26, 45),  # Turkey, Caucasus
    (45, 75, 30, 180),  # Russia
    (35, 55, 45, 90),  # Central Asia
    (8, 30, 68, 90),  # India
    (20, 50, 90, 122),  # China
    (40, 50, 122, 135),  # Korea, Manchuria
    (5, 22, 95, 110),  # South-East Asia
    (-8, 5, 95, 120),  # Indonesia
    (-10, 0, 130, 150),  # New Guinea
    (31, 45, 130, 145),  # Japan
    (-38, -12, 113, 153),  # Australia
    (-46, -35, 166, 178),  # New Zealand
    (-90, -65, -180, 180),  # Antarctica
]

LAND_SHADES = "%#@"
SEA_SHADES = ".:"


def wrap_lon(lon: float) -> float:
    return (lon + 180) % 360 - 180


def is_land(lat: float, lon: float) -> bool:
    lon = wrap_lon(lon)
    return any(a <= lat <= b and c <= lon <= d for a, b, c, d in LAND)


def project(lat: float, lon: float, lon0: float, rx: int, ry: int):
    """Screen offset (dy, dx) from the globe's centre, or None if on the far side."""
    la, lo = math.radians(lat), math.radians(lon - lon0)
    xw, yw, zw = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
    y = yw * math.cos(TILT) - zw * math.sin(TILT)
    z = yw * math.sin(TILT) + zw * math.cos(TILT)
    if z <= 0:
        return None
    return round(-y * ry), round(xw * rx)


def render(rx: int, ry: int, lon0: float):
    """Cells of the globe: list of (dy, dx, char, is_land)."""
    out = []
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            x, y = dx / rx, -dy / ry
            r2 = x * x + y * y
            if r2 > 1:
                continue
            z = math.sqrt(1 - r2)
            yw = y * math.cos(TILT) + z * math.sin(TILT)
            zw = -y * math.sin(TILT) + z * math.cos(TILT)
            lat = math.degrees(math.asin(max(-1.0, min(1.0, yw))))
            lon = math.degrees(math.atan2(x, zw)) + lon0
            light = 0.35 + 0.65 * z  # brighter in the middle
            if is_land(lat, lon):
                ch = LAND_SHADES[min(len(LAND_SHADES) - 1, int(light * len(LAND_SHADES)))]
                out.append((dy, dx, ch, True))
            else:
                out.append((dy, dx, SEA_SHADES[int(light > 0.8)], False))
    return out


def size_for(h: int, w: int) -> tuple[int, int]:
    """Globe radii (rx, ry) for an area of h rows by w columns. Chars are ~2:1."""
    ry = max(2, min((h - 1) // 2, (w - 1) // 4))
    return 2 * ry, ry
