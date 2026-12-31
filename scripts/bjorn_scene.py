"""Pixel art for the bug-fix card: Bjorn on his longship off the cliffs of Ireland."""

from __future__ import annotations

from math import sin
import random

PIXEL = 4
WIDTH, HEIGHT = 215, 100  # in art pixels
SEA_Y = 79
SHIP_X, SHIP_Y = 122, 62

Pixels = dict[tuple[int, int], str]

BJORN_COLORS = {
    "A": "#9e6f3b", "b": "#b86524", "B": "#e68d3d", "C": "#f2a89d", "e": "#fffeff", "E": "#2d2b35",
    "f": "#dddee2", "F": "#fbfaf9", "g": "#be9834", "G": "#f0cd59", "h": "#7b8490", "H": "#afb8c2",
    "l": "#dde4ea", "M": "#8c3834", "o": "#1f6b42", "O": "#2f9a5f", "R": "#f9b368", "s": "#e3af8c",
    "S": "#f8d1af", "w": "#cfc0a2", "W": "#f4ecd6", "x": "#a6afba", "X": "#d7dde4",
}
BJORN = """
......w..................w......
......Ww................wW......
.......Ww...hhhhhhhh...wW.......
.......WWwhHHHHHHHHHHhwWW.......
........WWhHHlHHHHlHHhWW........
.........hHHHHHHHHHHHHh.........
.........hGhhGhhhhGhhGh...XX....
..........SSSSSSSSSSSS....XXXx..
..........SEESSSSSSEES...AXXXx..
..........SEeSSSSSSeES...AXXx...
..........CSSSSssSSSSC...AXx....
.........bBSSSSSSSSSSBb..A......
.........bBBBRRRRRRBBBb..A......
.........bBBBBBMMBBBBBb..A......
.........bBBBBBBBBBBBBb..A......
........FfbBBBBBBBBBBbfF.A......
.......FFFfbBBBBBBBBbfFFFA......
.......OOOOFbBBBBBBbFOOOOA......
......FOOOOOobbBBbboOOOOOA......
......FFOOOOOOobboOOOOOOFA......
......SS.OOOOOOGGOOOOOO.SA......
.........OOOOOOooOOOOOO.........
.........OOOOOOooOOOOOO.........
.........OOOOOOooOOOOOO.........
""".strip("\n").split("\n")

DRAGON_COLORS = {"g": "#a8742c", "G": "#e0a63f", "y": "#fff3c4", "r": "#c2402f", "w": "#fff8e6"}
DRAGON = """
......g..g....
....gGGgGGg...
..gGGGGGGGGg..
.GGGGyyGGGGGg.
GGGGGGyGGGGGg.
GwGwGGGGGGGGg.
rrrrrGGGGGGGg.
.GGGGGGGGGGGg.
......gGGGGGg.
.......GGGGGg.
""".strip("\n").split("\n")

SHAMROCK = """
...aa.aa...
...aaaaa...
...aaaaa...
.aa.aaa.aa.
aaaa.a.aaaa
.aaaaaaaaa.
aaaa.a.aaaa
.aa..s..aa.
.....s.....
....ss.....
""".strip("\n").split("\n")


def stamp(pixels: Pixels, rows: list[str], x: int, y: int, colors: dict[str, str]) -> None:
    for dy, row in enumerate(rows):
        for dx, char in enumerate(row):
            if char in colors:
                pixels[x + dx, y + dy] = colors[char]


def outline(pixels: Pixels, color: str) -> None:
    edge = {
        (x + dx, y + dy)
        for x, y in pixels
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        if (x + dx, y + dy) not in pixels
    }
    pixels.update(dict.fromkeys(edge, color))


def to_svg(pixels: Pixels, indent: str = "    ") -> list[str]:
    """Turn pixels into one path per colour, merging horizontal runs to keep the file small."""

    runs: dict[str, list[str]] = {}
    seen: set[tuple[int, int]] = set()
    for x, y in sorted(pixels, key=lambda point: (point[1], point[0])):
        if (x, y) in seen:
            continue
        color, length = pixels[x, y], 1
        while pixels.get((x + length, y)) == color:
            seen.add((x + length, y))
            length += 1
        width = length * PIXEL
        runs.setdefault(color, []).append(f"M{x * PIXEL} {y * PIXEL}h{width}v{PIXEL}h-{width}z")
    return [f'{indent}<path fill="{color}" d="{"".join(parts)}"/>' for color, parts in runs.items()]


def shamrock_icon(x: int, y: int, size: int = 2) -> str:
    cells = [
        f"M{x + dx * size} {y + dy * size}h{size}v{size}h-{size}z"
        for dy, row in enumerate(SHAMROCK)
        for dx, char in enumerate(row)
        if char != "."
    ]
    return f'<path fill="#4fd08a" d="{"".join(cells)}"/>'


def draw_land() -> Pixels:
    rnd = random.Random(17)
    pixels: Pixels = {}
    # soft hills along the horizon
    for x in range(WIDTH):
        top = round(SEA_Y - 4 - 2.5 * sin(x / 17) - 1.5 * sin(x / 7 + 1))
        for y in range(top, SEA_Y):
            pixels[x, y] = "#1c5a45" if y == top else "#13443a"
    # sheer cliffs stepping up to the right edge, one headland behind the other
    for start, height, grass, grass_dark, rock in (
        (128, 26, "#2c8a58", "#1f6b47", ("#244a45", "#1d3e3c", "#2c5650")),
        (168, 41, "#3fb56e", "#2a8a55", ("#35615a", "#2a504c", "#426f66")),
    ):
        level = 0
        for x in range(start, WIDTH):
            level = min(height, level + (6 if x < start + 4 else rnd.choice((0, 0, 0, 1))) + (height // 2 if x == start else 0))
            top = SEA_Y - level
            for y in range(top, SEA_Y):
                depth = y - top
                if depth < 2:
                    pixels[x, y] = grass
                elif depth < 4 + (x * 7 % 3):
                    pixels[x, y] = grass_dark
                else:
                    pixels[x, y] = rock[1] if (y // 3) % 3 == 0 else rock[2] if (x * 5 + y // 4) % 11 == 0 else rock[0]
    # round tower
    ground = min(y for x, y in pixels if x == 207)
    for y in range(ground - 19, ground + 1):
        for x in range(204, 211):
            pixels[x, y] = "#6f8580" if x < 206 else "#4f6661" if x > 208 else "#5f7671"
    for row in range(6):
        for x in range(207 - row // 2 - 1, 208 + row // 2 + 1):
            pixels[x, ground - 25 + row] = "#3d524e"
    for y in (ground - 15, ground - 14, ground - 8, ground - 7):
        pixels[207, y] = "#ffd36b"
    # sheep
    for x in (148, 156, 191):
        y = min(py for px, py in pixels if px == x) - 3
        for dx in range(5):
            pixels[x + dx, y] = pixels[x + dx, y + 1] = "#f2f0e6"
        pixels[x - 1, y] = pixels[x + 1, y + 2] = pixels[x + 4, y + 2] = "#26302e"
    return pixels


def draw_ship() -> Pixels:
    """The longship in its own coordinates: gunwale around y=14, prow on the left."""

    length = 86
    middle = length / 2
    pixels: Pixels = {}
    # sail: cream and green stripes with a shamrock
    for y in range(-38, -9):
        bulge = round(2 * sin((y + 38) / 28 * 3.14))
        for x in range(13 - bulge, 47 - bulge):
            stripe = (x + bulge - 13) // 5 % 2
            pixels[x, y] = "#f3ead2" if stripe else "#2f9a5f"
            if y in (-38, -10):
                pixels[x, y] = "#cfc0a2"
    for x in range(15, 46):
        for y in range(-37, -10):
            if ((x - 29.5) / 14) ** 2 + ((y + 24) / 13) ** 2 <= 1:
                pixels[x, y] = "#f3ead2"
    for dy in range(20):
        for dx in range(22):
            if SHAMROCK[dy // 2][dx // 2] != ".":
                pixels[19 + dx, -34 + dy] = "#1f7d4a"
    for x in range(10, 50):
        pixels[x, -39] = "#6b4526"
    for y in [*range(-44, -38), *range(-9, 16)]:
        pixels[30, y] = pixels[31, y] = "#6b4526"
    for x in range(32, 40):
        for y in range(-44, -40):
            if x - 32 < 8 - abs(y + 42) * 2:
                pixels[x, y] = "#f08a35"
    figure: Pixels = {}
    stamp(figure, BJORN, 47, -9, BJORN_COLORS)
    outline(figure, "#1d2126")
    pixels.update(figure)
    # hull
    hull: Pixels = {}
    planks = ("#8a5a30", "#6f4524")
    for x in range(length):
        u = abs((x + 0.5 - middle) / middle)
        top, bottom = round(14 - 15 * u**4), round(28 - 17 * u**3)
        for y in range(top, bottom):
            hull[x, y] = "#c08a4a" if y == top else planks[(y - top) // 3 % 2]
    for y in range(-10, 1):  # neck and stern post
        for x in range(4):
            hull[x + (y + 10) // 6, y] = "#a8742c" if x == 3 else "#8a5a30"
        for x in range(3):
            hull[length - 3 + x - (y + 10) // 6, y] = "#8a5a30"
    for x, y in ((82, -11), (83, -11), (84, -11), (81, -12), (82, -12), (81, -13), (82, -14), (83, -14), (84, -13)):
        hull[x, y] = "#e0a63f"
    stamp(hull, DRAGON, -9, -19, DRAGON_COLORS)
    for index, center in enumerate(range(14, 76, 9)):  # shields
        color, dark = (("#2f9a5f", "#1f6b42"), ("#f3ead2", "#cfc0a2"), ("#f08a35", "#b8601c"))[index % 3]
        middle_y = round(14 - 15 * abs((center + 0.5 - middle) / middle) ** 4) + 4
        for y in range(-4, 5):
            for x in range(-4, 5):
                distance = x * x + y * y
                if distance <= 17:
                    hull[center + x, middle_y + y] = "#f0cd59" if distance <= 1 else dark if distance > 10 else color
    outline(hull, "#1d1a18")
    pixels.update(hull)
    return pixels


def draw_wave(top: int, bottom: int, period: int, phase: int, crest: str, body: str) -> Pixels:
    """A wave band wide enough to slide sideways by one period and loop without a seam."""

    pixels: Pixels = {}
    for x in range(-period, WIDTH + period):
        t = (x + phase) % period / period
        rise = round(1.5 * sin(t * 6.2832))
        for y in range(top + rise, bottom):
            pixels[x, y] = crest if y == top + rise and rise <= 0 else body
    return pixels


def scene_styles() -> str:
    return (
        "<style>"
        "@keyframes swell{to{transform:translateX(-80px)}}"
        "@keyframes drift{to{transform:translateX(96px)}}"
        "@keyframes bob{0%,100%{transform:translateY(0) rotate(-.8deg)}50%{transform:translateY(5px) rotate(.8deg)}}"
        "@keyframes twinkle{50%{opacity:.25}}"
        ".w1{animation:drift 9s linear infinite}.w2{animation:swell 6s linear infinite}.w3{animation:drift 5s linear infinite}"
        ".ship{animation:bob 4s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 90%}"
        ".star{animation:twinkle 3s ease-in-out infinite}"
        "@media (prefers-reduced-motion:reduce){.w1,.w2,.w3,.ship,.star{animation:none}}"
        "</style>"
    )


def render_scene() -> list[str]:
    """SVG lines for the full background; draw text on top of them."""

    width, height = WIDTH * PIXEL, HEIGHT * PIXEL
    rnd = random.Random(5)
    lines = [
        "  <defs>",
        '    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06161c"/><stop offset=".8" stop-color="#14473f"/></linearGradient>',
        '    <radialGradient id="glow" cx=".68" cy=".78" r=".42"><stop offset="0" stop-color="#f0a552" stop-opacity=".75"/><stop offset="1" stop-color="#f0a552" stop-opacity="0"/></radialGradient>',
        f'    <clipPath id="card"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="28"/></clipPath>',
        "  </defs>",
        f"  {scene_styles()}",
        '  <g clip-path="url(#card)" shape-rendering="crispEdges">',
        f'    <rect width="{width}" height="{height}" fill="url(#sky)"/>',
        f'    <rect width="{width}" height="{height}" fill="url(#glow)"/>',
    ]
    for index in range(26):
        x, y = rnd.randrange(104, WIDTH - 4) * PIXEL, rnd.randrange(3, 32) * PIXEL
        lines.append(
            f'    <rect class="star" style="animation-delay:-{index % 6 * 0.5}s" x="{x}" y="{y}" width="3" height="3" fill="#e9f5dc"/>'
        )
    lines += to_svg(draw_land())
    for name, wave in (("w1", draw_wave(SEA_Y, HEIGHT, 24, 0, "#57b7a5", "#1d6b6c")),):
        lines += [f'    <g class="{name}">', *to_svg(wave, "      "), "    </g>"]
    lines += [f'    <g transform="translate({SHIP_X * PIXEL} {SHIP_Y * PIXEL})"><g class="ship">', *to_svg(draw_ship(), "      "), "    </g></g>"]
    for name, wave in (
        ("w2", draw_wave(SEA_Y + 7, HEIGHT, 20, 6, "#8fdcc8", "#175a60")),
        ("w3", draw_wave(SEA_Y + 14, HEIGHT, 24, 13, "#57b7a5", "#104650")),
    ):
        lines += [f'    <g class="{name}">', *to_svg(wave, "      "), "    </g>"]
    lines.append("  </g>")
    lines.append(
        f'  <rect x="1.5" y="1.5" width="{width - 3}" height="{height - 3}" rx="28" fill="none" stroke="#2f9a5f" stroke-width="3"/>'
    )
    return lines
