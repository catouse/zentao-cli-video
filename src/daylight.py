"""A shared solar arc, pixel sky and light on the lake, from morning to night."""

from functools import lru_cache
from itertools import pairwise
from math import sin, sqrt
from random import Random

import skia as sk
from scipy.interpolate import PchipInterpolator

from graphics import TAU, Canvas, gradient, interp, mix, ramp

# Hues at the zenith, high clouds, low clouds, foothills and water's edge.
SKY = (
    (0.0, ("71b3ec", "aadafa", "d2eaf7", "f8e5d2", "ffe2bd")),
    (4.3, ("70bbf4", "a6dffc", "c8ecfd", "deeff3", "f6ead4")),
    (9.8, ("66bcf4", "9fdffd", "c2edfe", "d2f1fc", "e3f3f7")),
    (14.0, ("60b8f1", "9cdefe", "c1edfe", "cff2fe", "d4f4ff")),
    (18.3, ("68bbf1", "a1defa", "c7eefe", "d8f0f6", "eaf1e9")),
    (21.6, ("6fa6e3", "a4d1f7", "d4e7f6", "f6e5d3", "ffe4c5")),
    (24.8, ("535fa7", "a6a5d7", "f0c7c7", "ffc592", "ffe0a9")),
    (27.1, ("444e90", "916db1", "ed919e", "ffa05f", "ffd88b")),
    (28.3, ("162e63", "5b4e91", "c15c88", "ff7b56", "ffad57")),
    (28.95, ("0c234b", "2f366f", "664476", "ce5e74", "f98e58")),
    (29.66, ("051729", "0a2a51", "123450", "1e304a", "564262")),
)


# Frame the arc separately for each camera. Leave the summit beside the
# conversation in landscape and in the clear sky above it in portrait.
def curve(*points):
    return PchipInterpolator(*zip(*points))


WIDE = curve(
    (0, 758),
    (4, 584),
    (8, 427),
    (13.8, 352),
    (17, 372),
    (20, 456),
    (23.2, 607),
    (25.8, 664),
    (27.6, 724),
    (28.12, 762),
    (28.6, 849),
    (29.07, 965),
)
TALL = curve(
    (0, 1544),
    (4.9, 1384),
    (6.9, 1318),
    (8.1, 1135),
    (9.69, 521),
    (10.90, 203),
    (14.35, 147),
    (18.6, 174),
    (20.15, 214),
    (20.7, 335),
    (21.85, 690),
    (23.45, 1139),
    (25.8, 1303),
    (27.6, 1405),
    (28.0, 1450),
    (28.65, 1659),
    (29.1, 1787),
)


@lru_cache(maxsize=4)
def sun(t, tall):
    u = t / 29
    x = 822 - 485 * u**1.83 if tall else 1765 - 120 * u - 950 * u**3
    y = float((TALL if tall else WIDE)(t))
    radius = (67 if tall else 62) + 19 * ramp(y, 225 if tall else 350, 1450 if tall else 772)
    radius *= mix(0.73, 1.0, ramp(t, 20.7, 28.3))
    return round(x), round(y), radius


def warmth(t):
    morning = 0.28 * (1 - ramp(t, 0, 10.5))
    afternoon = ramp(t, 19.3, 28.5) * (1 - ramp(t, 28.55, 29.73))
    return morning, afternoon


@lru_cache(maxsize=3)
def cloud_light(t):
    if t >= 29.78:
        return None
    a, b = warmth(t)
    if a + b < 0.001:
        return None
    # Keep daylight shadows cool and reserve the warm tint for the low sun.
    return sk.ColorFilters.Matrix(
        [
            1.00,
            0.03 * a + 0.05 * b,
            0,
            0,
            0,
            0.22 * b,
            1 - 0.075 * a - 0.46 * b,
            0,
            0,
            0,
            0,
            0,
            1 - 0.19 * a - 0.39 * b,
            0,
            0.064 * b,
            0,
            0,
            0,
            1,
            0,
        ]
    )


def atmosphere(t):
    for (a, lo), (b, hi) in pairwise(SKY):
        if t <= b:
            u = ramp(t, a, b)
            return [interp(c, d, u) for c, d in zip(lo, hi)]
    return SKY[-1][1]


def disc(g, t, x, y, r, alpha):
    morning, late = warmth(t)
    heat = 0.68 * morning + late
    top = interp("fffef3", "fffaca", heat)
    bottom = interp("ffdf96", "ff9444", heat)
    alpha *= 0.72 + 0.28 * late
    # A fixed 36-pixel grid keeps the stepped edges stable as the disc grows.
    pitch = r / 18
    for i in range(-18, 18):
        dy = i + 0.5
        u = (dy + 18) / 36
        w = round(sqrt(18**2 - dy**2))
        row = y + round(i * pitch)
        h = round((i + 1) * pitch) - round(i * pitch)
        shade = ramp(u, 0.21, 0.99)
        width = round(w * pitch)
        g.box(x - width, row, width * 2, h, interp(top, bottom, shade), alpha)


def daylight_sky(g, t, tall):
    if t >= 29.78:
        return
    fade = 1 - ramp(t, 29.09, 29.78)
    colors = [(c, fade) for c in atmosphere(t)]
    horizon = 1724 if tall else 939
    g.box(0, 0, g.w, g.h, gradient(0, 0, 0, horizon, colors, [0, 0.32, 0.57, 0.80, 1]))
    if t >= 29.38:
        return
    x, y, r = sun(t, tall)
    a, b = warmth(t)
    hot = 0.65 * a + b
    power = 1 - ramp(t, 28.53, 29.38)
    # Keep the sun diffused until it nears the hills at dusk.
    haze = power * (0.32 + 0.68 * b)
    g.glow(x, y, r * 7.5, interp("fff8c1", "ff9d44", hot), (0.24 + 0.30 * hot) * haze)
    g.glow(x, y, r * 3.8, "ffe166", (0.28 + 0.25 * hot) * haze)
    g.glow(x, y, r * 1.83, "fff8bb", 0.85 * haze)
    disc(g, t, x, y, r, power)
    # Backlit, wind-drawn threads of haze cut across a low sun.
    strength = (0.25 * (1 - ramp(t, 1.9, 5.5)) + ramp(t, 23.6, 27.1)) * power
    if strength > 0:
        for dx, dy, span, speed in [
            (-2.40, -0.48, 1.29, 10),
            (-1.68, -0.40, 0.92, 10),
            (0.43, 0.24, 1.42, -7),
            (0.95, 0.33, 1.53, -7),
            (-1.86, 0.59, 1.49, 13),
            (-0.56, 0.68, 0.83, 13),
        ]:
            drift = (t - (26.6 if t > 16 else 1.2)) * speed
            sy = y + dy * r
            sx = x + dx * r + drift
            color = "ffe6af" if abs(dx) >= 0.9 else "ffc37a"
            g.box(sx, sy, r * span, 4, color, 0.72 * strength)
            if span > 1:
                g.box(sx + r * span * 0.28, sy - 4, r * span * 0.46, 4, color, 0.40 * strength)


# Key out only the flat sky of the painted panorama. The towers, far hills
# and the changing construction silhouette all occlude the disc and its halo.
# Work at the art's native resolution before the camera and wave passes.
TONE = sk.RuntimeEffect.MakeForShader("""
    uniform shader art;
    uniform float3 key;
    uniform float2 light;
    uniform float strength;
    uniform float4 camera;
    uniform float2 sun;
    half4 main(float2 p) {
        float3 c = art.eval(p).rgb;
        float3 df = abs(c - key);
        float alpha = smoothstep(0.031, 0.092, max(df.r, max(df.g, df.b)));
        alpha = mix(1.0, alpha, strength * (1.0 - smoothstep(319.0, 340.0, p.y)));
        float value = dot(c, float3(0.225, 0.68, 0.095));
        float water = smoothstep(342.0, 350.0, p.y);
        float3 dawn = c * float3(1.05, 0.945, 0.798)
                      + float3(0.035, 0.003, 0.048)
                      + value * float3(0.128, 0.037, 0.0);
        float3 dusk = c * float3(0.82, 0.56, 0.574)
                      + float3(0.076, 0.021, 0.098)
                      + value * value * float3(0.54, 0.114, 0.002);
        dusk += water * value * float3(0.187, 0.062, 0.067);
        float3 color = mix(mix(c, dawn, light.x), dusk, light.y);
        // A golden slope on the hills follows the sun across both camera moves.
        float dx = mix(camera.y, camera.z, saturate((p.x - 703.0) / 766.0));
        float screen = p.x * camera.x + dx;
        float dist = abs(screen - sun.x) * camera.w;
        float haze = (1.0 - smoothstep(0.0, 1.0, dist)) * sun.y;
        float depth = saturate((c.b - c.r) * 1.7) * smoothstep(0.23, 0.65, value);
        float sunset = light.x * 0.72 + light.y;
        color += haze * (0.18 + depth) * float3(0.27, 0.125, 0.02) * sunset;
        color += haze * value * float3(0.11, 0.069, 0.026) * water * sunset;
        return half4(saturate(color) * alpha, alpha);
    }
""")


@lru_cache(maxsize=1)
def panorama():
    return Canvas(2172, 400)


def illuminate(src, t, n, tall, z, left, right):
    if t >= 29.78:
        return src
    light = warmth(t)
    # With the sun overhead, the ungraded panorama is shared across frames.
    if not n and not any(light):
        return light_pass(src, n, light, 1.0, None)
    x, y, r = sun(t, tall)
    altitude = ramp(y, 680 if tall else 470, 1490 if tall else 810)
    haze = altitude * (1 - ramp(t, 28.65, 29.39))
    view = (z, left, right, 1 / (r * 5.4)), (float(x), haze), 1080 if tall else 1920
    return light_pass(src, n, light, 1 - ramp(t, 29.60, 29.78), view)


@lru_cache(maxsize=1)
def light_pass(src, n, light, strength, view):
    g = panorama()
    effect = sk.RuntimeShaderBuilder(TONE)
    effect.setChild("art", src.makeShader())
    effect.setUniform("key", [mix(a, b, n) / 255 for a, b in zip((202, 241, 254), (1, 26, 41))])
    effect.setUniform("light", list(light))
    effect.setUniform("strength", strength)
    x0, x1 = 0, g.w
    if view:
        camera, position, width = view
        effect.setUniform("camera", list(camera))
        effect.setUniform("sun", list(position))
        # Screen bounds plus a margin for the wave strips' sampling offsets.
        z, left, right, _ = camera
        x0 = max(0, int(-max(left, right) / z) - 16)
        x1 = min(g.w, int((width - min(left, right)) / z) + 16)
    else:
        effect.setUniform("camera", [1.0, 0.0, 0.0, 0.0])
        effect.setUniform("sun", [0.0, 0.0])
    # Skip the empty sky above the trees on static daylight sets.
    top = 120 if not n and light[1] == 0 else 0
    g.c.clear(0)
    g.box(x0, top, x1 - x0, g.h - top, sk.Paint(Shader=effect.makeShader(), BlendMode=sk.BlendMode.kSrc))
    return g.surface.makeImageSnapshot()


rng = Random(111)
WAVES = tuple((rng.uniform(-1, 1), rng.uniform(0.4, 1), rng.random() * TAU) for i in range(52))


def sun_glitter(g, t, line, tall):
    if t >= 29.39:
        return
    x, _, r = sun(t, tall)
    a, b = warmth(t)
    hot = a * 0.72 + b
    amount = (0.15 + 0.77 * hot) * (1 - ramp(t, 28.45, 29.39))
    color = interp("ffffe8", "ffcb69", hot)
    depth = g.h - line
    with g.clip(0, line, g.w, depth):
        with g.move(x, line, (1.0, max(0.45, depth / 231))):
            g.glow(0, 0, 272, color, amount * 0.37)
            g.glow(0, 0, 132, "ffe189", amount * 0.58)
        for i, (jitter, width, phase) in enumerate(WAVES):
            u = (i + 0.33) / len(WAVES)
            spread = 0.53 + u * 1.13
            sway = sin(t * 1.92 + phase) * r * 0.22
            px = x + r * jitter * spread + sway
            py = line + depth * u + 2 * sin(t * 2.5 + phase)
            blink = 0.55 + 0.45 * sin(t * 2.21 + 4.1 * phase)
            w = r * (1.43 - 0.68 * u) * width * (0.47 + blink * 0.68)
            opacity = amount * blink * (1 - 0.58 * u)
            g.box(px - w / 2, py, w, 4 if i % 3 else 6, color, opacity)
            if i % 5 == 1:
                g.box(px - w * 0.2, py, w * 0.52, 3, "fffbe3", opacity)
            if i % 9 == 4:
                g.star(px, py, 13 * blink, "fffce0", opacity)
