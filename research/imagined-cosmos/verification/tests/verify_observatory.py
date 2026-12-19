"""Verify the encoded observatory movie against its source images, audio cues and format."""

import argparse
from pathlib import Path
import subprocess
import sys
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from observatory_cut import Observatory, W, H, FPS, SECONDS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("movie", type=Path)
    parser.add_argument("--proof", type=Path)
    args = parser.parse_args()
    sequences = (
        ("motion", "png", [*range(552, 696), *range(714, 766)], (W, H)),
        ("clean-motion", "png", [*range(552, 696), *range(714, 766)], (W, H)),
        ("webframes", "jpg", range(264), (W, H)),
        ("clean-plates", "png", (336, 468, 696, 792), (2240, 1260)),
    )
    for folder, suffix, indices, dimensions in sequences:
        directory = args.work / folder
        expected = {f"{index:04d}.{suffix}" for index in indices}
        assert {p.name for p in directory.glob(f"*.{suffix}")} == expected, folder
        for filename in expected:
            with Image.open(directory / filename) as picture:
                assert picture.size == dimensions, (folder, filename, picture.size)
        print("SOURCE RESOLUTION", folder, len(expected), dimensions)
    source = Observatory(args.work)
    exe = imageio_ffmpeg.get_ffmpeg_exe()

    def decode(*cmd):
        return subprocess.check_output(
            [exe, "-nostdin", "-v", "error", *cmd], stdin=subprocess.DEVNULL
        )

    data = decode("-i", str(args.movie), "-an", "-f", "framemd5", "-").splitlines()
    frames = [d for d in data if d[:1].isdigit()]
    assert (
        len(frames) == FPS * SECONDS and len({r.split(b",")[-1] for r in frames}) > 750
    )
    assert any(f"{W}x{H}".encode() in l for l in data if b"dimensions" in l)
    sheet = Image.new("RGB", (1080, 622), (8, 14, 18))
    times = [0.5, 3.5, 9, 14, 20, 26, 30.5, 33, 39, 43.5, 46, 51]
    avg = []
    for idx, t in enumerate(times):
        raw = decode(
            "-ss",
            str(t),
            "-i",
            str(args.movie),
            "-frames:v",
            "1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        )
        image = Image.frombytes("RGB", (W, H), raw)
        src = source.frame(round(t * FPS))
        mae = np.abs(
            np.asarray(image).astype("int16") - np.asarray(src).astype("int16")
        ).mean()
        assert mae < 7.0, (t, mae)
        avg.append(round(float(mae), 2))
        thumb = image.resize((270, 152), Image.Resampling.LANCZOS)
        x, y = (idx % 4) * 270, (idx // 4) * 202
        sheet.paste(thumb, (x, y))
        ImageDraw.Draw(sheet).text((x + 5, y + 159), f"{t:g} s", fill=(224, 226, 209))
    sound = np.frombuffer(
        decode(
            "-i", str(args.movie), "-vn", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"
        ),
        "<f4",
    ).reshape(-1, 2)
    rms = lambda a, b: float(
        np.sqrt(np.mean(sound[round(a * 48000) : round(b * 48000)] ** 2))
    )
    assert (
        round(len(sound) / 48000, 1) == SECONDS and max(np.abs(sound).max(axis=0)) < 1
    )
    assert rms(31.5, 31.72) < 0.001 and rms(31.85, 32.12) > 0.012 and rms(39, 44) > 0.02
    assert np.sqrt(np.mean((sound[:, 0] - sound[:, 1]) ** 2)) > 0.004
    olds = Image.open(args.movie.parent / "observatory-ring-opengl.jpg")
    news = Image.open(args.movie.parent / "observatory-ring.jpg")
    assert olds.size == news.size == (2240, 1260)
    clouds = [
        np.asarray(Image.open(args.movie.parent / n))
        for n in ("growth-octic.webp", "growth-response.webp")
    ]
    assert clouds[0].shape == clouds[1].shape == (1080, 1920, 3)
    density_diff = np.abs(clouds[0].astype("int16") - clouds[1].astype("int16")).mean()
    assert 0.5 < density_diff < 35
    if args.proof:
        sheet.crop((0, 0, 1080, 582)).save(args.proof, quality=91)
    print(
        "ENCODED",
        len(frames),
        "frames",
        W,
        H,
        "stereo",
        SECONDS,
        "seconds",
        "picture mean errors",
        avg,
    )
    print(
        "SIMULATED_PAIR mean absolute display change",
        density_diff,
        "pause/contact/volume RMS",
        rms(31.5, 31.72),
        rms(31.85, 32.12),
        rms(39, 44),
    )


if __name__ == "__main__":
    main()
