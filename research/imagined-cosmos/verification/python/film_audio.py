"""Original stereo cue for the growth comparator, synthesized from strings and impacts."""

from pathlib import Path
import wave
import numpy as np

RATE = 48000
DURATION = 45.0


def write_score(path):
    score = np.zeros((round(DURATION * RATE), 2), dtype=np.float64)
    rng = np.random.default_rng(74035)

    def place(start, sound, pan=0.0):
        i = round(start * RATE)
        count = min(len(score) - i, len(sound))
        if count <= 0:
            return
        angle = (pan + 1) * np.pi / 4
        score[i : i + count] += sound[:count, None] * np.array(
            [np.cos(angle), np.sin(angle)]
        )

    def note(t0, hz, duration, level, pan, bowed=False):
        t = np.arange(round(duration * RATE)) / RATE
        if bowed:
            env = (1 - np.exp(-t * 1.6)) * np.maximum(0, 1 - t / duration) ** 1.3
            sig = (
                np.sin(2 * np.pi * hz * t + 0.035 * np.sin(2 * np.pi * 4.1 * t))
                + 0.26 * np.sin(2 * np.pi * 2 * hz * t)
                + 0.07 * np.sin(2 * np.pi * 3 * hz * t)
            )
        else:
            env = (
                (1 - np.exp(-t * 155))
                * np.exp(-t * 2.7 / duration)
                * np.minimum(1, (duration - t) / 0.23)
            )
            sig = np.zeros_like(t)
            for partial, amp in enumerate((1, 0.47, 0.22, 0.13, 0.06, 0.04), 1):
                freq = hz * partial * (1 + 0.00019 * partial**2)
                sig += amp * np.sin(2 * np.pi * freq * t) * np.exp(-t * 0.25 * partial)
            sig *= 0.92 + 0.08 * np.cos(2 * np.pi * 1.17 * t)
        dry = level * env * sig
        place(t0, dry, pan)
        for dt, g, b in (
            (0.053, 0.14, -0.56),
            (0.123, 0.09, 0.69),
            (0.244, 0.05, -0.21),
        ):
            place(t0 + dt, dry * g, b)

    def latch(t0, bright, pan, level=0.13):
        t = np.arange(round(0.35 * RATE)) / RATE
        noise = rng.normal(0, 1, len(t))
        modes = sum(
            a * np.sin(2 * np.pi * f * bright * t) * np.exp(-t / d)
            for f, a, d in (
                (824, 0.48, 0.045),
                (1573, 0.28, 0.088),
                (2671, 0.20, 0.13),
                (4113, 0.08, 0.06),
            )
        )
        place(t0, level * (modes + 0.45 * noise * np.exp(-t / 0.005)), pan)

    def brush(t0, duration, level, pan):
        t = np.arange(round(duration * RATE)) / RATE
        n = rng.normal(0, 1, len(t))
        band = np.convolve(n, np.ones(6) / 6, "same") - np.convolve(
            n, np.ones(35) / 35, "same"
        )
        place(
            t0,
            level
            * band
            * np.sin(np.pi * t / duration) ** 2
            * (0.65 + 0.35 * np.sin(2 * np.pi * 19 * t) ** 2),
            pan,
        )

    # Three-note figure, voiced farther apart each time another path becomes visible.
    for t, h, d, l, p in [
        (0.15, 146.83, 5.4, 0.115, -0.20),
        (1.93, 220.0, 4.9, 0.074, 0.33),
        (4.26, 261.63, 4.3, 0.064, 0.08),
        (7.0, 146.83, 3.8, 0.078, -0.28),
        (9.3, 196.0, 3.0, 0.054, 0.21),
        (12.04, 110.0, 5.0, 0.11, -0.25),
        (13.66, 164.81, 4.3, 0.068, 0.32),
        (15.90, 220.0, 3.65, 0.058, 0.08),
        (17.45, 293.66, 2.7, 0.08, -0.13),
        (21.55, 146.83, 3.0, 0.073, -0.15),
        (23.64, 174.61, 3.1, 0.075, -0.37),
        (25.0, 220.0, 2.55, 0.07, 0.22),
        (26.18, 261.63, 2.8, 0.07, -0.25),
        (27.62, 329.63, 2.1, 0.065, 0.38),
        (32.20, 293.66, 3.4, 0.11, -0.45),
        (32.52, 311.13, 3.4, 0.09, 0.45),
        (37.46, 146.83, 6.2, 0.11, -0.19),
        (39.39, 220.0, 5.1, 0.085, 0.28),
        (41.13, 293.66, 3.6, 0.061, 0.03),
    ]:
        note(t, h, d, l, p)
    for t, h, d, l in (
        (0.0, 73.42, 6.8, 0.043),
        (11.95, 55.0, 11.0, 0.055),
        (22.2, 87.31, 7.0, 0.047),
        (36.9, 73.42, 7.1, 0.052),
    ):
        note(t, h, d, l, -0.1, True)
    brush(6.28, 0.57, 0.16, -0.38)
    latch(6.59, 0.74, -0.36, 0.09)
    latch(12.0, 0.84, -0.2)
    latch(17.12, 1.23, -0.39)
    for i in range(6):
        latch(23.10 + 1.02 * i, 0.62 + 0.065 * i, -0.46 + i * 0.17, 0.047)
    brush(29.78, 1.57, 0.25, 0.42)
    # The mechanism comes to rest. Give the viewer silence before the contacts and dyad.
    silence = np.arange(round(30.96 * RATE), round(31.79 * RATE))
    fade = 0.5 + 0.5 * np.cos(np.pi * np.minimum(1, (silence / RATE - 30.96) / 0.11))
    score[silence] *= fade[:, None]
    latch(31.85, 0.83, -0.38, 0.22)
    latch(31.98, 1.27, 0.43, 0.17)
    score[-RATE:] *= np.linspace(1, 0, RATE)[:, None]
    score *= 0.82 / np.max(np.abs(score))
    with wave.open(str(Path(path)), "wb") as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(np.rint(score * 32767).astype("<i2").tobytes())
