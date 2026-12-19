"""Decode both shipping editions and measure the registered sonification in their actual stereo mix."""

import json
import re
import subprocess
import sys
import zipfile
import hashlib
from pathlib import Path
import numpy as np


def verify(root, work, ff):
    public = root / "public"
    info = {}
    for name, width, height in (
        ("gravity-afterword.mp4", 3840, 2160),
        ("gravity-afterword-720p.mp4", 1280, 720),
    ):
        p = public / name
        desc = subprocess.run(
            [ff, "-hide_banner", "-i", str(p)], capture_output=True
        ).stderr.decode()
        assert (
            f"{width}x{height}" in desc
            and "48000 Hz, stereo" in desc
            and "mov_text" in desc
        )
        scan = subprocess.run(
            [
                ff,
                "-nostdin",
                "-hide_banner",
                "-i",
                str(p),
                "-map",
                "0:v:0",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            check=True,
        ).stderr.decode()
        n = int(re.findall(r"frame=\s*(\d+)", scan)[-1])
        assert n == 1152
        info[name] = {
            "pixels": [width, height],
            "frames": n,
            "sha256": hashlib.file_digest(p.open("rb"), "sha256").hexdigest(),
        }
    main = str(public / "gravity-afterword.mp4")

    def decoded(*args):
        return subprocess.check_output(
            [ff, "-nostdin", "-v", "error", "-i", main, *args, "pipe:1"]
        )

    sound = np.frombuffer(
        decoded("-map", "0:a", "-ar", "48000", "-ac", "2", "-f", "f32le"), "<f4"
    ).reshape(-1, 2)
    assert abs(len(sound) / 48000 - 48) < 0.07
    r = json.loads((root / "verification/results/gravity-bench.json").read_text())
    b = r["models"][format(r["roots"][0], ".13g")]["scales"]
    freq = 246 * b["0.1"]["growth"]["2.0"]["mean"] / b["0.03"]["growth"]["2.0"]["mean"]
    peaks = {}
    for label, t, dt, target in (
        ("unison", 16.12, 0.49, 246),
        ("split", 24.02, 1.12, freq),
    ):
        sec = sound[round(48000 * t) : round(48000 * (t + dt))]
        f = np.fft.rfftfreq(131072, 1 / 48000)
        use = (f > 222) & (f < 253)
        window = np.hanning(len(sec))[:, None]
        fft = np.abs(np.fft.rfft(sec * window, n=131072, axis=0))
        measured = f[use][np.argmax(fft[use], axis=0)]
        assert max(abs(measured - [246, target])) < 2, (label, measured, target)
        peaks[label] = measured.tolist()
    loud = (
        subprocess.run(
            [
                ff,
                "-nostdin",
                "-hide_banner",
                "-i",
                main,
                "-vn",
                "-af",
                "ebur128=peak=true",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            check=True,
        )
        .stderr.decode()
        .split("Summary:")[-1]
    )
    lufs = float(re.search(r"I:\s*([-.\d]+) LUFS", loud)[1])
    dbtp = float(re.search(r"Peak:\s*([-.\d]+) dBFS", loud)[1])
    frames = np.frombuffer(
        decoded(
            "-map", "0:v", "-vf", "fps=2,scale=320:180,format=gray", "-f", "rawvideo"
        ),
        "u1",
    ).reshape(-1, 180, 320)
    assert len(frames) == 96
    motion = []
    for start, end in zip((0, 8, 16, 26, 36), (8, 16, 26, 36, 48)):
        seq = frames[start * 2 + 1 : end * 2]
        motion.append(
            float(np.max(np.abs(seq[:-1].astype(float) - seq[1:]).mean(axis=(1, 2))))
        )
    assert min(motion) > 0 and dbtp < 0 and -30 < lufs < -8
    with zipfile.ZipFile(public / "same-note-screening.zip") as z:
        for name in z.namelist():
            if name.endswith(".html"):
                continue  # offline links differ deliberately
            p = root / "whitepaper" / name if name.endswith(".pdf") else public / name
            assert z.read(name) == p.read_bytes(), name
        archive = z.namelist()
    independent = json.loads((work / "proof/gravity-audio.json").read_text())
    text = " ".join(q["text"].lower() for q in independent)
    for phrase in (
        "light bends",
        "microwave sky",
        "uncertainty",
        "single note",
        "rival",
    ):
        assert phrase in text
    result = {
        "editions": info,
        "sampled_frames_full_muted_cut": len(frames),
        "shot_motion": motion,
        "decoded_stereo_peak_Hz": peaks,
        "expected_short_wave_Hz": freq,
        "integrated_LUFS": lufs,
        "true_peak_dBTP": dbtp,
        "independent_audio_transcript": independent,
        "voice_review": "Automated speech transcription renders Octic approximately. The embedded and offline captions spell it correctly.",
        "offline_files": archive,
        "offline_bytes": (public / "same-note-screening.zip").stat().st_size,
    }
    (root / "verification/results/gravity-screen.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(
        "DECODED",
        peaks,
        "loudness",
        lufs,
        dbtp,
        "complete frames",
        len(frames),
        "ZIP",
        len(archive),
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
