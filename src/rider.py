"""One character for both the chat portrait and the seated sailor."""

from functools import lru_cache
from math import sin

from graphics import interp, mix, ramp, window
from timing import PULL, PUSH, SEND, typing

# The bangs, two blue highlights, profile and collar also appear on the deck.
AVATAR = """
......HHHHH.....
.....HHHHHHH....
....HHHHHhHHH...
...HHHHHHHHhHH..
...HHHHHHHHHHH..
...HFHHFHHHHHH..
...HFFFFFFFHHH..
...EHFFEHFFHHF..
...EHFFEHFFHHF..
...FFFFFFSFFH...
....FFHHFFFH....
.....SFFFFS.....
....BBSSSSBB....
...BbbFFFFbbB...
..BBBBBbbBBBBB..
..bbBBBBBBBBbb..
"""
COLORS = {
    "H": "113757",
    "h": "356182",
    "F": "ffe1bc",
    "E": "12324b",
    "S": "f49e67",
    "B": "2273a0",
    "b": "4fbfd6",
}
FACE = AVATAR.strip().splitlines()[:12]
PROFILE = """
......HHHHH.....
.....HHHHHHH....
....HHHHHhHHH...
...HHHHHHHHhHH..
...HHHHHHHHHHH..
...HHHFHHHHHHH..
....FFFFHHHHHH..
....EFFFFHFHHH..
...FEFFFFSFHH...
....FFFFFSHHH...
....HHFFFFHH....
.....SFFFFS.....
""".strip().splitlines()

# Use the same keystrokes as the score, including the first four exchanges.
PRESSES = tuple(t for t, person, _ in typing() if person)


def push(clock):
    return ramp(clock, *PUSH) * (1 - ramp(clock, *PULL))


def typing_pose(clock):
    taps = [0.0, 0.0]
    for i, at in enumerate(PRESSES):
        if abs(clock - at) < 0.1:
            p = ramp(clock, at - 0.055, at) * (1 - ramp(clock, at, at + 0.081))
            taps[i % 2] = max(taps[i % 2], p)
    # Lift the near wrist and press Return firmly with one hand.
    send = ramp(clock, SEND - 0.068, SEND) * (1 - ramp(clock, SEND, SEND + 0.17))
    lift = window(clock, SEND - 0.25, SEND - 0.018, 0.097)
    taps[1] = max(send * 1.18, taps[1]) - 1.38 * lift
    return taps


def step_line(g, x, y, x1, y1, w, col):
    """Short pixel segments with square ends, used for seams and the limbs."""
    count = max(abs(x - x1), abs(y - y1), 1)
    for i in range(count + 1):
        g.box(round(mix(x, x1, i / count)) - w // 2, round(mix(y, y1, i / count)) - w // 2, w, w, col)


@lru_cache(maxsize=96)
def palette(light, night):
    dark = {
        "H": "061d32",
        "h": "193c53",
        "F": "103049",
        "E": "061e32",
        "S": "0b2138",
        "B": "09283e",
        "b": "143c51",
        "N": "061929",
        "P": "061f34",
        "L": "0b2a40",
        "A": "122f46",
        "W": "15334b",
        "J": "0a2537",
        "D": "081c32",
        "O": "0b253a",
        "R": "1b445a",
        "X": "0a1d2a",
    }
    lit = {
        **COLORS,
        "N": "06162b",
        "P": "123557",
        "L": "1f5375",
        "A": "398cbb",
        "W": "d9fafb",
        "J": "144776",
        "D": "102540",
        "O": "28506a",
        "R": "7be1f0",
        "X": "bc5f40",
    }
    if night:
        dark.update({"h": "22526d", "b": "1a526b", "F": "173b51", "W": "25485d", "R": "5aabc3"})
    return {k: interp(v, lit[k], light / 60) for k, v in dark.items()}


def head(g, clock, light, pal, x, y):
    # In profile his nose breaks the silhouette. As the screen lights up he
    # turns three quarters, showing the same face as the earlier avatar.
    turn = 31.47 <= clock <= 34.77
    face = FACE if turn else PROFILE
    blink = any(abs(clock - at) < 0.063 for at in (31.46, 32.18, 34.49))
    x -= 16
    # A two-tone rim from the moon and the small warm stern lamp.
    rim = pal["R"]
    with g.move(x, y):
        for j, row in enumerate(face):
            a, b = 2 * (len(row) - len(row.lstrip("."))), 2 * len(row.rstrip("."))
            g.box(a - 1, j * 2 - 1, b - a + 2, 4, pal["N"])
        for j, row in enumerate(face):
            a, b = 2 * (len(row) - len(row.lstrip("."))), 2 * len(row.rstrip("."))
            if j < 3:
                g.box(a, j * 2 - 1, 2, 2, rim)
            if j == 0:
                g.box(a, -1, b - a, 1, rim)
            if j < 9:
                g.box(b, j * 2, 1, 2, interp(rim, "ffc26a", 0.80 * light))
        for j, row in enumerate(face):
            for i, c in enumerate(row):
                if c == ".":
                    continue
                if blink and (c == "E" or (turn and j in (7, 8) and i in (4, 8))):
                    c = "F"
                g.box(2 * i, 2 * j, 2, 2, pal[c])
        if blink:
            for eye in (6, 14) if turn else (8,):
                g.box(eye, 16, 4 if turn else 3, 1, pal["E"])
                if turn and clock > SEND:
                    g.box(eye + 1, 15, 2, 1, pal["E"])
                    g.box(eye + 1, 16, 2, 1, pal["F"])
        # Soft screen light under the fringe, against the nose and cheek.
        if light > 0:
            g.box(8, 12, 11 if turn else 7, 1, "de9f83", light * 0.91)
            g.box(6 if turn else 8, 18, 2, 2, "fff7d9", light)
            g.box(9, 18, 3, 1, "ffc793", light)
            g.box(16, 18, 2, 2, "ff9a72", light * 0.86)
            g.box(10, 22, 8, 1, "ffa876", light * 0.72)
            g.box(14, 15 if clock < 32.25 else 16, 1, 1, "fffcef", light if turn and not blink else 0)
            if SEND < clock < 34.77:
                g.box(10, 20, 6, 2, pal["F"])
                g.box(10, 19, 1, 1, pal["H"])
                g.box(11, 20, 4, 1, pal["H"])
                g.box(15, 19, 1, 1, pal["H"])
            g.box(18, 4, 3, 1, "79b5d9", light * 0.7)
            g.box(24, 11, 4, 1, "143047", light * 0.6)
            if turn:
                g.box(26, 16, 2, 1, "ffad70", light)
        # Tiny windblown lock.
        if sin(3.6 * clock) > 0.25:
            g.box(26, 6, 3, 2, pal["H"])
            g.box(28, 5, 2, 2, pal["H"])


def sailor(g, clock, night):
    light = ramp(clock, 30.87, 31.76) * (1 - 0.46 * ramp(clock, 34.55, 35.58))
    p = palette(round(60 * light), night > 0.6)
    far, near = typing_pose(clock)
    nudge = window(clock, 34.19, 34.64, 0.20)
    bend = round(ramp(clock, 32.08, 32.55) * 2 * (1 - ramp(clock, 34.27, 34.79)))
    breathe = round(0.56 * sin(3.0 * clock) + nudge) + bend // 2
    # Near and far knees, sitting on a low cockpit bench. Both feet rest on deck.
    for dx, dy, coat in [(-6, -1, "D"), (1, 0, "P")]:
        with g.move(dx, dy):
            g.poly(
                [
                    (156, 120),
                    (186, 117),
                    (192, 123),
                    (191, 129),
                    (165, 129),
                    (164, 140),
                    (155, 140),
                    (155, 132),
                    (154, 126),
                ],
                p["N"],
            )
            g.box(156, 121, 34, 7, p[coat])
            g.box(156, 125, 7, 14, p[coat])
            g.box(156, 121, 20, 2, p["L"])
            g.box(156, 122, 2, 12, p["L"])
            g.box(155, 136, 9, 3, p["b"])
            g.panel(148, 138, 17, 7, p["N"], 1, 2)
            g.panel(149, 139, 15, 5, p["A"], 1, 1)
            g.box(148, 143, 16, 2, p["W"])
            g.box(149, 140, 6, 3, p["W"])
            g.box(156, 139, 1, 3, p["W"])
    # Far sleeve and hand behind the computer.
    h = round(2 * far)
    step_line(g, 178, 104, 167, 113, 8, p["J"])
    step_line(g, 167, 113, 153, 111 + h, 5, p["b"])
    g.panel(148, 109 + h, 10, 5, interp(p["F"], "e99d68", light * 0.77), 1, 1)
    g.box(148, 109 + h, 7, 2, interp(p["F"], "ffcf99", light), 0.92)
    g.box(149, 113 + h, 3, 1, p["S"])
    # Torso, hem, hood and the double stripe of the avatar's blue collar.
    with g.move(-bend, 0):
        g.poly(
            [
                (178, 95),
                (188, 95),
                (195, 100),
                (197, 107),
                (198, 123),
                (192, 125),
                (170, 124),
                (171, 111),
                (173, 101),
            ],
            p["N"],
        )
        g.box(178, 93, 10, 9, p["S"])
        g.box(175, 100, 17, 22, p["B"])
        g.box(173, 104, 22, 17, p["B"])
        g.box(191, 107, 5, 16, p["J"])
        g.box(190, 116, 4, 5, p["P"])
        g.box(173, 121, 23, 2, p["J"])
        g.box(191, 106, 5, 8, p["J"])
        g.box(194, 107, 2, 6, p["B"])
        g.box(192, 114, 4, 4, p["P"])
        g.box(190, 116, 4, 2, p["P"])
        g.box(193, 107, 1, 5, p["A"])
        g.box(195, 107, 1, 9, "ffba62", light * 0.75)
        g.panel(181, 99, 17, 10, p["J"], 2, 2)
        g.panel(182, 98, 16, 8, p["B"], 2, 1)
        g.box(188, 99, 9, 3, p["b"])
        g.box(184, 99, 7, 4, p["b"])
        g.box(174, 99, 5, 4, p["b"])
        g.box(175, 102, 11, 3, p["b"])
        g.box(178, 100, 6, 3, p["W"])
        g.box(176, 105, 2, 7, p["W"])
        g.box(179, 106, 1, 4, p["b"])
    head(g, clock, light, p, 183 - bend, 74 + breathe)
    # The folding screen, keyboard and tilted lid are separate silhouettes.
    outline = "041728"
    metal = interp("123953", "326481", light)
    edge = interp("38677d", "84e5f6", max(light, night * 0.54))
    g.box(136, 116, 37, 4, outline)
    g.box(137, 116, 35, 2, metal)
    g.box(139, 116, 32, 1, edge)
    for i in range(6):
        g.box(151 + 3 * i, 115, 2, 1, outline)
    g.box(165, 118, 3, 1, "96fff7", max(0.45, light))
    # Hands alternate on each of the original key sounds.
    h = round(near * 2)
    lift = round(near)
    step_line(g, 186 - bend, 107, 181, 115 + lift, 9, p["N"])
    step_line(g, 185 - bend, 107, 180, 114 + lift, 7, p["A"])
    step_line(g, 184 - bend, 106, 180, 111 + lift, 3, p["b"])
    step_line(g, 180, 115 + lift, 168, 112 + h, 7, p["J"])
    step_line(g, 181, 114 + lift, 168, 111 + h, 5, p["B"])
    step_line(g, 180, 113 + lift, 169, 110 + h, 2, p["b"])
    g.box(166, 109 + h, 3, 6, p["b"])
    g.panel(158, 109 + h, 9, 5, p["S"], 1, 1)
    g.box(157, 110 + h, 8, 3, p["F"])
    g.box(159, 109 + h, 5, 1, p["F"])
    g.box(158, 110 + h, 5, 1, p["W"])
    g.box(164, 111 + h, 2, 3, p["S"])
    g.box(157, 112 + h, 2, 2, p["F"])
    g.box(161, 112 + h, 2, 2, p["F"])
    # The hinges recede from the viewer. The cool edge is the screen facing him.
    for dy in range(23):
        x = 126 + (dy * 7) // 22
        g.box(x, 94 + dy, 20, 1, outline)
        if 1 <= dy <= 21:
            g.box(x + 1, 94 + dy, 17, 1, metal)
            g.box(x + 2, 94 + dy, 2, 1, "467ea0", light * 0.67)
            g.box(x + 18, 94 + dy, 1, 1, edge)
            g.box(x + 19, 94 + dy, 1, 1, "ceffff", light)
    g.box(127, 94, 18, 1, edge)
    g.box(135, 116, 18, 2, outline)
    # A small lit spiral on the lid, like the one on the sail.
    with g.move(144, 101, (-1, 1)):
        g.img("reverse", 0, 0, 9, 9, a=0.38 + 0.60 * light)
    flash = window(clock, SEND - 0.02, SEND + 0.48, 0.16)
    if flash > 0:
        g.glow(140, 104, 15, "8af8ff", 0.5 * flash)
        g.star(145, 100, 7 * flash, "d8feff", flash)
    if max(night, light) > 0:
        g.glow(157, 106, 24, "57dafa", night * 0.13 + light * 0.11 + flash * 0.25)
        g.glow(153, 100, 14, "75eafb", night * 0.13 + flash * 0.35)
        g.box(155, 115, 12, 1, "e8ffff", flash)
