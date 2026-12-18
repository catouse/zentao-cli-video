"""Portrait staging for mobile. Keep the same shot timings, Foley and score."""

from math import sin

from actors import dialogue
from daylight import cloud_light, daylight_sky
from film import CLIENTS, finish, opening
from graphics import (
    AQUA,
    WHITE,
    clamp,
    gradient,
    interp,
    out,
    pop,
    ramp,
)
from lake import night_view, scene_light, stars, world
from rider import push
from timing import lake_time

PW, PH = 1080, 1920


def tall_sky(g, t, n, close=0):
    day = 1 - n
    v = t if t < 32 else t - 45
    cs = [
        interp(a, b, n)
        for a, b in zip(
            ("65bcf6", "ace4fd", "caf0fe", "caf0fe"), ("051528", "0a3157", "011a29", "011a29")
        )
    ]
    if t >= 29.09:
        g.box(-100, -200, PW + 200, 2220, gradient(0, 0, 0, 1500 - 620 * close, cs, [0, 0.49, 0.93, 1]))
    daylight_sky(g, t, True)
    if n:
        for i, (xx, yy, w, p) in enumerate(stars):
            y = yy * 1.8
            x = xx * 0.59
            a = (0.48 + 0.29 * sin(p + t * 2.1)) * n
            if 270 < y < 1250:
                a *= 0.43 + 0.55 * night_view(t)
            if i % 11 == 0:
                g.star(x, y, w * 2.2, "83dfff", a)
            else:
                g.box(x, y, w, w, "b4e5ff", a)
        lunar = ramp(t, 28.71, 29.61)
        my = 186 + 137 * (1 - lunar)
        g.glow(864, my, 258, "7acbff", 0.22 * n * lunar)
        g.img("moon", 790, my - 76, 148, a=n * lunar)
        g.img("wisp", 685 + 25 * sin(t * 0.88), 220, 280, a=0.32 * n)
    for i, (name, x, y, w, s) in enumerate(
        [
            ("cloud-bank", -219, 223, 489, 14),
            ("cloud", 725, 106, 569, 11),
            ("wisp", 67, 68, 204, 10),
            ("wisp", 796, 489, 335, 7),
            ("cloud", -316, 765, 398, 13),
            ("cloud", 703, 1271, 492, 17),
            ("cloud-bank", -395, 1307, 592, 16),
            ("wisp", 344, 1365, 212, 9),
        ]
    ):
        g.img(
            name,
            x + s * 7 * sin(0.105 * t + i * 0.23),
            y + 10 * sin(t * 0.61 + i),
            w,
            a=0.84 * day + 0.07 * n,
            tone=cloud_light(t),
        )
    if day:
        with g.move(185 + 125 * v, 297 - 19 * v, 1, -7):
            g.box(-258, 9, 269, 4, gradient(-258, 9, 10, 9, [("ffffff", 0), ("ffffff", day)]))
            g.img("airplane", 0, -14, 104, a=day)
        for i, (dx, dy, w) in enumerate(((0, 0, 67), (74, 45, 49), (140, 13, 40))):
            x = 58 + dx + 76 * v
            y = (1430 + dy - 12 * v if t > 30 else 1272 + dy - 38 * v) + 18 * sin(2.4 * t - i * 0.86)
            j = [0, 1, 2, 1, 0, 0][int((t + 0.21 * i) * 7.5) % 6]
            g.img("gull", x, y, w, a=0.78 * day, src=(j * 96, 0, 96, 48))


def tall_connect(g, t):
    v = t - 41
    leave = ramp(t, 44.4, 44.89)
    if v < -0.22 or leave == 1:
        return
    with g.move(0, -138 * leave, a=1 - leave):
        k = out((v + 0.22) / 0.44)
        if k > 0:
            g.txt("查任务、读需求、同步进度", 540, 399 + 56 * (1 - k), 75, WHITE, 790, "center", a=k)
            g.txt(
                "通过 Skill 或 MCP 接入 AI 助手",
                540,
                559 + 50 * (1 - k),
                52,
                AQUA,
                600,
                "center",
                a=ramp(v, -0.14, 0.32),
            )
        for i, (img, name, c) in enumerate(CLIENTS):
            x = 184 + i * 244
            d = v - 0.21 - i * 0.11
            if d <= 0:
                continue
            p = pop(d / 0.48, 0.84)
            size = 99 if img == "workbuddy" else 113
            with g.move(x, 783 + 6 * sin(3 * t + i), p):
                g.glow(0, 0, 130, c, 0.11)
                g.img(img, -size / 2, -size / 2, size, smooth=True)
            g.txt(name, x, 899 + 36 * (1 - p), 35, WHITE, 680, "center", a=clamp(p))
            dx = abs(540 - x) - 81
            h = 215 if i in (0, 3) else 164
            direction = 1 if x < 540 else -1
            prog = out((d - 0.3) / 0.67)
            if prog <= 0:
                continue
            with g.move(x, 970, (direction, 1)):
                g.box(-2, 0, 4, h * clamp(prog * 2), c, 0.67)
                g.box(-2, h, dx * clamp(prog * 2 - 1), 4, c, 0.67)
                g.box(-7, -7, 14, 14, c)
                if d > 0.95:
                    pos = ((d - 0.95) * 0.95) % 1 * (dx + h)
                    xx = max(0, pos - h)
                    yy = min(pos, h)
                    g.glow(xx, yy, 42, c, 0.42)
                    g.box(xx - 8, yy - 8, 17, 17, c)
        k = pop((v - 0.99) / 0.47, 0.7)
        if k > 0:
            with g.move(540, 1161, k):
                g.glow(0, 0, 190, AQUA, 0.27)
                g.img("reverse", -106, -106, 212, smooth=True)


def vertical(g, clock):
    t = lake_time(clock)
    tall_sky(g, t, scene_light(t), push(clock))
    world(g, t, True, clock)
    opening(g, t, True)
    if 3.64 < t < 35.78:
        dialogue(g, clock, True)
    tall_connect(g, t)
    finish(g, t, True)


def tall_poster(g):
    tall_sky(g, 48.13, 0)
    world(g, 48.13, True)
    opening(g, 2.18, True)
