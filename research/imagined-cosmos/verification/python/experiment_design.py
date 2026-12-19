"""Choose informative measurements from existing Imagined Cosmos predictions."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from math import log2
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_triangular
from scipy.special import ndtr, ndtri, roots_hermitenorm


RESULTS = Path(__file__).resolve().parents[1] / "results"
DESIGNS = ("distances", "growth", "joint")


def information_bits(distance, prior, order=96):
    """Expected information about a binary label in a common-covariance Gaussian design."""
    if not 0 < prior < 1 or not np.isfinite(distance) or distance < 0:
        raise ValueError("A finite nonnegative separation and a prior strictly between zero and one are required.")
    if distance == 0:
        return 0.0
    log_odds = np.log(prior) - np.log1p(-prior)
    entropy = -(prior*np.log(prior)+(1-prior)*np.log1p(-prior))/np.log(2)
    if distance >= 32:
        return float(entropy)
    half_square = distance**2 / 2

    def gain(z):
        first = -np.logaddexp(0, -log_odds-half_square-distance*z)-np.log(prior)
        second = -np.logaddexp(0, log_odds-half_square+distance*z)-np.log1p(-prior)
        return (prior*first+(1-prior)*second)/np.log(2)

    if distance > 3:
        bits, _ = quad(lambda z: gain(z)*np.exp(-z*z/2)/np.sqrt(2*np.pi), -12, 12, epsabs=1e-13)
    else:
        z, weights = roots_hermitenorm(order)
        bits = weights @ gain(z) / np.sqrt(2*np.pi)
    return float(np.clip(bits, 0, entropy))


def separation(delta, covariance):
    """Mahalanobis distance using the marginal covariance of the coordinates actually measured."""
    matrix = np.asarray(covariance, dtype=float)
    vector = np.asarray(delta, dtype=float)
    if matrix.shape != (len(vector), len(vector)) or not np.allclose(matrix, matrix.T):
        raise ValueError("Covariance does not match the prediction coordinates.")
    whitened = solve_triangular(np.linalg.cholesky(matrix), vector, lower=True)
    return float(np.linalg.norm(whitened))


def growth_designs(archive, prior, noise, costs):
    rows = {}
    target = 2*ndtri(.9)
    for calibration, models in sorted(archive["fits"].items()):
        cases = {}
        for sample, meta in sorted(archive["consensus"].items()):
            cov = np.asarray(meta["covariance"], dtype=float)
            kinds = np.asarray(meta["kinds"])
            if len(kinds) != len(meta["z"]) or set(kinds) != {"f_sigma8", "dm_over_rs", "dh_over_rs"}:
                raise ValueError(f"Unexpected coordinates for {sample}")
            predictions = [np.asarray(models[name]["released_consensus_comparisons"][sample]["all_observables_model"])
                           for name in ("constant", "octic")]
            if any(x.shape != kinds.shape or not np.isfinite(x).all() for x in predictions):
                raise ValueError(f"Invalid {sample} predictions")
            delta = predictions[1]-predictions[0]
            growth = kinds == "f_sigma8"
            for design, mask in (("distances", ~growth), ("growth", growth), ("joint", np.ones_like(growth))):
                name = f"{sample}/{design}"
                d = separation(delta[mask], cov[np.ix_(mask, mask)]) / noise
                bits = information_bits(d, prior)
                cases[name] = {
                    "separation": d, "expected_bits": bits,
                    "correct_choice_equal_prior": float(ndtr(d/2)),
                    "sigma_multiplier_for_90pct_equal_prior": d/target if d else None,
                    "relative_cost": costs[name], "bits_per_relative_cost": bits/costs[name],
                }
            joint = cases[f"{sample}/joint"]["expected_bits"]
            for existing, extra in (("distances", "growth"), ("growth", "distances")):
                increment = joint-cases[f"{sample}/{existing}"]["expected_bits"]
                if increment < -1e-10:
                    raise ArithmeticError("Adding a coordinate reduced information.")
                cases[f"{sample}/joint"][f"additional_bits_from_{extra}"] = max(0.0, increment)
        rows[calibration] = cases
    ranking = {}
    for name in sorted(costs):
        utilities = [case[name]["bits_per_relative_cost"] for case in rows.values()]
        ranking[name] = {"minimum": min(utilities), "maximum": max(utilities)}
    return rows, ranking


def exact_controls(archive):
    # A shared control occurs once in both input tables. Equal weight is per distinct parameter point.
    unique = {}
    for name, group in (("quadratic_quintic_controls", "couplings"), ("higher_operator_controls", "couplings_g_h_u_v")):
        for row in archive[name]:
            coefficients = list(map(Fraction, row[group]))
            coefficients += [Fraction(0)]*(4-len(coefficients))
            key = tuple(map(Fraction, row["fields"])) + tuple(coefficients)
            response = (tuple(map(Fraction, row["hessian_ss_sb_bb"])), Fraction(row["T"]), Fraction(row["U"]))
            if key in unique and unique[key] != response:
                raise ValueError("Conflicting predictions for the same physical control.")
            unique[key] = response
    labels = {}
    for title, selected in (("two_point", (0,)), ("two_and_three_point", (0,1)),
                            ("two_and_four_point", (0,2)), ("two_three_four_point", (0,1,2))):
        groups = {}
        for key, response in unique.items():
            signature = tuple(response[i] for i in selected)
            groups.setdefault(signature, []).append(key[2])
        weights = [len(group)/len(unique) for group in groups.values()]
        labels[title] = {
            "distinguishable_groups": len(groups),
            "information_about_parameter_point_bits": -sum(w*log2(w) for w in weights) + 0.0,
            "largest_remaining_coupling_ratio": str(max(max(group)/min(group) for group in groups.values())),
        }
    return {"distinct_parameter_points": len(unique), "designs": labels,
            "assumption": "Exact noiseless homogeneous controls with equal weight per distinct parameter point."}


def analyze(growth, quintic, prior, noise, costs):
    if not np.isfinite(noise) or noise <= 0 or not 0 < prior < 1:
        raise ValueError("A positive finite error scale and a prior strictly between zero and one are required.")
    names = {f"{sample}/{design}" for sample in growth["consensus"] for design in DESIGNS}
    if set(costs)-names or any(not np.isfinite(c) or c <= 0 for c in costs.values()):
        raise ValueError("Unknown design or invalid relative cost.")
    costs = {name: costs.get(name, 1.0) for name in sorted(names)}
    rows, ranking = growth_designs(growth, prior, noise, costs)
    winners = {}
    for calibration, cases in rows.items():
        best = max(case["bits_per_relative_cost"] for case in cases.values())
        winners[calibration] = [name for name, case in cases.items()
                                if abs(case["bits_per_relative_cost"]-best) <= 1e-12]
    return {
        "design_scope": "Conditional discrimination of two specified CAMB forecasts at each public distance calibration.",
        "models": ["constant dark energy", "canonical scalar with the paper's octic background"],
        "prior_octic": prior, "error_bar_multiplier": noise, "ranking_by_calibration": winners,
        "utility_ranges_across_calibrations": ranking, "observational_designs": rows,
        "microscopic_controls": exact_controls(quintic),
        "absolute_scale": {"status": "undetermined", "evidence": "GFT-SEXTIC-MATCHING.md",
                           "next_test": "Determine the physical six-point coefficient from independent inputs in a stable model."},
        "interpretation": "No measured central values or observed fit scores enter the design utility. "
                          "The catalog calibrations are alternatives. The LRG and QSO blocks are evaluated separately. "
                          "Equal relative costs are a comparison convention. Point forecasts omit within-model parameter uncertainty.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--growth", type=Path, default=RESULTS/"gft-stabilized-growth.json")
    parser.add_argument("--quintic", type=Path, default=RESULTS/"gft-quintic-response.json")
    parser.add_argument("--prior-octic", type=float, default=.5)
    parser.add_argument("--noise-scale", type=float, default=1,
                        help="Multiplier on published standard errors, retaining correlations.")
    parser.add_argument("--cost", action="append", default=[], metavar="SAMPLE/DESIGN=RELATIVE_COST")
    args = parser.parse_args()
    try:
        costs = {}
        for item in args.cost:
            name, price = item.rsplit("=", 1)
            if name in costs:
                raise ValueError(f"Duplicate relative cost for {name}")
            costs[name] = float(price)
        files = {"growth": args.growth.read_bytes(), "quintic": args.quintic.read_bytes()}
        result = analyze(json.loads(files["growth"]), json.loads(files["quintic"]),
                         args.prior_octic, args.noise_scale, costs)
        result["source_sha256"] = {name: sha256(data).hexdigest() for name, data in files.items()}
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+"\n")
    except (ValueError, np.linalg.LinAlgError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
