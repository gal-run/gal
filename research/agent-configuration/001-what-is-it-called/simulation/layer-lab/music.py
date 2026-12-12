"""The music of simulation "Layer lab", made from the same data and timing as the picture: no samples, no loops, no
voices. What the agents share gathers into a chord; what they enforce stays scattered.

  python music.py AGENTS OVERLAY OUT.wav

What is data and what is not:
  data          A clock that ticks once for each agent as the scan reaches it, tick and tock in turn (27 ticks).
                An organ chord of four voices, one for each open standard, on the tones of the chord sounding: AGENTS.md
                its root, Agent Skills its third, MCP its fifth, Agent Plugins its ninth. A voice's loudness is the share
                of all 27 agents that the scan has so far found documenting its standard, so the chord gathers as the
                scan goes on, and the Agent Plugins voice, at 11 of 27, stays faint.
                One piano note for each agent as it is scanned, on the left with the guidance: its pitch is the tone of
                the chord numbered by how many of the four standards the agent documents (0 to 4: root, third, fifth,
                octave, ninth), an octave higher again if it names an instruction file of its own.
                One pluck for each settings path an agent names, on the right with the controls. The 25 paths take the
                25 notes of the C major pentatonic scale over five octaves, one each in an order set by a hash of the
                name, so no two paths share a note, and each sounds a little off the clock, by the hash too;
                the two agents that give the same bare name ring the same note. In the closing wave every agent's path
                rings again in the picture's order and timing, over the beat: 25 different notes, scattered.
  illustrative  Everything else: the tempo (120 BPM, the scan's own clock), the chords under the organ (C, G, A minor,
                F), the organ pedal and the low swell that open the video, the break and riser before the wave, the drop
                under it (kick, rolling bass, clap, hats), the lead's closing phrase (the four voices' notes rising to
                the A above), the timbres, the hall and the mix.

Writes 48 kHz 16-bit stereo. Needs numpy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import wave
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser(prog="music.py")
ap.add_argument("agents")
ap.add_argument("overlay")
ap.add_argument("out")
ARGS = ap.parse_args()
AG = json.load(open(ARGS.agents, encoding="utf-8"))["agents"]
OV = json.load(open(ARGS.overlay, encoding="utf-8"))
SR = 48_000
DUR, BEAT, SCAN, WAVE = OV["duration"], OV["beat"], OV["scan"], OV["wave"]
C0 = OV["controls"][0]
n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(1)
DRY = np.zeros((2, n))
SEND = np.zeros(n)                     # what goes to the hall
A = 110.0
VOICE = {"AGENTS.md": 0, "MCP": 2, "Agent Skills": 1, "Agent Plugins": 4}   # which chord tone each standard's voice holds
assert sorted(VOICE) == sorted(OV["standards"])


def hz(semitones: float) -> float:
    return A * 2 ** (semitones / 12)


def unit(seed: str) -> float:
    return int(hashlib.sha256(seed.encode()).hexdigest()[:8], 16) / 2**32


def place(sig: np.ndarray, at: float, pan: float = 0.0, gain: float = 1.0, send: float = 0.0) -> None:
    """Add a mono signal at time `at`; pan -1 (left) to 1 (right), equal power; `send` of it also goes to the hall."""
    i = int(round(at * SR))
    if i >= n:
        return
    if i < 0:                          # a sound that starts before the video: keep the part inside it
        sig, i = sig[-i:], 0
    s = sig[: n - i] * gain
    DRY[0, i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4)
    DRY[1, i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4)
    SEND[i:i + len(s)] += s * send


def band(x: np.ndarray, lo: float | None = None, hi: float | None = None, order: int = 2) -> np.ndarray:
    """High-pass at `lo` and low-pass at `hi` (Butterworth magnitudes, zero phase), applied in the frequency domain."""
    m = len(x)
    size = 1 << (2 * m - 1).bit_length()
    f = np.fft.rfftfreq(size, 1 / SR)
    g = np.ones_like(f)
    if lo:
        g /= np.sqrt(1 + (lo / np.maximum(f, 1e-6)) ** (2 * order))
    if hi:
        g /= np.sqrt(1 + (f / hi) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(x, size) * g, size)[:m]


def secs(length: float) -> np.ndarray:
    return np.arange(int(SR * length)) / SR


# ---- instruments ----
def piano(f: float, length: float = 2.2) -> np.ndarray:
    """A soft piano: stretched partials, the higher ones dying faster, and a little hammer."""
    tt = secs(length)
    out = np.zeros_like(tt)
    for k in range(1, 15):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 15_000:
            break
        out += np.sin(2 * np.pi * fk * tt + unit(f"piano {k}") * 6.28) * k ** -1.1 * np.exp(-tt * (0.8 + 0.5 * k))
    out *= np.clip(tt / 0.003, 0, 1)
    hammer = band(rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 260), lo=700, hi=4500)
    return 0.45 * out + 0.25 * hammer


def pluck(f: float, length: float = 1.6) -> np.ndarray:
    """A warm synth pluck: harmonic partials, the higher ones dying faster; the high notes a little softer."""
    tt = secs(length)
    out = np.zeros_like(tt)
    for k in range(1, 11):
        if f * k > 12_000:
            break
        out += np.sin(2 * np.pi * f * k * tt) / k * np.exp(-tt * (3.0 + 1.4 * k))
    return out * np.clip(tt / 0.002, 0, 1) * 0.55 * min(1.0, (440 / f) ** 0.35)


def tick(high: bool) -> np.ndarray:
    """A clock: a crisp metal tick with a short ring, tick a little higher than tock."""
    tt = secs(0.06)
    f1, f2 = (3400, 5900) if high else (3000, 5200)
    body = (np.sin(2 * np.pi * f1 * tt) + 0.6 * np.sin(2 * np.pi * f2 * tt)) * np.exp(-tt * 150)
    click = band(rng.uniform(-1, 1, len(tt)), lo=2000) * np.exp(-tt * 1600)
    return 0.55 * body + 0.6 * click


def saw(f: float, tt: np.ndarray, harmonics: int, phase: float = 0.0) -> np.ndarray:
    """A band-limited sawtooth."""
    out = np.zeros_like(tt)
    for k in range(1, harmonics + 1):
        if f * k > 16_000:
            break
        out += np.sin(2 * np.pi * f * k * tt + phase * k) / k
    return out * 0.6


def organ(f: float, tt: np.ndarray, pedal: bool = False) -> np.ndarray:
    """Pipe organ: 8', 4', 2 2/3', 2' and mixtures, two ranks a few cents apart (a pedal adds the 16')."""
    stops = ((0.5, 0.25), (1, 1.0), (2, 0.7), (3, 0.45), (4, 0.35)) if pedal else \
        ((1, 1.0), (2, 0.55), (3, 0.3), (4, 0.28), (6, 0.12), (8, 0.08))
    out = np.zeros_like(tt)
    for k, w in stops:
        for cents in (-1.5, 1.5):
            out += w * np.sin(2 * np.pi * f * k * 2 ** (cents / 1200) * tt + unit(f"organ {f} {k} {cents}") * 6.28)
    return out / 4


# ---- the clock of the music: beats on the scan's own clock; bars counted back from the drop under the wave ----
beats = [SCAN[0] + BEAT * k for k in range(int(DUR / BEAT) + 2)]
DROP = min(b for b in beats if b >= C0 - 0.1)
BAR = 4 * BEAT
PLAN = {-7: "C", -6: "C", -5: "G", -4: "G", -3: "Am", -2: "Am", -1: "F", 0: "C", 1: "G"}
HOME = "C"                                        # the chord outside the plan
ROOT = {"Am": 0, "F": -4, "C": 3, "G": -2}       # semitones from A2


def chord_at(x: float) -> str:
    j = int(np.floor((x - DROP) / BAR))
    return PLAN.get(j, HOME)


BREAK = DROP - 1.5
TONES = [12, 15, 19, 22, 24]                       # the lead's notes: A3, C4, E4, G4, then A4


def chord_tones(name: str) -> list[int]:
    """Root, third, fifth, octave and ninth of a chord, from the root's A3 octave (semitones from A2)."""
    r = ROOT[name] + 12
    third = 3 if name.endswith("m") else 4
    return [r, r + third, r + 7, r + 12, r + 14]


def held(voice: int, pedal: bool = False) -> np.ndarray:
    """An organ note that follows the chords, bar by bar, with short crossfades."""
    out = np.zeros(n)
    edges = sorted({0.0, DUR} | {DROP + j * BAR for j in range(-12, 4) if 0 < DROP + j * BAR < DUR})
    for a, b in zip(edges, edges[1:]):
        i0, i1 = max(int((a - 0.04) * SR), 0), min(int((b + 0.04) * SR), n)
        name = chord_at((a + b) / 2)
        semis = ROOT[name] - 12 if pedal else chord_tones(name)[voice]
        seg = organ(hz(semis), t[i0:i1], pedal=pedal)
        out[i0:i1] += seg * np.clip((t[i0:i1] - a + 0.04) / 0.08, 0, 1) * np.clip((b + 0.04 - t[i0:i1]) / 0.08, 0, 1)
    return out
DRIVE = 1.3                            # the glue's drive into tanh: sets how loud the mix sits against its peaks

# ---- data: a tick per agent, a piano note per agent, a pluck per settings path ----
paths = sorted({p for a in AG for p in a["settings"]}, key=unit)
assert len(paths) <= 25, "one note of the C major pentatonic scale over five octaves per path"
path_hz = {p: hz(12 + 12 * (i // 5) + (0, 3, 5, 7, 10)[i % 5]) for i, p in enumerate(paths)}   # from A3 up
for k, a in enumerate(AG):
    ts = SCAN[k]
    place(tick(k % 2 == 0), ts, 0.0, 1.0, 0.12)
    own = any(f != "AGENTS.md" for f in a["instruction"])
    place(piano(hz(chord_tones(chord_at(ts))[min(len(a["standards"]), 4)] + 12 * own)), ts, -0.5, 0.25, 0.3)
    for p in a["settings"]:
        place(pluck(path_hz[p]), ts + 0.04 * (unit("late " + p) - 0.5) + 0.03, 0.55, 0.29, 0.5)
        place(pluck(path_hz[p]), WAVE[k], 0.35 + 0.5 * unit("pan " + p), 0.28, 0.45)

# ---- data: the organ's four voices, each as loud as the share of agents found documenting its standard ----
swell = np.clip((t - BREAK) / (DROP - BREAK), 0, 1)                      # the break: the organ swells into the drop
after = t >= DROP
duck = np.ones(n)                                                        # the kick's pump, under the drop
for b in beats:
    if b >= DROP - 0.01:
        i = int(round(b * SR))
        m = min(int(0.3 * SR), n - i)
        if m > 0:
            duck[i:i + m] = 1 - 0.55 * np.exp(-np.arange(m) / SR * 11)
for name in VOICE:
    share = np.zeros(n)
    for k, a in enumerate(AG):
        if name in a["standards"]:
            share += np.clip((t - SCAN[k]) / 0.35, 0, 1) / len(AG)
    voice = held(VOICE[name]) * share * (1 + 0.5 * swell) * np.where(after, 0.55 * duck, 1.0)
    place(voice, 0.0, {"AGENTS.md": -0.25, "MCP": 0.25, "Agent Skills": -0.1, "Agent Plugins": 0.1}[name], 0.37, 0.45)

# ---- illustrative: the pedal under the chords, opening the video at once and swelling into the drop ----
pedal = np.zeros(n)
for j in range(-8, 3):
    b0 = DROP + j * BAR
    env = np.clip((t - b0) / 0.04, 0, 1) * np.clip((b0 + BAR + 0.04 - t) / 0.04, 0, 1)
    if env.any():
        pedal += organ(hz(ROOT[PLAN.get(j, HOME)] - 12), t, pedal=True) * env
level = 0.3 + 0.45 * np.clip(t / BREAK, 0, 1) ** 1.5 + 0.35 * swell
place(pedal * level * np.where(after, 0.45 * duck, 1.0), 0.0, 0.0, 0.5, 0.3)
tt = secs(1.6)                                                           # the low swell on the first frame
place((np.sin(2 * np.pi * 55 * tt) + 0.4 * np.sin(2 * np.pi * 110 * tt)) * np.exp(-tt * 2.2) * np.clip(tt / 0.01, 0, 1),
      0.0, 0.0, 0.55, 0.2)

# ---- illustrative: the break's riser, then the drop under the wave ----
m = int((DROP - BREAK) * SR)
p = np.linspace(0, 1, m)
noise = rng.uniform(-1, 1, m)
riser = (band(noise, 300, 1200) * (1 - p) + band(noise, 1200, 5000) * p * (1 - p) * 4 + band(noise, 5000) * p) * p ** 2
sweep = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2.5 * p)) / SR) * p ** 3
place(riser * 0.5 + 0.12 * sweep, BREAK, 0.0, 0.5, 0.35)
tt = secs(1.6)
hit = np.tanh(2 * (np.sin(2 * np.pi * 50 * tt) + 0.5 * np.sin(2 * np.pi * 100 * tt)) * np.exp(-tt * 2.4))
place(hit, DROP, 0.0, 0.4)
for pan in (-0.3, 0.3):               # a cymbal, a little different on each side
    place(band(rng.uniform(-1, 1, int(SR * 2.2)), lo=4500) * np.exp(-secs(2.2) * 2.2), DROP, pan, 0.32, 0.3)


def kick() -> np.ndarray:
    tt = secs(0.4)
    f = 55 + 110 * np.exp(-tt * 30)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    click = band(rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 700), lo=2500)
    return np.tanh(2.2 * body) + 0.35 * click


def clap() -> np.ndarray:
    tt = secs(0.35)
    hits = sum(np.where(tt >= d, np.exp(-(tt - d) * (140 if d < 0.02 else 22)), 0) for d in (0.0, 0.009, 0.019))
    return band(rng.uniform(-1, 1, len(tt)), 900, 3800) * hits


def hat(open_: bool) -> np.ndarray:
    tt = secs(0.3 if open_ else 0.05)
    return band(rng.uniform(-1, 1, len(tt)), lo=7000) * np.exp(-tt * (14 if open_ else 110))


sixteenth = BEAT / 4
for b in (b for b in beats if DROP - 0.01 <= b < DUR):
    place(kick(), b, 0.0, 0.55)
    if round((b - DROP) / BEAT) % 2 == 1:
        place(clap(), b, 0.0, 1.4, 0.25)
    for s in range(4):
        place(hat(False), b + s * sixteenth, 0.25, (0.66, 0.33, 0.48, 0.33)[s])
        if s:                          # the rolling bass: the three sixteenths after each kick, the last an octave up
            f = hz(ROOT[chord_at(b)] - 12 + 12 * (s == 3))
            tt = secs(sixteenth * 0.92)
            note = band(saw(f, tt, 30), hi=900 + 500 * (s == 3)) * np.clip(tt / 0.004, 0, 1) * np.exp(-tt * 9)
            place(note, b + s * sixteenth, 0.0, 0.46)
    place(hat(True), b + BEAT / 2, -0.25, 0.32, 0.1)

# ---- illustrative: the lead's closing phrase, A, C, E and G rising to the A above ----
for i, semis in enumerate(TONES):
    at = DROP + 3 * BEAT + i * BEAT
    length = BEAT * 0.95 if i < 4 else DUR - at
    tt = secs(length)
    voices = sum(saw(hz(semis + 12) * 2 ** (c / 1200), tt, 20, unit(f"lead {c}") * 6.28) for c in (-14, -6, 0, 6, 14))
    env = np.clip(tt / 0.012, 0, 1) * (np.exp(-tt * 0.9) if i == 4 else np.clip((length - tt) / 0.03, 0, 1))
    place(band(voices / 5, lo=200, hi=7000) * env, at, 0.0, 0.8, 0.35)

# ---- a hall (its tail dies faster in the highs), a gentle glue, short fades at both ends so a loop does not click ----
size = 1 << (n + int(4 * SR)).bit_length()
wet = np.zeros((2, n))
for ch in range(2):
    ir_t = secs(3.6)
    noise = rng.normal(0, 1, len(ir_t))
    ir = (band(noise, hi=500) * np.exp(-6.9 * ir_t / 3.4) + band(noise, 500, 3000) * np.exp(-6.9 * ir_t / 2.6)
          + band(noise, lo=3000) * np.exp(-6.9 * ir_t / 1.3)) * np.clip(ir_t / 0.02, 0, 1)
    ir = np.concatenate((np.zeros(int(0.03 * SR)), ir / np.sqrt(np.sum(ir ** 2))))
    wet[ch] = np.fft.irfft(np.fft.rfft(SEND, size) * np.fft.rfft(ir, size), size)[:n]
mixd = np.stack([band(ch, lo=28) for ch in DRY + 0.45 * wet], axis=1)
mixd = np.tanh(DRIVE * mixd / np.max(np.abs(mixd)))
mixd /= np.max(np.abs(mixd)) / 0.81
mixd[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
mixd[:int(0.005 * SR)] *= np.linspace(0, 1, int(0.005 * SR))[:, None]
with wave.open(str(Path(ARGS.out)), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mixd * 32767).astype("<i2").tobytes())
print(ARGS.out)
