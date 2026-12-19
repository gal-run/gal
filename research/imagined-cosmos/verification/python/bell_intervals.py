"""Posterior central intervals for latent growth ratios in the two illustrative models."""

from pathlib import Path
import argparse
import json
import numpy as np
from scipy.special import logsumexp, ndtr
from scipy.optimize import brentq
from survey_growth_forecast import TARGETS, log_growth_ratio, posterior
from survey_prediction import (
    OMEGA_LIMITS,
    distance_shapes,
    scale_posterior,
    uniform_rule,
)


def summaries(values, weights):
    rows = []
    for z, v in zip(TARGETS, values.T):
        ix = np.argsort(v)
        cdf = np.cumsum(weights[ix]) - 0.5 * weights[ix]
        q = np.interp([0.025, 0.16, 0.84, 0.975], cdf, v[ix])
        rows.append(
            dict(
                z=float(z),
                mean=float(v @ weights),
                q025=float(q[0]),
                q16=float(q[1]),
                q84=float(q[2]),
                q975=float(q[3]),
            )
        )
    return rows


def predictive_range(sample, weights, sigma):
    def quantile(p):
        def residual(x):
            return float(weights @ ndtr((x - sample) / sigma)) - p

        return brentq(
            residual, float(sample.min()) - 9 * sigma, float(sample.max()) + 9 * sigma
        )

    return [quantile(0.025), quantile(0.975)]


def intervals(bao, model):
    raw, w = posterior(bao, 0.5, 112, 49)
    octic = summaries(np.exp(raw), w)
    om, prior = uniform_rule(*OMEGA_LIMITS, 100)
    shapes = distance_shapes(np.array(bao["z"]), bao["kind"], om, np.zeros_like(om))
    ll, *_ = scale_posterior(shapes, np.array(bao["value"]), np.array(bao["cov"]))
    joint = ll + np.log(prior)
    values = np.exp(
        log_growth_ratio(om, np.zeros_like(om), gravity_response=model["gamma"])
    )
    other_weights = np.exp(joint - logsumexp(joint))
    other = summaries(values, other_weights)
    noisy = {
        f"{sigma:.3f}": {
            "A": predictive_range(np.exp(raw[:, -1]), w, sigma),
            "B": predictive_range(values[:, -1], other_weights, sigma),
        }
        for sigma in (0.010, 0.025)
    }
    for series, expected in (
        (octic, model["octic_GR"]),
        (other, model["reference_with_response"]),
    ):
        for row, mu in zip(series, expected):
            if abs(row["mean"] - mu) > 2e-6:
                raise ValueError((row, mu))
    return {
        "description": "BAO-conditioned latent growth ratio, equal-tailed 68% and 95% intervals. These exclude future measurement noise. B has fixed matched gamma. Ratios share their low-redshift denominator.",
        "A": octic,
        "B": other,
        "future_gaussian_central95": noisy,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    bao = json.loads((a.root / "data/dr2-exact/bao.json").read_text())
    model = json.loads(
        (a.root / "verification/results/growth-response.json").read_text()
    )["variants"]["0.5"]
    result = intervals(bao, model)
    a.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("Z2_INTERVALS", result["A"][-1], result["B"][-1])
