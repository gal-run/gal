#!/usr/bin/env python3
"""Does an energy of empty space that was once larger by beta, rho = rho0 [1 + beta (1 - a^3)], agree with galaxies, exploding stars and the oldest light?

    rising_energy_distances.py [OUTPUT.json]

Direct part: written from the formulas; amount of matter and both scales free. Fitted part: the project's own acoustic program (gft_stabilized_cmb.py),
which adds the oldest light. Without the oldest light both parts have to agree to 0.05 in every sum of squares, or nothing is written.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from gft_stabilized_cmb import AcousticProfile

ROOT = Path(__file__).resolve().parents[2]
BETAS = (0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5)
STARS = ("pantheonplus", "desy5", "desdovekie", "union3")
RADIATION = 8.6e-5


def load(name):
    return json.loads((ROOT / "data/dr2-exact" / name).read_text())


GALAXIES, LIGHT, SETS = load("bao.json"), load("cmb-prior.json"), {n: load(f"sn-{n}.json") for n in STARS}
Z, D, KIND = np.array(GALAXIES["z"]), np.array(GALAXIES["value"]), GALAXIES["kind"]
WEIGHT = np.linalg.inv(np.array(GALAXIES["cov"]))
GRID = np.linspace(0, 2.5, 50001)


def direct(beta, matter):
    """Sums of squares of the galaxies and of each collection of stars, for one universe."""
    a = 1 / (1 + GRID)
    e = np.sqrt(matter / a**3 + RADIATION / a**4 + (1 - matter - RADIATION) * (1 + beta * (1 - a**3)))
    far = np.r_[0, np.cumsum((1 / e[1:] + 1 / e[:-1]) / 2) * (GRID[1] - GRID[0])]
    across, along = np.interp(Z, GRID, far), 1 / np.interp(Z, GRID, e)
    t = np.array([h if "DH" in k else m if "DM" in k else (z * m * m * h) ** (1 / 3) for k, z, m, h in zip(KIND, Z, across, along)])
    rest = D - (t @ WEIGHT @ D) / (t @ WEIGHT @ t) * t
    out = [rest @ WEIGHT @ rest]
    for s in SETS.values():
        mu = 5 * np.log10(np.interp(np.array(s["knotsZ"]), GRID, far))
        out.append(s["c"] - 2 * np.array(s["b"]) @ mu + mu @ np.array(s["M"]) @ mu)
    return out


def growth(beta, matter, redshifts):
    """Growing mode D and dD/dln(a) at the redshifts, by Runge and Kutta's method."""
    e2 = lambda a: matter / a**3 + RADIATION / a**4 + (1 - matter - RADIATION) * (1 + beta * (1 - a**3))
    slope = lambda a: -3 * matter / a**4 - 4 * RADIATION / a**5 - 3 * (1 - matter - RADIATION) * beta * a * a
    f = lambda a, y: np.array([y[1], -(3 / a + slope(a) / (2 * e2(a))) * y[1] + 1.5 * matter / (a**5 * e2(a)) * y[0]])
    grid, y = np.geomspace(1e-3, 1, 6000), np.array([1e-3 + 2 / 3 * RADIATION / matter, 1.0])
    rows = [y]
    for a, c in zip(grid, grid[1:]):
        h = c - a
        k1 = f(a, y); k2 = f(a + h / 2, y + h / 2 * k1); k3 = f(a + h / 2, y + h / 2 * k2); k4 = f(c, y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); rows.append(y)
    rows, at = np.array(rows), 1 / (1 + np.array(redshifts))
    return np.interp(at, grid, rows[:, 0]), np.interp(at, grid, grid * rows[:, 1])


def fitted(beta, stars, light=True):
    """The project's program: baryons, matter and present dark density free. Without the oldest light the baryons, which then only set the ruler, are held near their usual amount."""
    program = AcousticProfile(GALAXIES, LIGHT, SETS[stars] if stars else None, 48)
    def misses(x):
        galaxies, oldest, *rest = program.residual(np.r_[x, beta * x[2]], "octic")
        return np.concatenate([galaxies, oldest if light else [(x[0] - 0.02237) / 0.00015], *rest])
    best = min(least_squares(misses, start, x_scale=[1.5e-4, 1.2e-3, 0.03],
                             bounds=([0.01, 0.05, 0.02], [0.04, 0.4, 1]), jac="3-point", ftol=1e-12, xtol=1e-12, gtol=1e-9, max_nfev=300).cost
               for start in ([0.0224, 0.140, 0.32], [0.0224, 0.143, 0.27]))
    return 2 * best + (program.sn.constant if stars else 0)


def main():
    matters = np.arange(0.24, 0.40, 0.001)
    table = {b: np.array([direct(b, m) for m in matters]) for b in BETAS}
    out = {"law": "rho = rho0 [1 + beta (1 - a^3)]", "free": "matter fraction, length of the ruler, brightness of the stars", "galaxies": {}, "galaxies_stars": {}, "with_oldest_light": {}, "growth_gap": {}}
    out["galaxies"] = {str(b): float(table[b][:, 0].min()) for b in BETAS}
    curves, redshifts = [], np.linspace(0.1, 2.0, 39)      # 0.35 is the sixth
    for j, name in enumerate(STARS, 1):
        joint = {b: table[b][:, 0] + table[b][:, j] for b in BETAS}
        out["galaxies_stars"][name] = {str(b): float(joint[b].min() - joint[0.0].min()) for b in BETAS}
        ratio = {}
        for b in (0.0, 0.1, 0.5):
            speed = growth(b, matters[joint[b].argmin()], redshifts)[1]
            ratio[b] = speed / speed[0]
        out["growth_gap"][name] = {str(b): float(ratio[0.0][5] / ratio[b][5] - 1) for b in (0.1, 0.5)}
        curves.append(100 * (ratio[0.1] / ratio[0.0] - 1))
    out["growth_curve"] = {"law": "beta = 1/10 against a constant, percent, mean of the four collections", "redshift": redshifts.round(3).tolist(), "percent": np.mean(curves, axis=0).round(5).tolist()}
    for name in (None, *STARS):
        sums = {b: fitted(b, name) for b in (0.0, 0.1, 0.15, 0.5)}
        out["with_oldest_light"][name or "no stars"] = {str(b): float(v - sums[0.0]) for b, v in sums.items()}
    stored = json.loads((ROOT / "verification/results/gft-stabilized-cmb.json").read_text())["fits"]
    base = {n or "no stars": fitted(0.0, n) for n in (None, *STARS)}
    out["agreement_with_stored_constant_fits"] = max(abs(base["no stars" if n == "bao-only" else n] - v["constant"]["chi2"]) for n, v in stored.items())
    assert out["agreement_with_stored_constant_fits"] < 0.05
    out["agreement_of_the_two_programs"] = max(abs(fitted(b, n, False) - (table[b][:, 0] + (table[b][:, STARS.index(n) + 1] if n else 0)).min()) for n in (None, *STARS) for b in (0.0, 0.1, 0.5))
    assert out["agreement_of_the_two_programs"] < 0.05
    same = growth(0.0, 0.31, [0])[0][0]                   # equal matter, equal start: how much less the matter is clumped today
    out["less_clumped_today_equal_start"] = {str(b): float(1 - growth(b, 0.31, [0])[0][0] / same) for b in (0.1, 0.5)}
    text = json.dumps(out, indent=1) + "\n"
    Path(sys.argv[1]).write_text(text) if len(sys.argv) > 1 else print(text)


if __name__ == "__main__":
    main()
