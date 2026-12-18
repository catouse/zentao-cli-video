"""Deterministic pixel shells above the lake, with water reflections."""

from functools import lru_cache
from math import cos, exp, pi, sin
from random import Random

import skia as sk

from graphics import TAU, Canvas, mix, ramp, window
from timing import BASE_NIGHT, BEAT, SHOW

PX = 4
# Each shell has its own color ramp, from cool residue to the white-hot head.
GOLD = ("ed6935", "ffac3c", "ffe379", "fff5ce")
ICE = ("407bff", "40cbff", "73ffed", "ddfbff")
ROSE = ("be458c", "ff688c", "ffad92", "fff4c4")
LILAC = ("7450db", "b389ff", "efaeff", "fff4ff")
MINT = ("138ab9", "2edebd", "94ffcc", "edffff")
PALE = ("fb803a", "ffbd42", "ffe983", "ffffe5")
PALETTES = (GOLD, ICE, ROSE, LILAC, MINT, PALE)

# Frame-space burst centers, visible radii and launch points. The vertical
# composition has its own spacing so the display clears both the moon and town.
WIDE = (
    (600, 322, 176, 741),
    (1333, 295, 182, 1173),
    (934, 224, 193, 1390),
    (519, 341, 153, 782),
    (1395, 325, 160, 1150),
    (957, 242, 215, 957),
)
TALL = (
    (288, 603, 194, 444),
    (782, 644, 192, 646),
    (501, 375, 224, 741),
    (259, 719, 161, 451),
    (820, 707, 164, 643),
    (541, 435, 240, 532),
)
LIFE = (1.37, 1.41, 1.52, 1.55, 1.59, 1.11)
LEAD = (0.62, 0.55, 0.56, 0.60, 0.60, 0.54)


@lru_cache(2)
def layer(tall):
    return Canvas(270, 480) if tall else Canvas(480, 270)


def sparkle(c, x, y, size, hot, pal, a):
    x, y = round(x), round(y)
    s = max(1, round(size))
    c.box(x - s, y, 2 * s + 1, 1, pal[2], a)
    c.box(x, y - s, 1, 2 * s + 1, pal[2], a)
    c.box(x, y, 1, 1, hot, a)
    if s >= 3:
        c.box(x - 1, y - 1, 3, 3, hot, 0.89 * a)


@lru_cache(None)
def particles(index):
    rng = Random(713 + index * 1383)
    parts = []
    # Velocity rings, not uniformly expanding discs. The outer ring burns
    # longest while a shorter, denser group lights the center.
    specs = (
        [(22, 1.00, 1), (15, 0.69, 0.88), (10, 0.43, 0.75)]
        if index < 3
        else [(18, 0.98, 0.96), (12, 0.61, 0.83)]
    )
    if index == 5:
        specs = [(27, 1, 1), (19, 0.80, 0.90)]
    for band, (count, radius, lifetime) in enumerate(specs):
        offset = rng.random() * TAU
        for j in range(count):
            angle = offset + TAU * (j + rng.uniform(-0.17, 0.17)) / count
            speed = radius * rng.uniform(0.90, 1.05)
            phase = rng.random()
            length = lifetime * rng.uniform(0.79, 1.02)
            twist = rng.uniform(-0.06, 0.06)
            parts.append((speed * cos(angle), speed * sin(angle), twist, length, phase, band, j))
    return parts


def position(x, y, r, part, u):
    dx, dy, k = part[:3]
    # Drag dissipates the initial impulse. Gravity bends the trails and the
    # breeze slowly carries all of the embers in the direction of the boat.
    f = 1.051 * (1 - exp(-3.46 * u))
    side = k * sin(pi * u)
    return (
        x + r * (f * dx - side * dy + 0.084 * u * u),
        y + r * (f * dy * 0.917 + side * dx + u * (0.56 * u - 0.105)),
    )


def rocket(c, x, y, bx, sea, age, duration, index, pal):
    # The middle burst grows from the shooting star in the night sky.
    f = (age + duration) / duration
    if f <= 0 or age > 0.21:
        return

    def path(q):
        if index == 2:
            v = q * (0.88 + 0.12 * q)
            return mix(bx, x, v), mix(y * 0.17, y, v * v * 0.29 + 0.71 * v)
        return mix(bx, x, q) + sin(q * pi) * (-1 if index % 2 else 1) * 1.75, mix(
            sea - 3, y, q * (1.44 - 0.44 * q)
        )

    for j in range(29, 0, -1):
        t = f - j * 0.011
        if not 0 < t < 1:
            continue
        xx, yy = path(t)
        u = 1 - j / 30
        fade = (1 - ramp(age, 0.02, 0.21)) * u
        spark = (sin(71 * j + 10 * age) + cos(17 * j)) * (1 - u) * 1.75
        if j >= 10 and j % 4 == 1:
            continue
        c.box(round(xx + spark), round(yy) + j * 0.05, 1, 1, pal[2 if j < 10 else 1], fade)
    if f < 1:
        xx, yy = path(f)
        c.glow(xx, yy, 9, pal[1], 0.50)
        sparkle(c, xx, yy, 1.52 + sin(f * 13) * 0.6, "ffffff", pal, 0.96)


def petals(c, x, y, r, age, index, pal):
    u = age / LIFE[index]
    if not 0 <= u < 1:
        return
    energy = 1 - ramp(u, 0.35, 1)
    flash = 1 - ramp(u, 0, 0.13)
    c.glow(x, y + r * u * u * 0.25, r * (0.87 + 0.69 * ramp(u, 0, 0.5)), pal[1], energy * 0.19)
    c.glow(x, y, r * 0.68, pal[2], flash * 0.58)
    if flash > 0.02:
        sparkle(c, x, y, 2.5 + flash * 4, "ffffff", pal, flash)
    for part in particles(index):
        life, phase, band, j = part[3:]
        a = u / life
        if a >= 1:
            continue
        fade = 1 - ramp(a, 0.52, 0.99)
        x1, y1 = position(x, y, r, part, u)
        # Spaced cells follow each curved trajectory. The color cools from
        # ivory to saturated pink, amber, violet or blue along each trail.
        tail = (0.206 + 0.064 * phase) * (1 - 0.235 * band)
        for m in range(14, 0, -1):
            v = u - tail * m / 14
            if v <= 0 or (m > 8 and (j + m) % 3 == 0):
                continue
            xx, yy = position(x, y, r, part, v)
            xx, yy = round(xx), round(yy)
            strength = (1 - m * 0.061) * fade * (1 - 0.28 * a)
            c.box(xx, yy, 1, 1, pal[2 if m < 3 else (1 if m < 10 else 0)], strength)
            if m < 4 and band == 0:
                c.box(xx - 1, yy - 1, 2, 2, pal[1], strength * 0.58)
        x1 = round(x1)
        y1 = round(y1)
        flicker = sin(TAU * (phase + u * 3.72))
        glow = fade * (0.79 + 0.21 * flicker)
        if band == 0 or (band == 1 and j % 3 == 0):
            c.glow(x1, y1, 4.7, pal[1], glow * 0.47)
        if (j + band) % 4 == 0 and flicker > 0.20 and 0.19 < a < 0.94:
            sparkle(c, x1, y1, 1 + 1.58 * flicker, "ffffff", pal, fade)
        elif band == 0 and a < 0.70:
            c.box(x1 - 1, y1 - 1, 2, 2, pal[2], glow)
            c.box(x1, y1, 1, 1, pal[3], fade)
        else:
            c.box(x1, y1, 1, 1, pal[3 if a < 0.51 else 2], glow)
        if a > 0.31 and band == 0:
            step = 1 if phase > 0.5 else -1
            c.box(
                x1 + step * round(phase * 4),
                y1 + round(3 + phase * 5),
                1,
                1,
                pal[1],
                fade * (0.55 + 0.30 * flicker),
            )
    if index == 5:
        check_sparks(c, x, y, r, u, pal)
    elif 0.085 < u < 0.71:
        # Delayed embers light the heart after the first petals fly apart.
        for j in range(17):
            f = (u - 0.085 - 0.025 * (j % 5)) / 0.53
            if not 0 < f < 1:
                continue
            a = window(f, 0, 1, 0.29) * (0.74 + 0.24 * sin(21 * f + j * 7))
            angle = j * 2.39996 + index * 0.94
            d = r * (0.135 + 0.074 * (j % 3)) * (1 - exp(-3 * f))
            xx = x + d * cos(angle) + r * 0.02 * f
            yy = y + d * sin(angle) + r * 0.12 * f**2
            if j % 6 == 2:
                sparkle(c, xx, yy, 1, pal[3], pal, a)
            else:
                c.box(round(xx), round(yy), 1, 1, pal[2 if j % 2 else 3], a)


def check_point(p):
    # Short downstroke, then a longer rising stroke, like the task checkmarks.
    if p < 0.32:
        return mix(-0.49, -0.145, p / 0.32), mix(-0.025, 0.315, p / 0.32)
    t = (p - 0.32) / 0.68
    return mix(-0.145, 0.50, t), mix(0.315, -0.395, t)


def check_sparks(c, x, y, r, u, pal):
    if not 0.082 < u < 0.99:
        return
    head = ramp(u, 0.082, 0.36)
    scale = r * (0.68 + 0.32 * ramp(u, 0.085, 0.47))
    x += r * 0.04 * u
    y += r * (0.026 + 0.06 * u * u)
    bright = window(u, 0.082, 0.99, 0.13)
    fall = ramp(u, 0.772, 1)
    # Overlapping amber halos bind the bright, stepped embers into a single
    # stroke. The moving tip writes the check in time with the last bell.
    for j in range(35):
        p = j / 34
        if p > head:
            break
        dx, dy = check_point(p)
        phase = j * 2.39996
        cx = round(x + scale * dx + fall * 3 * sin(phase))
        cy = round(y + scale * dy + fall * (3 + 4 * cos(phase)))
        a = bright * (0.85 + 0.15 * sin(phase + u * 22))
        c.glow(cx, cy, 5.25, pal[1], a * 0.38)
        c.box(cx - 1, cy - 1, 3, 3, pal[1], a)
        c.box(cx - 1, cy, 3, 1, pal[2], a)
        c.box(cx, cy - 1, 1, 3, pal[2], a)
        c.box(cx, cy, 1, 1, pal[3], bright)
        if j % 6 == 2 and sin(phase + u * 17) > 0.39:
            sparkle(c, cx, cy, 2, pal[3], pal, a)
        if j % 3 == 0 and p < head - 0.08:
            c.box(
                cx + round(4 * sin(phase)), cy + 3 + round(3 * cos(phase + u * 3)), 1, 1, pal[2], a * 0.67
            )
    for p in (0, 0.32, 1):
        if p <= head:
            dx, dy = check_point(p)
            sparkle(c, x + scale * dx, y + scale * dy, 2.5, "ffffff", pal, bright * (1 - fall))
    if u < 0.54:
        dx, dy = check_point(head)
        cx, cy = x + scale * dx, y + scale * dy
        a = bright * (1 - ramp(u, 0.34, 0.54))
        c.glow(cx, cy, 9, pal[2], 0.54 * a)
        sparkle(c, cx, cy, 4.0, "ffffff", pal, a)


def paint_show(g, t, line, tall):
    if not 35.79 < t < 40.73:
        return
    screen = layer(tall)
    screen.c.clear(sk.ColorTRANSPARENT)
    sea = line / PX
    specs = TALL if tall else WIDE
    visible = False
    for i, (beat, _) in enumerate(SHOW):
        age = t - (BASE_NIGHT + beat * BEAT)
        if age < -LEAD[i] or age >= LIFE[i]:
            continue
        visible = True
        cx, cy, r, bx = specs[i]
        r *= 1.08 if tall else (1.11 if i in (2, 5) else 1.18)
        x = cx / PX
        y = (cy + 0.32 * (line - (1212 if tall else 740))) / PX
        palette = PALETTES[i]
        rocket(screen, x, y, bx / PX, sea, age, LEAD[i], i, palette if i != 2 else ICE)
        petals(screen, x, y, r / PX, age, i, palette)
    if not visible:
        return
    image = screen.surface.makeImageSnapshot()
    with g.clip(0, 0, g.w, line):
        g.img(image, 0, 0, g.w, g.h)
    # Sample the actual moving bursts in broken, offset scanlines. They
    # sit behind the sail, never covering a building or the boat's wake.
    depth = g.h - line
    projection = depth / (line * 0.95)
    for j in range(int(depth / 4)):
        v = (j + 0.5) * 4 / depth
        k = 1.8 * j + 4.1 * t
        a = (0.23 + 0.154 * sin(k) + 0.07 * cos(8 * j + 2.1 * t)) * (1 - 0.22 * v * v)
        if a < 0.08:
            continue
        sx = sin(j * 0.74 + t * 3.3) * 3 + cos(k * 1.8) * 4
        sy = sea - j / projection + sin(k) * 1.4 + cos(k * 0.38) * 2.1
        if sy < 0:
            continue
        g.img(image, sx * PX, line + 4 * j, g.w, 4, src=(0, sy, screen.w, 1.4), a=a)
