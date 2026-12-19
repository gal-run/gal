"""Original score and spoken performance for The Weight of Light (48 seconds)."""

import json
import math
import sys
import wave
import zipfile
from pathlib import Path

END = 48
LINES = (
    (
        0.75,
        "That arc was a galaxy before it was a question. Its light took the long way around a cluster.",
    ),
    (
        8.9,
        "Galaxies fall. Light bends. Gravity has to tell both stories with the same equations.",
    ),
    (
        16.7,
        "Tune two universes to agree nearby. Listen further back. Only one separates the short waves from the long.",
    ),
    (
        26.5,
        "The microwave sky gives us a second reading. Its uncertainty is wider than the difference we predict.",
    ),
    (
        36.5,
        "Measure both scales at redshift two. A split would challenge our Octic hypothesis. A single note would challenge its rival.",
    ),
)


def perform(folder, dest):
    import onnxruntime as ort
    from piper import PiperVoice
    from piper.config import PiperConfig, SynthesisConfig

    ss = ort.SessionOptions()
    ss.intra_op_num_threads = 3
    ss.inter_op_num_threads = 1
    model = next(folder.glob("*.onnx"))
    voice = PiperVoice(
        ort.InferenceSession(
            str(model), sess_options=ss, providers=["CPUExecutionProvider"]
        ),
        PiperConfig.from_dict(json.loads(model.with_suffix(".onnx.json").read_text())),
    )
    for i, (_, line) in enumerate(LINES):
        f = dest / f"take-{i}.wav"
        with wave.open(str(f), "wb") as out:
            voice.synthesize_wav(
                line,
                out,
                syn_config=SynthesisConfig(
                    length_scale=0.98, noise_scale=0.40, noise_w_scale=0.62
                ),
            )
    with zipfile.ZipFile(
        dest / "gravity-voice.zip", "w", compression=zipfile.ZIP_DEFLATED
    ) as archive:
        for i in range(len(LINES)):
            name = f"take-{i}.wav"
            rec = zipfile.ZipInfo(name, date_time=(2026, 11, 27, 0, 0, 0))
            rec.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(rec, (dest / name).read_bytes())


def mix(root, dest):
    import numpy as np
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    from bell_score import RATE, Score

    with zipfile.ZipFile(root / "verification/assets/gravity-voice.zip") as archive:
        for i in range(len(LINES)):
            (dest / f"take-{i}.wav").write_bytes(archive.read(f"take-{i}.wav"))
    data = json.loads((root / "verification/results/gravity-bench.json").read_text())
    fit = data["caps"]["0.0001"]["roots"][0]
    scale = data["models"][format(fit, ".13g")]["scales"]
    ratio = (
        scale["0.1"]["growth"]["2.0"]["mean"] / scale["0.03"]["growth"]["2.0"]["mean"]
    )
    s = Score()
    s.output = np.zeros((RATE * END, 2), np.float32)
    for idx, (delta, frequency) in enumerate(((0, 196), (0.31, 293.6648), (1.11, 196))):
        s.metal(0.16 + delta, frequency, 0.42, [-0.60, 0.0, 0.62][idx], 3.6, True)
    s.breath(1.0, 6.8, 65, 1900, 0.034, -0.45)
    s.bow(3.6, 8.0, 65.406, 0.082, 0.30, 2.5, 2.2)
    for j in range(8):
        t = 8.55 + 0.79 * j
        s.click(t, 98, 0.14, -0.64)
        s.bow(t + 0.17, 1.65, 392, 0.039, 0.64, 0.16, 0.7)
    for t in (15.9, 20.1, 23.0):
        f = 246.0
        sep = 1 if t < 20 else ratio
        s.bow(t, 3.1, f, 0.21, -0.66, 0.20, 1)
        s.bow(t + 0.002, 3.1, f * sep, 0.21, 0.66, 0.20, 1)
    for j in range(7):
        s.bow(
            26.0 + 0.72 * j,
            4.4,
            73.416 * [1, 1.5, 2.01, 2.5, 3, 3.5, 4][j],
            0.041,
            (-1) ** j * (0.22 + 0.05 * j),
            1.25,
            1.4,
        )
    s.breath(28, 7.5, 140, 2450, 0.035, 0.18)
    for j, f in enumerate([98, 146.832, 196]):
        s.bow(35.5 + j * 0.79, 7.6 - j * 0.66, f, 0.07, (-1) ** j * 0.4, 0.9, 2.0)
    # Return of the first film's seal. On the third stroke the data determine the pitch interval.
    for j, (t, f) in enumerate(((43.9, 196), (44.21, 293.6648), (45.01, 196))):
        s.metal(t, f, 0.26, -0.64, 2.2, True)
        s.metal(t + 0.01, f * (ratio if j == 2 else 1), 0.26, 0.64, 2.2, True)
    music = s.output * 0.5 / max(abs(s.output).max(), 1e-6)
    voice = np.zeros(RATE * END)
    envelope = np.ones(RATE * END)
    cues = []
    for i, (start, line) in enumerate(LINES):
        sr, pcm = wavfile.read(dest / f"take-{i}.wav")
        audio = pcm.astype(float) / 32768
        active = np.where(abs(audio) > 0.003)[0]
        audio = audio[max(0, active[0] - int(0.05 * sr)) : active[-1] + int(0.1 * sr)]
        divisor = math.gcd(sr, RATE)
        audio = resample_poly(audio, RATE // divisor, sr // divisor)
        begin = round(start * RATE)
        last = begin + len(audio)
        assert (
            last
            < ((LINES[i + 1][0] - 0.18) if i + 1 < len(LINES) else END - 0.6) * RATE
        ), (i, len(audio) / RATE)
        voice[begin:last] = audio * 0.75 / max(np.max(abs(audio)), 0.2)
        fade = round(0.21 * RATE)
        envelope[begin - fade : begin] = np.linspace(1, 0.33, fade)
        envelope[begin:last] = 0.33
        envelope[last : last + fade] = np.linspace(0.33, 1, fade)
        cues.append((start, last / RATE, line))
    mix = music * envelope[:, None] + voice[:, None] * 0.91
    mix *= 0.88 / max(abs(mix).max(), 1e-6)
    wavfile.write(dest / "gravity.wav", RATE, np.round(mix * 32767).astype("<i2"))

    def stamp(s):
        millis = int(round(s * 1000))
        return f"00:{millis // 60000:02d}:{millis // 1000 % 60:02d}.{millis % 1000:03d}"

    (root / "public/gravity-afterword.vtt").write_text(
        "WEBVTT\n\n"
        + "\n\n".join(f"{stamp(s)} --> {stamp(e)}\n{line}" for s, e, line in cues)
        + "\n"
    )
    print("AUDIO", cues, "sonification interval", ratio)


if __name__ == "__main__":
    cmd, a, b = sys.argv[1:]
    if cmd == "perform":
        perform(Path(a), Path(b))
    if cmd == "mix":
        mix(Path(a), Path(b))
