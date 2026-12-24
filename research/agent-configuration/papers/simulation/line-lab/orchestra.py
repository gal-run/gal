"""An orchestra of recordings for the scores of the simulations: piano, harp, strings, glockenspiel and drums, played in a hall and mixed.

    from orchestra import *
    begin(SAMPLES, seconds, seed)     then put notes with struck, held and drum, and at last
    finish("out.wav", line)           line: the loudness of the piece as (times, factors)

SAMPLES is the folder that samples.py fills: VSCO 2 Community Edition and VCSL by Versilian Studios, both CC0. finish writes 48 kHz 24-bit stereo. Needs numpy.
"""
from __future__ import annotations

import re
import wave
from pathlib import Path

import numpy as np

SR, TAIL = 48000, 4.0
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
V, L = "VSCO-2-CE", "VCSL"
LEVELS: dict[str, np.ndarray] = {}                                              # how loud each instrument is in each second, to mix by


def begin(samples, seconds, seed):
    global SAMPLES, LAST, N, SIZE, rng, dry, wet
    SAMPLES, LAST, N, rng = Path(samples), seconds, int((seconds + TAIL) * SR), np.random.default_rng(seed)
    SIZE = 2 ** max(22, int(np.ceil(np.log2(N + 6 * SR))))                      # a fast size for the transforms: 87 seconds, or more for a longer piece
    dry, wet = np.zeros((N, 2)), np.zeros((N, 2))


def read(path):
    """A recording as floats, stereo, and its rate."""
    with wave.open(str(path)) as w:
        size, channels, rate = w.getsampwidth(), w.getnchannels(), w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, size)
    x = np.zeros(len(raw), np.int32)
    for i in range(size):
        x |= raw[:, i].astype(np.int32) << (8 * (4 - size + i))
    x = (x / 2**31).reshape(-1, channels)
    return (np.repeat(x, 2, axis=1) if channels == 1 else x[:, :2]), rate


def resampled(x, step):
    """`x` read `step` samples at a time, through a 16-point windowed sinc in 512 positions between two samples."""
    at = np.arange(8, len(x) - 9, step)
    base = at.astype(int)
    k = np.arange(-7, 9)[None, :] - np.arange(512)[:, None] / 512
    cut = min(1.0, 1 / step)
    table = (np.sinc(k * cut) * cut * (0.5 + 0.5 * np.cos(np.pi * np.clip(k / 8.5, -1, 1)))).astype(np.float32)
    phase = ((at - base) * 512).astype(int)
    out = np.zeros((len(at), 2))
    for i in range(16):
        out += x[base + i - 7] * table[phase, i][:, None]
    return out


class Instrument:
    """Recordings of one instrument by pitch and loudness. `octave`: VSCO calls the middle C "C3"."""

    def __init__(self, folder, layers, octave=1):
        self.notes, self.kept, self.folder, self.layers, self.octave = {}, {}, folder, layers, octave
        self.name = folder.split("/")[-2 if "Strings" in folder or "Piano" in folder else -1] + (" short" if folder.lower().endswith("spic") else "")
        self.turn = 0

    def open(self):
        for layer, pattern in enumerate(self.layers):
            for path in sorted((SAMPLES / self.folder).iterdir()):
                m = re.search(pattern, path.name)
                if m:
                    midi = 12 * (int(m[2]) + self.octave) + PC[m[1][0]] + (len(m[1]) > 1)
                    self.notes.setdefault(midi, {}).setdefault(layer, []).append(path)

    def play(self, midi, layer, seconds):
        if not self.notes:
            self.open()
        near = min(self.notes, key=lambda m: (abs(m - midi), m))
        takes = self.notes[near].get(layer) or next(iter(self.notes[near].values()))
        self.turn += 1
        path = takes[self.turn % len(takes)]
        seconds = min(12, int(seconds + 1.99))
        if (path, midi, seconds) not in self.kept:
            x, rate = read(path)
            level = np.abs(x).max(1)
            x = x[max(0, int(np.argmax(level > 0.02 * level.max())) - 40):]
            cents = tuning(x, rate, near)
            y = resampled(np.vstack([np.zeros((8, 2)), x[: int(rate * seconds * 1.35)]]), rate / SR * 2 ** ((midi - near - cents / 100) / 12))
            # As loud as its loudest quarter of a second: a bowed note takes a while to get there.
            loud = np.sqrt(max(np.mean(y[i: i + SR // 4] ** 2) for i in range(0, max(1, min(len(y), 3 * SR) - SR // 4), SR // 16))) + 1e-9
            self.kept[path, midi, seconds] = y / loud * 0.1
        return self.kept[path, midi, seconds]


def tuning(x, rate, midi):
    """How far the recording is from its note, in cents, from its strongest partial near it. Only small errors are believed."""
    part = x[int(0.12 * rate): int(0.9 * rate)].mean(1)
    power = np.abs(np.fft.rfft(part * np.hanning(len(part)), 2**18))
    freq = np.fft.rfftfreq(2**18, 1 / rate)
    note = 440 * 2 ** ((midi - 69) / 12)
    near = (freq > note * 0.97) & (freq < note * 1.03)
    cents = 1200 * np.log2(freq[near][power[near].argmax()] / note)
    return cents if abs(cents) < 35 else 0.0


note = r"_([A-G]#?)(\d)"
piano = Instrument(f"{L}/Chordophones/Zithers/Grand Piano, Steinway B/Sus", [note + r"_vl2", note + r"_vl3"])
harp = Instrument(f"{L}/Chordophones/Composite Chordophones/Concert Harp", [note + r"_mf", note + r"_f\d"])
glock = Instrument(f"{V}/Percussion/Glock", [note], 2)
violins = Instrument(f"{V}/Strings/Violin Section/susVib", [note + "_v1", note + "_v2"], 2)
violas = Instrument(f"{V}/Strings/Viola Section/susvib", [note + "_v1", note + "_v2"], 2)

cellos = Instrument(f"{V}/Strings/Cello Section/susvib", [r"susvib_([A-G]#?)(\d)_v1", r"susvib_([A-G]#?)(\d)_v3"], 2)
short = Instrument(f"{V}/Strings/Cello Section/spic", [r"spic_([A-G]#?)(\d)_v1", r"spic_([A-G]#?)(\d)_v2"], 2)
quick = Instrument(f"{V}/Strings/Violin Section/Spic", [r"Spic_([A-G]#?)(\d)_v1", r"Spic_([A-G]#?)(\d)_v2"], 2)
bass = Instrument(f"{V}/Strings/Solo Contrabass/SusVib", [r"SusVib_([A-G]#?)(\d)_v1", r"SusVib_([A-G]#?)(\d)_v3"], 2)


def put(t, x, gain, pan=0.0, hall=0.35, who="other"):
    at = int(t * SR)
    if at < 0:
        x, at = x[-at:], 0
    x = x[: N - at]
    power = LEVELS.setdefault(who, np.zeros(int(LAST + TAIL)))
    each = np.add.reduceat((x**2).mean(1) * gain**2, np.arange(0, len(x), SR))
    power[at // SR: at // SR + len(each)] += each[: len(power) - at // SR]
    side = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
    dry[at: at + len(x)] += x * side * gain * (1 - hall * 0.5)
    wet[at: at + len(x)] += x * side * gain * hall


def shaped(x, dur, attack, release, swell=(1.0, 1.0, 1.0)):
    """A held note: in over `attack`, out over `release`, and as loud as `swell` says at its start, middle and end."""
    n = min(len(x), int((dur + release) * SR))
    t = np.arange(n) / SR
    up = np.sin(np.clip(t / attack, 0, 1) * np.pi / 2) ** 2
    down = np.cos(np.clip((t - n / SR + release) / release, 0, 1) * np.pi / 2) ** 2
    return x[:n] * (up * down * np.interp(t / max(dur, 0.01), [0, 0.5, 1], swell))[:, None]


def held(who, t, dur, notes, gain, attack=0.55, release=0.7, swell=(0.8, 1.0, 0.9), layer=0, pan=0.0, hall=0.55):
    for i, midi in enumerate(notes):
        put(t + rng.uniform(-0.012, 0.012), shaped(who.play(midi, layer, dur + release), dur, attack, release, swell), gain, pan + 0.12 * (i - (len(notes) - 1) / 2), hall, who.name)


def struck(who, t, midi, vel, pan=0.0, hall=0.4, ring=6.0, late=0.006):
    layer = 1 if vel > 0.62 else 0
    x = who.play(midi, layer, ring)
    n = min(len(x), int(ring * SR))
    fade = np.cos(np.clip((np.arange(n) / SR - ring + 1.0) / 1.0, 0, 1) * np.pi / 2) ** 2 if n == int(ring * SR) else np.ones(n)
    put(t + rng.uniform(0, late), x[:n] * fade[:, None], vel, pan, hall, who.name)


drums = {}


def drum(t, name, gain, pan=0.0, hall=0.45, dur=6.0, attack=0.001):
    if name not in drums:
        x, rate = read(SAMPLES / V / "VSCO 1 Percussion/drums" / f"{name}.wav")
        level = np.abs(x).max(1)
        x = resampled(np.vstack([np.zeros((8, 2)), x[int(np.argmax(level > 0.03 * level.max())):]]), rate / SR)
        drums[name] = x / np.abs(x).max()
    put(t, shaped(drums[name], dur, attack, 0.6), gain, pan, hall, "drums")


def deep(t, gain, high=66.0, low=36.0, dur=1.8):
    """The floor under a big drum, which no recording has: a sine that sinks."""
    s = np.arange(int(dur * SR)) / SR
    pitch = low + (high - low) * np.exp(-s * 9)
    x = np.sin(2 * np.pi * np.cumsum(pitch) / SR) * np.exp(-s * 2.6) * np.clip(s / 0.004, 0, 1) * np.clip((dur - s) / 0.2, 0, 1)
    put(t, np.stack([x, x], 1), gain, 0, 0.05)


def ground(t, dur, midi, gain):
    s = np.arange(int((dur + 0.4) * SR)) / SR
    x = np.sin(2 * np.pi * 440 * 2 ** ((midi - 69) / 12) * s) * np.clip(s / 0.25, 0, 1) * np.clip((dur + 0.4 - s) / 0.4, 0, 1)
    put(t, np.stack([x, x], 1), gain, 0, 0.0)


def breath(t0, t1, gain, low=500.0, high=6000.0):
    """Air that rises towards a new scene."""
    n = int((t1 - t0) * SR)
    x = rng.standard_normal((n, 2))
    power = np.fft.rfft(x, axis=0)
    freq = np.fft.rfftfreq(n, 1 / SR)
    band = np.exp(-((np.log(freq + 1) - np.log((low * high) ** 0.5)) / 0.9) ** 2)
    x = np.fft.irfft(power * band[:, None], n, axis=0)
    x /= np.abs(x).max()
    s = np.arange(n) / n
    put(t0, x * (s**3 * np.clip((1 - s) / 0.03, 0, 1))[:, None], gain, 0, 0.5)


def hall(seconds=4.2):
    """A concert hall: sixteen early echoes, then noise that dies sooner the higher it is."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    freq = np.fft.rfftfreq(n, 1 / SR)
    out = np.zeros((n, 2))
    centres = 125 * 2.0 ** np.arange(8)
    for centre, dies in zip(centres, (3.0, 3.1, 2.9, 2.6, 2.2, 1.7, 1.1, 0.6)):
        band = np.exp(-((np.log2(freq + 1) - np.log2(centre)) / 0.6) ** 2)
        noise = np.fft.irfft(np.fft.rfft(rng.standard_normal((n, 2)), axis=0) * band[:, None], n, axis=0)
        out += noise / noise.std() * np.exp(-6.91 * t / dies)[:, None] * (0.8 if centre < 200 else 1.0)
    out *= (np.clip((t - 0.028) / 0.05, 0, 1) ** 1.5)[:, None] * 0.35
    for _ in range(16):
        at = rng.uniform(0.012, 0.085)
        out[int(at * SR), rng.integers(2)] += 9.0 * np.exp(-at * 22) * rng.choice([-1, 1])
    return out / np.sqrt((out**2).sum())


def filtered(x, shape):
    n, size = len(x), SIZE
    return np.fft.irfft(np.fft.rfft(x, size, axis=0) * shape(np.fft.rfftfreq(size, 1 / SR))[:, None], size, axis=0)[:n]


def followed(x, seconds):
    k = np.exp(-0.5 * (np.arange(-3, 3, 1 / (seconds * SR))) ** 2)
    size = SIZE
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(k / k.sum(), size), size)[len(k) // 2: len(k) // 2 + len(x)]


def limited(x, ceiling=0.84):
    peak = np.abs(x).max(1)
    n = int(0.004 * SR)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    held = np.lib.stride_tricks.sliding_window_view(np.pad(need, (n, n), mode="edge"), 2 * n + 1).min(1)
    k = np.hanning(2 * n + 1)
    return x * np.convolve(np.pad(held, (n, n), mode="edge"), k / k.sum(), "valid")[:, None]


def finish(out, line):
    room = hall()
    size = SIZE
    back = np.fft.irfft(np.fft.rfft(filtered(wet, lambda f: f**2 / (f**2 + 160**2)), size, axis=0) * np.fft.rfft(room, size, axis=0), size, axis=0)[:N]
    mixed = dry + back * 1.35
    # Less mud around 300 Hz, a little more air on top, nothing below 28 Hz.
    mixed = filtered(mixed, lambda f: f**4 / (f**4 + 28**4) * (1 - 0.22 * np.exp(-((np.log2(f + 1) - np.log2(300)) / 0.7) ** 2)) * (1 + 0.28 / (1 + (7000 / (f + 1)) ** 2)))


    mixed *= np.interp(np.arange(N) / SR, *line)[:, None]
    # The loudest second sets the scale. What is louder than a third of it comes down a little, and the last peaks are caught.
    level = np.sqrt(np.maximum(followed((mixed**2).mean(1), 0.09), 1e-12))
    top = np.quantile(level[: int(LAST * SR)], 0.98)
    mixed *= (np.maximum(level / (top / 3), 1.0) ** -0.22 / top)[:, None]
    fade = np.interp(np.arange(N) / SR, [0, 0.02, LAST - 1.1, LAST], [0, 1, 1, 0])
    mixed = (mixed * fade[:, None])[: int(LAST * SR)]


    final = limited(mixed * 0.34)
    final += (rng.random(final.shape) - rng.random(final.shape)) / 2**23
    data = np.clip(final * 2**23, -(2**23), 2**23 - 1).astype("<i4")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(data.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
    print(f"peak {np.abs(final).max():.2f}, rms {np.sqrt((final**2).mean()):.3f}")
