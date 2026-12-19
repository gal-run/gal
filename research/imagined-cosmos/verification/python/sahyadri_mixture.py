"""Propagate satellite-number uncertainty through the observed same-position transfer fit."""

import argparse
import json
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from sahyadri_projection import archived_weight, jackknife


def real_design(t):
    return np.concatenate([t.real, t.imag], axis=0)


def epoch_response(frac, hosts, satellites, x, weights):
    """Value and exact derivative of one epoch's contribution to the signed log response."""
    difference = real_design(satellites - hosts)
    t = real_design(hosts) + frac * difference
    A, y = t[:, 1:], t[:, 0]
    dA, dy = difference[:, 1:], difference[:, 0]
    gram = A.T @ A
    b = np.linalg.solve(gram, A.T @ y)
    db = np.linalg.solve(gram, dA.T @ (y - A @ b) + A.T @ (dy - dA @ b))
    basis = np.array([np.ones(len(x)), x * x, x**4])
    response = 1 + b @ basis
    if response.min() <= 0:
        raise ValueError("Nonpositive transfer")
    return float(weights @ np.log(response)), float(weights @ ((db @ basis) / response))


def finite_bound(width, base, frac, terms):
    """Maximize the separable objective over a bounded interval at each epoch."""
    lower = []
    upper = []
    flo = []
    fhi = []
    for f, term in zip(frac, terms):
        a, b = max(0.0, f - width), min(1.0, f + width)
        points = np.linspace(a, b, 17)
        values = np.array([term(p)[0] for p in points])
        candidates = list(zip(values, points))
        for sign in (-1, 1):
            for i in range(1, len(points) - 1):
                if sign * values[i] <= min(sign * values[i - 1], sign * values[i + 1]):
                    v = minimize_scalar(
                        lambda p: sign * term(p)[0],
                        bounds=(points[i - 1], points[i + 1]),
                        method="bounded",
                        options={"xatol": 2e-12},
                    )
                    candidates.append((sign * v.fun, v.x))
        val0, f0 = min(candidates)
        val1, f1 = max(candidates)
        lower.append(val0)
        upper.append(val1)
        flo.append(f0)
        fhi.append(f1)
    lo = sum(lower) - base
    hi = sum(upper) - base
    if abs(lo) > abs(hi):
        return abs(lo), flo, lo
    return abs(hi), fhi, hi


def study(cache, design, expected):
    epochs = json.loads((cache / "epochs.json").read_text())
    keys = sorted(epochs, key=epochs.get)
    zs = np.array([epochs[s] for s in keys])
    x, weight, _ = archived_weight(design, zs)
    hosts = []
    sats = []
    frac = []
    mix_error = []
    for s in keys:
        with np.load(cache / f"modes-{s}-96.npz") as p:
            h, all_tracers, u = p["measurements"][:3]
            n = p["counts"]
        f = n[2] / n[1]
        err = float(np.max(abs((1 - f) * h + f * u - all_tracers)))
        assert n[0] + n[2] == n[1] and err < 1e-10
        hosts.append(h)
        sats.append(u)
        frac.append(float(f))
        mix_error.append(err)
    frac = np.array(frac)
    terms = [
        lambda f, i=i: epoch_response(f, hosts[i], sats[i], x, weight[:, i])
        for i in range(len(keys))
    ]
    vals, g = np.array([term(f) for term, f in zip(terms, frac)]).T
    B = float(vals.sum())
    np.testing.assert_allclose(B, expected["B"], atol=1e-13)
    for i, term in enumerate(terms):
        eps = 1e-5
        np.testing.assert_allclose(
            (term(frac[i] + eps)[0] - term(frac[i] - eps)[0]) / (2 * eps),
            g[i],
            atol=2e-10,
        )
    leave = []
    b_leave = []
    for mode in range(len(hosts[0])):
        keep = np.arange(len(hosts[0])) != mode
        r = np.array(
            [
                epoch_response(f, h[keep], u[keep], x, w)
                for f, h, u, w in zip(frac, hosts, sats, weight.T)
            ]
        )
        leave.append(r[:, 1])
        b_leave.append(r[:, 0].sum())
    leave = np.array(leave)
    np.testing.assert_allclose(
        jackknife(b_leave), expected["sigma_delete_mode"], atol=2e-12
    )
    limit = design["required_external_sigma"]
    linear = limit / np.abs(g).sum()
    width = brentq(
        lambda a: finite_bound(a, B, frac, terms)[0] - limit, 0, 1, xtol=1e-12
    )
    adv, witness, change = finite_bound(width, B, frac, terms)
    realized = sum(term(f)[0] for f, term in zip(witness, terms)) - B
    np.testing.assert_allclose(abs(realized), limit, atol=1e-13)
    assert np.max(np.abs(np.array(witness) - frac)) <= width + 1e-13
    # Cross-check all 32 corners against the one-dimensional extremum search.
    edges = list(product(*[(max(0.0, f - width), min(1.0, f + width)) for f in frac]))
    corner_max = max(
        abs(sum(term(v)[0] for term, v in zip(terms, corner)) - B) for corner in edges
    )
    assert adv >= corner_max - 1e-12
    scan = {}
    for e in (0.01, 0.02, 0.05):
        worst, _, sign = finite_bound(e, B, frac, terms)
        common = [
            sum(
                term(float(np.clip(f + shift, 0, 1)))[0] for term, f in zip(terms, frac)
            )
            - B
            for shift in (-e, e)
        ]
        scan[str(e)] = dict(worst_displacement=worst, common_shift_displacements=common)
    return dict(
        natural_fraction=frac.tolist(),
        natural_B=B,
        mixed_mode_max_error_kms=max(mix_error),
        epoch_derivatives=g.tolist(),
        derivative_internal_sigma=[jackknife(leave[:, i]) for i in range(len(keys))],
        derivative_common_shift=float(g.sum()),
        common_derivative_internal_sigma=jackknife(leave.sum(axis=1)),
        worst_case_linear_fraction_error=linear,
        finite_fraction_error=width,
        witness_fractions=witness,
        witness_delta_B=change,
        target=limit,
        corner_crosscheck_absolute=float(abs(adv - corner_max)),
        examples=scan,
        description="Absolute fractional errors on the satellite number fraction at each epoch. The finite witness is conditional on this box, catalogue, reference and interpolation. It is not a measured error or a survey constraint.",
    )


def run(root, folder, variant, output=None, source=None):
    res = root / "verification/results"
    design = json.loads((res / "common-joint.json").read_text())["design"]
    measured = json.loads((source or res / "sahyadri-velocity.json").read_text())
    records = {
        name: study(folder / sub, design, measured["fits"][name]["96"]["all"])
        for name, sub in [("default2048", "survey"), (variant, variant)]
    }
    (output or res / "sahyadri-mixture.json").write_text(
        json.dumps(records, indent=2, allow_nan=False) + "\n"
    )
    for name, r in records.items():
        print("MIXTURE", name, json.dumps(r))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("variant")
    args = parser.parse_args()
    run(args.root, args.folder, args.variant)
