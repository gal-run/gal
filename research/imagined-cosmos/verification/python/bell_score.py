"""Original score for bronze, sympathetic glass, bowed strings and counted rests."""

import argparse
from pathlib import Path
import math
import wave
import numpy as np
from scipy.signal import butter, sosfilt
from bell_story import BAO_STRIKES, END, GROWTH_NOTES, Evidence

RATE = 48000
TAU = 2 * math.pi


class Score:
    def __init__(self):
        self.output = np.zeros((END * RATE, 2), dtype=np.float32)
        self.noise = np.random.default_rng(419031)

    def lay(self, start, voice, pan=0, volume=1):
        a = round(start * RATE)
        n = min(len(voice), len(self.output) - a)
        if n <= 0:
            return
        x = voice[:n] * volume
        for c, g in enumerate(
            (math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4))
        ):
            self.output[a : a + n, c] += g * x

    def time(self, d):
        return np.arange(round(d * RATE), dtype=np.float64) / RATE

    def metal(self, t, f, g=1, pan=0, length=6, glass=False):
        x = self.time(length)
        ratios = (
            [1, 2.01, 2.405, 3.076, 4.22, 5.42, 6.78]
            if not glass
            else [1, 2.70, 4.56, 6.22]
        )
        gains = (
            [1, 0.37, 0.72, 0.30, 0.13, 0.11, 0.045]
            if not glass
            else [1, 0.37, 0.19, 0.067]
        )
        y = np.zeros_like(x)
        for i, (r, w) in enumerate(zip(ratios, gains)):
            y += (
                w
                * np.exp(-x * (0.55 + 0.26 * i))
                * (
                    np.sin(TAU * f * r * x)
                    + 0.17 * np.sin(TAU * (f * r + 0.69 + 0.29 * i) * x)
                )
            )
        y *= 1 - np.exp(-x * 410)
        self.lay(t, y, pan, 0.30 * g)
        for delay, scale, shift in (
            (0.081, 0.15, -0.30),
            (0.193, 0.085, 0.41),
            (0.347, 0.04, -0.2),
        ):
            self.lay(t + delay, y, np.clip(pan + shift, -1, 1), g * 0.30 * scale)

    def breath(self, t, l, lo, hi, vol, pan=0, rise=0.48):
        x = self.time(l)
        sos = butter(2, [lo, hi], fs=RATE, btype="bandpass", output="sos")
        noise = sosfilt(sos, self.noise.standard_normal(len(x)))
        y = noise * np.sin(np.pi * x / l) ** (0.8 + rise)
        self.lay(t, y / max(0.08, np.std(noise)), pan, vol)

    def bow(self, t, l, f, g, pan=0, attack=0.28, release=0.34, slow=0):
        x = self.time(l)
        env = np.minimum(1, x / attack) ** 2 * np.minimum(1, (l - x) / release) ** 2
        phase = (
            TAU * f * x + 0.075 * np.sin(TAU * 4.3 * x) + slow * np.sin(TAU * 0.124 * x)
        )
        y = (
            np.sin(phase) + 0.33 * np.sin(2 * phase + 0.24) + 0.13 * np.sin(3 * phase)
        ) * (0.88 + 0.12 * np.cos(x * 2.4))
        self.lay(t, y * env, pan, g)

    def click(self, t, f, g, pan=0):
        x = self.time(0.47)
        y = np.sin(TAU * (f * x + f * 0.018 * (1 - np.exp(-58 * x)))) * np.exp(-21 * x)
        y += 0.22 * self.noise.standard_normal(len(x)) * np.exp(-115 * x)
        self.lay(t, y * (1 - np.exp(-800 * x)), pan, g)

    def write(self, f):
        peak = np.max(np.abs(self.output))
        self.output *= 0.86 / peak
        with wave.open(str(f), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(RATE)
            wf.writeframes(np.round(self.output * 32767).astype("<i2").tobytes())


def compose(ev, out):
    s = Score()
    # The single opening impact, full centre, is the musical promise at the last rest.
    s.breath(0.1, 8, 65, 245, 0.012, -0.25)
    s.metal(1.75, 220, 1.0, 0, 9)
    s.bow(6, 8, 55, 0.085, -0.1, 2.1, 1.3)
    s.breath(10.7, 2.32, 380, 3700, 0.065, 0.18)
    for t in [13.12, 14.26, 15.57, 17.15, 19.05]:
        u = (t - 13) / 8
        s.click(t, 420 - 175 * u, 0.13 * (1 - 0.6 * u), -0.6 + u)
        s.metal(t + 0.045, 660 - 110 * u, 0.18 * (1 - u * 0.8), -0.23, 1.85, True)
    for i in range(14):
        t = 21 + i * 0.626
        s.click(
            t,
            96 if i % 2 == 0 else 287,
            0.13 if i % 3 == 0 else 0.061,
            (-1) ** i * 0.39,
        )
    for i, r in enumerate([1, 1.20, 1.50, 1.80]):
        s.bow(21.2 + i * 1.8, 7 - i * 0.36, 110 * r, 0.065, (-1) ** i * 0.43, 1.8, 1.2)
    s.breath(27.7, 2.9, 48, 650, 0.10, -0.25)
    zs = ev.redshifts
    for i, (t, z) in enumerate(zip(BAO_STRIKES, zs)):
        s.metal(
            t,
            164.8138 * 2 ** (0.76 * np.log1p(z) / np.log1p(zs[-1])),
            0.41,
            (i - 3) / 4,
            3.9,
        )
        s.bow(t + 0.035, 0.97, 51.91, 0.113 * (0.75 + i * 0.04), 0, 0.04, 0.62)
    s.breath(38.5, 1.5, 74, 2900, 0.115, 0.12)
    for t in [40.1, 42.7, 45.7]:
        s.click(t, 106, 0.30, 0.12)
    for i, t in enumerate([40.2, 44.6, 49.2]):
        s.bow(t, 3.25, 220, 0.12, -0.30, 0.18, 0.86)
        s.bow(t + 0.009, 3.25, 220, 0.12, 0.30, 0.18, 0.86)
    for j in range(5):
        s.click(50.1 + 0.92 * j, 550, 0.034 * (1 - j * 0.13), 0.56)
    s.breath(56.1, 2, 160, 2350, 0.045, 0)
    for i, r in enumerate((1, 1.5, 2.0, 2.25, 2.67)):
        s.bow(
            58.1 + i * 0.8,
            9.5 - i * 0.39,
            97.9989 * r,
            0.052,
            (-1) ** i * (0.28 + 0.075 * i),
            2.25,
            1.7,
            0.19 * i,
        )
    spec = ev.rows("cam143x143")
    for j, idx in enumerate([170, 500, 780, 1150, 1520, 1850]):
        f = 188 + math.sqrt(max(spec[idx]["v"], 0)) * 5.6
        s.metal(67.15 + j * 1.15, f, 0.29, (-1) ** j * 0.42, 3.1, True)
    s.breath(72.9, 2.4, 270, 5200, 0.047, -0.15)
    for i, f in enumerate((110, 130.81, 164.81, 196)):
        s.bow(75 + i * 1.3, 6.9, f, 0.070, (-1) ** i * 0.42, 1.35, 1)
    for i in range(18):
        s.click(
            82.9 + i * 0.43,
            103 if i % 3 == 0 else 340,
            0.19 if i % 3 == 0 else 0.066,
            math.sin(i * 1.5) * 0.43,
        )
    for i in range(6):
        s.bow(
            83.2 + i * 1.12,
            1.65,
            73.416 * (1 if i % 3 < 2 else 1.5),
            0.16,
            -0.08,
            0.08,
            0.51,
        )
    for i, f in enumerate((55, 82.4, 110, 146.83, 164.8, 220)):
        s.bow(
            91 + i * 0.8, 10.7 - i * 0.6, f, 0.075, (-1) ** i * 0.49, 1 + i * 0.21, 1.02
        )
    for j, t in enumerate(GROWTH_NOTES):
        a = ev.growth["A"][j]["mean"]
        b = ev.growth["B"][j]["mean"]
        end = 112.9 if j == 5 else GROWTH_NOTES[j + 1] + 0.16
        s.bow(t, end - t, 220 * a / b, 0.158, -0.40, 0.10, 0.18)
        s.bow(t, end - t, 220, 0.158, 0.40, 0.10, 0.18)
        s.click(t, 113, 0.18, (-1) ** j * 0.42)
    s.breath(112.05, 0.94, 100, 1950, 0.09, 0.27)
    for t in [114.2, 116.9]:
        s.click(t, 331, 0.045, 0.40)
    s.bow(119, 4.08, 110, 0.088, -0.48, 0.26, 0.78)
    s.bow(
        119,
        4.08,
        110 * ev.growth["A"][-1]["mean"] / ev.growth["B"][-1]["mean"],
        0.088,
        0.48,
        0.26,
        0.78,
    )
    # A lift of the arm, a latch, and then an entire measure without the promised strike.
    s.breath(122.2, 2.0, 220, 2700, 0.082, -0.11)
    s.click(124.45, 94, 0.115, -0.14)
    s.bow(129.5, 8.5, 55, 0.017, 0, 2, 3)
    s.breath(130.5, 7, 100, 360, 0.006, 0.37)
    s.write(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    compose(Evidence(a.root), a.output)
