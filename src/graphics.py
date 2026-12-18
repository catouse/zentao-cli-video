"""Small, frame-independent Skia drawing toolkit for the ZenTao CLI film."""

import os
import re
from contextlib import contextmanager
from functools import lru_cache
from math import pi
from pathlib import Path

import numpy as np
import skia as sk

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ART = ASSETS / "art"
WIDTH, HEIGHT, FPS = 1920, 1080, 60
NAVY, WHITE = "0b2a43", "effbff"
AQUA, MINT = "76e3f4", "69f3bf"
TAU = 2 * pi
rect = sk.Rect.MakeXYWH
clamp = lambda x: max(0.0, min(1.0, x))
mix = lambda a, b, x: a + (b - a) * x


def ease(x):
    x = clamp(x)
    return (3 - 2 * x) * x * x


def out(x):
    return 1 - (1 - clamp(x)) ** 3


def pop(x, m=1.25):
    x = clamp(x) - 1
    return 1 + (m + 1) * x**3 + m * x**2


def ramp(t, start, end):
    return ease((t - start) / (end - start))


def window(t, start, end, fade=0.35):
    return ramp(t, start, start + fade) * ramp(t, end, end - fade)


def interp(c0, c1, t):
    return "".join(
        f"{round(mix(int(c0[i : i + 2], 16), int(c1[i : i + 2], 16), clamp(t))):02x}"
        for i in range(0, 6, 2)
    )


def rgba(color, alpha=1):
    return round(clamp(alpha) * 255) << 24 | int(color, 16)


@lru_cache(1024)
def solid(color, alpha=255, aa=False):
    return sk.Paint(Color=(alpha << 24) | int(color, 16), AntiAlias=aa)


def paint(color, a=1, aa=False):
    return solid(color, round(clamp(a) * 255), aa)


def gradient(x0, y0, x1, y1, cs, stops=None):
    p = sk.Paint(AntiAlias=False)
    p.setShader(
        sk.GradientShader.MakeLinear(
            [(x0, y0), (x1, y1)], [rgba(*c) if isinstance(c, tuple) else rgba(c) for c in cs], stops
        )
    )
    return p


def path(points):
    p = sk.Path()
    p.moveTo(*points[0])
    for point in points[1:]:
        p.lineTo(*point)
    p.close()
    return p


@lru_cache(None)
def image(name):
    ext = ".webp" if name in ("lake", "lake-night", "sailboat") else ".png"
    f = ART / (name + ext)
    return sk.Image.open(str(f)).makeRasterImage()


@lru_cache(None)
def face(family, weight):
    if family == "cn":
        file = Path(os.environ.get("CJK_FONT", ASSETS / "fonts" / "lake-scene-sc.otf"))
        if not file.exists():
            fallback = sk.FontMgr.RefDefault().matchFamilyStyle(
                "PingFang SC", sk.FontStyle(weight, 5, sk.FontStyle.kUpright_Slant)
            )
            if fallback is None:
                raise RuntimeError("Set CJK_FONT to the Source Han Sans SC variable font file.")
            return fallback
    else:
        file = ASSETS / "fonts" / "manrope.woff2"
    ft = sk.Typeface.MakeFromFile(str(file))
    if ft is None:
        raise ValueError("Missing typeface " + str(file))
    v = sk.FontArguments.VariationPosition
    cs = v.Coordinates([v.Coordinate(int.from_bytes(b"wght", "big"), weight)])
    return ft.makeClone(sk.FontArguments().setVariationDesignPosition(v(cs)))


@lru_cache(1024)
def font(family, size, weight):
    f = sk.Font(face(family, weight), size)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


@lru_cache(4096)
def runs(text, size, weight, family):
    res = []
    for s in re.findall(r"[ -~]+|[^ -~]+", text):
        if ord(s[0]) > 126:
            name = "cn"
        else:
            name = "sans" if family == "cn" else family
        f = font(name, size, min(weight, 800) if name == "sans" else weight)
        if 0 in f.textToGlyphs(s):
            raise ValueError("Missing glyph in " + s)
        res.append((s, f, f.measureText(s)))
    return res


def length(text, size, weight=600, family="cn"):
    return sum(r[2] for r in runs(text, size, weight, family))


NEAR = sk.SamplingOptions(sk.FilterMode.kNearest)
SMOOTH = sk.SamplingOptions(sk.FilterMode.kLinear)


class Canvas:
    def __init__(self, w=WIDTH, h=HEIGHT):
        self.data = np.zeros((h, w, 4), dtype=np.uint8)
        self.surface = sk.Surface(self.data)
        self.c = self.surface.getCanvas()
        self.w, self.h = w, h

    def save(self, f):
        self.surface.makeImageSnapshot().save(str(f), sk.kPNG, 100)

    @contextmanager
    def move(self, x=0, y=0, scale=1, angle=0, a=1, anchor=None):
        c = self.c
        if a < 0.999:
            c.saveLayerAlpha(None, round(clamp(a) * 255))
        else:
            c.save()
        try:
            c.translate(x, y)
            if angle:
                c.rotate(angle)
            if scale != 1:
                if isinstance(scale, tuple):
                    c.scale(*scale)
                else:
                    c.scale(scale, scale)
            if anchor:
                c.translate(-anchor[0], -anchor[1])
            yield
        finally:
            c.restore()

    @contextmanager
    def clip(self, x, y, w, h):
        self.c.save()
        self.c.clipRect(rect(x, y, max(w, 0), max(h, 0)))
        try:
            yield
        finally:
            self.c.restore()

    def box(self, x, y, w, h, col, a=1, aa=False):
        if a <= 0 or w <= 0 or h <= 0:
            return
        self.c.drawRect(rect(x, y, w, h), paint(col, a, aa) if isinstance(col, str) else col)

    def poly(self, points, col, a=1, aa=False):
        self.c.drawPath(path(points), paint(col, a, aa) if isinstance(col, str) else col)

    def panel(self, x, y, w, h, col, step=8, n=3, a=1):
        s = step
        pts = []
        for xx, yy, xdir, ydir in [
            (x, y, 1, 1),
            (x + w, y, -1, 1),
            (x + w, y + h, -1, -1),
            (x, y + h, 1, -1),
        ]:
            sub = [(xx, yy + n * s * ydir)]
            for i in range(n):
                sub.extend(
                    [
                        (xx + (i + 1) * s * xdir, yy + (n - i) * s * ydir),
                        (xx + (i + 1) * s * xdir, yy + (n - i - 1) * s * ydir),
                    ]
                )
            pts.extend(sub if xdir * ydir == 1 else sub[::-1])
        self.poly(pts, col, a)

    def glow(self, x, y, r, color, alpha):
        if alpha <= 0:
            return
        p = sk.Paint()
        p.setShader(
            sk.GradientShader.MakeRadial(
                (x, y), r, [rgba(color, alpha), rgba(color, alpha * 0.44), rgba(color, 0)], [0, 0.38, 1]
            )
        )
        self.box(x - r, y - r, r * 2, r * 2, p)

    def img(self, name, x, y, w=None, h=None, a=1, src=None, smooth=False, tone=None):
        if a <= 0:
            return
        im = image(name) if isinstance(name, str) else name
        if src is None:
            src = (0, 0, im.width(), im.height())
        if w is None:
            w = src[2]
        if h is None:
            h = w * src[3] / src[2]
        p = paint("ffffff", a)
        if tone is not None:
            p = sk.Paint(p)
            p.setColorFilter(tone)
        self.c.drawImageRect(im, rect(*src), rect(x, y, w, h), SMOOTH if smooth else NEAR, p)

    def txt(self, text, x, y, size, color=WHITE, weight=600, align="left", family="cn", a=1):
        # x is the alignment anchor, y is the optical midline.
        segs = runs(text, size, weight, family)
        w = sum(i[2] for i in segs)
        if a <= 0:
            return w
        if align == "center":
            x -= w / 2
        elif align == "right":
            x -= w
        for s, f, dx in segs:
            self.c.drawString(s, x, y + size * 0.366, f, paint(color, a, True))
            x += dx
        return w

    def star(self, x, y, r, col=WHITE, a=1):
        s = r / 4
        # The cross has a two-step taper, like the highlights on the lake.
        self.poly(
            [
                (x + u * s, y + v * s)
                for u, v in [
                    (-0.55, -4),
                    (0.55, -4),
                    (0.55, -2),
                    (1, -2),
                    (1, -1),
                    (2, -1),
                    (2, -0.55),
                    (4, -0.55),
                    (4, 0.55),
                    (2, 0.55),
                    (2, 1),
                    (1, 1),
                    (1, 2),
                    (0.55, 2),
                    (0.55, 4),
                    (-0.55, 4),
                    (-0.55, 2),
                    (-1, 2),
                    (-1, 1),
                    (-2, 1),
                    (-2, 0.55),
                    (-4, 0.55),
                    (-4, -0.55),
                    (-2, -0.55),
                    (-2, -1),
                    (-1, -1),
                    (-1, -2),
                    (-0.55, -2),
                ]
            ],
            col,
            a,
        )

    def cells(self, pattern, x, y, px, palette, a=1):
        for row, line in enumerate(pattern.strip().splitlines()):
            for col, key in enumerate(line.strip()):
                if key in palette:
                    self.box(x + col * px, y + row * px, px, px, palette[key], a)
