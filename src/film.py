"""Timeline, motion type and art direction. The animation is sampled at 60 fps."""

from math import sin

from actors import dialogue, guide
from brand import endmark, masthead
from graphics import (
    AQUA,
    NAVY,
    WHITE,
    clamp,
    length,
    out,
    pop,
    ramp,
)
from lake import world
from rider import push
from timing import lake_time

CLIENTS = (
    ("workbuddy", "WorkBuddy", "92b7ff"),
    ("codex", "Codex", AQUA),
    ("cursor", "Cursor", WHITE),
    ("claudecode", "Claude Code", "ff986f"),
)


def titleline(g, txt, x, y, sz, t, ink=NAVY, weight=760, span=0.5):
    w = length(txt, sz, weight)
    f = t / span
    if f <= 0:
        return
    with g.move(0, round(16 * (1 - out(f)))):
        if f < 1:
            with g.clip(x - w / 2 - 6, y - sz, (w + 12) * out(f), 2 * sz):
                g.txt(txt, x, y, sz, ink, weight, "center")
        else:
            g.txt(txt, x, y, sz, ink, weight, "center")


def opening(g, t, tall=False):
    masthead(g, t, tall)
    if t >= 3.50:
        return
    leave = ramp(t, 2.96, 3.50)
    if tall:
        x, y, font, weight = 540, 1090, 64, 730
        zoom = 1
    else:
        x, y, font, weight = 960, 562, 69, 740
        zoom = 1 + 0.014 * sin(t * 0.73)
    anchor = y if tall else 371
    with g.move(x, anchor - 32 * leave, zoom, a=1 - leave, anchor=(x, anchor)):
        titleline(g, "在 AI 助手里直接用禅道", x, y, font, t - 1.04, NAVY, weight, 0.73)


def connect(g, t):
    v = t - 41
    leave = ramp(t, 44.40, 44.89)
    if v < -0.22 or leave == 1:
        return
    with g.move(0, -142 * leave, a=1 - leave):
        k = out((v + 0.22) / 0.44)
        if k > 0:
            g.txt("查任务、读需求、同步进度", 960, 161 + 56 * (1 - k), 89, WHITE, 790, "center", a=k)
            g.txt(
                "通过 Skill 或 MCP 接入 AI 助手",
                960,
                294 + 50 * (1 - k),
                48,
                AQUA,
                600,
                "center",
                a=ramp(v, -0.14, 0.32),
            )
        for i, (img, name, c) in enumerate(CLIENTS):
            x = 375 + i * 390
            d = v - 0.21 - i * 0.11
            f = pop(d / 0.48, 0.84)
            if d <= 0:
                continue
            size = 98 if img == "workbuddy" else 103
            with g.move(x, 457 + 6 * sin(3 * t + i), f):
                g.glow(0, 0, 134, c, 0.10)
                g.img(img, -size / 2, -size / 2, size, smooth=True)
            g.txt(name, x, 570 + 36 * (1 - f), 42, WHITE, 680, "center", a=clamp(f))
            # Data travels along the elbows to the mark in the middle.
            l = abs(960 - x) - 88
            h = 88 if i in (0, 3) else 58
            direction = 1 if x < 960 else -1
            prog = out((d - 0.3) / 0.67)
            if prog <= 0:
                continue
            with g.move(x, 632, (direction, 1)):
                g.box(-2, 0, 4, h * clamp(prog * 2), c, 0.6)
                g.box(-2, h, l * clamp(prog * 2 - 1), 4, c, 0.6)
                g.box(-7, -7, 14, 14, c)
                if d > 0.95:
                    pos = ((d - 0.95) * 0.95) % 1 * (l + h)
                    xx = max(0, pos - h)
                    yy = min(pos, h)
                    g.glow(xx, yy, 39, c, 0.42)
                    g.box(xx - 7, yy - 7, 16, 16, c)
        k = pop((v - 0.99) / 0.47, 0.7)
        if k > 0:
            with g.move(960, 705, k):
                g.glow(0, 0, 170, AQUA, 0.26)
                g.img("reverse", -90, -90, 180, smooth=True)


def finish(g, t, tall=False):
    v = t - 45
    if v < 0:
        return
    endmark(g, v, tall)
    guide(g, v - 0.16, tall)


def scene(g, clock):
    t = lake_time(clock)
    world(g, t, clock=clock)
    if push(clock) > 0:
        a = 1 - ramp(clock, 30.10, 30.68) if clock < 34.2 else ramp(clock, 35.54, 35.94)
        if a:
            with g.move(a=a):
                opening(g, t)
    else:
        opening(g, t)
    if 3.64 < t < 35.78:
        dialogue(g, clock, False)
    connect(g, t)
    finish(g, t)


def poster(g):
    world(g, 48.13)
    opening(g, 2.18)
