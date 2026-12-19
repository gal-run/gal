"""Build a distributable, release-faithful flat-sky response from public M, W, C and P."""

import hashlib
import io
import json
import sys
from pathlib import Path
import numpy as np
from velocity_inputs import SAMPLES, filenames


def read_power(text):
    lines = text.splitlines()
    header = [i for i, line in enumerate(lines) if line.startswith("### header ###")]
    if len(header) != 2:
        raise ValueError("unrecognized measurement header")
    rows = np.loadtxt(io.StringIO("\n".join(lines[header[1] + 1 :])))
    if rows.shape[0] != 400:
        raise ValueError(rows.shape)
    counts = rows[:, 12].reshape(40, 10)

    def average(col):
        return np.ma.average(col.reshape(40, 10), axis=1, weights=counts).filled(np.nan)

    return average(rows[:, 1]), np.concatenate(
        [average(rows[:, 2 + 2 * l]) for l in range(5)]
    )


def run(root, folder):
    manifest = json.loads(
        (root / "verification/results/velocity-inputs.json").read_text()
    )
    arr = {}
    for key in SAMPLES:
        paths = {k: folder / v for k, v in filenames(key).items()}
        for p in paths.values():
            with p.open("rb") as f:
                assert (
                    hashlib.file_digest(f, "sha256").hexdigest()
                    == manifest["files"][p.name]["sha256"]
                )
        m, w, c = [np.loadtxt(paths[q]) for q in ("M", "W", "C")]
        assert (m.shape, w.shape, c.shape) == ((2000, 1200), (200, 2000), (200, 200))
        k, y = read_power(paths["P"].read_text())
        operator = w @ m
        # Check the release's multipole block ordering using a different finite input per ell.
        test = np.concatenate(
            [np.cos(np.arange(400) * (0.002 + i * 0.006)) * (i + 1) for i in range(3)]
        )
        wide = m @ test
        np.testing.assert_allclose(
            wide.reshape(5, 400)[::2].ravel(), test, rtol=1e-11, atol=1e-11
        )
        np.testing.assert_allclose(operator @ test, w @ wide, rtol=1e-10, atol=1e-11)
        np.testing.assert_allclose(c, c.T, rtol=1e-8, atol=1e-7)
        assert np.all(np.isfinite(y.reshape(5, 40)[:, 2:15]))
        arr.update(
            {
                key + "_response": operator,
                key + "_cov": c,
                key + "_k": k,
                key + "_observed": y,
            }
        )
        print(key, np.round(k[2:5], 6), np.round(y.reshape(5, 40)[:, 3], 2))
    dest = root / "verification/assets/velocity-spectrum-inputs.npz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(dest, **arr)
    print(dest, dest.stat().st_size)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
