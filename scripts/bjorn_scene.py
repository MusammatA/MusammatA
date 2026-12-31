"""Pixel art for the profile cards: Bjorn, his longship and the green mountains of Ireland."""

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
    "l": "#dde4ea", "M": "#8c3834", "o": "#8c3334", "O": "#b64843", "R": "#f9b368", "s": "#e3af8c",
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

AXE = """
..www....
.wXXXww..
wXXXXXa..
wXXXXaa..
.wXXaa...
..waa....
...aa....
....aa...
.....aa..
......aa.
""".strip("\n").split("\n")
AXE_COLORS = {"w": "#f2f6f8", "X": "#afb8c2", "a": "#b0763c"}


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


def axe_icon(x: int, y: int, size: int = 2) -> str:
    """A small axe, used as a list bullet."""

    paths = []
    for key, color in AXE_COLORS.items():
        cells = "".join(
            f"M{x + dx * size} {y + dy * size}h{size}v{size}h-{size}z"
            for dy, row in enumerate(AXE)
            for dx, char in enumerate(row)
            if char == key
        )
        paths.append(f'<path fill="{color}" d="{cells}"/>')
    return "".join(paths)


# One mountain range: grass tip, sunlit grass, slope, shaded slope, deep shade
FAR_RANGE = ("#2f7a5c", "#246650", "#1d5745", "#194c3e", "#164238")
MID_RANGE = ("#5cc276", "#3c9c5c", "#2f844f", "#266f45", "#1f5d3c")
NEAR_RANGE = ("#8ee07a", "#58b85c", "#439f50", "#358746", "#2a713d")


def draw_range(pixels: Pixels, base: int, peaks: list[tuple[int, int, int]], colors: tuple[str, ...], seed: int) -> None:
    """Draw grassy mountains. Each peak is (centre, height, half-width of its flat top); a wide top makes a plateau."""

    rnd = random.Random(seed)
    ridge = []
    for x in range(WIDTH):
        level = 0.0
        for center, peak, flat in peaks:
            run = max(0, abs(x - center) - flat)
            level = max(level, peak - run * 0.8 - (1.5 * sin(run / 3) if run else 0))
        ridge.append(max(0, round(level)))
    for x, level in enumerate(ridge):
        slope = ridge[min(x + 2, WIDTH - 1)] - ridge[max(x - 2, 0)]
        for depth in range(level):
            y = base - level + depth
            if depth == 0:
                color = colors[0]
            elif depth < 3 + (x * 7 % 3):
                color = colors[1]
            else:
                # terraces of grass, darker on the side facing away from the light
                shade = 2 + (slope < 0) + ((depth + x // 9) % 9 > 6)
                color = colors[min(shade, 4)]
            pixels[x, y] = color
        for _ in range(level // 9):  # tufts
            y = base - level + rnd.randrange(3, max(4, level))
            if y < base:
                pixels[x, y] = colors[1]


SHEEP = """
...www..
bbwwwww.
bbwwwwww
..wwwwww
..b...b.
""".strip("\n").split("\n")


def draw_sheep(pixels: Pixels, x: int, ground: int) -> None:
    stamp(pixels, SHEEP, x, ground - len(SHEEP), {"w": "#f2f0e6", "b": "#26302e"})


def draw_land() -> Pixels:
    pixels: Pixels = {}
    draw_range(pixels, SEA_Y, [(20, 11, 14), (66, 8, 10), (112, 30, 3), (150, 42, 12), (200, 52, 6)], FAR_RANGE, 3)
    draw_range(pixels, SEA_Y, [(122, 18, 7), (166, 26, 15), (212, 38, 12)], MID_RANGE, 8)
    draw_range(pixels, SEA_Y, [(44, 4, 14), (134, 8, 12), (190, 14, 22)], NEAR_RANGE, 21)
    draw_sheep(pixels, 160, SEA_Y - 26)
    draw_sheep(pixels, 206, SEA_Y - 38)
    return pixels


OAR_LOCKS = [(x, 17) for x in range(17, 73, 9)]


def draw_oar(x: int, y: int) -> Pixels:
    """A wooden oar reaching from its oarlock back and down into the water."""

    pixels: Pixels = {}
    for step in range(17):
        px, py = x + round(step * 0.55), y + step
        if step < 11:
            pixels[px, py], pixels[px + 1, py] = "#e0b070", "#a8742c"
        else:
            for dx in range(-1, 3):
                pixels[px + dx, py] = "#c98f4b" if dx < 1 else "#a8742c"
    outline(pixels, "#2a1a0e")
    return pixels


def draw_ship() -> Pixels:
    """The longship in its own coordinates: gunwale around y=14, prow on the left."""

    length = 86
    middle = length / 2
    pixels: Pixels = {}
    # sail: plain cream and red stripes
    for y in range(-38, -9):
        bulge = round(2 * sin((y + 38) / 28 * 3.14))
        for x in range(13 - bulge, 47 - bulge):
            stripe = (x + bulge - 13) // 5 % 2
            pixels[x, y] = "#f3ead2" if stripe else "#b64843"
            if y in (-38, -10):
                pixels[x, y] = "#cfc0a2"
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
    for x, y in OAR_LOCKS:
        hull[x, y] = hull[x + 1, y] = "#2a1a0e"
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
        "@keyframes row{0%,100%{transform:rotate(-13deg)}50%{transform:rotate(15deg)}}"
        ".ship{animation:bob 4s ease-in-out infinite;transform-origin:172px 90px}"
        ".oar{animation:row 2.4s ease-in-out infinite}"
        ".star{animation:twinkle 3s ease-in-out infinite}"
        "@media (prefers-reduced-motion:reduce){.w1,.w2,.w3,.ship,.oar,.star{animation:none}}"
        "</style>"
    )


def frame_open(width: int, height: int, glow: str) -> list[str]:
    """Sky, glow and clipping shared by every card."""

    return [
        "  <defs>",
        '    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07202a"/><stop offset="1" stop-color="#1d6455"/></linearGradient>',
        f'    <radialGradient id="glow" {glow}><stop offset="0" stop-color="#f0a552" stop-opacity=".7"/><stop offset="1" stop-color="#f0a552" stop-opacity="0"/></radialGradient>',
        f'    <clipPath id="card"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="28"/></clipPath>',
        "  </defs>",
        f"  {scene_styles()}",
        '  <g clip-path="url(#card)" shape-rendering="crispEdges">',
        f'    <rect width="{width}" height="{height}" fill="url(#sky)"/>',
        f'    <rect width="{width}" height="{height}" fill="url(#glow)"/>',
    ]


def frame_close(width: int, height: int) -> list[str]:
    return [
        "  </g>",
        f'  <rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="27" fill="none" stroke="#8a5a30" stroke-width="4"/>',
    ]


def stars(count: int, left: int, bottom: int, seed: int) -> list[str]:
    rnd = random.Random(seed)
    return [
        f'    <rect class="star" style="animation-delay:-{index % 6 * 0.5}s" x="{rnd.randrange(left, WIDTH - 4) * PIXEL}" '
        f'y="{rnd.randrange(3, bottom) * PIXEL}" width="3" height="3" fill="#e9f5dc"/>'
        for index in range(count)
    ]


def group(name: str, pixels: Pixels, style: str = "") -> list[str]:
    return [f'    <g class="{name}"{style}>', *to_svg(pixels, "      "), "    </g>"]


def render_backdrop(height: int, seed: int) -> list[str]:
    """A quieter scene for the stat cards: mountains along the bottom, then a strip of sea. Height must divide by PIXEL."""

    rows = height // PIXEL
    sea = rows - 9
    rnd = random.Random(seed)
    land: Pixels = {}
    far = [(x + rnd.randrange(-6, 7), rnd.randrange(16, 25), rnd.choice((2, 4, 10))) for x in range(10, WIDTH + 20, 42)]
    near = [(x + rnd.randrange(-8, 9), rnd.randrange(6, 13), rnd.choice((6, 14, 18))) for x in range(0, WIDTH + 20, 52)]
    draw_range(land, sea, far, FAR_RANGE, seed)
    draw_range(land, sea, near, MID_RANGE, seed + 1)
    x, peak, _ = near[2]
    draw_sheep(land, x, sea - peak)
    return [
        *frame_open(WIDTH * PIXEL, height, 'cx=".5" cy="1" r=".5"'),
        *stars(16, 90, 16, seed),
        *to_svg(land),
        *group("w1", draw_wave(sea, rows, 24, seed, "#57b7a5", "#1d6b6c")),
        *group("w2", draw_wave(sea + 5, rows, 20, seed + 6, "#8fdcc8", "#175a60")),
        *frame_close(WIDTH * PIXEL, height),
    ]


def render_scene() -> list[str]:
    """SVG lines for the bug card's full background; draw text on top of them."""

    width, height = WIDTH * PIXEL, HEIGHT * PIXEL
    place = f' transform="translate({SHIP_X * PIXEL} {SHIP_Y * PIXEL})"'
    lines = [
        *frame_open(width, height, 'cx=".56" cy=".78" r=".34"'),
        *stars(26, 104, 26, 5),
        *to_svg(draw_land()),
        *group("w1", draw_wave(SEA_Y, HEIGHT, 24, 0, "#57b7a5", "#1d6b6c")),
        f"    <g{place}>",
        *group("ship", draw_ship()),
        "    </g>",
        *group("w2", draw_wave(SEA_Y + 7, HEIGHT, 20, 6, "#8fdcc8", "#175a60")),
        f'    <g{place}><g class="ship">',
    ]
    for x, y in OAR_LOCKS:
        lines += group("oar", draw_oar(x, y), f' style="transform-origin:{x * PIXEL}px {y * PIXEL}px"')
    return [
        *lines,
        "    </g></g>",
        *group("w3", draw_wave(SEA_Y + 14, HEIGHT, 24, 13, "#57b7a5", "#104650")),
        *frame_close(width, height),
    ]
