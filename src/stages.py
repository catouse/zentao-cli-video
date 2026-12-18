"""Scenic layers for the lakeside town under construction, in 2172 × 400 world units."""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

import skia as sk

from graphics import (
    AQUA,
    WHITE,
    Canvas,
    clamp,
    image,
    mix,
    out,
    path,
    ramp,
    window,
)


def stamp(g, points, dx, dy, scale=1, flip=False):
    # Paint one group of shrubs from the same panorama in a new position.
    left = min(x for x, y in points)
    top = min(y for x, y in points)
    right = max(x for x, y in points)
    with g.move(
        dx + (right - left) * scale * flip, dy, (-scale if flip else scale, scale), anchor=(left, top)
    ):
        g.c.clipPath(path(points))
        g.img("lake", 0, 0)


BUSH = [
    (370, 207),
    (372, 198),
    (377, 196),
    (376, 190),
    (381, 182),
    (389, 181),
    (394, 182),
    (396, 178),
    (408, 180),
    (412, 187),
    (417, 188),
    (420, 194),
    (422, 198),
    (420, 204),
    (414, 211),
    (405, 213),
    (399, 218),
    (391, 216),
    (387, 212),
    (378, 212),
]
HEDGE = [
    (548, 334),
    (551, 327),
    (556, 327),
    (561, 319),
    (569, 319),
    (577, 315),
    (582, 317),
    (589, 311),
    (595, 312),
    (601, 321),
    (614, 322),
    (617, 328),
    (628, 330),
    (632, 334),
    (618, 338),
    (557, 337),
]


def west_clearing(g):
    # Empty lawn above the pier, retaining the paths, tree and front rail.
    with g.move():
        g.c.clipPath(
            path(
                [
                    (388, 284),
                    (416, 276),
                    (460, 267),
                    (569, 269),
                    (584, 269),
                    (583, 281),
                    (569, 290),
                    (567, 318),
                    (560, 322),
                    (553, 322),
                    (541, 329),
                    (485, 329),
                    (478, 323),
                    (467, 320),
                    (462, 324),
                    (426, 315),
                    (410, 310),
                    (409, 297),
                    (391, 297),
                ]
            )
        )
        g.img("lake", 380, 252, 230, 86, src=(581, 252, 66, 60))
        g.poly(
            [
                (383, 285),
                (410, 275),
                (481, 268),
                (546, 272),
                (565, 282),
                (574, 308),
                (549, 329),
                (421, 318),
            ],
            "104f62",
        )
        g.img("lake", 401, 285, 181, 47, src=(279, 253, 84, 21), smooth=True)
        g.img("lake", 402, 308, 177, 21, src=(278, 253, 81, 12), smooth=True, a=0.39)
        g.poly(
            [
                (416, 283),
                (510, 281),
                (539, 300),
                (570, 307),
                (570, 329),
                (481, 329),
                (458, 320),
                (420, 319),
            ],
            "43a48e",
            0.55,
        )
        g.poly([(399, 282), (440, 282), (488, 302), (457, 332), (403, 307)], "034765", 0.55)
        r = Random(617)
        for _ in range(110):
            x = r.randint(413, 579)
            y = r.randint(276, 329)
            g.box(
                x,
                y,
                r.choice([2, 4, 8]),
                r.randint(1, 3),
                r.choice(["287f7d", "7dd39d", "145c74", "2a998e"]),
                0.7,
            )
    for x, y, s in [
        (394, 273, 0.79),
        (428, 263, 0.85),
        (459, 263, 0.76),
        (495, 260, 0.82),
        (528, 267, 0.81),
        (551, 276, 0.60),
        (568, 278, 0.66),
        (407, 292, 0.65),
        (435, 304, 0.58),
    ]:
        stamp(g, BUSH, x, y, s, x % 2 == 0)
    stamp(g, HEDGE, 384, 295, 0.94)
    stamp(g, HEDGE, 538, 292, 1.04)
    stamp(g, HEDGE, 450, 312, 0.57, True)
    # A few small wildflowers mark the empty lawn next to the pier.
    for x, y in [(496, 307), (512, 313), (517, 310), (472, 300), (531, 319), (490, 310)]:
        g.box(x, y, 3, 3, "fee893")
        g.box(x + 2, y - 2, 2, 3, "ffffd5")
    for row in range(12):
        x0 = 398 + r.randrange(21)
        x1 = 567 + r.randrange(18)
        g.img("lake", x0, 364 + row * 3, x1 - x0, 3, src=(276 + r.randrange(17), 354 + row * 3, 101, 3))
        g.box(x0 + 15, 365 + row * 3, r.randint(36, 155), 1, "7cccea", 0.36)
    for x0, w in [(431, 16), (474, 15), (522, 14)]:
        g.img("lake", x0, 357, w, 43, src=(x0, 357, w, 43))


def right_shore(g):
    # Continue the layered distant hills behind the future buildings.
    with g.move():
        g.c.clipPath(
            path(
                [
                    (1558, 0),
                    (2044, 0),
                    (2044, 210),
                    (2052, 231),
                    (2006, 252),
                    (1890, 306),
                    (1819, 324),
                    (1670, 323),
                    (1606, 303),
                    (1571, 302),
                ]
            )
        )
        g.box(1510, 0, 605, 346, "caf0ff")
        with g.move(2031, 0, (-0.87, 1)):
            g.img("lake", -61, 0, 640, 342, src=(858, 0, 640, 342))
    # Far bank, near bank, sand and trees.
    g.poly(
        [
            (1574, 309),
            (1595, 296),
            (1620, 297),
            (1650, 287),
            (1674, 287),
            (1682, 282),
            (1737, 282),
            (1747, 278),
            (1806, 278),
            (1817, 271),
            (1876, 271),
            (1910, 253),
            (1936, 252),
            (1980, 238),
            (2018, 232),
            (2048, 218),
            (2085, 214),
            (2085, 255),
            (2028, 301),
            (1900, 335),
            (1864, 343),
            (1602, 345),
        ],
        "0c5473",
    )
    g.poly(
        [
            (1618, 337),
            (1667, 308),
            (1688, 308),
            (1730, 294),
            (1765, 294),
            (1806, 281),
            (1860, 281),
            (1935, 251),
            (2000, 244),
            (2042, 229),
            (2065, 253),
            (1990, 290),
            (1940, 302),
            (1855, 326),
            (1752, 337),
        ],
        "12799a",
    )
    g.poly(
        [
            (1590, 338),
            (1642, 328),
            (1732, 307),
            (1857, 283),
            (1946, 278),
            (1996, 264),
            (2040, 261),
            (1986, 294),
            (1933, 311),
            (1893, 312),
            (1868, 339),
            (1762, 343),
            (1610, 344),
        ],
        "053e5c",
    )
    r = Random(74)
    for x in range(1587, 2052, 18):
        y = 289 - 0.17 * (x - 1595) + 7 * sin(x / 33)
        stamp(g, BUSH, x, y, r.uniform(0.59, 1.08), x % 2 == 0)
    for x in range(1588, 2014, 51):
        y = 317 - 0.127 * (x - 1588) + 6 * sin(x / 77)
        stamp(g, HEDGE, x, y, r.uniform(0.66, 1.04), x % 2 == 0)
    for x in range(1602, 1861, 69):
        stamp(g, HEDGE, x, 309 - 0.088 * (x - 1602), 0.94)
    g.poly(
        [
            (1612, 341),
            (1650, 339),
            (1664, 334),
            (1691, 330),
            (1756, 325),
            (1861, 321),
            (1853, 339),
            (1786, 342),
            (1613, 344),
        ],
        "065577",
    )
    for x in range(1650, 1872, 27):
        stamp(g, HEDGE, x, 321 - 0.063 * (x - 1650), 0.57, x % 2 == 0)
    # Sample the new shoreline itself, with rippled scan lines that fade at depth.
    foliage = g.surface.makeImageSnapshot()

    for i in range(17):
        xx = 1563 + r.randrange(29)
        ww = 2028 + r.randrange(0, 85) - xx
        g.img("lake", xx, 344 + 4 * i, ww, 4, src=(2011, 344 + (4 * i) % 50, 156, 4))
        g.img(
            foliage,
            xx,
            344 + 4 * i,
            ww,
            4,
            src=(xx + r.randint(-7, 7), 336 - 4 * i, ww, 4),
            a=0.69 - 0.023 * i,
        )
        g.box(xx, 344 + 4 * i, ww, 4, "509eca", 0.17)
    for i in range(69):
        g.box(
            1555 + r.randint(0, 474),
            345 + r.randrange(53),
            r.randint(4, 62),
            r.randint(1, 3),
            "9cdcef",
            r.uniform(0.12, 0.40),
        )


def tower_gap(g):
    # An unbroken tree line behind the low pavilions. Keep their roofs in front.
    with g.move():
        g.c.clipPath(
            path(
                [
                    (1768, 25),
                    (2013, 25),
                    (2013, 206),
                    (2002, 214),
                    (1989, 218),
                    (1974, 224),
                    (1974, 236),
                    (1985, 239),
                    (1986, 243),
                    (1966, 248),
                    (1940, 256),
                    (1934, 266),
                    (1952, 270),
                    (1952, 279),
                    (1935, 274),
                    (1924, 278),
                    (1907, 288),
                    (1906, 293),
                    (1873, 293),
                    (1866, 286),
                    (1854, 283),
                    (1844, 276),
                    (1832, 282),
                    (1822, 280),
                    (1808, 290),
                    (1792, 288),
                    (1784, 280),
                    (1795, 262),
                    (1786, 253),
                    (1789, 248),
                    (1774, 236),
                    (1768, 230),
                ]
            )
        )
        g.img("lake", 1742, 16, 300, 307, src=(689, 48, 300, 307))
        g.poly(
            [
                (1764, 238),
                (1801, 240),
                (1824, 235),
                (1833, 239),
                (1875, 241),
                (1908, 242),
                (1946, 231),
                (1980, 235),
                (2012, 232),
                (2015, 310),
                (1764, 310),
            ],
            "156283",
        )
        for i, x in enumerate(range(1752, 2010, 27)):
            stamp(g, BUSH, x, 227 + 6 * sin(i), 0.9, i % 2 == 1)
        for i, x in enumerate(range(1751, 2018, 66)):
            stamp(g, HEDGE, x, 248 - 3 * i, 1.31)
        for i, x in enumerate(range(1775, 2000, 28)):
            stamp(g, BUSH, x, 266 - 5 * sin(i * 2), 1, i % 2 == 1)
    for i in range(10):
        xx = 1793 + int(9 * sin(i * 4))
        g.img(
            "lake",
            xx,
            361 + 4 * i,
            132 + int(29 * cos(i * 3)),
            4,
            src=(1992, 357 + 4 * i, 141, 4),
            a=0.97,
        )


@lru_cache(None)
def still(stage):
    if stage == 3:
        return image("lake")
    g = Canvas(2172, 400)
    g.img("lake", 0, 0)
    if stage < 2:
        west_clearing(g)
    if stage == 0:
        right_shore(g)
    else:
        tower_gap(g)
    return g.surface.makeImageSnapshot()


# Site plan coordinates and foundations for the staged reveals.
HALL_A = [
    (1591, 339),
    (1634, 339),
    (1634, 301),
    (1591, 298),
    (1596, 274),
    (1613, 270),
    (1640, 260),
    (1674, 264),
    (1700, 278),
    (1701, 300),
    (1670, 304),
    (1674, 338),
]
HALL_B = [
    (1692, 339),
    (1712, 327),
    (1712, 302),
    (1668, 302),
    (1677, 257),
    (1664, 244),
    (1714, 226),
    (1708, 212),
    (1724, 202),
    (1728, 159),
    (1733, 202),
    (1750, 208),
    (1741, 227),
    (1789, 242),
    (1795, 283),
    (1814, 293),
    (1861, 295),
    (1861, 337),
]
HALL_C = [
    (1937, 266),
    (1948, 249),
    (2005, 239),
    (2052, 245),
    (2082, 256),
    (2078, 266),
    (2060, 269),
    (2056, 295),
    (1952, 299),
    (1952, 271),
]
COTTAGE = [
    (397, 287),
    (458, 270),
    (582, 270),
    (580, 279),
    (567, 282),
    (566, 325),
    (464, 325),
    (411, 313),
    (411, 290),
]
WEST_SPIRE = [
    (1812, 287),
    (1815, 186),
    (1820, 140),
    (1826, 109),
    (1847, 77),
    (1856, 81),
    (1860, 147),
    (1878, 293),
]
EAST_SPIRE = [
    (1905, 291),
    (1909, 45),
    (1917, 46),
    (1938, 81),
    (1955, 127),
    (1975, 247),
    (1941, 259),
    (1951, 277),
]
PLANS = [
    (1587, 1705, 259, 337, 17.65, 18.65, HALL_A),
    (1705, 1925, 157, 339, 18.23, 19.70, HALL_B),
    (1925, 2095, 235, 305, 19.20, 20.42, HALL_C),
    (380, 648, 264, 330, 23.36, 24.75, COTTAGE),
    (1768, 1890, 75, 293, 25.40, 26.90, WEST_SPIRE),
    (1890, 2014, 43, 293, 25.84, 27.48, EAST_SPIRE),
]


def outline(g, plan, t):
    x1, x2, top, bottom, start, end, pts = plan
    a = window(t, start - 0.43, end + 0.29, 0.33)
    if a <= 0:
        return
    for color, thick, alpha in [("23ceff", 10, 0.40), ("ffffff", 2.2, 0.90)]:
        p = sk.Paint(
            AntiAlias=True,
            Color=sk.Color(
                int(color[0:2], 16), int(color[2:4], 16), int(color[4:], 16), int(a * alpha * 255)
            ),
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=thick,
        )
        p.setPathEffect(sk.DashPathEffect.Make([9, 5], t * 41))
        with g.clip(
            x1 - 54, top - 14, x2 - x1 + 109, 22 + (bottom - top) * ramp(t, end + 0.18, start - 0.16)
        ):
            g.c.drawPath(path(pts), p)


def build_layer(g, t, stage, indices):
    # The layers lift from the foundation in small groups of adjacent pixels.
    # Reflections are revealed with each column, never before its structure.
    start = PLANS[indices[0]][4]
    end = PLANS[indices[-1]][5]
    if t < start - 0.45:
        g.img(still(stage - 1), 0, 0)
        return
    if t > end + 0.84:
        g.img(still(stage), 0, 0)
        return
    g.img(still(stage - 1), 0, 0)
    for index in indices:
        plan = PLANS[index]
        x1, x2, top, bottom, s, e, _ = plan
        outline(g, plan, t)
        if t < s:
            continue
        x0 = x1 if index != 0 else 1532
        xe = x2 if index != 2 else 2135
        p = clamp((t - s) / (e - s))
        if p == 1:
            g.img(still(stage), x0, 0, xe - x0, 400, src=(x0, 0, xe - x0, 400))
        else:
            m = sk.Path()
            points = []
            for x in range(x0, xe, 10):
                f = clamp(
                    1.30 * p
                    - 0.17 * ((x - x0) / (xe - x0))
                    - 0.13 * (0.5 + 0.5 * sin(x * 51.8 + index * 3))
                )
                if not f:
                    continue
                w = min(10, xe - x)
                y = int((mix(bottom + 17, top - 12, f)) / 6) * 6
                h = int(mix(342, 400, min(f * 1.70, 1)))
                m.addRect(sk.Rect.MakeXYWH(x, 0 if f > 0.99 else y, w, h - (0 if f > 0.99 else y)))
                if x1 <= x < x2 and 0.025 < f < 0.98:
                    points.append((x, y, w))
            g.c.save()
            g.c.clipPath(m)
            g.img(still(stage), 0, 0)
            g.c.restore()
            for j, (x, y, w) in enumerate(points):
                c = WHITE if j % 3 else AQUA
                g.box(x, y - 4, w, 8, c, 0.92)
                g.box(x, y + 4, w, 7, AQUA, 0.4)
                u = (t * 2 + 0.12 * x) % 1
                if j % 2 == 0:
                    g.box(x, y - 36 * u, w * 0.74, 8, "fff7cb", 0.92 * (1 - u))
        # Brief dust and star bursts as each roof settles in place.
        if e - 0.23 < t < e + 0.82:
            r = Random(index * 439)
            for j in range(21):
                x = mix(x1, x2, r.random())
                y = top + r.randint(-9, 25)
                a = clamp((t - e + 0.23 - 0.20 * r.random()) / 0.83)
                y -= out(a) * r.randint(19, 83)
                col = r.choice([WHITE, "fbda76", "0fa9d2", WHITE])
                if j % 4 == 0:
                    g.star(x, y, 11 * sin(a * pi), col, sin(a * pi))
                else:
                    g.box(x, y, 6, 6, col, sin(a * pi))


@lru_cache(maxsize=1)
def shore_base():
    return Canvas(2172, 400)


# Window banks and their reflections. The houses light up in sequence
# during the blue hour before the uninterrupted night panorama takes over.
LIGHTS = (
    (28.72, ((299, 192, 17, 16), (315, 216, 18, 21))),
    (
        28.88,
        (
            (84, 259, 20, 24),
            (84, 296, 20, 24),
            (150, 247, 31, 38),
            (198, 249, 27, 34),
            (191, 296, 40, 35),
            (80, 365, 26, 34),
            (187, 350, 62, 50),
        ),
    ),
    (29.04, ((427, 292, 20, 19), (472, 286, 82, 35), (417, 366, 131, 34))),
    (29.22, ((1604, 276, 87, 16), (1624, 351, 50, 49))),
    (29.36, ((1716, 260, 62, 19), (1713, 352, 68, 48))),
    (29.52, ((1963, 272, 93, 22), (1955, 370, 106, 30))),
)


def twilight(g, t, n):
    with g.move(a=n):
        g.img("lake-night", 0, 0)
        if t > 29.79:
            return
        for at, rects in LIGHTS:
            q = 1 - ramp(t, at, at + 0.16)
            if q <= 0:
                continue
            for x, y, w, h in rects:
                g.img("lake", x, y, w, h, a=q, src=(x, y, w, h))
                g.box(x, y, w, h, "012c49", q * 0.78)
        # The skybridge gets its power just after the last pavilion does.
        q = 1 - ramp(t, 29.44, 29.76)
        g.box(1775, 30, 235, 166, "011a29", q * 0.28)


def lake_layers(t, n):
    # Cache static sets. Animated passes render offscreen at native pixel scale.
    if t < 17.17:
        return still(0)
    if 21.28 < t < 22.89:
        return still(1)
    if 28.35 < t and n <= 0:
        return image("lake")
    if n >= 1.0:
        return image("lake-night")
    g = shore_base()
    if t < 21.30:
        build_layer(g, t, 1, [0, 1, 2])
    elif t < 25.03:
        build_layer(g, t, 2, [3])
    elif t < 28.35:
        build_layer(g, t, 3, [4, 5])
    else:
        g.img("lake", 0, 0)
    if n > 0:
        twilight(g, t, n)
    return g.surface.makeImageSnapshot()
