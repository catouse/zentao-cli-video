"""A small daysailer with an open cockpit, drawn from the water up."""

from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin

from daylight import cloud_light
from graphics import Canvas, interp, mix, ramp
from rider import push, sailor
from rider import step_line as line
from timing import CONTACT, SURGE

# Pixel coordinates in the deck's moving reference frame.
W, H = 256, 176
INK = "071f33"


def wind_load(t):
    return ramp(t, CONTACT, CONTACT + 0.32) * (1 - ramp(t, 15.82, 16.77))


def headway(t):
    return ramp(t, SURGE, 15.29) * (1 - ramp(t, 15.84, 16.88))


def brass(g, x, y):
    g.panel(x - 3, y - 3, 7, 7, INK, 1, 2)
    g.panel(x - 2, y - 2, 5, 5, "e6a157", 1, 1)
    g.box(x - 1, y - 2, 2, 1, "ffe8a3")
    g.box(x - 1, y - 1, 3, 3, "4c554e")


def canvas(g, dark, fill):
    """A stitched, billowing sail with the ZenTao mark on its widest panel."""
    trims = ["c5f0fa", "94cddf", "4887a4"] if not dark else ["76b5cb", "487f9d", "235c7a"]
    seam, shadow, blue = trims
    stripe, bright = "f2fcff", "ffffff"
    g.box(106, 7, 7, 141, INK)
    g.box(107, 10, 4, 133, "46879c")
    g.box(110, 10, 1, 132, "98e4ec")
    g.box(107, 5, 5, 6, INK)
    g.box(108, 4, 3, 2, "efbc78")
    g.box(104, 130, 11, 15, "093a55")
    g.box(104, 131, 11, 3, "bd8250")
    for i in range(3):
        g.box(104, 131 + 3 * i, 10, 1, "ffcf89")
    # Both corners are tethered. The free edge takes the most draft halfway
    # up the sail while a small pocket opens between the mast ties.
    load = fill / 14
    for y in range(17, 128):
        v = (y - 17) / 110
        bow = sin(pi * v)
        edge = round(8 + 92 * (1 - v) ** (1.61 + 0.77 * load) - 4 * load * bow)
        edge = max(6, edge)
        pocket = round(6 * load * bow**2)
        g.box(edge - 2, y, 106 - edge + 2, 1, INK)
        if y in (17, 18, 126, 127):
            continue
        g.box(edge, y, 104 - edge, 1, shadow)
        if y < 23 or y > 122:
            continue
        x = edge + 2
        g.box(x, y, 102 - x, 1, seam)
        x += 1 + round((1 - v) * 3)
        cut = round(1 + 5 * v * v)
        if dark:
            # Moonlight catches the head and falls off towards the foot of the sail.
            bright = interp("c7effb", "659cbb", round(v * 20) / 20)
            stripe = interp("9fd0e6", "427799", round(v * 20) / 20)
        g.box(x, y, 102 - x - cut - pocket, 1, stripe)
        g.box(x + round(3 * v), y, max(0, 96 - x - round(v * 7) - pocket), 1, bright)
        if load and 0.26 < v < 0.90:
            g.box(edge + 4, y, 3, 1, "c6f1ff", 0.82 * load)
        if y % 4 in (1, 2):
            g.box(edge + 1, y, 1, 1, blue)
    g.poly([(9, 123), (22, 114), (35, 122)], shadow)
    g.poly([(88, 122), (100, 112), (101, 122)], seam)
    g.box(11, 121, 93, 2, "58adc4")
    g.box(13, 123, 91, 1, "21779a")
    for i in range(22):
        g.box(16 + 4 * i, 119, 2, 1, shadow)
    for j in (28, 47, 67, 87, 107, 121):
        g.box(103, j, 10, 3, INK)
        g.box(102, j, 9, 1, "c5ecfa")
    g.box(4, 126, 109, 4, INK)
    g.box(7, 126, 100, 2, "5598b1")
    g.box(7, 126, 93, 1, "a9e6ed")
    line(g, 11, 129, 21, 144, 2, INK)
    line(g, 73, 129, 51, 144, 1, INK)
    line(g, 89, 129, 66, 144, 1, INK)
    # Cabin rim, cleats, and two mooring posts.
    g.box(31, 136, 55, 10, INK)
    g.box(34, 138, 50, 5, "417c92")
    for x in (37, 52, 67):
        g.box(x, 139, 12, 4, "0a2d45")
        g.box(x + 1, 139, 8, 1, "79dded")
    g.box(30, 135, 58, 2, "d3f6f6")
    # The deck faces east. Keep both marks readable in screen space.
    with g.move(95 - round(7 * load), 63, (-1, 1)):
        g.img("logo", 0, 0, 51, 51, smooth=True)
    for x, y in [(16, 124), (100, 123)]:
        g.box(x - 1, y - 1, 3, 3, "386281")
        g.box(x, y, 1, 1, "e3ffff")


def cockpit(g, dark):
    # Deck planking, back rail, lamp pedestal and the box seat.
    plank = "8e5736" if not dark else "673f38"
    gold = "f9c47f" if not dark else "d09861"
    g.box(13, 144, 223, 5, INK)
    for k in (23, 92, 120, 211, 238):
        g.box(k, 133, 3, 14, INK)
        g.box(k, 134, 1, 10, "5e9db1")
    for x, y, w in [(84, 133, 44), (206, 133, 35), (9, 134, 17)]:
        g.box(x, y, w, 2, INK)
        g.box(x, y, w, 1, "78bbca")
    g.box(22, 143, 214, 4, plank)
    g.box(38, 144, 195, 1, gold)
    for i in (35, 67, 126, 153, 186, 210):
        g.box(i, 144, 1, 2, INK)
    g.panel(171, 123, 40, 22, INK, 1, 2)
    g.box(173, 127, 36, 16, "603d37")
    for j, col in enumerate(["995737", "754637", "b5683f"]):
        g.box(174, 128 + j * 5, 34, 4, col)
        g.box(174, 128 + j * 5, 33, 1, gold)
        g.box(176, 129 + j * 5, 13, 2, plank)
    g.panel(169, 121, 43, 8, INK, 1, 2)
    g.box(171, 123, 39, 4, "8d4e31")
    g.box(172, 123, 38, 2, "d49457")
    g.box(174, 125, 23, 3, "492e30")
    g.box(169, 122, 31, 2, "1f2b37")
    for i in (174, 201):
        g.box(i, 129, 4, 15, INK)
        g.box(i + 1, 130, 2, 13, "437688")
        g.box(i + 1, 131, 2, 2, "e5b369")
    # An open brass lamp provides an amber counterlight to the screen.
    g.panel(220, 127, 15, 18, INK, 1, 2)
    g.box(222, 128, 11, 15, "915441")
    g.box(224, 130, 3, 13, "e98e46")
    g.box(229, 130, 2, 13, "7d4834")
    g.box(219, 127, 17, 2, "ffd48b")
    g.panel(219, 121, 17, 7, INK, 1, 2)
    g.box(220, 123, 15, 2, "c38250")
    g.box(220, 122, 15, 1, "fcdb8d")
    g.panel(220, 107, 15, 16, INK, 1, 2)
    g.box(222, 109, 11, 12, "d88635" if dark else "7eb8c5")
    g.box(224, 109, 7, 11, "ffd467" if dark else "d1f3f9")
    g.box(225, 112, 4, 7, "fff7b3" if dark else "f9fdff")
    g.box(219, 107, 17, 3, INK)
    g.box(221, 105, 13, 3, INK)
    g.box(223, 103, 9, 3, INK)
    g.box(226, 100, 3, 4, INK)
    g.box(220, 107, 15, 1, "ad7948")
    g.box(222, 105, 6, 1, "fff3b2")
    g.box(224, 103, 3, 1, "b6d5db")
    g.box(221, 110, 1, 11, "de9a4e")
    g.box(233, 110, 1, 11, "ffe093")


def hull(g, dark):
    rail = [
        (1, 135),
        (12, 136),
        (28, 141),
        (64, 145),
        (170, 146),
        (205, 144),
        (230, 138),
        (251, 129),
        (255, 129),
        (255, 135),
        (246, 148),
        (223, 166),
        (207, 173),
        (44, 173),
        (23, 166),
        (5, 151),
        (2, 143),
    ]
    g.poly(rail, INK)
    g.poly(
        [
            (6, 140),
            (32, 146),
            (79, 149),
            (189, 149),
            (222, 144),
            (249, 134),
            (237, 151),
            (217, 165),
            (206, 170),
            (42, 170),
            (22, 162),
            (11, 151),
        ],
        "125272" if not dark else "0a3d60",
    )
    g.poly(
        [(15, 151), (43, 158), (182, 160), (225, 154), (235, 150), (206, 169), (43, 169), (25, 162)],
        "0b3856" if not dark else "0a2a48",
    )
    g.poly(
        [
            (10, 143),
            (39, 149),
            (113, 151),
            (194, 150),
            (221, 145),
            (249, 134),
            (245, 140),
            (205, 153),
            (139, 155),
            (40, 153),
            (14, 148),
        ],
        "2e94ad" if not dark else "216b91",
    )
    # A brass rub rail and a thin cream stripe follow the sheer line.
    points = [
        (4, 137),
        (22, 142),
        (42, 145),
        (78, 147),
        (165, 148),
        (203, 146),
        (223, 142),
        (239, 136),
        (252, 131),
    ]
    for a, b in pairwise(points):
        line(g, *a, *b, 3, "a56c45")
        line(g, *a, *b, 1, "ffdd9c")
        line(g, a[0] + 1, a[1] + 4, b[0] - 1, b[1] + 4, 1, "e1fbff" if not dark else "7de1eb")
    g.box(44, 167, 163, 2, "156282")
    g.box(57, 169, 137, 1, "4697a0")
    for x in (36, 61, 93, 125, 157, 189, 214):
        brass(g, x, 159 if 37 < x < 210 else 155)
        if dark:
            g.box(x - 1, 158 if 37 < x < 210 else 154, 3, 2, "ffc567")
    for x in (22, 78, 115, 174, 232):
        y = 144 if x == 22 else (138 if x == 232 else 148)
        g.box(x - 2, y - 4, 5, 8, INK)
        g.box(x - 4, y - 5, 9, 3, INK)
        g.box(x - 3, y - 5, 7, 1, "85c8db")
        g.box(x - 1, y - 2, 2, 4, "527f89")
    # A high brass stem and a short, squared-off transom.
    line(g, 241, 138, 253, 132, 3, "c38a52")
    line(g, 242, 136, 253, 131, 1, "ffe8b7")
    line(g, 249, 140, 253, 134, 2, "ffdc90")
    g.box(6, 144, 4, 8, "236484")
    g.box(6, 144, 2, 7, "7ecadd")
    # Inboard dock lines and knots.
    for x in (38, 86):
        for dx in range(0, 17, 3):
            g.box(x + dx, 141 if x == 38 else 143, 3, 5, "613f31")
            g.box(x + dx, 142 if x == 38 else 144, 2, 3, "ffd189")
    g.box(66, 172, 140, 1, "4590a5")


@lru_cache(maxsize=20)
def layer(fore, dark, fill=0):
    c = Canvas(W, H)
    if fore:
        hull(c, dark)
    else:
        # The open cockpit belongs aft. The pointed bow still faces right.
        with c.move(W, 0, (-1, 1)):
            canvas(c, dark, fill)
            cockpit(c, dark)
    return c.surface.makeImageSnapshot()


def pennant(g, t, pressure):
    # The wave travels from its attachment to its free end on the right.
    length = 46 + round(12 * pressure)
    for i in range(length):
        v = i / (length - 1)
        tail = round((1 - v) * 12) + 2
        y = round(
            5
            + (5 - 4 * pressure) * v
            + v * (3.35 - pressure) * sin(7 * v - 6 * t - 5 * ramp(t, CONTACT, 16.5))
        )
        x = 149 + i
        top = y + (14 - tail) // 2
        g.box(x, top, 1, tail, INK)
        g.box(x, top + 1, 1, tail - 2, "178eb2")
        if tail > 4:
            g.box(x, top + 2, 1, 2, "73edf2")
        if tail > 7:
            g.box(x, top + tail - 3, 1, 1, "085875")


@lru_cache(maxsize=1)
def deck():
    return Canvas(W, H)


def vessel(t, clock, n, pressure):
    c = deck()
    c.c.clear(0)
    tone = cloud_light(t)
    c.img(layer(False, False, round(pressure * 14)), 0, 0, tone=tone)
    if n > 0:
        c.img(layer(False, True), 0, 0, a=n)
    pennant(c, t, pressure)
    with c.move(W, 0, (-1, 1)):
        sailor(c, clock, n)
    c.img(layer(True, False), 0, 0, tone=tone)
    if n > 0:
        c.img(layer(True, True), 0, 0, a=n)
        c.glow(29, 115, 32, "ffa73d", n * (0.36 + 0.05 * sin(clock * 4)))
        c.glow(29, 115, 13, "ffce5d", n * 0.43)
        c.box(27, 111, 3, 8, "fffbd6", n)
    return c.surface.makeImageSnapshot()


def lit_water(g, t, q, line):
    """The opposite bank stays in the distance as focus settles on the deck."""
    if q <= 0:
        return
    import skia as sk

    g.box(0, line, g.w, g.h - line, "0b4877", q * 0.19)
    g.glow(g.w * 0.52, line, 640, "267fa5", 0.24 * q)
    # A string of window glints and broken highlights beneath the sill.
    for i in range(21):
        x = g.w * ((i * 0.618034 + 0.17) % 1)
        v = (i * 0.377 + 0.3) % 1
        y = line - (9 + v * 42)
        power = q * (0.65 + 0.23 * sin(t * 2.78 + 1.38 * i)) * (0.42 + 0.48 * v)
        r = (3 + 6 * ((i * 0.84) % 1)) * (0.5 + 0.5 * q)
        c = "ffd382" if i % 4 else "72d8ff"
        g.glow(x, y, r * 5, c, power * 0.56)
        g.box(x - r, y - r, 2 * r, r * 2, c, power)
        for j in range(3):
            xx = x + 12 * sin(j * 14 + t * 2.7 + i)
            g.box(xx - 10, line + 12 + j * 14, 20 + j * 4, 4, c, power * (0.6 - 0.1 * j))
    # Re-focus the scenery only. Keep crisp pixels on the moving boat.
    if q > 0.06:
        blur = 6.7 * ramp(q, 0.08, 0.98)
        if blur > 0.12:
            back = g.surface.makeImageSnapshot()
            fil = sk.ImageFilters.Blur(blur, blur, sk.TileMode.kClamp)
            g.c.drawImage(back, 0, 0, sk.SamplingOptions(), sk.Paint(ImageFilter=fil))
    g.box(0, 0, g.w, g.h, "04152c", q * 0.15)


def far_width(w, tall):
    return w * 0.94 + 72 if tall else w + 76


def boat_view(g, t, clock, bx, by, w, night, tall):
    q = push(clock)
    pressure = wind_load(t)
    speed = headway(t)
    # The camera tracks a point at the sailor's eyes, on a different plane
    # from the mountains and the shoreline.
    width = far_width(w, tall)
    bx = min(g.w - width * 0.52 - 10, max(10 + width * 0.52, bx))
    far = width / W
    creep = ramp(clock, 31.1, 34.35)
    close_scale = 8.65 + 0.37 * creep if tall else 13.12 + 0.49 * creep
    # Let the mast cross smoothly. A little more travel near the two ends
    # spreads the movement of the bright sail over the whole camera move.
    travel = q**1.2
    scale = mix(far, close_scale, travel + 0.061 * sin(2 * pi * travel))
    xf = mix(477, 490, creep) if tall else mix(810, 786, creep)
    yf = mix(1030, 1013, creep) if tall else mix(462, 450, creep)
    x = mix(bx - 55 * far, xf, q) + 55 * scale
    # Follow the hull first. The eye line takes over as it leaves the shot.
    framing = q + (0.085 if not tall else 0.052) * sin(pi * q) ** 2
    y = mix(by - 87 * far, yf, framing) + 87 * scale
    y += (1 - q) * 3 * sin(3.7 * t) + q * 6 * sin(2.94 * clock)
    heel = (1 - q) * 1.30 * sin(3.2 * t) + q * 0.49 * sin(2.66 * clock)
    heel += 2.4 * pressure - 3.8 * speed
    y -= 2.0 * speed
    if night:
        g.glow(x - 55 * scale, y - 85 * scale, 96 * scale, "409cc3", (0.42 - 0.28 * q) * night)
    if 0.05 < q and not tall:
        g.glow(x - 98 * scale, y - 58 * scale, 55 * scale, "ffbb56", q * 0.13)
    sprite = vessel(t, clock, night, pressure)
    width = W * scale
    # Sample the actual animated deck upside down. Use a finer scale close to
    # the boat, and spread the amber lamp's reflection farther into the lake.
    h = min(g.h - y + 12, 148 * scale)
    if h > 0:
        step = max(3, round(scale * 4))
        for i in range(0, round(h), step):
            v = i / (148 * scale)
            dx = sin(1.47 * i / step + 4.7 * t) * (2 + v * 13) + 4 * v * cos(0.58 * i + 3 * t)
            with g.clip(0, y + i - 2, g.w, step), g.move(x + dx, y - 2, (scale, -scale), -heel):
                g.img(
                    sprite,
                    -128,
                    -173,
                    W,
                    H,
                    a=(0.49 - 0.42 * v) * (0.86 + 0.13 * sin(i + t * 3.3)),
                    smooth=True,
                )
        if night:
            for j in range(10):
                k = 0.5 + 0.5 * sin(3.4 * t + j * 6.89)
                g.box(
                    x - (100 + 8 * sin(j * 4.2 + t * 3) + 9 * k) * scale,
                    y + 3 + j * 7,
                    (5 + 18 * k) * scale,
                    2 + (j % 2),
                    "ffb764",
                    night * (0.66 - j * 0.044) * k,
                )
    # The moving hull leaves two ribbons of foam opening out astern.
    slope = sin(heel * pi / 180)
    stern = y - width * 0.315 * slope
    if speed:
        distance = width * (0.33 + 0.61 * speed)
        for bank in (-1, 1):
            for j in range(19):
                u = (j / 19 + t * 0.94 + bank * 0.12) % 1
                xx = x - width * 0.3 - distance * u
                yy = stern + bank * (2 + u * 16) + 2 * sin(2.2 * j + t * 5)
                a = speed * (1 - u) ** 1.35
                span = (8 + 13 * (0.5 + 0.5 * cos(21 * j))) * (1 + u)
                g.box(xx - span, yy - 1, span + 4, 5, "81ddec", a * 0.72)
                g.box(xx - span, yy, span, 3, "f9ffff", a)
                if j % 3 == 0:
                    g.box(xx - 8, yy - 4, 5, 4, "edffff", a)
    for j in range(17):
        v = (t * (0.6 + 0.06 * (j % 3)) + j * 0.187 + ramp(t, SURGE, 16.36) * 1.27) % 1
        xx = x - width * 0.34 - width * v * (0.87 + speed * 0.72)
        yy = stern - 6 + (j % 5) * 3 + v * 15
        g.box(
            xx,
            yy,
            14 + v * width * (0.31 + 0.32 * speed),
            2 + j % 3,
            "e2fcff",
            (0.95 - 0.9 * v) * (0.88 - 0.52 * night),
        )
    with g.move(x, y, scale, heel):
        g.img(sprite, -128, -173, W, H, smooth=scale < 1.80)
    # Spray rises at the bow, following pitch at the waterline.
    bow = y + width * 0.315 * slope
    for i in range(9):
        u = (i * 0.14 + t * 1.6 + ramp(t, SURGE, 16.39) * 1.43) % 1
        xx = x + width * (0.33 + (0.12 + 0.095 * speed) * u) - i * 0.95
        yy = bow - 2 - (5 + 10 * speed) * sin(u * pi) + (i % 3) * 2
        g.box(xx, yy, 6 + 4 * speed, 3 + speed, "edfcff", 0.91 * (1 - u) * (1 - 0.42 * night))
        if speed:
            g.box(xx + 7, yy - 5 - (i % 3) * 3, 4, 3, "f9ffff", speed * (1 - u))
    if q > 0.08:
        # Fine motes pick out the focal plane without obscuring the keyboard.
        for i in range(22):
            phase = clock * 0.88 + i * 2.72
            xx = g.w * ((0.715 * i + 0.17) % 1) + 41 * cos(0.73 * phase)
            yy = g.h * ((0.42 * i + 0.23) % 1) + 19 * sin(0.87 * phase)
            if xf - 22 * scale < xx < xf + 54 * scale and yf - 15 * scale < yy < yf + 46 * scale:
                continue
            v = max(0, sin(phase)) ** 2 * q
            if v:
                warm = i % 3 == 0
                c = "ffca76" if warm else "9aeffe"
                g.glow(xx, yy, 18, c, 0.24 * v)
                g.box(xx - 2, yy - 2, 5, 5, c, 0.8 * v)
