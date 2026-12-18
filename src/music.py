"""Wind on the Lake. Original pulse-channel score and synced cues at 48 kHz."""

import sys
from math import pi, sqrt
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

from timing import BEAT, BPM, BRIDGE, CHECKS, CONTACT, LENGTH, NIGHT, SEND, SHOW, typing

RATE = 48000
STEP = BEAT / 4
BAR = BEAT * 4
BARS = 23
N = round((BARS * 4 + 1) * 60 / BPM * RATE)
assert N == round(LENGTH * RATE)
TAU = 2 * pi
rng = np.random.default_rng(1746)


def bus():
    return np.zeros((N, 2), dtype=np.float32)


mel, answer, chords, bass, drums, fx, air, bells, keys = [bus() for _ in range(9)]
duck = np.ones(N, dtype=np.float32)
# A shift-register sequence at variable divider rates for the noise channel.
bits = signal.max_len_seq(15)[0].astype(np.float64) * 2 - 1


def clock(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def note(name):
    if not isinstance(name, str):
        return name
    return 12 * (1 + int(name[-1])) + (
        "C",
        "C#",
        "D",
        "D#",
        "E",
        "F",
        "F#",
        "G",
        "G#",
        "A",
        "A#",
        "B",
    ).index(name[:-1])


def hz(n):
    return 440 * 2 ** ((note(n) - 69) / 12)


def add(track, at, y, gain, pan=0):
    first = round(at * RATE)
    length = min(len(y), N - first)
    if length <= 0:
        return
    y = y[:length] * gain
    track[first : first + length, 0] += sqrt(1 - pan) * y
    track[first : first + length, 1] += sqrt(1 + pan) * y


def filt(y, cutoff, kind="low", order=2):
    return signal.sosfilt(signal.butter(order, cutoff, kind, fs=RATE, output="sos"), y, axis=0)


def edge(t, length, start=0.001, end=0.006):
    return np.minimum(1, t / start) * np.clip((length - t) / end, 0, 1)


def sequence(t, rate):
    start = rng.integers(len(bits))
    return bits[(start + np.floor(t * rate).astype(int)) % len(bits)]


def blep(x, step):
    # Band-limit the hard edges of a pulse without blurring its attack.
    a = 1 - np.minimum(1, x / step)
    b = 1 - np.minimum(1, (1 - x) / step)
    return b * b - a * a


def pulse(p, step, duty):
    a = p % 1
    v = (a < duty) * 2.0 - 2 * duty
    return (v + blep(a, step) - blep((a - duty) % 1, step)) * (0.87 / np.sqrt(4 * duty * (1 - duty)))


def triangle(p):
    x = np.floor(p * 32) % 32
    return (np.minimum(x, 31 - x) - 7.5) / 7.5


def chip(track, at, n, dur, gain, pan=0, duty=0.25, voice="reed", slide=0, glide=0):
    n = note(n)
    t = clock(dur)
    bend = slide * np.maximum(0, 1 - t / 0.037) ** 2 + glide * (t / dur)
    if voice == "reed":
        bend += np.minimum(0.084, np.maximum(0, (t - 0.17) * 0.66)) * np.sin(TAU * 4.75 * t)
    f = hz(n) * np.exp2(bend / 12)
    step = f / RATE
    p = np.cumsum(step)
    if voice == "bass":
        y = triangle(p + 0.24) * 0.88 + 0.20 * np.sin(TAU * p)
        y += (0.19 * triangle(2 * p + 0.24) + 0.110 * triangle(4 * p + 0.24)) * np.exp(-t * 4.6)
        amp = (0.47 + 0.53 * np.exp(-t * 8)) * edge(t, dur, 0.005, 0.078)
    elif voice == "bell":
        y = (
            0.94 * triangle(p + 0.24)
            + 0.26 * triangle(p * 2 + 0.24)
            + 0.16 * pulse(p, step, 0.25) * np.exp(-t * 16)
        )
        amp = (0.8 * np.exp(-t * 11) + 0.2 * np.exp(-t * 3)) * edge(t, dur, 0.0018, 0.05)
    elif voice == "reed":
        # One band-limited pulse and a rounded 4-bit wave share the lead.
        # A short, soft attack leaves space for the sound of the key caps.
        y = 0.53 * pulse(p, step, duty) + 0.49 * triangle(p + 0.24) + 0.12 * np.sin(TAU * p)
        amp = 0.37 + 0.45 * np.exp(-t * 3.9) + 0.18 * np.exp(-t * 37)
        amp *= edge(t, dur, 0.010, min(0.077, dur * 0.27))
    elif voice == "tine":
        y = 0.88 * triangle(p + 0.24) + 0.22 * pulse(p, step, duty) * np.exp(-t * 9)
        y += 0.15 * np.sin(TAU * p * 2.002) * np.exp(-t * 5.7)
        amp = (0.75 * np.exp(-t * 2.5) + 0.25 * np.exp(-t * 13)) * edge(t, dur, 0.009, 0.11)
    elif voice == "pluck":
        y = pulse(p, step, duty) * 0.76 + 0.32 * triangle(p + 0.24)
        amp = (0.26 * np.exp(-t * 3.1) + 0.74 * np.exp(-t * 15)) * edge(t, dur, 0.004, 0.026)
    else:
        raise ValueError(voice)
    add(track, at, y * amp, gain, pan)


def parse(row):
    cells = row.replace("|", " ").split()
    assert len(cells) == 16, row
    for j, token in enumerate(cells):
        if token in (".", "-"):
            continue
        k = j + 1
        while k < len(cells) and cells[k] == "-":
            k += 1
        yield j, note(token), k - j


def swing(j):
    return STEP * (j + (0.115 if j % 2 else 0))


# Sixteen cells per bar. A dash ties a note forward, a dot leaves space.
# The six-note hook returns with a new ending as the town gains buildings.
HOOK = "D5 - . A4 | D5 - F#5 - | - . E5 - | D5 - - ."
REPLY = "B4 - . F#4 | B4 - D5 - | - . C#5 - | B4 - - ."
SCORE = (
    ("D6", "theme", HOOK),
    ("Bm7", "theme", REPLY),
    ("Gmaj7", "talk", ". . G4 - | B4 - - . | D5 - - - | A4 - B4 -"),
    ("A9", "talk", "C#5 - - . | B4 - A4 - | - - . . | E4 - A4 -"),
    ("D6", "talk", "D5 - . . | . . A4 - | D5 - E5 - | F#5 - - ."),
    ("Gmaj7/A9", "turn", "G5 - - . | D5 - B4 - | A4 - - - | . . C#5 -"),
    ("Bm7", "theme", REPLY),
    ("Gmaj7", "talk", "B4 - - - | . . G4 - | D5 - - . | B4 - - ."),
    ("D6", "turn", "A4 - . F#4 | A4 - D5 - | - . E5 - | F#5 - - -"),
    ("A9", "talk", "E5 - - - | . . C#5 - | B4 - - . | A4 - - ."),
    ("Gmaj7", "talk", "B4 - - . | A4 - G4 - | - - . . | D4 - G4 -"),
    ("Bm7/A9", "turn", "F#4 - . . | B4 - D5 - | C#5 - - . | A4 - - -"),
    ("D6", "dusk", ". . . . | . . . . | F#5 - - - | E5 - D5 -"),
    # On deck. Leave the downstroke of Return clear for the send chime.
    ("Gmaj7", "dusk", "B4 - - . | D5 - - - | . . . . | B4 - - ."),
    ("A9", "dusk", "A4 - - . | . . . . | E5 - - . | C#5 - - ."),
    ("Bm7", "dusk", "B4 - - . | F#4 - - - | . . . . | B4 - - ."),
    ("Gmaj7/A9", "dusk", "D5 - - . | E5 - - . | D5 - - . | C#5 - A4 -"),
    ("D6", "sky", "A4 - - - | D5 - - - | F#5 - - - | A5 - - -"),
    ("Gmaj7/A7s", "sky", "G5 - - - | B4 - - - | D5 - - - | - . C#5 -"),
    ("D6", "theme", HOOK),
    ("Bm7", "theme", "B4 - . F#4 | B4 - D5 - | - . E5 - | F#5 - - ."),
    ("Gmaj7/A9", "turn", "G5 - - . | F#5 - D5 - | E5 - - . | C#5 - A4 -"),
    ("D6", "home", "D5 - - . | A4 - . . | D5 - - - | - - - -"),
)
assert len(SCORE) == BARS
assert 17 * BAR == NIGHT
# Root, fifth and three upper voices. Keep the thirds clear of the bass.
HARMONY = {
    "D6": ("D2", "A2", "F#3", "B3", "A4"),
    "Gmaj7": ("G2", "D3", "B3", "F#4", "A4"),
    "A9": ("A2", "E3", "G3", "C#4", "B4"),
    "Bm7": ("B2", "F#3", "A3", "D4", "F#4"),
    "A7s": ("A2", "E3", "G3", "D4", "A4"),
}


def tune(i):
    _, style, line = SCORE[i]
    for j, n, length in parse(line):
        at = i * BAR + swing(j)
        held = length * STEP
        dur = held * (0.88 if length < 3 else 0.98)
        amp = 0.144 if j == 0 else (0.133 if j % 2 == 0 else 0.110)
        if n >= 79:
            amp *= 0.88
        if any(abs(at - check) < 1e-6 for check in CHECKS):
            amp *= 0.76
        if style in ("dusk", "sky"):
            # In the open night sky the beat moves to two bell channels.
            chip(mel, at, n, held + 0.40, amp * 1.20, -0.055, voice="tine")
            chip(mel, at, n - 12, held + 0.18, amp * 0.53, 0.08, 0.5, "reed")
            chip(answer, at + 0.006, n, held + 0.14, amp * 0.46, 0.21, voice="bell")
            if style == "sky" and j in (0, 4, 8, 12):
                chip(answer, at + 0.008, n + 12, 0.44, amp * 0.29, -0.20, voice="bell")
            continue
        if style == "talk":
            amp *= 0.79
        if style == "home" and j == 8:
            dur = 1.55
        bend = -0.58 if j == 0 and style in ("turn", "theme") else 0
        duty = 0.5 if i in (0, 3, 4, 6, 9, 10, 19, 21, 22) else 0.25
        chip(mel, at, n, dur, amp, -0.06, duty, "reed", bend)
        chip(mel, at + 0.005, n, max(0.29, dur + 0.17), amp * 0.40, 0.10, voice="bell")
        if j in (0, 6, 12) and length >= 2 and style in ("theme", "turn", "home"):
            chip(answer, at + 0.008, n - 12, dur + 0.14, amp * 0.46, 0.25, 0.5, "tine")
        if i in (19, 20, 21) and length > 2:
            third = n - (4 if n in (note("F#5"), note("B4")) else 3)
            chip(answer, at + 0.012, third, dur, 0.042, 0.42, 0.5, "reed")


def backing(i):
    at = i * BAR
    changes, style, _ = SCORE[i]
    quiet = style in ("sky", "dusk")
    split = "/" in changes
    awake = style in ("theme", "turn")
    for half, name in enumerate(changes.split("/")):
        r, f, *upper = HARMONY[name]
        pos = at + half * BAR / 2
        # Loose, finger-played blocks with just a few offbeat responses.
        for j, n in enumerate(upper):
            dur = 1.14 if split else 1.89
            if style == "home":
                dur = 2.13
            chip(
                chords,
                pos + 0.024 * j,
                n,
                dur,
                (0.072, 0.069, 0.055)[j],
                (-0.42, 0.46, -0.14)[j],
                0.25,
                "tine",
            )
        # A quiet answering phrase in the space between the lead notes.
        for step, n in {
            0: ((10, "A4"), (14, "F#4")),
            3: ((9, "G4"), (11, "E4")),
            6: ((10, "F#4"), (14, "D4")),
            8: ((10, "A4"), (14, "D5")),
            12: ((6, "A4"), (10, "D5")),
            17: ((6, "A4"), (10, "D5"), (14, "F#5")),
            19: ((10, "A4"), (14, "F#4")),
            20: ((10, "F#4"), (14, "D4")),
        }.get(i, ()):
            chip(answer, pos + swing(step) + 0.01, n, 0.54, 0.042, 0.39, 0.25, "tine")
        if style == "home":
            for j, n in enumerate(["F#3", "A3", "D4", "F#4", "A4"]):
                chip(
                    chords,
                    pos + 1.2 + j * 0.055,
                    n,
                    1.62 - 0.05 * j,
                    0.063,
                    (-1) ** j * 0.38,
                    voice="tine",
                )
        else:
            accents = (6,) if split else ((6, 12) if awake else (8,))
            if i in (13, 15):
                accents = ()
            for step in accents:
                for j in (0, 1, 2):
                    gain = (0.033, 0.030, 0.024)[j] * (0.90 if awake else 0.77)
                    chip(
                        chords,
                        pos + swing(step) + 0.018 * j + 0.018,
                        upper[j],
                        0.39 if awake else 0.6,
                        gain,
                        (0.27, -0.38, 0.48)[j],
                        0.5,
                        "tine" if quiet else "pluck",
                    )
        if split:
            bassline = ((0, r, 5.8), (6, f, 1.66)) if awake else ((0, r, 7.6),)
        elif style == "home":
            bassline = ((0, r, 6.9), (8, r, 10.4))
        elif awake:
            bassline = ((0, r, 5.4), (6, f, 1.74), (8, note(r) + 12, 3.35), (12, f, 3.15))
        elif quiet:
            bassline = ((0, r, 7.8), (8, f, 6.5))
        else:
            bassline = ((0, r, 6.45), (8, f, 3.32), (12, r, 3.2))
        for step, n, span in bassline:
            gain = 0.195 if step == 0 else (0.132 if n == f else 0.149)
            chip(bass, pos + swing(step), n, span * STEP, gain, 0, voice="bass")


def kick(at, vol):
    t = clock(0.246)
    p = 61 * t + 1.55 * (1 - np.exp(-t * 47)) + 0.23 * (1 - np.exp(-t * 336))
    body = 0.91 * np.sin(TAU * p) + 0.18 * triangle(p + 0.24)
    y = body * np.exp(-t * 15) + 0.11 * sequence(t, 9280) * np.exp(-t * 236)
    add(drums, at, y * edge(t, 0.246, 0.0016, 0.038), 0.285 * vol)
    i = round(at * RATE)
    duck[i : i + len(t)] = np.minimum(duck[i : i + len(t)], 1 - 0.32 * vol * np.exp(-24 * t))


def rim(at, vol):
    t = clock(0.16)
    p = 227 * t + 0.78 * (1 - np.exp(-t * 109))
    sound = 0.92 * np.sin(TAU * p) * np.exp(-t * 43) + 0.34 * triangle(530 * t + 0.24) * np.exp(-t * 68)
    noise = filt(sequence(t, 11675), [700, 5400], "band")
    sound += 0.92 * noise * np.exp(-t * 31)
    add(drums, at, sound * edge(t, 0.16, 0.0009, 0.022), 0.088 * vol, 0.14)


def brush(at, vol, pan):
    t = clock(0.10)
    noise = filt(sequence(t, 23861), [4600, 9300], "band")
    add(drums, at, noise * edge(t, 0.10, 0.003, 0.019) * np.exp(-t * 43), 0.036 * vol, pan)


def rhythm(i):
    at = i * BAR
    _, style, _ = SCORE[i]
    if style in ("sky", "dusk"):
        return
    if style == "home":
        kick(at, 0.70)
        kick(at + BEAT * 2, 0.58)
        return
    awake = style in ("theme", "turn")
    kick(at, 0.94 if awake else 0.74)
    kick(at + BEAT * 2, 0.65 if awake else 0.48)
    for j in (4, 12):
        rim(at + swing(j) + 0.022, 0.96 if awake else 0.62)
    for j in (2, 6, 10, 14) if awake else (2, 10):
        brush(at + swing(j) + 0.025, (0.92 if j % 8 == 2 else 0.62), -0.28 if j < 8 else 0.27)


# Foley lives on its own bus so the instrumental can also be exported by itself.
def wind(at, dur, gain, pan=0):
    t = clock(dur)
    p = t / dur
    curve = np.sin(pi * p) ** 2.4
    stream = rng.normal(0, 1, len(t))
    y1 = filt(stream, [210, 860], "band")
    y2 = filt(stream, [940, 3050], "band")
    y = (y1 * (1 - p) + 0.55 * y2 * p) * curve
    i = round(at * RATE)
    fx[i : i + len(t), 0] += gain * y * (1 + pan * (0.5 - p))
    fx[i : i + len(t), 1] += gain * y * (1 + pan * (p - 0.5))


def click(at, volume, pan):
    t = clock(0.052)
    y = sequence(t, 11290) + 0.9 * triangle(715 * t)
    add(fx, at, filt(y, 630, "high") * np.exp(-t * 183) * edge(t, 0.052, 0.00035), volume, pan)


def arc(at, n1, n2, duration, vol, pan=0):
    # Stepped pitch ramps are driven by a 120 Hz effect clock.
    t = clock(duration)
    u = np.floor(t * 120) / (duration * 120)
    f = hz(n1) * 2 ** ((note(n2) - note(n1)) * (1 - (1 - u) ** 2) / 12)
    d = f / RATE
    y = pulse(np.cumsum(d), d, 0.25)
    add(fx, at, y * edge(t, duration, 0.001, 0.015) * (0.9 - 0.67 * u), vol, pan)


def cue(at, notes, pan, level, spacing=0.069):
    for k, n in enumerate(notes):
        pos = at + spacing * k
        chip(fx, pos, n, 0.061 if k + 1 < len(notes) else 0.166, level * 0.62, pan, 0.5, "pluck")
        if k + 1 == len(notes):
            chip(fx, pos + 0.002, n, 0.348, level, pan * 0.80, voice="bell")


def keyboard():
    # Two materials share the same mechanism. Each press has a small contact
    # transient, a damped case resonance, and a much lighter return stroke.
    prng = np.random.default_rng(38472)
    previous = -1
    for i, (at, human, char) in enumerate(typing()):
        span = 0.095 if human else 0.076
        t = clock(span)
        j = prng.uniform(0.86, 1.14)
        pitch = (331 if human else 530) * j
        noise = prng.normal(size=len(t))
        keyup = prng.uniform(0.023, 0.034) if human else prng.uniform(0.014, 0.023)
        a = np.maximum(t - keyup, 0)
        tone = 0
        for ratio, level, decay in (
            (1, 0.56, 114),
            (2.36, 0.33, 159),
            (3.74, 0.20, 206),
            (5.82, 0.15, 258),
        ):
            f = pitch * ratio * prng.uniform(0.978, 1.022)
            phase = prng.uniform(-0.15, 0.13)
            tone += level * np.sin(TAU * (f * t + phase)) * np.exp(-t * decay)
        clack = filt(noise, [590 if human else 1160, 4800 if human else 6110], "band")
        snap = filt(noise, 8300, "low") * np.exp(-t * 712)
        d = np.maximum(t - (0.0026 if human else 0.0016), 0)
        down = tone + 0.74 * clack * np.exp(-t * 147) + 0.42 * snap
        down += (
            (1.12 * clack + 0.62 * np.sin(TAU * pitch * 1.5 * d))
            * np.exp(-d * 195)
            * np.minimum(1, d / 0.0004)
        )
        up = (
            (0.46 * np.sin(TAU * pitch * 2.17 * a) + 0.87 * clack)
            * np.exp(-a * 199)
            * np.minimum(a / 0.00035, 1)
        )
        y = down * (1 - np.exp(-t * 5800)) + (0.53 if human else 0.36) * up
        y = filt(y, 230, "high")
        y *= edge(t, span, 0.0002, 0.012)
        rms = np.sqrt(np.mean(y[:960] ** 2))
        gain = (0.034 if human else 0.0265) * prng.uniform(0.81, 1.08)
        if at - previous < 0.06:
            gain *= 0.84
        if at - previous > 0.18:
            gain *= 1.10
        elif i % 3 == 1:
            gain *= 0.83
        previous = at
        if char in ("。", "？", "，"):
            gain *= 1.1
        pan = prng.uniform(0.12, 0.28) if human else prng.uniform(-0.26, -0.13)
        add(keys, at, y, gain / rms, pan)


def dialogue_gain():
    # A smooth dip across each utterance, avoiding per-key level pumping.
    gain = np.ones(N, dtype=np.float32)
    phrases = []
    for at, human, _ in typing():
        if not phrases or at - phrases[-1][1] > 0.30 or human != phrases[-1][2]:
            phrases.append([at, at, human])
        else:
            phrases[-1][1] = at
    for start, end, human in phrases:
        a = round((start - 0.135) * RATE)
        b = round((end + 0.31) * RATE)
        time = np.arange(a, b) / RATE
        fade = np.minimum(
            np.clip(1 + (time - start) / 0.135, 0, 1), np.clip((end + 0.31 - time) / 0.25, 0, 1)
        )
        gain[a:b] = np.minimum(gain[a:b], 1 - (0.206 if human else 0.183) * np.sin(pi * 0.5 * fade) ** 2)
    return gain


def fireworks():
    # Small, diffuse bursts share their downbeats with the night melody.
    for i, (beat, pan) in enumerate(SHOW):
        at = NIGHT + beat * BEAT
        power = 0.74 if beat == 5 else (1.08 if i == 5 else 0.95)
        wind(at - 0.51, 0.51, 0.077 * power, pan)
        t = clock(0.52)
        f = (86 if i == 5 else 109) * rng.uniform(0.93, 1.06)
        phase = f * t + 1.63 * (1 - np.exp(-t * 61))
        color = filt(sequence(t, 9700), [320, 3400], "band")
        y = 0.84 * np.sin(TAU * phase) * np.exp(-t * 19) + 0.78 * color * np.exp(-t * 12)
        add(fx, at, y * edge(t, 0.52, 0.003, 0.05), 0.087 * power, pan * 0.66)
        # A small pitched glint follows the main impact in each shell.
        high = ("A5", "D6", "F#6", "D6", "G6", "A5")[i]
        chip(fx, at + 0.105, high, 0.5, 0.033 * power, pan, voice="bell")
        if i == 5:
            chip(fx, at + 0.24, "D6", 0.58, 0.038, -0.12, voice="bell")
        # Loose, tiny glittering pops follow the outward-moving embers.
        for j in range(12):
            p = at + rng.uniform(0.079, 0.528)
            t = clock(0.048)
            z = filt(sequence(t, 16900), [1900, 7000], "band") * np.exp(-t * 165)
            add(
                fx,
                p,
                z * edge(t, 0.048, 0.0005, 0.008),
                power * rng.uniform(0.008, 0.029),
                pan + rng.uniform(-0.26, 0.26),
            )


def completion_notes():
    # The soundtrack and the interface share one score and one clock.
    for at in CHECKS:
        bar = round(at / BEAT) // 4
        step = round((at - bar * BAR) / STEP)
        notes = {j: n for j, n, _ in parse(SCORE[bar][2])}
        assert abs(bar * BAR + swing(step) - at) < 1e-6
        yield at, notes[step]


def foley():
    for at, d, pan, vol in [
        (0, 0.59, 0.66, 0.094),
        (3.46, 0.54, 0.66, 0.094),
        (9.63, 0.84, -0.69, 0.075),
        (11.32, 0.87, -0.40, 0.092),
        (13.73, 1.33, 1.61, 0.326),
        (14.34, 1.10, 1.3, 0.126),
        (15.9, 1.53, 1.14, 0.086),
        (20.14, 1.11, -0.56, 0.071),
        (22.32, 1.24, -0.96, 0.094),
        (24.77, 1.23, 1.32, 0.131),
        (27.60, 1.73, -0.53, 0.107),
        (29.79, 0.54, 0.68, 0.076),
        (35.31 + BRIDGE, 0.75, -0.49, 0.093),
        (40.66 + BRIDGE, 0.73, -0.40, 0.123),
        (44.51 + BRIDGE, 1.21, -0.68, 0.188),
    ]:
        wind(at, d, vol * 0.79, pan)
    keyboard()
    fireworks()

    # A low key contact and an answering fourth as the message leaves the deck.
    click(SEND, 0.083, 0.19)
    chip(fx, SEND, "A3", 0.082, 0.093, 0.20, 0.50, "pluck")
    cue(SEND + 0.022, (76, 81), 0.12, 0.085, 0.095)
    wind(30.02, 1.55, 0.065, -0.70)
    wind(SEND + 0.09, 1.47, 0.065, 0.79)

    # Rotor blades, gust and sail.
    for j, n in enumerate((59, 62, 66)):
        chip(bells, 12.05 + j * 0.145, n, 0.103, 0.037, -0.48, 0.5, "pluck")
    arc(13.77, 55, 74, 0.143, 0.058, -0.48)
    for j, n in enumerate((67, 71, 74, 79)):
        chip(bells, 13.868 + j * 0.085, n, 0.139, 0.041, -0.49 + 0.17 * j, 0.125, "pluck")
    cue(CONTACT, (74, 79, 83), 0.24, 0.050, 0.067)
    # A double sound for each roof, panned to the corresponding bank.
    for at, n, pan in [
        (18.65, 69, 0.22),
        (19.70, 74, 0.35),
        (20.42, 79, 0.57),
        (24.75, 74, -0.43),
        (26.90, 74, 0.30),
        (27.48, 81, 0.52),
    ]:
        click(at - 0.02, 0.066, pan)
        chip(fx, at - 0.008, n - 12, 0.074, 0.067, pan, 0.5, "pluck")
        cue(at + 0.034, (n, n + 12), pan, 0.050, 0.056)
    # Light the windows in order from left to right.
    for j, (t, n) in enumerate(
        zip((28.72, 28.88, 29.04, 29.22, 29.36, 29.52, 29.69), (62, 66, 69, 74, 78, 81, 86), strict=True)
    ):
        chip(bells, t, n, 0.32, 0.078, 0.19 * j - 0.60, voice="bell")
        chip(bells, t, n, 0.112, 0.018, 0.18 * j - 0.59, 0.25, "pluck")
    # Accent the three actual melody notes as each status turns green.
    for at, n in completion_notes():
        click(at, 0.078, 0.22)
        chip(fx, at, n, 0.092, 0.073, 0.18, 0.50, "pluck")
        chip(fx, at, n + 12, 0.21, 0.061, 0.26, voice="bell")
        chip(fx, at + BEAT / 8, n + 12, 0.36, 0.132, 0.25, voice="bell")
        chip(fx, at + BEAT / 8, n + 12, 0.113, 0.052, 0.19, 0.25, "pluck")
    for j, n in enumerate((62, 66, 69, 74)):
        chip(bells, 41.21 + BRIDGE + 0.11 * j, n, 0.18, 0.035, -0.55 + 0.35 * j, 0.5, "pluck")
    cue(41.99 + BRIDGE, (66, 69, 74), 0.03, 0.045)
    for j, n in enumerate((62, 66, 69, 74)):
        chip(bells, 45.18 + BRIDGE + j * 0.095, n, 0.31, 0.044, 0.31 - j * 0.18, voice="bell")
    cue(45.89 + BRIDGE, (74, 81), 0.07, 0.037)
    for k, n in enumerate((74, 81, 86)):
        chip(
            bells, 50.463 + BRIDGE + 0.055 * k, n, 0.40, 0.055 - 0.010 * k, 0.33 * k - 0.34, voice="bell"
        )
    for at, d in [
        (0, 4.9),
        (10.27, 7.24),
        (17.58, 7.18),
        (27.2, 9.46 + BRIDGE),
        (34.8 + BRIDGE, 6.85),
        (44.5 + BRIDGE, 6.5),
    ]:
        t = clock(d)
        for pan in (-0.86, 0.86):
            y = filt(rng.normal(size=len(t)), [330, 2900], "band")
            y *= np.sin(pi * t / d) ** 0.62 * (0.78 + 0.22 * np.cos(TAU * (0.45 * t + 0.27 * pan)))
            add(air, at, y, 0.025 if at == 34.8 + BRIDGE else 0.012, pan)


def delay(x, seconds, gain, swap=True):
    k = round(seconds * RATE)
    result = np.zeros_like(x)
    result[k:] = x[:-k, :: -1 if swap else 1] * gain
    return result


def mix():
    # Use a short room and a light dotted-eighth echo for depth.
    lead = filt(mel, 3190)
    support = filt(chords + answer * 0.95, 3440)
    echo = delay(lead, STEP * 3, 0.153) + delay(lead, STEP * 6, 0.052, False)
    echo += delay(support, STEP * 3, 0.092)
    source = filt(lead + 0.70 * support, 3100)
    taps = np.zeros_like(source)
    for k, (dt, vol) in enumerate(
        ((0.023, 0.16), (0.036, 0.15), (0.057, 0.089), (0.078, 0.074), (0.111, 0.055), (0.149, 0.043))
    ):
        p = round(dt * RATE)
        taps[p:, k % 2] += vol * source[:-p, 1 - k % 2]
    y = (lead + support + filt(echo, 3040) + taps) * (0.84 + 0.16 * duck[:, None])
    y += filt(bass, 1700) * 0.898 * duck[:, None]
    y += filt(drums, 9300, order=3)
    y += filt(bells, 5110)
    return y


def master(y):
    x = filt(y, 35, "high")
    x = 0.81 * x + 0.19 * filt(x, 3650, order=1)
    x = np.tanh(x * 1.38)
    x = filt(x, 14200, order=3)
    x *= 0.87 / np.max(np.abs(x))
    x[:120] *= np.linspace(0, 1, 120)[:, None]
    x[-12000:] *= np.cos(np.linspace(0, pi / 2, 12000))[:, None] ** 2
    return x


def save(path, y):
    write(path, RATE, y.astype("float32"))
    peak = 20 * np.log10(abs(y).max())
    rms = 10 * np.log10((y**2).mean())
    print(f"{Path(path).name} peak {peak:.2f} dBFS, RMS {rms:.2f} dBFS")


if __name__ == "__main__":
    for bar in range(BARS):
        tune(bar)
        backing(bar)
        rhythm(bar)
    foley()
    score = mix()
    picture = score * dialogue_gain()[:, None]
    picture += filt(fx, 7400) + air + filt(keys, 8600)
    save(sys.argv[1], master(picture))
    if len(sys.argv) > 2:
        save(sys.argv[2], master(score))
