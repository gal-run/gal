"""Decode both movies, validate chapter boundaries, key images, design evidence and mix."""

import hashlib, json, re, subprocess, sys
from pathlib import Path
import imageio_ffmpeg
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from same_note_story import SCENES, END, FPS, MASTER, SMALL, end
from same_note_picture import CuttingRoom
from verify_observed_film import decode


def verify(root, archive, stage, out):
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    movie = root / "public" / MASTER

    def sha(p):
        with p.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    editions = {}
    for n, dims in [(MASTER, "3840x2160"), (SMALL, "1280x720")]:
        p = root / "public" / n
        proc = subprocess.run(
            [ff, "-hide_banner", "-nostdin", "-i", str(p)], capture_output=True
        )
        info = proc.stderr.decode()
        chap = [
            (round(float(a), 3), round(float(b), 3))
            for a, b in re.findall(
                r"Chapter #0:\d+: start ([.\d]+), end ([.\d]+)", info
            )
        ]
        assert chap == [(s.start, end(i)) for i, s in enumerate(SCENES)], chap
        assert dims in info and "48000 Hz, stereo" in info and "mov_text" in info, info[
            -2200:
        ]
        frames, secs = imageio_ffmpeg.count_frames_and_secs(str(p))
        assert frames == END * FPS and abs(secs - END) < 0.08
        editions[n] = dict(
            frames=frames,
            seconds=secs,
            dimensions=dims,
            sha256=sha(p),
            bytes=p.stat().st_size,
        )
    expected_cues = sum(len(s.lines) for s in SCENES)
    assert (root / "public/same-note.vtt").read_text().count(" --> ") == expected_cues
    sheet = Image.new("RGB", (1500, 1128))
    errs = []
    for i, times in enumerate(
        [
            (2, 9),
            (3, 9),
            (2, 9),
            (2, 8),
            (3, 7),
            (2, 10),
            (2, 8),
            (4, 10),
            (4, 10),
            (2, 9),
            (3, 12),
            (4, 14),
        ]
    ):
        c = CuttingRoom(i, root, archive, stage, out)
        for j, t in enumerate(times):
            actual = decode(ff, movie, SCENES[i].start + t)
            theory = c.frame(t).resize(actual.size, Image.Resampling.BOX)
            error = float(
                np.mean(np.abs(np.asarray(actual, float) - np.asarray(theory, float)))
            )
            assert error < 8.0, (i, t, error)
            errs.append(error)
            if j == 1:
                sheet.paste(actual.resize((500, 282)), ((i % 3) * 500, (i // 3) * 282))
    sheet.save(out / "final-stills.jpg", quality=93)
    cmd = [
        ff,
        "-nostdin",
        "-v",
        "error",
        "-i",
        str(movie),
        "-map",
        "0:a:0",
        "-f",
        "f32le",
        "-ar",
        "48000",
        "-ac",
        "2",
        "pipe:1",
    ]
    pcm = np.frombuffer(
        subprocess.check_output(cmd, stdin=subprocess.DEVNULL), "<f4"
    ).reshape(-1, 2)
    rms = lambda t, dt: float(
        np.sqrt(np.mean(pcm[round(t * 48000) : round((t + dt) * 48000)] ** 2))
    )
    segments = [rms(s.start, end(i) - s.start) for i, s in enumerate(SCENES)]
    assert min(segments) > 0.014 and abs(pcm).max() < 0.99
    bands = []
    for t, k in [(98.6, "one"), (110.7, "two")]:
        x = pcm[round(48000 * t) : round(48000 * (t + 2.4))]
        amp = abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0))
        freq = np.fft.rfftfreq(len(x), 1 / 48000)
        found = []
        for c in (0, 1):
            select = (freq > 227) & (freq < 255)
            found.append(float(freq[select][np.argmax(amp[select, c])]))
        bands.append(dict(response=k, left_peak_Hz=found[0], right_peak_Hz=found[1]))

    def pulse(t, base):
        vals = pcm[round(t * 48000) : round((t + 0.23) * 48000)].mean(axis=1)
        f = np.fft.rfftfreq(len(vals), 1 / 48000)
        y = abs(np.fft.rfft(vals * np.hanning(len(vals))))
        ok = np.abs(f - base) < 9
        return float(f[ok][np.argmax(y[ok])])

    motif = [
        [pulse(t + off, f) for off, f in [(0.0, 196.0), (0.31, 293.665), (1.11, 196.0)]]
        for t in (0.08, 123.86)
    ]
    levels = subprocess.run(
        [
            ff,
            "-nostdin",
            "-hide_banner",
            "-i",
            str(movie),
            "-vn",
            "-af",
            "loudnorm=I=-16:TP=-1.8:LRA=12:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
    ).stderr.decode()
    ebu = json.loads(levels[levels.rfind("{") : levels.rfind("}") + 1])
    result = dict(
        editions=editions,
        chapters=len(SCENES),
        captions=expected_cues,
        decoded_shots_checked=len(errs),
        maximum_mean_pixel_difference=max(errs),
        sound=dict(
            ebu_integrated_LUFS=float(ebu["input_i"]),
            ebu_true_peak_dBTP=float(ebu["input_tp"]),
            loudness_range_LU=float(ebu["input_lra"]),
            chapter_rms=segments,
            forecast_voice_dominant_frequencies=bands,
            three_note_motif_opening_and_return_Hz=motif,
        ),
    )
    (root / "verification/results/same-note-film.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result))


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
