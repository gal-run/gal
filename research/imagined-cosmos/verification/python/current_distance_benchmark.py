"""Distance-only tests of a fixed accelerating power law using existing public data."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import differential_evolution, minimize, minimize_scalar
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "data" / "dr2-exact"
SAMPLES = ("pantheonplus", "desdovekie", "union3")
FIXED_EXPONENT = 0.75
# This parameter box gives the distance-only CPL fit an explicit, reproducible scope.
# Early-universe consistency is a separate test.
CPL_BOUNDS = ((0.05, 0.65), (-3.0, -0.2), (-5.0, 4.0))
NODES, WEIGHTS = np.polynomial.legendre.leggauss(48)


def inverse_expansion(z, matter, w0, wa):
    log_redshift = np.log1p(z)
    dark_energy = np.exp(3 * (1 + w0 + wa) * log_redshift - 3 * wa * z / (1 + z))
    return (matter * (1 + z)**3 + (1 - matter) * dark_energy)**-0.5


def distances(z, cosmology, params):
    """Return D_M and D_H in units of c/H0 for flat backgrounds."""
    if cosmology == "power_law":
        p, = params
        log_redshift = np.log1p(z)
        transverse = log_redshift if p == 1 else np.expm1((1 - p) * log_redshift) / (1 - p)
        return transverse, np.exp(-p * log_redshift)
    matter = params[0]
    w0, wa = params[1:] if cosmology == "cpl" else (-1.0, 0.0)
    grid = z[..., np.newaxis] * (1 + NODES) / 2
    transverse = z / 2 * (inverse_expansion(grid, matter, w0, wa) @ WEIGHTS)
    return transverse, inverse_expansion(z, matter, w0, wa)


def quadrature_replay(z, cosmology, params):
    if cosmology == "power_law":
        integrand = lambda point: (1 + point)**-params[0]
    else:
        matter = params[0]
        w0, wa = params[1:] if cosmology == "cpl" else (-1.0, 0.0)
        integrand = lambda point: inverse_expansion(point, matter, w0, wa)
    return np.array([quad(integrand, 0, point, epsabs=1e-12, epsrel=1e-12)[0] for point in z])


class Bao:
    def __init__(self, fixture, cutoff=np.inf):
        index = np.asarray(fixture["z"]) <= cutoff
        self.z = np.asarray(fixture["z"])[index]
        self.kinds = np.asarray(fixture["kind"])[index]
        self.mean = np.asarray(fixture["value"])[index]
        self.covariance = np.asarray(fixture["cov"])[np.ix_(index, index)]
        self.factor = cho_factor(self.covariance)

    def residual(self, cosmology, params):
        transverse, radial = distances(self.z, cosmology, params)
        candidates = {"DM_over_rs": transverse, "DH_over_rs": radial,
                      "DV_over_rs": np.cbrt(self.z * transverse**2 * radial)}
        basis = np.array([candidates[kind][index] for index, kind in enumerate(self.kinds)])
        weighted_basis = cho_solve(self.factor, basis)
        amplitude = float(weighted_basis @ self.mean / (weighted_basis @ basis))
        assert amplitude > 0
        difference = self.mean - amplitude * basis
        score = float(difference @ cho_solve(self.factor, difference))
        return score, amplitude, basis

    def mode_ratio_test(self, exponent):
        """Test D_M - R D_H, removing the common sound-horizon scale."""
        transverse, radial = distances(self.z, "power_law", (exponent,))
        contrasts = []
        for z in np.unique(self.z):
            i = np.flatnonzero((self.z == z) & (self.kinds == "DM_over_rs"))
            j = np.flatnonzero((self.z == z) & (self.kinds == "DH_over_rs"))
            if len(i) == len(j) == 1:
                row = np.zeros(len(self.z))
                row[i[0]] = 1
                row[j[0]] = -transverse[i[0]] / radial[j[0]]
                contrasts.append(row)
        design = np.asarray(contrasts)
        difference = design @ self.mean
        cov = design @ self.covariance @ design.T
        score = float(difference @ cho_solve(cho_factor(cov), difference))
        return {"chi2": score, "degrees_of_freedom": len(contrasts),
                "gaussian_tail_probability": float(chi2.sf(score, len(contrasts)))}


class Supernova:
    def __init__(self, fixture):
        self.z = np.array(fixture["knotsZ"])
        self.matrix = np.array(fixture["M"])
        self.b = np.array(fixture["b"])
        self.c = fixture["c"]

    def chi2(self, cosmology, params):
        transverse, _ = distances(self.z, cosmology, params)
        shape = 5 * np.log10(transverse)
        shape -= shape[0]
        return float(self.c - 2 * self.b @ shape + shape @ self.matrix @ shape)


def fit(bao, sn=None):
    def parts(cosmology, params):
        bao_score, amplitude, basis = bao.residual(cosmology, params)
        return bao_score, amplitude, basis, sn.chi2(cosmology, params) if sn else 0.0

    def total(cosmology, params):
        bao_score, _, _, sn_score = parts(cosmology, params)
        return bao_score + sn_score

    best_matter = minimize_scalar(lambda value: total("lcdm", (value,)), bounds=CPL_BOUNDS[0],
                                  method="bounded", options={"xatol": 1e-11})
    best_power = minimize_scalar(lambda value: total("power_law", (value,)), bounds=(-0.5, 2.5),
                                 method="bounded", options={"xatol": 1e-11})
    assert best_matter.success and best_power.success
    target = lambda values: total("cpl", values)
    best_cpl = differential_evolution(target, CPL_BOUNDS, seed=1337, tol=1e-10,
                                      polish=False, updating="immediate")
    assert best_cpl.success
    # A separate local method from four fixed starts checks the global-search result.
    local = [minimize(target, start, method="Nelder-Mead", bounds=CPL_BOUNDS,
                      options={"xatol": 1e-8, "fatol": 2e-8, "maxiter": 3000})
             for start in ((best_matter.x, -1.0, 0.0), (.18, -.7, -1.5),
                           (.34, -1.2, 1.0), (.45, -2.5, 3.0))]
    assert all(result.success for result in local)
    candidate = min([best_cpl, *local], key=lambda result: result.fun)
    assert abs(candidate.fun - best_cpl.fun) < 1e-4
    assert sum(result.fun - candidate.fun < 1e-4 for result in local) >= 1
    models = {
        "fixed_power_law": ("power_law", (FIXED_EXPONENT,)),
        "free_power_law": ("power_law", (best_power.x,)),
        "lcdm": ("lcdm", (best_matter.x,)),
        "cpl": ("cpl", tuple(candidate.x)),
    }
    results = {}
    z = np.unique(np.concatenate((bao.z, sn.z))) if sn else np.unique(bao.z)
    for name, (cosmology, params) in models.items():
        score, amplitude, basis, sn_score = parts(cosmology, params)
        independent_scale = minimize_scalar(
            lambda trial: float((bao.mean - trial * basis)
                                @ cho_solve(bao.factor, bao.mean - trial * basis)),
            bounds=(amplitude / 2, amplitude * 2), method="bounded",
        )
        assert independent_scale.success and abs(independent_scale.x / amplitude - 1) < 2e-7
        computed, _ = distances(z, cosmology, params)
        reference = quadrature_replay(z, cosmology, params)
        error = float(np.max(abs(computed / reference - 1)))
        assert error < 1e-9
        results[name] = {"parameters": [float(value) for value in params], "bao": score,
                         "sn": sn_score, "total": score + sn_score, "c_over_h0_rd": amplitude,
                         "quadrature_max_relative_error": error}
    return results, abs(float(candidate.fun - best_cpl.fun))


def verified_inputs(root):
    manifest = json.loads((root / "manifest.json").read_text())["fixtures"]
    data = {}
    digests = {}
    for filename in ("bao.json", *[f"sn-{sample}.json" for sample in SAMPLES]):
        raw = (root / filename).read_bytes()
        digest = sha256(raw).hexdigest()
        assert digest == manifest[filename], filename
        data[filename] = json.loads(raw)
        digests[filename] = digest
    return data, digests


def full_sn_replay(raw_root, name, sample_fixture, results):
    sys.path.insert(0, str(ROOT / "scripts"))
    from exact_rvm_reference import SnFull, load_sn_full

    for pathname, expected in sample_fixture["sha256"].items():
        assert sha256((raw_root / pathname).read_bytes()).hexdigest() == expected, pathname
    full = SnFull(*load_sn_full(name, str(raw_root)))
    results_full = {}
    for model, result in results.items():
        cosmology = "power_law" if "power_law" in model else model
        transverse, _ = distances(full.z_hd, cosmology, result["parameters"])
        residual = full.mag - 5 * np.log10(transverse)
        residual -= residual[0]
        exact = float(residual @ full.p_mat @ residual)
        error = exact - result["sn"]
        assert abs(error) < .02, (name, model, error)
        results_full[model] = {"full_chi2": exact, "full_minus_fixture_chi2": error}
    return results_full


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-sn", type=Path, required=True, help="directory containing the pinned public raw SN files")
    args = parser.parse_args()
    inputs, digests = verified_inputs(FIXTURE)
    summary = {"fixture_sha256": digests, "models": {
        "fixed_power_law": "flat and a(t) proportional to t^(4/3) throughout fitted interval",
        "free_power_law": "flat and H/H0=(1+z)^beta",
        "lcdm": "flat matter and cosmological constant with late-time radiation neglected",
        "cpl": "flat matter and w(a)=w0+wa(1-a) with late-time radiation neglected",
    }, "cpl_box_order_matter_w0_wa": CPL_BOUNDS, "panels": {}}
    all_bao = Bao(inputs["bao.json"])
    low_bao = Bao(inputs["bao.json"], cutoff=1.0)
    for label, bao, sample in [("bao_all", all_bao, None), ("bao_z_lt_one", low_bao, None),
                               *[(f"bao_all_plus_{name}", all_bao, name) for name in SAMPLES]]:
        fixture = inputs[f"sn-{sample}.json"] if sample else None
        results, replay = fit(bao, Supernova(fixture) if fixture else None)
        panel = {"n_bao": len(bao.z), "model_fits": results, "cpl_search_delta_chi2": replay,
                 "fixed_power_delta_chi2_from_lcdm": results["fixed_power_law"]["total"] - results["lcdm"]["total"],
                 "cpl_delta_chi2_from_lcdm": results["cpl"]["total"] - results["lcdm"]["total"]}
        if sample:
            panel["full_supernova_covariance_replay"] = full_sn_replay(args.raw_sn, sample, fixture, results)
        else:
            panel["scale_free_ratio_test"] = bao.mode_ratio_test(FIXED_EXPONENT)
            panel["fixed_power_bao_tail_probability"] = float(chi2.sf(results["fixed_power_law"]["bao"], len(bao.z) - 1))
        summary["panels"][label] = panel
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
