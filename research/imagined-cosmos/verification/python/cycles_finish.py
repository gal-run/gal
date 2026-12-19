"""Denoise the Cycles exposures and prepare matched optical comparison images."""

import argparse
from pathlib import Path
import subprocess
import tempfile
import time
import numpy as np
from PIL import Image


def pfm_write(path, values):
    height, width = values.shape[:2]
    with path.open("wb") as stream:
        stream.write(f"PF\n{width} {height}\n-1.0\n".encode())
        stream.write(np.ascontiguousarray(values[::-1], dtype="<f4").tobytes())


def pfm_read(path):
    with path.open("rb") as f:
        if f.readline().strip() != b"PF":
            raise ValueError("RGB PFM expected")
        width, height = map(int, f.readline().split())
        scale = float(f.readline())
        v = np.frombuffer(f.read(), dtype="<f4" if scale < 0 else ">f4").reshape(
            height, width, 3
        )
    return v[::-1] * abs(scale)


def denoise(im, target, binary):
    with tempfile.TemporaryDirectory(dir=target.parent) as td:
        tmp = Path(td)
        raw = np.asarray(im).astype(np.float32) / 255
        pfm_write(tmp / "input.pfm", raw)
        cmd = [
            str(binary),
            "-d",
            "cpu",
            "--ldr",
            str(tmp / "input.pfm"),
            "--srgb",
            "-q",
            "high" if im.width > 1500 else "balanced",
            "--threads",
            "1",
            "-o",
            str(tmp / "out.pfm"),
            "-v",
            "0",
        ]
        subprocess.run(
            cmd, check=True, stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL
        )
        clean = pfm_read(tmp / "out.pfm")
        if not np.isfinite(clean).all():
            raise ValueError("Nonfinite denoised exposure")
        texture = 0.035 if im.width > 1500 else 0.012
        image = Image.fromarray(
            np.rint(255 * np.clip((1 - texture) * clean + texture * raw, 0, 1)).astype(
                "uint8"
            )
        )
        image.save(tmp / "clean.png", compress_level=2)
        (tmp / "clean.png").replace(target)


def process(root, binary, follow):
    todo = [("cycles", "clean-plates", n) for n in (336, 468, 696, 792)]
    todo += [
        ("motion", "clean-motion", n) for n in (*range(552, 696), *range(714, 766))
    ]
    for dst in ("clean-plates", "clean-motion"):
        (root / dst).mkdir(exist_ok=True)
    while todo:
        progressed = False
        for src, dst, n in todo.copy():
            name = f"{n:04d}.png"
            target = root / dst / name
            if not target.is_file():
                try:
                    with Image.open(root / src / name) as f:
                        im = f.convert("RGB")
                except (OSError, FileNotFoundError):
                    if follow:
                        continue
                    raise
                denoise(im, target, binary)
            todo.remove((src, dst, n))
            progressed = True
        if not progressed:
            time.sleep(2)


def comparison(root, out):
    from growth_instrument_film import Film, font
    from film_stage import Stage

    native = Image.open(root / "clean-plates/0468.png").convert("RGB")
    film = Film()
    old = Stage(*native.size, film.z, film.curves, font)
    gl, _ = old.frame(468 / 24)
    for name, im in (
        ("observatory-ring.jpg", native),
        ("observatory-ring-opengl.jpg", gl),
    ):
        im.save(out / name, quality=96, subsampling=0)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("assets", type=Path)
    p.add_argument("--oidn", type=Path)
    p.add_argument("--compare", type=Path)
    p.add_argument("--follow", action="store_true")
    args = p.parse_args()
    if args.oidn:
        process(args.assets, args.oidn, args.follow)
    if args.compare:
        comparison(args.assets, args.compare)
