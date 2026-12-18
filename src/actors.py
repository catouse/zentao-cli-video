"""Pixel art and motion primitives for a conversation with an agent."""

from math import pi, sin

from graphics import (
    MINT,
    NAVY,
    WHITE,
    clamp,
    length,
    mix,
    out,
    pop,
    ramp,
    window,
)
from rider import AVATAR, COLORS
from timing import (
    ACCEPT,
    ANSWERS,
    ASK,
    BEAT,
    CHECK_OFFSETS,
    EXITS,
    SEND,
    SOURCES,
    START,
    TASKS,
    question_keys,
    reply_keys,
    revealed,
    row_keys,
)


def check(g, x, y, s, color=MINT):
    g.cells(
        """
.........XX
........XXX
.......XXX.
XX....XXX..
XXX..XXX...
.XXXXXX....
..XXXX.....
...XX......
""",
        x - 5 * s,
        y - 4 * s,
        s,
        {"X": color},
    )


TEAL = "07778d"
SLATE = "496780"
COMPLETED = "01795b"
PAPER = "fbfeff"


def avatar(g, x, y):
    """The human looks left towards the conversation."""
    with g.move(x - 56, y - 56):
        g.panel(0, 5, 112, 112, "092a42", 7, 3, 0.23)
        g.panel(0, 0, 112, 112, "ffffff", 7, 3)
        g.panel(6, 6, 100, 100, "ffcf86", 6, 3)
        g.cells(AVATAR, 8, 9, 6, COLORS)


def acceptance_pose(t, tall, x, y, width):
    """Start at the laptop, rise beside the face, then dock at the chat avatar."""
    clock = t + ACCEPT
    appear = out((t + 0.23) / 0.29)
    dock = ramp(clock, SEND, SEND + 1.62)
    left, py, scale = (194, 700, 0.98) if tall else (1017, 375, 0.795)
    keyboard = (721, 1196) if tall else (1138, 711)
    across = appear**2 if tall else appear
    arc = 162 * sin(pi * appear) if tall else 0
    scale = mix(scale * (0.20 + 0.80 * appear), 1.0, dock)
    scale *= 1 + 0.026 * window(clock, SEND, SEND + 0.28, 0.14)
    # The temporary anchor is the left edge of the speech bubble. The
    # existing conversation is right-aligned, including the final portrait.
    inset = 50 if tall else -6
    near_x = mix(keyboard[0], left, across) + (width + inset) * scale
    # Clear the moon before the portrait pops back into the conversation.
    across = dock if tall else ramp(clock, SEND + 0.17, SEND + 1.23)
    px = mix(near_x, x, across)
    py = mix(mix(keyboard[1], py, appear) - arc, y, dock) - (56 if tall else 66) * sin(pi * dock)
    portrait = pop((clock - SEND - (0.67 if tall else 0.97)) / 0.48, 0.87)
    return px, py, scale, portrait, dock


def question(g, index, t, tall, night=False):
    """Reveal an instruction in the same right-aligned bubble on each turn."""
    if t < -0.24:
        return
    size = 55 if tall else 58
    lines = ASK[index] if tall else ["".join(ASK[index])]
    w = max(length(s, size, 680) for s in lines) + 97
    h = 144 + len(lines[1:]) * 82
    if tall:
        x, cy = 945, 419
    else:
        x, cy = (1484 if index == 4 else 1635), 153
    p = pop((t + 0.23) / 0.48, 0.66)
    color = "b4edff" if night else "0c3b5e"
    ink = NAVY if night else WHITE
    a = ramp(t, -0.23, 0.08)
    if a == 0:
        return
    if index == 4:
        x, cy, scale, show, dock = acceptance_pose(t, tall, x, cy, w)
    else:
        cy += (1 - p) * 62
        scale, show, dock = 0.89 + 0.11 * p, 1, 1
    with g.move(x, cy, scale, a=a):
        if show > 0:
            with g.move(43 if tall else 108, 0, show, a=clamp(show)):
                avatar(g, 0, 0)
        right = 6 if not tall else -50
        xx = right - w
        if index == 4 and dock < 1:
            g.panel(xx - 4, -h / 2 - 4, w + 8, h + 8, "0a3151", 10, 3, 0.71 * (1 - dock))
        g.panel(xx, -h / 2 + 9, w, h, "031f39", 10, 3, 0.21)
        g.panel(xx, -h / 2, w, h, color, 10, 3)
        if index == 4 and dock < 0.45:
            f = 1 - ramp(dock, 0.04, 0.45)
            if tall:
                for j in range(4):
                    g.box(xx + 268 + j * 10, h / 2 - 2 + j * 10 * f, 74 - j * 20, 12 * f, color)
            else:
                for j in range(3):
                    g.box(xx + 3 - (14 + 10 * j) * f, -24 + 10 * j, 14 * f, 54 - 20 * j, color)
        pointer = ramp(dock, 0.36, 0.65) if tall else ramp(dock, 0.56, 0.78)
        for j in range(3):
            g.box(right + j * 10 * pointer - 3, -24 + 10 * j, 14 * pointer, 54 - 20 * j, color)
        n = revealed(question_keys(index), t)
        for i, line in enumerate(lines):
            y = (i - (len(lines) - 1) / 2) * 82
            s = line[: max(0, n)]
            dx = g.txt(s, xx + 49, y, size, ink, 680)
            if 0 <= n < len(line):
                g.box(xx + 53 + dx, y - size * 0.49, 4, size, ink, 0.8)
            n -= len(line)


def robot_icon(g, x, y, v):
    """Draw the 19 by 17 robot on the same pixel grid during the whole blink."""
    # The antenna and the side sensors share the outline color with the eyes.
    step = 4
    left, top = x + 30 - 9.5 * step, y - 8.5 * step
    g.cells(
        """
........NNN........
........NaN........
........NNN........
.........N.........
.........N.........
....NNNNNNNNNNN....
...NNWWWWWWWWWNN...
..NNWWWWWWWWWWcNN..
..NWWWWWWWWWWWWcN..
N.NWWWWWWWWWWWWcN.N
N.NWWWWWWWWWWWWcN.N
N.NWWWWWWWWWWWWcN.N
N.NWWWWWWWWWWWWcN.N
N.NWcccccccccccbN.N
..NNcbbbbbbbbbbNN..
...NNsssssssssNN...
....NNNNNNNNNNN....
""",
        left,
        top,
        step,
        {"N": NAVY, "a": "65deee", "W": WHITE, "c": "d9f4fc", "b": "b7ebfb", "s": "8bd0ed"},
    )
    # Close to one row and open again without any subpixel deformation.
    rows = 3 - round(2 * window(v, 1.60, 1.78, 0.074))
    for col in (5, 11):
        g.box(left + col * step, top + (9 if rows == 3 else 10) * step, 3 * step, rows * step, NAVY)


def bounce(g, t, x, y, color):
    for j in range(3):
        a = (sin(t * 10 - 1.18 * j) + 1) / 2
        g.panel(x + 33 * j, y - 7 * a, 17, 17, color, 3, 1, 0.4 + 0.6 * a)


def pending(g, x, y, elapsed, remaining):
    # A one-beat sweep of eight square lamps. The ring slides into the
    # tick's position just before the music hits, leaving room for the text.
    offsets = ((0, -17), (12, -12), (17, 0), (12, 12), (0, 17), (-12, 12), (-17, 0), (-12, -12))
    x = round(x - 68 * ramp(remaining, 0.16, 0.01))
    head = 8 * elapsed / BEAT
    for k, (dx, dy) in enumerate(offsets):
        trail = (head - k) % 8
        power = (1 - trail / 8) ** 1.50
        size = 8 + 2 * int(power > 0.62)
        g.box(x + dx - size / 2, round(y) + dy - size / 2, size, size, TEAL, 0.18 + 0.82 * power)


def checklist(g, v, tall, w, done):
    pad = 51 if tall else 64
    top, step = (239, 123) if tall else (163, 94)
    for i, (key, name) in enumerate(TASKS):
        events = row_keys(i, done)
        p = out((v - events[0] + 0.12) / 0.24)
        if not p:
            continue
        y = top + i * step + 23 * (1 - p)
        right = w - pad
        g.box(pad, y - step * 0.5, w - 2 * pad, 2, "d6e7f0", p)
        g.txt(key, pad, y, 43 if tall else 47, TEAL, 765, a=p)
        written = revealed(events, v)
        g.txt(name[:written], pad + (137 if tall else 186), y, 48 if tall else 54, NAVY, 687, a=p)
        if written < len(name):
            continue
        if not done:
            g.txt("未开始", right, y, 39 if tall else 41, "56728b", 534, "right", a=p)
            continue
        remaining = CHECK_OFFSETS[i] - v
        if remaining > 1e-6:
            pending(g, right - 86, y, v - events[-1], remaining)
            continue
        # Both the tick and text are legible on the very first beat frame.
        pulse = 1 + 0.21 * window(-remaining, 0, 0.22, 0.10)
        check(g, right - 154, y, 3.6 * pulse, "009464")
        g.txt("已完成", right, y, 39 if tall else 41, COMPLETED, 682, "right")


def response(g, v, tall, w, i):
    # Keep the waterfront clear of text, even during close-ups.
    pad = 53 if tall else 65
    for j in [2, 3] if i == 3 else [i - 1]:
        reveal = out((v - 1.58) / 0.39)
        if i == 3:
            reveal *= 1 - ramp(v, 4.34, 4.64) if j == 2 else ramp(v, 4.62, 4.96)
        if not reveal:
            continue
        lines = ANSWERS[j] if tall else ["".join(ANSWERS[j])]
        count = revealed(reply_keys(j), v)
        size = 59 if tall else 57
        for k, line in enumerate(lines):
            y = (207 if tall else 164) + 84 * k
            width = g.txt(line[: max(0, count)], pad, y, size, NAVY, 686, a=reveal)
            if 0 <= count < len(line) and v > reply_keys(j)[0] - 0.06:
                g.box(pad + width + 4, y - 0.43 * size, 4, 0.88 * size, TEAL, 0.66 * reveal)
            count -= len(line)


def answer(g, v, tall, i):
    listing = i in (0, 4)
    if tall:
        x, y, w, h = 65, 642, 936, 577 if listing else 376
    else:
        if listing:
            x, y, w, h = 208, 286, 1250, 414
        else:
            x = 567 if i == 1 else 446 if i == 3 else 139
            y = 270
            w = 899 if i == 1 else 1140 if i == 2 else 1028
            h = 239
    p = pop((v - 1.195) / 0.41, 0.64)
    if p <= 0:
        return
    with g.move(x, y + 60 * (1 - p), 0.97 + 0.03 * p, a=ramp(v, 1.195, 1.40)):
        a = out((v - 1.36) / 0.56)
        hh = mix(134, h, a)
        width = mix(294, w, a)
        g.panel(0, 11, width, hh, "07304b", 10, 3, 0.31)
        g.panel(0, 0, width, hh, PAPER, 10, 3)
        for j in range(3):
            g.box(-12 * (j + 1), 44 + j * 11, 14, 61 - j * 22, PAPER)
        pad = 51 if tall else 64
        cy = 85 if tall else 65
        robot_icon(g, pad, cy, v)
        if v < 1.71:
            with g.move(a=1 - ramp(v, 1.46, 1.71)):
                bounce(g, v, pad + 101, cy - 6, TEAL)
        with g.clip(0, 0, width, hh):
            if v > 1.53:
                caption = SOURCES[i]
                ink = SLATE
                if i == 3 and v > 4.58:
                    caption = "正在调试两岸灯光"
                ca = ramp(v, 1.53, 1.78)
                if i == 3:
                    ca *= 1 - ramp(v, 4.40, 4.58) if v <= 4.58 else ramp(v, 4.58, 4.85)
                if i == 4:
                    delta = v - CHECK_OFFSETS[-1]
                    if delta < -1e-6:
                        ca *= 1 - ramp(delta, -0.11, 0)
                    else:
                        caption = "三项任务已同步到禅道"
                        ink = COMPLETED
                        ca *= ramp(delta, -0.02, 0.095)
                g.txt(caption, pad + 92, cy, 37 if tall else 39, ink, 602, a=ca)
            if listing:
                checklist(g, v, tall, w, i == 4)
            else:
                response(g, v, tall, w, i)


def dialogue(g, t, tall):
    for i in range(5):
        v = t - round(START[i] * 60) / 60
        elapsed = t - ACCEPT if i == 4 else v
        if elapsed < -0.23 or t >= START[i + 1] - 0.21:
            continue
        leave = ramp(t, *EXITS[i])
        if leave >= 1:
            continue
        with g.move(0, -84 * leave, a=1 - leave):
            question(g, i, elapsed, tall, i == 4)
            answer(g, v, tall, i)


def guide(g, t, tall):
    q = pop((t - 0.46) / 0.57, 0.48)
    if q <= 0:
        return
    with g.move(540 if tall else 960, (888 if tall else 543) + 50 * (1 - q), q, a=clamp(q)):
        if tall:
            g.txt("扫码查看接入指南", 0, -236, 61, NAVY, 710, "center")
            g.img("guide", -185, -104, 370)
            g.txt("zentao-cli.pages.dev", 0, 375, 52, NAVY, 740, "center")
        else:
            g.img("guide", -472, -167, 333)
            g.txt("扫码查看接入指南", -61, -56, 66, NAVY, 740)
            g.txt("zentao-cli.pages.dev", -61, 66, 52, "1b5777", 710)
