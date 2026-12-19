"""Test the hidden response against realistic redshift mixing and anchor precision."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import ndtr

from high_redshift_velocity import step


def forecast(law, redshifts, n, w0, point_sigma):
    # Gaussian window truncated to physical range. This is an explicit design
    # response, not a surrogate for either held-out survey.
    edges = np.linspace(0, 4, 8001)
    z = (edges[:-1] + edges[1:]) / 2
    shape = step(z, law)
    kernels = []
    for center, width in zip(redshifts, w0):
        if width == 0:
            kernels.append(float(step(center, law)))
            continue
        p = np.diff(ndtr((edges - center) / width))
        p /= p.sum()
        kernels.append(float(p @ shape))
    kernels = np.array(kernels)
    const = np.ones(len(n))
    scale = np.sqrt(n) / np.array(point_sigma)
    if np.ptp(kernels) < 1e-10:
        return dict(identified=False, window_responses=kernels.tolist())
    centered = kernels - np.average(kernels, weights=scale**2)
    _, r = np.linalg.qr(scale[:, None] * np.stack([const, centered], axis=1))
    error = 1 / abs(r[1, 1])
    np.testing.assert_allclose(error, 1 / np.linalg.norm(scale * centered), rtol=2e-12)
    return dict(
        identified=True,
        window_responses=kernels.tolist(),
        sigma_alpha=error,
        separation=abs(law["alpha"]) / error,
    )


def run(root):
    base = root / "verification/results"
    law = json.loads((base / "sahyadri-coverage.json").read_text())["designs"][
        "only_above_1_4"
    ]["separable_quadratic"]
    layouts = {
        "plateau_only": [1.65, 1.85, 2.05, 2.25],
        "high_edge": [1.50, 1.69, 1.98, 2.25],
        "onset_bracket": [1.35, 1.69, 1.98, 2.25],
        "earlier_anchor": [1.00, 1.69, 1.98, 2.25],
    }
    curves = {}
    for name, z in layouts.items():
        curves[name] = {
            str(width): forecast(law, z, [1] * 4, [width] * 4, [1] * 4)
            for width in (0, 0.03, 0.06, 0.12, 0.20)
        }
    result = dict(
        configurations=layouts,
        unit_noise=curves,
        interpretation="Four Gaussian redshift windows of identical specified width and unit independent error on the k² amplitude. The number labeled separation is in these arbitrary unit-amplitude noise units. Ratios isolate how the window and location change leverage after an unknown stationary quadratic is removed. Real survey covariance and calibration would dictate forecast significance.",
    )
    (base / "high-redshift-windows.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(
        "WINDOW LEVERAGE",
        [
            (s, {w: m.get("sigma_alpha") for w, m in r.items()})
            for s, r in curves.items()
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    run(p.parse_args().root)
