"""Compose an original 48 kHz stereo score locked to the survey edit and acoustic bins."""

import argparse
import json
import wave
from pathlib import Path
import numpy as np
from observed_film_chapters import CHAPTERS, SECONDS

RATE = 48000


class Ensemble:
    def __init__(self):
        self.buf = np.zeros((RATE * SECONDS, 2), np.float32)
        self.rng = np.random.default_rng(194621)

    def put(self, start, snd, pan=0, space=True):
        n0 = round(start * RATE)
        for delay, g, p in (
            [
                (0, 1, pan),
                (0.067, 0.13, -pan * 0.8),
                (0.181, 0.085, 0.58),
                (0.307, 0.044, -0.62),
            ]
            if space
            else [(0, 1, pan)]
        ):
            first = n0 + round(delay * RATE)
            n = min(len(snd), len(self.buf) - first)
            if n <= 0:
                continue
            angle = (1 + p) * np.pi / 4
            self.buf[first : first + n, 0] += snd[:n] * g * np.cos(angle)
            self.buf[first : first + n, 1] += snd[:n] * g * np.sin(angle)

    def tone(self, at, hz, length, loud, pan, bowed=False):
        t = np.arange(int(length * RATE)) / RATE
        phase = 2 * np.pi * hz * t
        if bowed:
            env = (1 - np.exp(-t * 1.4)) * np.minimum(1, (length - t) / 1.3)
            y = (
                np.sin(phase + 0.026 * np.sin(2 * np.pi * 4.2 * t))
                + 0.27 * np.sin(2 * phase)
                + 0.11 * np.sin(3 * phase)
            )
            y *= 0.82 + 0.18 * np.sin(2 * np.pi * (0.17 + 0.02 * pan) * t + 0.6)
        else:
            env = (
                (1 - np.exp(-65 * t))
                * np.exp(-3.3 * t / length)
                * np.minimum(1, (length - t) / 0.16)
            )
            y = (
                np.sin(phase)
                + 0.31 * np.sin(2.002 * phase) * np.exp(-0.46 * t)
                + 0.12 * np.sin(3.007 * phase) * np.exp(-1.1 * t)
            )
        self.put(at, loud * env * y, pan)

    def impact(self, at, level, pan=0):
        t = np.arange(int(1.65 * RATE)) / RATE
        phase = 2 * np.pi * (39 * t + 50 * 0.092 * (1 - np.exp(-t / 0.092)))
        skin = np.sin(phase) + 0.36 * np.sin(phase * 2.03) + 0.14 * np.sin(phase * 3.16)
        head = self.rng.normal(0, 0.50, len(t)) * np.exp(-t / 0.012)
        self.put(
            at,
            level * (skin * np.exp(-t / 0.35) + head) * np.minimum(1, t / 0.005),
            pan,
        )

    def sweep(self, at, duration, level, pan):
        t = np.arange(round(duration * RATE)) / RATE
        n = self.rng.normal(0, 1, len(t))
        band = np.convolve(n, np.ones(5) / 5, "same") - np.convolve(
            n, np.ones(31) / 31, "same"
        )
        x = t / duration
        env = (x**1.8) * np.minimum(1, (1 - x) * 18)
        pitched = np.sin(2 * np.pi * (67 * t + 65 * t * t / duration))
        self.put(at, level * env * (0.65 * band + 0.13 * pitched), pan)

    def metal(self, at, pitch, loud, pan):
        t = np.arange(round(2.7 * RATE)) / RATE
        y = sum(
            a * np.sin(2 * np.pi * pitch * r * t) * np.exp(-t / d)
            for r, a, d in [
                (1, 1, 0.86),
                (2.38, 0.46, 0.56),
                (4.04, 0.22, 0.28),
                (6.77, 0.11, 0.14),
            ]
        )
        self.put(at, loud * y * np.minimum(1, t / 0.013), pan)


def compose(catalog, out):
    groups = {g["key"]: g for g in catalog["groups"]}
    e = Ensemble()
    # A three-note question returns in different registers as the evidence changes.
    roots = [
        73.416,
        73.416,
        65.406,
        73.416,
        55,
        82.407,
        65.406,
        73.416,
        87.307,
        73.416,
        73.416,
    ]
    levels = [
        0.052,
        0.061,
        0.071,
        0.090,
        0.049,
        0.086,
        0.104,
        0.119,
        0.134,
        0.115,
        0.039,
    ]
    for i, c in enumerate(CHAPTERS):
        at = c.time
        end = CHAPTERS[i + 1].time if i + 1 < len(CHAPTERS) else SECONDS
        dur = end - at
        root = roots[i]
        level = levels[i]
        for factor, pan, amp in [(1, -0.18, 1), (1.5, 0.22, 0.66), (2, 0.44, 0.30)]:
            e.tone(at + 0.08, root * factor, dur - 0.05, level * amp, pan, True)
        pulses = 3 if i < 3 else 4 if i < 7 else 7
        if c.key == "coda":
            pulses = 2
        notes = [2, 3, 3.56, 4, 4.49, 5.33, 6]
        for b in range(pulses):
            offset = 0.62 + b * (dur - 2) / pulses
            e.tone(
                at + offset,
                root * notes[b],
                2.8,
                level * 0.9,
                (-1) ** b * (0.18 + 0.06 * b),
            )
        e.sweep(end - 2.4, 2.25, 0.12 + i * 0.009, -0.64 if i % 2 else 0.64)
        if c.key not in ("sky", "coda"):
            e.impact(at + 0.14, 0.13 + 0.021 * i, 0.14 * (-1) ** i)
    # The seven crossings are keyed to the actual sorted DESI effective redshifts.
    zs = sorted({r["z"] for r in groups["bao"]["rows"]})
    for i, z in enumerate(zs):
        at = 28 + 1.0 + i * 1.47
        e.metal(
            at,
            200 * 2 ** (np.log1p(z) / np.log1p(zs[-1])),
            0.125,
            -0.78 + 1.56 * i / (len(zs) - 1),
        )
    # A widening stereo string pair marks the two dimensionless normalized forecasts.
    high = [r["v"] for r in groups["growthModel"]["rows"] if r["z"] == 2.0]
    anchor = min(high)
    for i, v in enumerate(high):
        e.tone(101.3, 293.665 * v / anchor, 4.7, 0.148, [-0.81, 0.81][i], True)
    for n in range(42):
        at = 63.4 + n * 0.96
        if 98.1 < at < 100.65:
            continue
        e.impact(at, 0.074 + 0.079 * min(1, n / 31), -0.27 if n % 2 else 0.27)
        if n > 9:
            e.metal(
                at + 0.46,
                233.08 * 2 ** ((n % 7) / 12),
                0.024 + 0.011 * (n % 3),
                (-1) ** n * 0.78,
            )
    for at in (0.1, 42.0, 94.0, 100.85, 106.05):
        e.impact(at, 0.36 if at in (94.0, 100.85) else 0.22)
    # A chorus rises from the measured temperature-peak structure. Pitch, pan and tempo
    # are aesthetic mappings; these are audible transpositions rather than cosmic audio.
    tt = groups["cam143x143"]["rows"]
    for j, (lo, hi) in enumerate([(130, 320), (410, 650), (690, 985)]):
        band = [v for v in tt if lo <= v["ell"] <= hi]
        y = np.convolve([v["v"] for v in band], np.ones(15) / 15, mode="valid")
        peak = band[int(np.argmax(y)) + 7]["ell"]
        e.metal(54.12 + j * 2.75, 190 * (peak / 200) ** 0.70, 0.11, -0.66 + j * 0.66)
    # Three sections of low brass and high bowed partials move across the stereo field.
    for start, root in [(73.8, 73.416), (83.75, 87.307), (94.0, 73.416)]:
        length = 9.45 if start < 90 else 5.4
        t = np.arange(round(length * RATE)) / RATE
        attack = (1 - np.exp(-t * 0.65)) * np.minimum(1, (length - t) / 0.63)
        for harmonic, pan, level in [
            (1.0, -0.70, 0.062),
            (1.5, 0.68, 0.055),
            (2.376, -0.24, 0.039),
        ]:
            ph = 2 * np.pi * root * harmonic * t
            brass = np.zeros(len(t))
            for part in range(1, 8):
                brass += (
                    (1 / part**1.35)
                    * np.sin(part * ph + 0.04 * np.sin(2 * np.pi * 4.8 * t))
                    * np.minimum(1, 0.32 + t * part / 13)
                )
            e.put(start, level * attack * brass, pan)
    for j in range(14):
        at = 85.1 + j * 0.67
        e.metal(
            at,
            293.665 * 2 ** ([0, 7, 10, 12, 14, 17, 19][j % 7] / 12),
            0.039 + j * 0.0015,
            (-1) ** j * 0.84,
        )
    for at, scale in [(40.2, 0.30), (72.0, 0.30), (92.0, 0.41), (98.1, 0.31)]:
        e.sweep(at, 1.56, scale, -0.76)
        e.sweep(at + 0.19, 1.35, scale * 0.76, 0.79)
    # Thin the whole ensemble to near-silence before the last test, leaving headroom for the return.
    for a, b in [(41.22, 41.91), (99.40, 100.75)]:
        ia, ib = round(a * RATE), round(b * RATE)
        t = np.arange(ib - ia) / RATE
        env = 1 - 0.973 * np.minimum(1, t / 0.16) * np.minimum(1, ((b - a) - t) / 0.12)
        e.buf[ia:ib] *= env[:, None]
    e.buf[: RATE // 6] *= np.linspace(0, 1, RATE // 6)[:, None]
    e.buf[-2 * RATE :] *= np.linspace(1, 0, 2 * RATE)[:, None]
    e.buf = np.tanh(e.buf * 0.95)
    e.buf *= 0.78 / max(1e-8, np.max(np.abs(e.buf)))
    with wave.open(str(out), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(np.rint(e.buf * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog", type=Path)
    p.add_argument("wav", type=Path)
    a = p.parse_args()
    compose(json.loads(a.catalog.read_text()), a.wav)
