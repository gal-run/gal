"""Independently compute the redshift-node projection and injected error from released equations."""
import argparse
import json
from pathlib import Path

import numpy as np


def quadrature(design):
    k = np.asarray(design["k"])
    z = np.asarray(design["z"])
    psi = np.asarray(design["normalized_spectral_shapes"])
    target = np.asarray(design["target_weights"])
    _, w = np.polynomial.legendre.leggauss(k.size)
    wk = w * k**2 / np.dot(w, k**2)
    x = k / .1
    basis = np.array([np.ones_like(k), x**2, x**4]).T
    moment = basis[:, 1:].T @ (wk[:, None] * psi)
    columns = np.abs(moment).argmax(axis=0)
    idx = np.arange(z.size)
    wz = target[columns, idx] / moment[columns, idx]
    assert wz.min() > 0
    np.testing.assert_allclose(moment * wz, target, atol=1e-13)
    np.testing.assert_allclose(wz.sum(), 1, atol=2e-13)
    left = (z - 1.5) / .5
    right = (2.2559480881413783 - z) / .2559480881413783
    support = np.clip(np.minimum(left, right), 0, 1)
    return basis, wk * (psi @ (wz * support))


def check(rows, basis, weights, sign):
    total = rows.sum(axis=0)
    results = []
    for row in np.concatenate((total[None], total[None] - rows), axis=0):
        eva, eve = np.linalg.eigh(row[:3])
        if eva[0] <= eva[-1] * 1e-9:
            return None
        beta = eve @ ((eve.T @ row[3]) / eva)
        predicted = 1 + basis @ beta
        if predicted.min() <= 0:
            return None
        results.append(sign * np.dot(weights, np.log(predicted)))
    return results[0], np.array(results[1:])


def jackknife(x):
    return (x.size - 1)**.5 * x.std()


def validate(root):
    folder = root / "verification"
    report = json.loads((folder / "results/large-z2-reconstruction.json").read_text())
    design = json.loads((folder / "results/common-joint.json").read_text())["design"]
    basis, weights = quadrature(design)
    blind = report["blind"]
    known = blind["truth"]["expected_node_B"]
    analytical = np.log(1 + basis @ np.array(blind["truth"]["coefficients"])) @ weights
    np.testing.assert_allclose(known, analytical, atol=1e-12)
    compared = 0
    unusable = 0
    with np.load(folder / "assets/large-z2-modes.npz", allow_pickle=False) as file:
        for tag, inverse in (("restricted_spectrum", "restricted"), ("aliased", "aliased")):
            dense = file[f"blind__{tag}_dense"]
            for i in range(2):
                reference, leave = check(dense[i,2], basis, weights, 1)
                np.testing.assert_allclose(reference, known, atol=2e-12)
                for name, row in blind["recovered"].items():
                    if not name.startswith(tag+"_"):
                        continue
                    for j, method in enumerate(("first", "second", "combined", "cross_reference")):
                        expected = row[i][method]["error_vs_dense"]
                        fit = check(file["blind__"+name][i,j], basis, weights, 1)
                        if fit is None:
                            assert not expected["valid"]
                            unusable += 1
                            continue
                        value, omit = fit
                        delta = value - reference
                        bounds = abs(delta) + 1.96 * jackknife(omit-leave)
                        np.testing.assert_allclose([delta,bounds], [expected["node_difference"],expected["upper_abs_approx95"]],
                                                   atol=1e-10, rtol=2e-9)
                        compared += 1
                for mesh in ("mesh_96", "mesh_128"):
                    rows = file[f"inverse__{inverse}__{mesh}"][i].sum(axis=0)
                    fit = check(rows, basis, weights, -1)
                    expected = report["inverse"]["stats"][inverse]["cases"][mesh][i]["combined"]
                    if fit is None:
                        assert not expected["valid"]
                        unusable += 1
                        continue
                    delta = fit[0] - known
                    bound = abs(delta) + 1.96 * jackknife(fit[1])
                    np.testing.assert_allclose((delta,bound), (expected["error_vs_hidden_truth"],expected["approx95_abs_error"]),
                                               atol=1e-10, rtol=2e-9)
                    compared += 1
    assert compared + unusable == 2 * 2 * (4*5 + 2)
    print(f"INDEPENDENT_EIGENSOLVE {compared} finite results and {unusable} unidentified fits audited at two mass cuts.")
    return compared, unusable


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    validate(p.parse_args().root)
