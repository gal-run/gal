"""Fourth-order cosmographic fit to the original Pantheon catalogue, and the resulting clock bound on the vacuum term.

No dark-energy model is used. The distance mapping assumes spatial flatness (see CLOCK-BOUND.md, deviations).
Registered settings: series in y=z/(1+z) to fourth order, all 1,048 supernovae, absolute magnitude marginalized
analytically, released statistical plus systematic covariance, flat priors.
"""
import gzip
import json
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT/"inputs/optical-catalog"
THRESHOLD = 0.1


def series():
    """Luminosity distance in units of c/H0 as a series in y, derived from the Taylor expansion of a(t)."""
    t, z, y, q, j, s = sp.symbols("t z y q j s")
    scale = 1 + t - q*t**2/2 + j*t**3/6 + s*t**4/24
    c = sp.symbols("c1:5")
    lookback = sum(c[i]*z**(i+1) for i in range(4))
    condition = sp.expand(sp.series(scale.subs(t, lookback)*(1+z) - 1, z, 0, 5).removeO())
    found = {}
    for n in range(1, 5):
        found[c[n-1]] = sp.solve(condition.coeff(z, n).subs(found), c[n-1])[0]
    lookback = lookback.subs(found)
    comoving = -sp.integrate(sp.series(1/scale, t, 0, 4).removeO(), t)
    distance_z = sp.expand(sp.series((1+z)*comoving.subs(t, lookback), z, 0, 5).removeO())
    assert distance_z.coeff(z, 1) == 1 and sp.simplify(distance_z.coeff(z, 2) - (1-q)/2) == 0
    distance_y = sp.expand(sp.series(distance_z.subs(z, y/(1-y)), y, 0, 5).removeO())
    coefficients = [sp.factor(distance_y.coeff(y, n)) for n in range(1, 5)]
    assert coefficients[0] == 1
    return [str(k) for k in coefficients], sp.lambdify((q, j, s), coefficients[1:], "numpy")


def load():
    with gzip.open(CATALOG/"lcparam_full_long.txt.gz", "rt") as source:
        rows = [line.split() for line in source if not line.startswith("#")]
    z = np.array([float(r[1]) for r in rows]); mb = np.array([float(r[4]) for r in rows]); dmb = np.array([float(r[5]) for r in rows])
    with gzip.open(CATALOG/"sys_full_long.txt.gz", "rt") as source:
        values = np.array(source.read().split(), dtype=float)
    n = int(values[0]); assert n == len(z) == 1048 and len(values) == n*n + 1
    return z, mb, values[1:].reshape(n, n) + np.diag(dmb**2)


def fit(z, mb, cov, coefficients, fixed_snap=None):
    y = z/(1+z)
    factor = cho_factor(cov)
    ones = np.ones(len(z)); weight_ones = cho_solve(factor, ones); norm = ones @ weight_ones

    def chi2(p):
        q, j = p[0], p[1]
        s = fixed_snap if fixed_snap is not None else p[2]
        c2, c3, c4 = coefficients(q, j, s)
        distance = y + c2*y**2 + c3*y**3 + c4*y**4
        if np.any(distance <= 0):
            return 1e30
        delta = mb - 5*np.log10(distance)
        return float(delta @ cho_solve(factor, delta) - (weight_ones @ delta)**2/norm)

    size = 2 if fixed_snap is not None else 3
    best = None
    for start in ([-0.5, 1.0, 0.0], [-0.3, 0.0, 0.0], [-0.8, 3.0, 5.0], [-0.6, 1.5, -2.0]):
        trial = minimize(chi2, start[:size], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-9, maxiter=40000, maxfev=40000))
        trial = minimize(chi2, trial.x, method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-11, maxiter=40000, maxfev=40000))
        if best is None or trial.fun < best.fun:
            best = trial
    p = best.x
    steps = np.maximum(1e-3*np.abs(p), 1e-3)
    hessian = np.zeros((size, size))
    for i in range(size):
        for k in range(size):
            e_i = np.eye(size)[i]*steps[i]; e_k = np.eye(size)[k]*steps[k]
            hessian[i, k] = (chi2(p+e_i+e_k) - chi2(p+e_i-e_k) - chi2(p-e_i+e_k) + chi2(p-e_i-e_k))/(4*steps[i]*steps[k])
    covariance = 2*np.linalg.inv(hessian)
    assert np.all(np.linalg.eigvalsh(covariance) > 0)
    q, j = p[0], p[1]
    s = fixed_snap if fixed_snap is not None else p[2]
    bound = (s + 6*j - 6*q + q*j)/12
    gradient = np.array([(j-6)/12, (q+6)/12, 1/12])[:size]
    variance = gradient @ covariance @ gradient + (covariance[0, 0]*covariance[1, 1] + covariance[0, 1]**2)/144
    sigma = float(np.sqrt(variance))
    return dict(supernovae=int(len(z)), chi2=best.fun, degrees_of_freedom=int(len(z) - size - 1),
                q=float(q), j=float(j), s=float(s), snap_fixed=fixed_snap is not None,
                sigma=[float(v) for v in np.sqrt(np.diag(covariance))],
                correlation=(covariance/np.sqrt(np.outer(np.diag(covariance), np.diag(covariance)))).round(6).tolist(),
                bound=float(bound), sigma_bound=sigma, upper_limit_95=float(bound + 1.645*sigma),
                informative=bool(sigma <= THRESHOLD), precision_shortfall_factor=float(sigma/THRESHOLD))


def run():
    text, coefficients = series()
    z, mb, cov = load()
    full = fit(z, mb, cov, coefficients)
    fixed = fit(z, mb, cov, coefficients, fixed_snap=full["s"])
    low = z < 0.8
    cut = fit(z[low], mb[low], cov[np.ix_(low, low)], coefficients)
    result = dict(series_in_y=text, threshold_sigma_bound=THRESHOLD, fourth_order_all=full, snap_fixed_at_fourth_order_best_fit=fixed,
                  fourth_order_below_redshift_0_8=cut,
                  scope="Original Pantheon catalogue, CMB-frame redshifts, statistical plus systematic covariance, magnitude offset marginalized. "
                        "Covariance from the numerical Hessian at the best fit. Flat distance mapping. Truncated series; the three registered "
                        "variants are all reported.")
    (ROOT/"results/clock-cosmography.json").write_text(json.dumps(result, indent=2)+"\n")
    for name in ("fourth_order_all", "snap_fixed_at_fourth_order_best_fit", "fourth_order_below_redshift_0_8"):
        r = result[name]
        print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "correlation"})


if __name__ == "__main__":
    run()
