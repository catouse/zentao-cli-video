"""Assemble the brand one native pixel at a time, then carry it into the shot."""

from functools import lru_cache
from math import pi, sin
from random import Random
from typing import NamedTuple

import skia as sk

from graphics import WHITE, image, interp, mix, ramp, window

FLIGHT = (2.86, 3.92)
ASSEMBLY = 1.20
COOL = 0.066
END_SPEED = 1.28


class Part(NamedTuple):
    # Left edge, vertical center, native pixel pitch.
    x: float
    y: float
    unit: float


def opening_pose(t, tall):
    """Both parts travel continuously from title size to their dialogue anchors."""
    p = ramp(t, *FLIGHT)
    arc = 4 * p * (1 - p)
    if tall:
        # The stacked icon takes the inside lane of a curved path. The word
        # passes to its right before they settle on the same baseline.
        size = mix(334, 48, p + 0.05 * arc)
        cx = 99 + 441 * (1 - p) ** 1.8
        icon = Part(cx - size / 2, mix(568, 159, p) - 45 * arc, size / 16)
        word = Part(mix(133, 132, p) + 64 * arc, mix(894, 159, p), mix(11, 3, p))
    else:
        zoom = 1 + 0.014 * sin(t * 0.73)
        pitch = mix(13 * zoom, 3, p)
        left = mix(960 - 47 * 13 * zoom, 116, p)
        line = mix(371 - 15 * zoom, 145, p) - 25 * arc
        icon = Part(left, line, pitch)
        word = Part(left + (20 - p) * pitch, line, pitch)
    return icon, word, 0.56 * (1 - p)


def closing_pose(tall):
    center, line, pitch = (540, 475, 9) if tall else (960, 225, 11)
    return Part(center - 47 * pitch, line, pitch), Part(center - 27 * pitch, line, pitch), 0.56


@lru_cache(None)
def cells(symbol):
    """Read the occupied cells of the original 16×16 and 74×10 artwork."""
    source = image("logo" if symbol else "word-navy")
    data = source.toarray(
        colorType=sk.ColorType.kRGBA_8888_ColorType, alphaType=sk.AlphaType.kUnpremul_AlphaType
    )
    h = 16 if symbol else 10
    n = source.height() // h
    grid = data[n // 2 :: n, n // 2 :: n]
    rng = Random(2017 if symbol else 141)
    tiles = []
    for y, row in enumerate(grid):
        for x, (r, g, b, a) in enumerate(row):
            if not a:
                continue
            # The wave travels up the roundel, then through the lettering.
            u, v = x / (len(row) - 1), y / (h - 1)
            wave = 0.37 + 0.105 * u + 0.17 * (1 - v) if symbol else 0.525 + 0.46 * u + 0.115 * (1 - v)
            wave += 0.034 * sin(17 * u + 1.8 * v) + rng.uniform(-0.063, 0.063)
            land = min(ASSEMBLY - COOL, wave)
            life = rng.uniform(0.36, 0.50)
            dx = rng.uniform(-3.6, 2.8) + (4.2 * (u - 0.5) if symbol else -1)
            dy = rng.uniform(4.2, 9.7) + 2.7 * (1 - v)
            ink = f"{r:02x}{g:02x}{b:02x}"
            tiles.append((x, y, ink, land, max(0.032, land - life), dx, dy, rng.random()))
    return tiles


def emerge(g, part, symbol, time, depth):
    left, cy, s = part
    top = cy - (8 if symbol else 5) * s
    settled = []
    airborne = []
    # Draw the slight extrusion first so neighbouring squares cover its top.
    for x, y, ink, land, start, dx, dy, seed in cells(symbol):
        if time < start:
            continue
        xx, yy = left + x * s, top + y * s
        if time >= land:
            settled.append((x, y, xx, yy, ink, time - land))
            if not symbol:
                g.box(xx, yy + depth * s, s, s, "4796bc")
        else:
            airborne.append((xx, yy, (time - start) / (land - start), dx, dy, seed))
    for x, y, xx, yy, ink, age in settled:
        if symbol and age >= COOL:
            g.img("logo", xx, yy, s, s, src=(x * 32, y * 32, 32, 32))
        else:
            col = interp("309ecb", ink, ramp(age, 0, COOL)) if age < COOL else ink
            g.box(xx, yy, s, s, col)
    for x, y, q, dx, dy, seed in airborne:
        f = (1 - q) ** 2
        # Luminous grains move up from the lake, cooling into dark ink.
        cx = x + s * (0.5 + dx * f + sin(q * pi) * (seed - 0.5) * 1.80)
        cy = y + s * (0.5 + dy * f)
        width = s * (0.23 + 0.77 * ramp(q, 0.08, 0.95))
        shine = ramp(q, 0, 0.26)
        col = interp("f7ffff", "27b5dc" if seed < 0.56 else "2177ae", ramp(q, 0, 0.62))
        col = interp(col, "309ecb", ramp(q, 0.6, 1))
        if seed > 0.53 and q < 0.80:
            r = width * 0.54
            g.box(
                cx - r * 0.5,
                cy + s * (0.74 + f * 1.27),
                r,
                r,
                WHITE,
                0.78 * shine * (1 - ramp(q, 0.42, 0.8)),
            )
        g.box(cx - width / 2, cy - width / 2, width, width, col, shine)
        if seed > 0.968:
            g.star(cx, cy, s * 1.15, WHITE, window(q, 0.21, 0.75, 0.20))


def fixed(g, pose, night=0, alpha=1):
    icon, word, depth = pose
    x, y, u = word
    # Interpolate moving edges and return to exact pixel sampling at rest.
    moving = 0 < depth < 0.56
    if depth > 0:
        g.img("word-shade", x, y - (5 - depth) * u, 74 * u, a=alpha, smooth=moving)
    for dark, a in ((False, alpha * (1 - night)), (True, alpha * night)):
        if a <= 0:
            continue
        g.img(
            "reverse" if dark else "logo",
            icon.x,
            icon.y - 8 * icon.unit,
            16 * icon.unit,
            a=a,
            smooth=True,
        )
        g.img("word-ice" if dark else "word-navy", x, y - 5 * u, 74 * u, a=a, smooth=moving)


def assemble(g, pose, time):
    icon, word, depth = pose
    if time < ASSEMBLY:
        emerge(g, icon, True, time, 0)
        emerge(g, word, False, time, depth)
    else:
        fixed(g, pose)
    # Two small lake-style highlights close the wave on the icon and the I.
    for part, x, y, at in ((icon, 12, -4, 0.51), (word, 73, -4.8, 1.094)):
        if not at - 0.09 < time < at + 0.24:
            continue
        b = window(time, at - 0.09, at + 0.24, 0.147)
        xx, yy = part.x + x * part.unit, part.y + y * part.unit
        g.glow(xx, yy, part.unit * 2.2, "86f4ff", 0.46 * b)
        g.star(xx, yy, part.unit * 1.59 * b, WHITE, b)


def masthead(g, t, tall):
    if t >= 35.78:
        return
    pose = opening_pose(t, tall)
    if t < 1.55:
        assemble(g, pose, t)
    else:
        # The high sky darkens earlier than the window lights come on.
        dusk = ramp(t, 24.60, 24.82) if tall else ramp(t, 25.13, 25.36)
        fixed(g, pose, dusk, 1 - ramp(t, 35.30, 35.78))


def endmark(g, v, tall):
    assemble(g, closing_pose(tall), v * END_SPEED)
