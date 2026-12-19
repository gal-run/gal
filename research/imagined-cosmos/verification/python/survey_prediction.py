"""Retrospective block prediction for the released DESI DR2 BAO Gaussian likelihood."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import cho_solve
from scipy.special import log_ndtr, logsumexp

from gft_bao_density_profile import RADIATION, MASS


SCALE_LIMITS = (23.0, 39.0)
OMEGA_LIMITS = (0.16, 0.48)
LOG_TWO_PI = np.log(2 * np.pi)


def uniform_rule(lo, hi, order):
    x, weights = leggauss(order)
    return lo + (hi - lo) * (x + 1) / 2, weights / 2


def distance_shapes(z, kinds, matter, beta, order=16):
    """Flat background, present-normalized positive octic density and fixed rho_r/rho_m."""
    nodes = np.unique(np.r_[0.0, z])
    selector = np.searchsorted(nodes, z)
    step = np.diff(nodes)
    frac, weights = uniform_rule(0, 1, order)
    samples = (nodes[:-1, None] + step[:, None] * frac).ravel()
    def radial(redshift):
        a_inv = 1 + redshift[None, :]
        om = matter[:, None]
        rad = (RADIATION / MASS) * om
        de = 1 - rad - om
        return (om * a_inv**3 + rad * a_inv**4 +
                de * (1 + beta[:, None] * (1 - a_inv**-3)))**-0.5
    dh = radial(nodes)[:, selector]
    segments = radial(samples).reshape(len(matter), len(step), order) @ weights
    dm = np.column_stack((np.zeros(len(matter)), np.cumsum(segments * step, axis=1)))[:, selector]
    dv = (z * dm**2 * dh)**(1/3)
    columns = {"DM_over_rs": dm, "DH_over_rs": dh, "DV_over_rs": dv}
    return np.column_stack([columns[k][:, i] for i, k in enumerate(kinds)])


def scale_posterior(shapes, y, cov):
    """Integrate the common acoustic scale over its normalized finite uniform prior."""
    root = np.linalg.cholesky(cov)
    precision = cho_solve((root, True), np.eye(len(y)))
    precision_shapes = shapes @ precision
    a = np.einsum("ij,ij->i", precision_shapes, shapes)
    sigma = 1 / np.sqrt(a)
    mu = (precision_shapes @ y) / a
    residual = y - mu[:, None] * shapes
    chi = np.einsum("ij,ij->i", residual @ precision, residual)
    lo, hi = (bound - mu for bound in SCALE_LIMITS)
    left, right = lo / sigma, hi / sigma
    # Reflect positive intervals to avoid subtracting two almost-unit CDFs.
    positive = left > 0
    top = log_ndtr(np.where(positive, -left, right))
    bottom = log_ndtr(np.where(positive, -right, left))
    mass = top + np.log(-np.expm1(bottom - top))
    logz = (-chi / 2 - np.log(np.diag(root)).sum() - (len(y)-1) * LOG_TWO_PI/2 +
            np.log(sigma) + mass - np.log(SCALE_LIMITS[1] - SCALE_LIMITS[0]))
    density_left = np.exp(-left**2/2 - LOG_TWO_PI/2 - mass)
    density_right = np.exp(-right**2/2 - LOG_TWO_PI/2 - mass)
    shift = density_left - density_right
    mean = mu + sigma * shift
    variance = sigma**2 * np.maximum(0, 1 + left*density_left - right*density_right - shift**2)
    return logz, mean, variance


def fold(shapes, y, cov, keep, logweights):
    take = np.flatnonzero(~keep)
    train = np.flatnonzero(keep)
    training_cov = cov[np.ix_(train, train)]
    loglike, scale, scale_var = scale_posterior(shapes[:, train], y[train], training_cov)
    logjoint = loglike + logweights
    evidence = logsumexp(logjoint)
    if not len(take):
        return float(evidence), [], []
    weights = np.exp(logjoint - evidence)
    cross = cov[np.ix_(train, take)]
    correction = np.linalg.solve(training_cov, cross)
    forecast_shape = shapes[:, take] - shapes[:, train] @ correction
    mean = scale[:, None] * forecast_shape + y[train] @ correction
    pooled = weights @ mean
    noise = np.diag(cov[np.ix_(take, take)] - cross.T @ correction)
    variance = noise + weights @ ((mean-pooled)**2 + scale_var[:, None] * forecast_shape**2)
    return float(evidence), pooled.tolist(), np.sqrt(variance).tolist()


def model(data, beta_max, order):
    z, y, cov = [np.asarray(data[key], dtype=float) for key in ("z", "value", "cov")]
    matter, wm = uniform_rule(*OMEGA_LIMITS, order)
    beta, wb = uniform_rule(0, beta_max, order//2) if beta_max else (np.array([0.]), np.array([1.]))
    mm, bb = np.meshgrid(matter, beta)
    shapes = distance_shapes(z, data["kind"], mm.ravel(), bb.ravel())
    logweights = np.log(np.outer(wb, wm).ravel())
    full, _, _ = fold(shapes, y, cov, np.ones(len(z), dtype=bool), logweights)
    scores = []
    for redshift in np.unique(z):
        keep = z != redshift
        evidence, mean, sd = fold(shapes, y, cov, keep, logweights)
        scores.append(dict(z=float(redshift), rows=np.flatnonzero(~keep).tolist(), mean=mean,
                           predictive_sd=sd, log_score=full-evidence))
    return scores


def study(data, order):
    constant = model(data, 0., order)
    variants = {}
    for bound in (.25, .5, 1.):
        result = model(data, bound, order)
        delta = [b["log_score"] - a["log_score"] for a, b in zip(constant, result)]
        variants[str(bound)] = dict(sum_delta=float(sum(delta)), delta=delta, folds=result)
    return dict(constant=constant, variants=variants)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    data = json.loads(raw)
    assert len(data["z"]) == 13 and len(set(data["z"])) == 7
    coarse, fine = study(data, 48), study(data, 80)
    score_error = max(abs(x-y) for key in fine["variants"]
                      for x, y in zip([coarse["variants"][key]["sum_delta"]]+coarse["variants"][key]["delta"],
                                      [fine["variants"][key]["sum_delta"]]+fine["variants"][key]["delta"]))
    assert score_error < .02, score_error
    fine.update(source=data["source"], source_sha256=data["sha256"], article="https://doi.org/10.1103/tr6y-kpc6",
                archive_sha256=hashlib.sha256(raw).hexdigest(), scale_bounds=SCALE_LIMITS, omega_bounds=OMEGA_LIMITS,
                radiation_to_matter=RADIATION/MASS, quadrature_orders=[48, 80], score_error=score_error,
                observations=[dict(z=z, kind=k, value=v, sigma=float(np.sqrt(data["cov"][i][i])))
                              for i,(z,k,v) in enumerate(zip(data["z"], data["kind"], data["value"]))],
                covariance=data["cov"], benchmark_beta_max=.5)
    args.output.write_text(json.dumps(fine, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"scores": {k:v["sum_delta"] for k,v in fine["variants"].items()},
                      "fold_deltas":fine["variants"]["0.5"]["delta"], "quadrature_error":score_error}))


if __name__ == "__main__":
    main()
