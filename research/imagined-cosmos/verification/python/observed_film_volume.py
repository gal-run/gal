"""Render a native UHD camera move through the existing paired first-order matter fields."""

import argparse
from pathlib import Path
from matter_optics import MatterLens

TOTAL = 120


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("npz", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    a.dest.mkdir(exist_ok=True, parents=True)
    lens = MatterLens(a.npz, 3840, 2160)
    for i in range(TOTAL):
        t = i / (TOTAL - 1)
        path = a.dest / f"{i:03d}.jpg"
        if path.exists():
            continue
        im = lens.frame(0.78 * t, 1.01, 128)
        tmp = path.with_suffix(".tmp")
        im.save(tmp, format="JPEG", quality=95, subsampling=0)
        tmp.replace(path)
        if i % 12 == 0 or i == TOTAL - 1:
            print("Native volume frame", i, flush=True)


if __name__ == "__main__":
    main()
