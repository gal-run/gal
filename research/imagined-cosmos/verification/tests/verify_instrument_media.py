"""Decode the encoded master and compare its picture, scientific geometry and stereo timing."""

import argparse
from pathlib import Path
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from film_geometry import path_point, world_y
from growth_instrument_film import Film, W, H, FPS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("--proof", type=Path)
    args = parser.parse_args()
    film = Film()
    exe = imageio_ffmpeg.get_ffmpeg_exe()

    def decode(*arguments):
        return subprocess.check_output(
            [exe, "-nostdin", "-v", "error", *arguments], stderr=subprocess.STDOUT
        )

    # Full decode checks the tail and actual delivered frame count.
    frame_hashes = decode(
        "-i", str(args.movie), "-an", "-f", "framemd5", "-"
    ).splitlines()
    frames = [row for row in frame_hashes if row[:1].isdigit()]
    assert len(frames) == 45 * FPS
    assert len({row.split(b",")[-1] for row in frames}) > 400
    starts = [path_point(0.35, film.z, s) for s in film.curves]
    ends = [path_point(2.0, film.z, s) for s in film.curves]
    assert np.linalg.norm(starts[0] - starts[1]) < 1e-8
    assert np.isclose(
        ends[0][1] - ends[1][1],
        world_y(film.curves[0][-1]) - world_y(film.curves[1][-1]),
    )
    assert ends[0][1] - ends[1][1] > 0.44
    samples = [4.0, 9.0, 14.0, 20.0, 26.0, 30.0, 33.0, 40.0]
    grid = Image.new("RGB", (960, 540), (13, 22, 23))
    errors = []
    for i, t in enumerate(samples):
        rgb = decode(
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
        im = Image.frombytes("RGB", (W, H), rgb)
        err = np.abs(
            np.asarray(im).astype("int16") - np.asarray(film.frame(t)).astype("int16")
        ).mean()
        assert err < 7.0, (t, err)
        errors.append(round(float(err), 2))
        grid.paste(im.resize((240, 135)), ((i % 4) * 240, 70 + (i // 4) * 205))
    if args.proof:
        grid.crop((0, 70, 960, 410)).save(args.proof, quality=90)
    raw = decode(
        "-i", str(args.movie), "-vn", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"
    )
    stereo = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
    assert round(len(stereo) / 48000, 1) == 45.0

    def level(a, b):
        interval = stereo[round(a * 48000) : round(b * 48000)]
        return float(np.sqrt(np.mean(interval**2)))

    pause, contact = level(31.50, 31.72), level(31.85, 32.12)
    assert pause < 0.001 and contact > 0.012 and np.max(np.abs(stereo)) < 1.0
    side = stereo[:, 0] - stereo[:, 1]
    assert np.sqrt(np.mean(side**2)) > 0.005
    print(
        "Encoded master:",
        len(frames),
        "frames at 24 fps.",
        "Mean picture errors on 8-bit RGB:",
        errors,
    )
    print("Stereo RMS in the pause and on caliper contact:", pause, contact)


if __name__ == "__main__":
    main()
