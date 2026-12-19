"""Compose the original score and mix the locally rendered spoken performance."""

import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from bell_score import RATE, Score
from same_note_story import END, SCENES, end


def write(path, array):
    wavfile.write(
        str(path), RATE, np.round(np.clip(array, -0.998, 0.998) * 32767).astype("<i2")
    )


def compose(root, out, ffmpeg):
    r = json.loads((root / "verification/results/same-note-growth.json").read_text())[
        "models"
    ]
    s = Score()
    s.output = np.zeros((RATE * END, 2), np.float32)

    def seal(t, double=False):
        # Three notes print the same registration mark. The final return is played by two sources.
        for k, (dt, f) in enumerate(((0, 196), (0.31, 293.6648), (1.11, 196))):
            if double:
                s.metal(t + dt, f, 0.36, -0.62, 3.6, True)
                s.metal(t + dt + 0.006, f, 0.36, 0.62, 3.6, True)
            else:
                s.metal(t + dt, f, 0.66, 0, 3.6, True)

    seal(0.08)
    s.breath(0.2, 11.5, 120, 1450, 0.018, -0.32)
    for j, f in enumerate([523.25, 392, 293.66, 196]):
        s.bow(2.4 + 1.77 * j, 3.5, f, 0.048 - 0.01 * j, (-1) ** j * 0.36, 0.55, 1.8)
    s.bow(12, 12.3, 65.406, 0.12, -0.16, 2.5, 2)
    s.bow(16, 8.7, 98, 0.07, 0.43, 2, 0.9)
    s.breath(20, 5.3, 38, 880, 0.09, 0.17)
    for j in range(22):
        f = 98 * 2 ** ((j % 7) / 12)
        s.click(25.6 + 0.50 * j, f, 0.11 + 0.027 * (j % 3), math.sin(j * 0.9) * 0.68)
        if j % 4 == 0:
            s.metal(
                25.65 + 0.50 * j,
                196 * 2 ** ((j % 7) / 12),
                0.32,
                math.sin(j * 0.9) * 0.48,
                2.8,
            )
    for j in range(4):
        s.bow(
            25 + 2.45 * j,
            6.1,
            49 * [1, 1.5, 2, 2.25][j],
            0.067,
            (-1) ** j * 0.38,
            0.6,
            1.25,
        )
    for t in (38.2, 42.3, 46.8):
        s.click(t, 380, 0.21, -0.35)
        s.click(t + 0.065, 380, 0.21, 0.35)
    s.bow(38.6, 10, 196, 0.052, -0.44, 0.72, 2.0)
    s.bow(38.62, 10, 196.13, 0.052, 0.44, 0.72, 2.0)
    s.breath(51.5, 3.5, 190, 660, 0.011)
    for j, f in enumerate([98, 146.832, 196, 246.94, 293.66, 392]):
        s.bow(
            59.5 + 0.65 * j,
            12.6 - 0.47 * j,
            f,
            0.044,
            (-1) ** j * (0.20 + 0.09 * j),
            2.4,
            2.05,
            0.11 * j,
        )
        s.metal(62.3 + 1.22 * j, 2 * f, 0.20, (-1) ** j * 0.39, 3.2, True)
    for j in range(24):
        t = 74.8 + j * 0.54
        s.click(
            t,
            73.416 if j % 4 == 0 else 224,
            0.23 if j % 4 == 0 else 0.08,
            math.sin(j * 1.4) * 0.62,
        )
        if j % 5 == 0:
            s.bow(t, 2.7, 73.416 * (1 + j * 0.017), 0.07, 0.25, 0.08, 1.2)
    s.breath(85.9, 4.0, 70, 3300, 0.082, -0.24)
    for j in range(3):
        s.bow(
            89 + j * 1.65, 4, 98 * 2 ** (j * 0.19), 0.075, (-1) ** j * 0.37, 0.27, 0.8
        )
    # Pitch is explicitly sonification of the forecast, not a measured sound from space.
    f0 = 246.0
    reference = r["A"]["2.0"]["mean"]
    for start, name, dt in [(96.7, "one", 5.5), (109.2, "two", 5.0)]:
        f1 = f0 * r[name]["2.0"]["mean"] / reference
        s.bow(start, dt, f0, 0.15, -0.66, 0.23, 0.65)
        s.bow(start, dt, f1, 0.15, 0.66, 0.23, 0.65)
    for t in (104.06, 105.67, 107.14):
        s.click(t, 138, 0.21, -0.21)
        s.metal(t + 0.025, 369, 0.18, 0.45, 1.7)
    s.bow(117.1, 3.3, 61.5, 0.103, -0.18, 0.77, 1.2)
    seal(123.86, True)
    s.breath(131.1, 2.9, 260, 2650, 0.047, 0.15)
    for j, ratio in enumerate((1, 1.5, 2)):
        s.bow(
            133.85 + j * 0.57,
            7.0 - 0.52 * j,
            65.406 * ratio,
            0.062,
            (-1) ** j * 0.44,
            1.43,
            2.0,
        )
    for t, f in [(143, 196), (145.3, 246), (149.4, 196)]:
        s.metal(t, f, 0.20, 0.28, 2.9, True)
    s.bow(151, 10.7, 98, 0.067, -0.17, 1.6, 2.7)
    s.bow(153.2, 7.4, 146.83, 0.041, 0.23, 2.0, 2.0)
    s.breath(157.7, 6.6, 150, 1100, 0.024, -0.30)
    s.output *= 0.63 / max(abs(s.output).max(), 0.001)
    voice = np.zeros(END * RATE, "f4")
    duck = np.ones(END * RATE, "f4")
    durations = []
    for i, c in enumerate(SCENES):
        for j, (offset, words) in enumerate(c.lines):
            f = out / "voice" / f"{i:02d}-{j}.wav"
            sr, pcm = wavfile.read(f)
            audio = pcm.astype("f4") / 32768
            active = np.flatnonzero(abs(audio) > 0.003)
            if not len(active):
                raise ValueError(f)
            audio = audio[
                max(0, active[0] - round(0.055 * sr)) : min(
                    len(audio), active[-1] + round(0.12 * sr)
                )
            ]
            start = c.start + offset
            stop = (
                c.start + c.lines[j + 1][0] if j + 1 < len(c.lines) else end(i)
            ) - 0.18
            stretch = max(1.0, len(audio) / sr / (stop - start))
            if stretch > 1.40:
                raise ValueError((i, j, stretch))
            if stretch > 1.001:
                args = [
                    ffmpeg,
                    "-v",
                    "error",
                    "-f",
                    "f32le",
                    "-ar",
                    str(sr),
                    "-ac",
                    "1",
                    "-i",
                    "pipe:0",
                    "-af",
                    f"atempo={stretch:.8f}",
                    "-ar",
                    str(RATE),
                    "-f",
                    "f32le",
                    "pipe:1",
                ]
                audio = np.frombuffer(
                    subprocess.check_output(args, input=audio.tobytes()), dtype="<f4"
                )
            else:
                g = math.gcd(sr, RATE)
                audio = resample_poly(audio, RATE // g, sr // g)
            length = min(len(audio), round((stop - start) * RATE))
            audio = audio[:length].copy()
            audio *= min(2.6, 0.105 / max(1e-5, np.sqrt(np.mean(audio**2))))
            a = round(start * RATE)
            voice[a : a + length] += audio
            begin = max(0, a - 7200)
            finish = min(len(duck), a + length + 14400)
            duck[begin:a] = np.minimum(duck[begin:a], np.linspace(1, 0.37, a - begin))
            duck[a : a + length] = 0.37
            duck[a + length : finish] = np.minimum(
                duck[a + length : finish], np.linspace(0.37, 1, finish - a - length)
            )
            durations.append(
                dict(
                    scene=i,
                    line=j,
                    start=start,
                    stop=(a + length) / RATE,
                    tempo=stretch,
                )
            )
    s.output *= duck[:, None]
    s.output += voice[:, None] * 0.89
    s.output *= 0.90 / abs(s.output).max()
    write(out / "score.wav", s.output)
    (out / "mix.json").write_text(json.dumps(durations, indent=2) + "\n")
    print(
        "SCORE",
        END,
        len(durations),
        "words",
        sum(len(text.split()) for sc in SCENES for _, text in sc.lines),
        "max tempo",
        max(v["tempo"] for v in durations),
        flush=True,
    )


if __name__ == "__main__":
    compose(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
