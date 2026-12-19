"""Exploratory geometry–growth comparison using the two published compressed covariances."""

from pathlib import Path
import json, sys
import numpy as np
from scipy.linalg import block_diag
from same_note_growth import posterior
from survey_prediction import distance_shapes


def run(w):
    r = w / "verification/results"
    study = json.loads((r / "same-note-growth.json").read_text())
    groups = {
        x["key"]: x
        for x in json.loads((w / "public/observational-data.json").read_text())[
            "groups"
        ]
    }
    a, b = groups["rsdLRG"], groups["rsdQSO"]
    v = np.array([x["v"] for x in a["rows"][-3:] + b["rows"]])
    C = block_diag(np.array(a["cov"])[-3:, -3:], np.array(b["cov"]))

    def transform(x):
        return np.log([x[0] / x[1], x[3] / x[4], x[5] / x[2]])

    J = np.zeros((3, 6))
    for i, (p, n) in enumerate([(0, 1), (3, 4), (5, 2)]):
        J[i, p] = 1 / v[p]
        J[i, n] = -1 / v[n]
    cov = J @ C @ J.T
    rng = np.random.default_rng(193103)
    draw = rng.multivariate_normal(v, C, 200000)
    mc = np.cov(
        np.array([np.log(draw[:, i] / draw[:, j]) for i, j in [(0, 1), (3, 4), (5, 2)]])
    )
    bao = json.loads((w / "data/dr2-exact/bao.json").read_text())
    means = {}
    for key, alt in [("A", True), ("GR", False), ("one", False), ("two", False)]:
        m, beta, weight = posterior(bao, 64, alt)
        shape = distance_shapes(
            np.array([0.698, 0.698, 1.48, 1.48]),
            ["DM_over_rs", "DH_over_rs"] * 2,
            m,
            beta,
            32,
        )
        means[key] = [
            float(weight @ np.log(shape[:, i] / shape[:, i + 1])) for i in (0, 2)
        ] + [study["models"][key]["log_Q_over_L"]["mean"]]
    info = {}
    for m in ["GR", "one", "two"]:
        d = np.array(means["A"]) - means[m]
        info[m] = dict(
            growth_only_sigma=float(abs(d[-1]) / np.sqrt(cov[-1, -1])),
            geometry_only_sigma=float(
                np.sqrt(d[:2] @ np.linalg.solve(cov[:2, :2], d[:2]))
            ),
            joint_sigma=float(np.sqrt(d @ np.linalg.solve(cov, d))),
        )
    # This is a distance between two forecast means in measurement noise, not a data significance.
    data = dict(
        compression=[
            "log F_AP(0.698)",
            "log F_AP(1.48)",
            "log projected QSO/LRG growth",
        ],
        observed=transform(v).tolist(),
        means=means,
        jacobian_covariance=cov.tolist(),
        monte_carlo_covariance=mc.tolist(),
        forecast_mean_separation=info,
        draws=len(draw),
        seed=193103,
        assumptions="Released full within-tracer Gaussian covariance; cross-tracer block approximated as zero following SDSS. DESI-conditioned forecast means; no combined goodness of fit or independent detection significance. Delta-method projection.",
        absolute_acceleration_scale="Unidentified by these dimensionless ratios.",
    )
    (r / "same-note-joint.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(info))
    print(
        "Observed",
        data["observed"],
        "method sigma",
        np.sqrt(np.diag(cov)),
        np.sqrt(np.diag(mc)),
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
