"""One 60 fps event sheet for text, key sounds, score and night effects."""

from bisect import bisect_right
from functools import lru_cache
from random import Random

BPM = 100
BEAT = 60 / BPM
# The arrival note, first billow and acceleration share this time base.
CONTACT = 14.56
SURGE = CONTACT + 0.12

# Two bars for the move onto the deck, the last question and the move back.
BRIDGE = 8 * BEAT
ACCEPT = 54 * BEAT
SEND = 57 * BEAT
PUSH = (29.88, 31.63)
PULL = (SEND, 60 * BEAT)
BASE_NIGHT = 36.0
NIGHT = BASE_NIGHT + BRIDGE
LENGTH = 51 + BRIDGE


def lake_time(t):
    """Keep the existing shoreline and title choreography on its own clock.

    Coast through the two extra bars at reduced speed, easing in and out so
    neither the waves nor the boat jump when the camera picks up the rider.
    """
    lead, span, edge = 29.8, 6.4, 0.85
    x = t - lead
    if x <= 0:
        return t
    if x >= span:
        return t - BRIDGE
    if x < edge:
        elapsed = 0.5 * x * x / edge
    elif x > span - edge:
        elapsed = span - edge - 0.5 * (span - x) ** 2 / edge
    else:
        elapsed = x - edge / 2
    return t - BRIDGE * elapsed / (span - edge)


# A beat offset and a stereo position for each firework.
SHOW = ((1, -0.42), (2, 0.42), (3, -0.04), (5, -0.52), (5, 0.52), (6, 0.0))

# Each pair is also a deliberate line break in the mobile composition.
ASK = (
    ("查一下禅道，", "湖畔小镇还差什么？"),
    ("先做任务 #108，", "风车和帆船怎么联动？"),
    ("按任务 #109 的图纸，", "建好东岸展馆。"),
    ("继续做任务 #112，", "天黑前完工。"),
    ("验收通过，", "把这三项任务标为完成。"),
)
START = (4, 10, 16, 22, 30 + 8 / 60 + BRIDGE, NIGHT)
EXITS = ((9.21, 9.76), (15.21, 15.76), (20.38, 20.91), (28.48, 28.96), (35.39 + BRIDGE, 35.76 + BRIDGE))
DURATION = (1.13, 1.18, 1.18, 1.04, 1.50)
TASKS = (
    ("#108", "让风车带动帆船"),
    ("#109", "搭建东岸三座展馆"),
    ("#112", "补齐建筑，点亮两岸"),
)
# Leave two beats to read the result while the melody continues.
# Use frame-aligned offsets for both the picture and the audio.
CHECKS = tuple(round((NIGHT - (len(TASKS) + 2 - i) * BEAT) * 60) / 60 for i in range(len(TASKS)))
CHECK_OFFSETS = tuple(t - START[4] for t in CHECKS)
# The final keystroke clears the next chime by four frames.
WAIT = BEAT + 4 / 60

SOURCES = (
    "需求 #86  ·  湖畔小镇",
    "已读取任务 #108 关联的需求 #86",
    "已从禅道读取施工图",
    "正在建设湖畔小镇",
    "正在更新禅道任务",
)
ANSWERS = (
    ("风车一转，", "帆船就借风加速。"),
    ("三座展馆沿湖排开，", "给双塔留出位置。"),
    ("西岸添一间小屋，", "东岸建起双塔。"),
    ("天一黑，", "窗灯和塔环就亮起来。"),
)


def keystrokes(text, start, stop, seed, person=False):
    # Human input has short groups and a pause at punctuation. Both tracks
    # use the first visible frame of each glyph as the acoustic onset.
    r = Random(seed)
    spans = []
    for i, c in enumerate(text[:-1]):
        weight = r.uniform(0.65, 1.30) if person else r.uniform(0.81, 1.18)
        if i % 4 == 2 and person:
            weight *= 1.28
        if c in "，。":
            weight *= 1.82 if person else 1.54
        if c == " " or text[i + 1] == " ":
            weight *= 0.66
        spans.append(weight)
    total = sum(spans)
    t = start
    result = [round(t * 60) / 60]
    for span in spans:
        t += span * (stop - start) / total
        result.append(round(t * 60) / 60)
    return tuple(result)


@lru_cache(None)
def question_keys(i):
    return keystrokes("".join(ASK[i]), 0.03, DURATION[i], 354 + i, True)


@lru_cache(None)
def reply_keys(j):
    a, b = ((1.72, 2.72), (1.72, 2.85), (1.72, 2.80), (4.72, 5.63))[j]
    return keystrokes("".join(ANSWERS[j]), a, b, 482 + j)


@lru_cache(None)
def row_keys(row, done):
    if done:
        end = CHECK_OFFSETS[row] - WAIT
        return keystrokes(TASKS[row][1], end - 0.36, end, 772 + row)
    start = 1.79 + row * BEAT
    return keystrokes(TASKS[row][1], start, start + 0.48, 772 + row)


def revealed(events, time):
    return bisect_right(events, time + 1e-6)


def typing():
    for i, t in enumerate(START[:-1]):
        for event, char in zip(question_keys(i), "".join(ASK[i]), strict=True):
            if char != " ":
                yield round(((ACCEPT if i == 4 else t) + event) * 60) / 60, True, char
        if i in (0, 4):
            for k, (_, title) in enumerate(TASKS):
                for event, c in zip(row_keys(k, i == 4), title, strict=True):
                    yield round((t + event) * 60) / 60, False, c
        else:
            for k in (2, 3) if i == 3 else (i - 1,):
                for event, c in zip(reply_keys(k), "".join(ANSWERS[k]), strict=True):
                    yield round((t + event) * 60) / 60, False, c
