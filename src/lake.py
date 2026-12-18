"""Day and night sets, actor motion and real-time water reflections."""

import random
from itertools import pairwise
from math import ceil, cos, pi, sin

from daylight import cloud_light, daylight_sky, illuminate, sun_glitter
from fireworks import paint_show
from graphics import (
    TAU,
    WHITE,
    clamp,
    gradient,
    interp,
    mix,
    out,
    pop,
    ramp,
    window,
)
from rider import push
from sailboat import W, boat_view, far_width, lit_water
from stages import lake_layers
from timing import CONTACT, SURGE

rng = random.Random(8307)
stars = [
    (rng.randrange(-60, 1990), rng.randrange(-40, 804), rng.choice([2, 3, 4, 4, 6]), rng.random() * TAU)
    for i in range(176)
]
ripples = [
    (rng.randrange(1920), rng.random(), rng.randint(12, 96), rng.uniform(0.28, 1.12), rng.random() * TAU)
    for i in range(138)
]


def night_view(t):
    # Reframe the completed waterfront while the sky is clear of typography.
    return ramp(t, 35.53, 37.10) * (1 - ramp(t, 40.78, 42.22))


def sky(g, t, night, close=0):
    stops = ["6bc0f7", "abe5ff", "caf0fe", "caf0fe"]
    late = ["031124", "08284c", "011a29", "011a29"]
    if night:
        stops = [interp(a, b, night) for a, b in zip(stops, late)]
    if t >= 29.09:
        g.box(-200, -200, 2320, 1550, gradient(0, 0, 0, 635 - 405 * close, stops, [0, 0.50, 0.82, 1]))
    daylight_sky(g, t, False)
    if night:
        for i, (x, y, w, p) in enumerate(stars):
            a = (0.46 + 0.3 * sin(p + t * 1.92)) * night
            if i % 11 == 1:
                g.star(x, y, w * 2, "97eaff", a)
            else:
                g.box(x, y, w, w, "c7eeff", a)
        lunar = ramp(t, 28.71, 29.61)
        my = 199 + 131 * (1 - lunar) - close * 91
        mx = 1792 - 218 * ramp(close, 0.48, 1)
        g.glow(mx, my, 280, "77caff", 0.22 * night * lunar)
        g.img("moon", mx - 72, my - 71, 144, a=night * lunar)
        g.img("wisp", mx - 142 + 40 * sin(0.3 * t), 202 - 91 * close, 295, a=0.41 * night)
        u = (t * 0.22 + 0.08) % 1
        if u < 0.21 and t < 35.65:
            f = u / 0.21
            x = 1470 - 625 * f
            y = 20 + 244 * f
            for i in range(29):
                g.box(x + 6 * i, y - 2.4 * i, 8, 4, "b9f3ff", 0.84 * (1 - i / 29) * sin(f * pi) * night)
    day = 1 - night
    clouds = [
        ("cloud-bank", -323, 49, 779, 20, 0.86),
        ("wisp", 530, 102, 308, 13, 0.46),
        ("cloud", 1570, 211, 654, 17, 0.94),
        ("cloud", -355, 427, 704, 22, 0.86),
        ("wisp", 1370, 474, 328, 12, 0.68),
        ("cloud-bank", 1760, 452, 494, 22, 0.64),
        ("wisp", 276, 547, 315, 20, 0.44),
        ("cloud", 1687, 551, 237, 8, 0.45),
    ]
    for j, (name, x, y, w, speed, a) in enumerate(clouds):
        dx = sin(t * 0.113 + j * 0.12) * speed * 5.5
        if j == 2:
            dx += 62
        if j == 0:
            dx -= 120 * ramp(t, 42, 45)
            if t < 29.78:
                a *= 1 - 0.76 * ramp(t, 23.3, 26.6) * (1 - night)
        g.img(
            name,
            x + dx,
            y + 8 * sin(0.75 * t + j),
            w,
            a=a * (day + 0.054 * night),
            tone=cloud_light(t),
        )
    if day > 0:
        plane_t = t if t < 32 else t - 45
        x = 849 + plane_t * 162
        y = (108 if t > 30 else 133) - 12 * plane_t
        with g.move(x, y, 1, -4):
            g.box(-391, 16, 410, 4, gradient(-391, 0, 12, 0, [("ffffff", 0), ("ffffff", day * 0.93)]))
            g.img("airplane", 0, -9, 112, a=day)
        for i, (dx, dy, w) in enumerate([(0, 0, 59), (78, 39, 44), (149, 5, 34)]):
            x = 50 + dx + 53 * plane_t
            y = 547 + dy - 19 * plane_t + 18 * sin(2.4 * t - i * 0.86)
            j = [0, 1, 2, 1, 0, 0][int((t + 0.21 * i) * 7.5) % 6]
            g.img("gull", x, y, w, a=0.86 * day, src=(96 * j, 0, 96, 48))


def turbine(g, t, n):
    colors = [
        interp(a, b, n) for a, b in zip(["235b7d", "6faecb", "f7fcff"], ["124463", "2b6c8d", "85cbed"])
    ]
    ink, shade, face = colors
    if t < 11.49:
        return
    mast = out((t - 11.49) / 0.90)
    with g.move(204, 200 - 108 * mast, 2):
        g.poly(
            [
                (-3, 0),
                (3, 0),
                (3, 18),
                (4, 18),
                (4, 36),
                (5, 36),
                (5, 54),
                (-5, 54),
                (-5, 36),
                (-4, 36),
                (-4, 18),
                (-3, 18),
            ],
            ink,
        )
        g.poly(
            [
                (-2, 1),
                (2, 1),
                (2, 18),
                (3, 18),
                (3, 36),
                (4, 36),
                (4, 52),
                (-4, 52),
                (-4, 36),
                (-3, 36),
                (-3, 18),
                (-2, 18),
            ],
            shade,
        )
        g.poly([(0, 2), (2, 2), (2, 18), (3, 18), (3, 36), (4, 36), (4, 51), (0, 51)], face)
        g.panel(-2, -4, 14, 8, ink, 1, 2)
        g.panel(-1, -3, 12, 6, shade, 1, 1)
        g.box(0, -3, 8, 2, face)
        rot = rotor_angle(t)
        for i in range(3):
            blade = pop((t - 12.03 - i * 0.145) / 0.48, 1.03)
            if blade < 0.001:
                continue
            with g.move(scale=blade, angle=rot + i * 120):
                g.poly(
                    [(-2, 0), (-2, -8), (-4, -13), (1, -44), (3, -44), (3, -12), (2, -7), (2, 0)],
                    ink,
                    aa=True,
                )
                g.poly(
                    [(-1, -1), (-1, -8), (-3, -13), (2, -42), (2, -12), (1, -7), (1, -1)], shade, aa=True
                )
                g.poly(
                    [(0, -5), (0, -12), (-1, -14), (2, -39), (2, -12), (1, -7), (1, -5)], face, aa=True
                )
        g.panel(-5, -5, 10, 10, ink, 2, 1)
        g.panel(-4, -4, 8, 8, face, 2, 1)
        g.box(-2, -2, 3, 3, shade)


# Time, projected position and horizontal tangent. The camera turns toward
# the opposite shore twice. In portrait the boat clears the first pavilion.
TRACK = (
    (0, 619, 12),
    (9.60, 734, 12),
    (11.48, 951, 12),
    (SURGE, 989.4, 12),
    (16.05, 1184, 29),
    (17.74, 759, 24),
    (20.10, 794, 17),
    (21.26, 1265, 14),
    (22.47, 1282, 14),
    (23.63, 1563, 12),
    (24.80, 1578, 0),
    (26.01, 440, 0),
    (27.60, 478, 14),
    (28.96, 959, 14),
    (35.78, 1053.2, 13.8),
    (41, 1115, 10),
    (51, 1215, 10),
)
TRACK_TALL = (
    (0, 456, 4.4),
    (9.60, 498, 4.4),
    (11.48, 521, 5),
    (SURGE, 537, 5),
    (16.05, 662, 18),
    (17.74, 161, 8),
    (20.10, 173, 6),
    (21.26, 542, 7),
    (22.47, 551, 7),
    (23.63, 922, 5),
    (24.8, 929, 0),
    (26.01, 153, 0),
    (27.60, 169, 8),
    (28.96, 515, 8),
    (35.78, 568.8, 7.9),
    (41, 600, 4.7),
    (51, 647, 5),
)


def boat_position(t, tall):
    keys = TRACK_TALL if tall else TRACK
    for left, right in pairwise(keys):
        if t <= right[0]:
            dt = right[0] - left[0]
            u = clamp((t - left[0]) / dt)
            return mix(left[1], right[1], (3 - 2 * u) * u * u) + dt * u * (1 - u) * (
                (1 - u) * left[2] - u * right[2]
            )
    return keys[-1][1]


def rotor_angle(t):
    dt = max(0, t - 12)
    return 8 + 23 * dt + min(dt, 1) * 30 + 410 * ramp(t, 13.86, 17.16)


def gust(g, t, x, y, bx, by):
    # A gust sets the rotor in motion and travels across the water to the sail.
    if not (13.76 < t < 16.09):
        return
    # The front of the gust strikes the fabric just as the high note sounds.
    for i in range(3):
        progress = clamp((t - 13.81 - i * 0.085) / ((CONTACT - 13.81) * 1.33))
        if progress == 0 or progress >= 1:
            continue
        for j in range(45):
            u = clamp(progress * 1.38 - 0.008 * j)
            xp = mix(x + 25, bx, u)
            yp = mix(y + 32, by, u * u * (3 - 2 * u)) - 72 * sin(pi * u) ** 2
            yp += sin(3 * pi * u) * 8 + (i - 1) * (19 - 7 * u)
            if 0 < u < 1:
                w = (bx - x) * 0.011
                a = sin(j * pi / 45) ** 0.8 * min(1, (1 - u) * 17) * min(1, u * 8)
                g.box(xp, yp + 4, w + 1, 5, "29a9df", a * 0.68)
                g.box(xp, yp, w + 1, 5, "ffffff", a)
    for j in range(12):
        age = clamp((t - CONTACT - j * 0.018) / 0.82)
        if 0 < age < 1:
            ang = TAU * j / 12
            radius = 31 + out(age) * 64
            g.star(
                bx + 19 + radius * cos(ang),
                by + 25 + radius * 0.85 * sin(ang),
                10 * sin(pi * age),
                WHITE,
                1 - age,
            )


def tower_orbit(g, t, n):
    if t < 27.49:
        return
    # Tilted ring, traced along the front arc and occluded on its return.
    f = ((t - 27.49) * 0.49) % 1
    for j in range(13):
        v = f - j * 0.007
        if 0 < v < 0.60:
            q = v / 0.60
            px = 1789 + 202 * q
            py = 166 - 30 * q - 40 * q * q
            g.glow(px, py, 18, "58faff", 0.26 * (1 - j / 13) * sin(q * pi))
            g.box(px - 2, py - 3, 4, 6, "bafaff", (1 - j / 13) * sin(q * pi))
            if j == 0:
                g.star(px, py, sin(q * pi) * 12 + 5, "edffff", sin(q * pi))


def scene_light(t):
    return ramp(t, 27.66, 29.78) * (1 - ramp(t, 44.58, 45.66))


def lake_camera(t, tall):
    # Four dolly moves correspond to the selected task and shore.
    wind = ramp(t, 9.60, 11.48) * (1 - ramp(t, 14.23, 16.06))
    halls = ramp(t, 16.05, 17.74) * (1 - ramp(t, 20.10, 21.26))
    house = ramp(t, 22.47, 23.63) * (1 - ramp(t, 24.80, 25.98))
    towers = ramp(t, 24.90, 26.01) * (1 - ramp(t, 27.60, 28.96))
    base = 1 - (wind + halls + house + towers)
    if tall:
        z = 0.625 * base + 1.26 * wind + 1.57 * halls + 1.6 * house + 1.52 * towers
        margin = -31 * base - 104 * wind - 185 * house
        xleft = margin + (1090 - 2172 * 1.57) * halls + (1054 - 2172 * 1.52) * towers
        xright = (
            (-31 - 2172 * 0.625 + 1142) * base
            - 104 * wind
            - 185 * house
            + (1090 - 2172 * 1.57) * halls
            + (1054 - 2172 * 1.52) * towers
        )
        # Extend the outer edge past the viewport.
        xleft += 120 * (halls + towers)
        xright += 120 * (halls + towers)
        line = 1656 + 68 * base
    else:
        z = 0.923 * base + 1.48 * wind + 1.52 * halls + 1.53 * house + 1.36 * towers
        xleft = xright = (
            -44 * base
            - 29 * wind
            - 134 * house
            + (1987 - 2172 * 1.52) * halls
            + (1982 - 2172 * 1.36) * towers
        )
        line = 925 + 14 * base
    view = night_view(t)
    if view > 0:
        # Keep the tips of both shorelines and the turbine in frame.
        z = mix(z, 0.642 if tall else 0.896, view)
        xleft = mix(xleft, -9 if tall else -13, view)
        xright = mix(xright, 1089 - 2172 * 0.642 if tall else -13, view)
        line = mix(line, 1212 if tall else 740, view)
    return z, xleft, xright, line


def surface_strips(g, src, t, n, edge, x0, x1, origin, z, alpha):
    # Wave strips from the current scenery contain only completed structures.
    a = max(0, x0)
    b = min(g.w, x1)
    if b - a <= 0:
        return
    count = ceil((g.h - edge + 6) / 4)
    if count <= 0:
        return
    view = night_view(t)
    for j in range(count):
        v = j / count
        dx = 6 * sin(j * 0.84 + t * 2.5) + 4 * cos(j * 3 + t * 3.3)
        sx = (a - origin) / z + dx
        sy = 395 - j * 2.7 % 43
        w = (b - a) / z
        sx = max(0, min(sx, 2172 - w))
        g.img(src, a, edge + j * 4, b - a, 4, src=(sx, sy, min(w, 2172), 4))
        # Reflect the façades across the water beyond the original shoreline.
        # Longer waves spread highlights towards the feet of the viewer.
        if view > 0:
            depth = j * 4
            fy = 289 - (0.75 * depth / (0.67 + z * 0.5)) + sin(t * 2.1 + j * 0.85) * 4
            fx = sx + (4 + 25 * v) * (cos(j * 0.29 + t * 2.04) + sin(j * 2.2 - t * 2.63))
            fx = max(0, min(fx, 2172 - w))
            shine = view * ramp(depth, 0, 41)
            if fy > 1:
                g.img(src, a, edge + depth, b - a, 4, src=(fx, fy, min(w, 2172), 4), a=shine)
            else:
                g.box(a, edge + depth, b - a, 4, alpha, shine)
        shade = mix(0.10 + 0.67 * v, 0.24 + 0.65 * ramp(v, 0, 0.82), view)
        g.box(a, edge + j * 4, b - a, 4, alpha, shade)


def golden_hour(g, t, n, line, z):
    # The sunset colors peak on the far side of the water.
    q = sin(n * pi) ** 1.2
    if q < 0.001:
        return
    y = line - 117 * z
    glow = gradient(
        0,
        0,
        0,
        line,
        [
            ("6a64b8", q * 0.40),
            ("a874ba", q * 0.39),
            ("f387a7", q * 0.57),
            ("ffd08f", q * 0.70),
            ("f99583", q * 0.22),
            ("713969", q * 0.12),
        ],
        [0, 0.40, 0.64, y / line, 1 - 42 / line, 1],
    )
    g.box(0, 0, g.w, line, glow)
    g.box(
        0,
        line,
        g.w,
        g.h - line,
        gradient(0, line, 0, g.h, [("713969", q * 0.12), ("e18871", q * 0.24), ("551d68", q * 0.13)]),
    )
    g.glow(g.w * 0.50, y + 13, g.w * 0.24, "ffce80", q * 0.33)
    for i in range(15):
        amp = 0.5 + 0.5 * sin(4 * t + i * 0.91)
        w = g.w * (0.015 + 0.08 * amp) * (1 - i * 0.024)
        xx = 0.5 * g.w - w / 2 + cos(t * 4.3 + i * 0.8) * 55
        g.box(xx, line + (i + 1) * (g.h - line) * 0.062, w, 4, "ffda98", q * amp * 0.60)


def lights(g, t, n, xleft, xright, y, z):
    if t < 28.72 or n == 0:
        return
    windows = [
        (28.72, 309, 210, 44),
        (28.88, 167, 283, 88),
        (29.04, 515, 305, 81),
        (29.22, 1645, 283, 67),
        (29.36, 1746, 268, 61),
        (29.52, 2001, 281, 78),
    ]
    for i, (at, x, v, r) in enumerate(windows):
        a = ramp(t, at, at + 0.15) * n
        life = 0.5 + 0.5 * cos(t * 1.54 + i * 0.43)
        q = window(t, at, at + 0.83, 0.23)
        xx = (xleft if x < 703 else xright) + z * x
        g.glow(xx, y + v * z, r * z, "ffbe46", a * (0.083 + 0.24 * q + 0.03 * life))
        if q > 0.03:
            g.star(xx, y + v * z, 13 * q, "fffbc8", q * 0.90)
        if i != 0:
            g.glow(xx, y + 380 * z, r * z * 0.68, "ffa83e", a * (0.068 + 0.09 * q + 0.03 * life))


def world(g, t, tall=False, clock=None):
    clock = t if clock is None else clock
    q = push(clock)
    n = scene_light(t)
    z, xleft, xright, line = lake_camera(t, tall)
    base_z, shoreline = z, line
    if q:
        z = mix(z, 1.12 if tall else 1.36, q)
        xleft = mix(xleft, (215 if tall else 550) - 703 * z, q)
        xright = mix(xright, (755 if tall else 1225) - 1469 * z, q)
        line = mix(line, 1210 if tall else 666, q)
    y = line - 345 * z
    if not tall:
        sky(g, t, n, q)
    # Blend the sky down to the panorama's horizon as a camera moves in.
    if t >= 29.26:
        hcolor = interp("caf0fe", "011a29", n)
        # Ease the lower sky into the night plate before closing its sky matte.
        fill = ramp(t, 29.26, 29.69)
        blend = 103 - (0 if tall else 92) * q
        g.box(
            0,
            y - blend,
            g.w,
            blend + 345 * z,
            gradient(0, y - blend, 0, y + 2, [(hcolor, 0), (hcolor, fill)]),
        )
    src = illuminate(lake_layers(t, n), t, n, tall, z, xleft, xright)
    edge = y + 400 * z
    l = 703
    r = 1469
    left = xleft + l * z
    right = xright + r * z
    pieces = [(0, l, xleft, left), (l, r, left, right), (r, 2172, right, xright + 2172 * z)]
    if abs(xleft - xright) < 0.01:
        pieces = [(0, 2172, xleft, xleft + 2172 * z)]
    # Magnify the banks independently in the narrow frame. Buildings retain
    # the correct aspect ratio, only the distant open water changes width.
    tint = interp("10678f", "001327", n)
    for a, b, x0, x1 in pieces:
        if x1 < 0 or x0 > g.w:
            continue
        g.img(src, x0, y, x1 - x0, 400 * z, src=(a, 0, b - a, 400), smooth=True)
        m = (x1 - x0) / (b - a)
        surface_strips(g, src, t, n, edge, x0, x1, x0 - m * a, m, tint)
    with g.move(xleft, y, z):
        with g.clip(94, -16, 218, 217):
            turbine(g, t, n)
        if 11.45 < t < 13.5:
            rng = random.Random(432)
            for i in range(30):
                u = clamp(t - 11.46 - rng.random() * 1.20)
                px = 204 + rng.uniform(-1, 1) * (20 + 73 * out(u))
                py = 200 - 108 * out((t - 11.45) / 0.85) - 99 * u + rng.randint(-34, 19)
                if u > 0:
                    g.star(px, py, sin(u * pi) * 8, "ffffff" if i % 2 else "269bc7", sin(pi * u))
    with g.move(xright, y, z):
        tower_orbit(g, t, n)
    if t > 44:
        golden_hour(g, t, n, line, z)
    lights(g, t, n, xleft, xright, y, z)
    for j, (xx, v, leng, s, phase) in enumerate(ripples):
        yy = line + v * (g.h - line + 3)
        power = max(0, sin(t * 2.4 * s + phase))
        x1 = xx * g.w / 1920 + 15 * sin(t * s + phase)
        if j % 13 == 1 and g.w * 0.26 < x1 < g.w * 0.74:
            g.star(x1, yy, 10 * power, "c6faff", power * 0.88)
        elif power > 0:
            g.box(
                x1,
                yy,
                0.22 * leng + leng * 0.8 * power,
                2 + v * 3,
                "a5eeff" if n > 0.55 else WHITE,
                power * (0.58 - 0.37 * n),
            )
    sun_glitter(g, t, line, tall)
    paint_show(g, t, line, tall)
    lit_water(g, clock, q, line)
    # The boat rides the same water plane as the shoreline. It catches the gust
    # and accelerates relative to the slowly panning town.
    bx = boat_position(t, tall)
    w = (150 + (base_z - 0.625) * 64) if tall else (162 + (base_z - 0.923) * 96)
    by = shoreline + (71 if tall else 45) + (121 if tall else 45) * night_view(t)
    if tall:
        # Keep the profile clear of the dock when looking along the wind.
        by += 65 * ramp(t, 9.6, 11.48) * (1 - ramp(t, 14.74, 16.05))
    # Let the wind pass behind the sailor and meet the forward sail.
    unit = far_width(w, tall) / W
    gust(g, t, xleft + 204 * z, y + 92 * z, bx + 53 * unit, by - 120 * unit)
    boat_view(g, t, clock, bx, by, w, n, tall)
