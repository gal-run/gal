"""How much sample variance cancellation is present in released joint observables?"""

import json
import sys
from pathlib import Path
import numpy as np
from scipy.linalg import block_diag, eigh, solve_triangular


def whiten(block, data):
    return solve_triangular(np.linalg.cholesky(block), data, lower=True)


def canonical(c, n):
    s = np.sqrt(c.diagonal())
    q = c / s[:, None] / s[None, :]
    k = whiten(q[n:, n:], whiten(q[:n, :n], q[:n, n:]).T).T
    return np.linalg.svd(k, compute_uv=False)


def experiment(q, n, random, draws):
    # Bartlett draws use the 929 covariance degrees of freedom. Preserve exact
    # cross-probe structural zeros, e.g. spectroscopic samples on distinct sky.
    dim = len(q)
    nu = 929
    l = np.linalg.cholesky(q)
    mask = q[:n, n:] == 0
    maxcorr = []
    rown, col = np.tril_indices(dim, -1)
    for i in range(draws):
        a = np.diag(np.sqrt(random.chisquare(nu - np.arange(dim))))
        a[rown, col] = random.standard_normal(len(rown))
        v = l @ a
        c = v @ v.T / nu
        c[:n, n:][mask] = 0
        c[n:, :n] = c[:n, n:].T
        maxcorr.append(float(canonical(c, n)[0]))
    return np.quantile(maxcorr, [0.025, 0.5, 0.975]).tolist()


def run(root):
    rng = np.random.default_rng(270311)
    summary = {}
    for label, n in [("conservative", 48), ("fiducial", 64)]:
        with np.load(root / "verification/assets/common-volume-inputs.npz") as d:
            c = d[label + "_cov"]
        s = np.sqrt(c.diagonal())
        q = c / s[:, None] / s[None, :]
        b = block_diag(q[:n, :n], q[n:, n:])
        rr = canonical(q, n)
        a = eigh(q, b, eigvals_only=True)
        expected = np.sort(np.r_[1 - rr, np.ones(n - len(rr)), 1 + rr])
        np.testing.assert_allclose(a, expected, atol=2e-12)
        r = rr[0]
        mask = q[:n, n:] == 0
        null = b.copy()
        # The null still has precisely the release's allowed lens–motion entries.
        null[:n, n:] = np.where(mask, 0, 1e-14)
        null[n:, :n] = null[:n, n:].T
        info = dict(
            n_lensing=n,
            n_clustering=len(q) - n,
            canonical=rr.tolist(),
            max_r=float(r),
            D_gain_min=float(1 / np.sqrt(1 + r)),
            D_gain_max=float(1 / np.sqrt(1 - r)),
            conditional_gain_max=float(1 / np.sqrt(1 - r * r)),
            nonzero_cross_entries=int((~mask).sum()),
            empirical_diagonalized_max=float(max(abs(q[:n, n:]).ravel())),
            finite_930_gaussian_plugin_95=experiment(q, n, rng, 600),
            finite_930_zero_cross_95=experiment(null, n, rng, 600),
            hartlap_joint=(930 - len(q) - 2) / 929,
        )
        summary[label] = info
        print(label, info)
    for r in [0.0, 0.99]:
        c = np.array([[1, r], [r, 1]])
        d = np.array([1, -1])
        ratio = np.sqrt((d @ np.linalg.solve(c, d)) / (d @ d))
        np.testing.assert_allclose(ratio, (1 - canonical(c, 1)[0]) ** -0.5)
    summary["uncertainty"] = (
        "Published 930 SLICS covariance, including collaboration area and calibration adjustments. Gaussian plug-in and zero-cross simulations are finite-mock sensitivity experiments (600 per cut and null); neither is an empirical interval for the underlying r. The full-precision bound is conditional on the released matrix."
    )
    (root / "verification/results/common-covariance.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
