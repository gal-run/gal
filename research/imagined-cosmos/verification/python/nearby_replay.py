"""Independently replay the evidence boundaries and the anchored vacuum inequality."""

import argparse
import json
from pathlib import Path

import numpy as np


def read(path):
    return json.loads(path.read_text())


def verify(path):
    rough = read(path/"nearby-lensing-forecast.json")
    refined = read(path/"nearby-lensing-forecast-fine.json")
    observed = read(path/"nearby-lensing-observed.json")
    optical = read(path/"nearby-shear-forecast.json")
    vacuum = read(path/"vacuum-offset.json")

    assert not refined["limber_used"] and observed["input_count"] == 583362
    assert rough["instrumental_noise_sha256"] == refined["instrumental_noise_sha256"]
    raw = observed["releases"]["PR3"]
    visual = observed["releases"]["PR4_2018like"]
    assert 0 < raw["weighted_overlap"] < raw["binary_overlap"] < 1
    assert abs(raw["weighted_overlap"] - visual["weighted_overlap"]) < .01
    assert all(.01 < x["mask_mixing_fraction_in_from_other_ell"] < .8 for x in (raw,visual))
    assert all(x["mask_coupling_validated_all_sky"] for x in (raw,visual))
    assert all(r["bright_median_z"] > r["faint_median_z"] for r in raw["slices"])
    assert len(set(raw["slices"][i]["shared"] for i in (1,2))) == 1
    assert all(sum(row["bright_counts"])+sum(row["faint_counts"])==row["shared"] for row in raw["slices"])
    qlim = np.asarray(refined["instrumental_noise"]["low_column_envelope"])
    ls = np.asarray(refined["instrumental_noise"]["multipoles"])
    max_grid_change = 0.
    for a,b,opt in zip(rough["windows"],refined["windows"],optical["windows"]):
        # In a Gaussian diagonal map covariance the calculation is a Euclidean norm.
        separate = np.linalg.norm(np.sqrt((2*ls+1)*np.asarray(b["squared_model_difference_cl"])/qlim))
        np.testing.assert_allclose(separate,b["expected_Z_full_sky"],rtol=3e-15)
        assert separate < 3
        assert b["expected_Z_shared_fsky_approx"] < separate
        assert b["optimistic_Z_if_half_noise_full_sky"] < 3
        assert max(v["difference"] for v in b["direct_kernel_checks"]) < 1e-9
        max_grid_change = max(max_grid_change, abs(separate - a["expected_Z_full_sky"]))
        np.testing.assert_allclose(opt["needed_area_at_reported_density_for_Z3_deg2"]
                                  *opt["expected_Z_shape_noise_only"]**2,
                                  9*optical["hsc_y3_reported_area_square_degrees"],rtol=5e-15)
    assert max_grid_change < 2e-7

    support = vacuum["archived_designer"]
    instab, sign = support["future_crossings"]
    assert 1 < instab["a"] < sign["a"] < support["analytic_latest_tensor_sign_loss_a"]
    for row in (instab,sign):
        np.testing.assert_allclose(row["a"],row["independent_a"],rtol=1e-9)
    for row in vacuum["locally_stable_metric_control"]["trials"]:
        assert row["relative_spin_two_gain"] >= 1 and row["trace_slope"] > 0
    for m in vacuum["locally_stable_metric_control"]["adjacent_finite_shifts"]:
        assert m["delta_R"] >= m["lower_bound"] > 0
        assert m["vacuum_change_in_initial_gr_units"] < m["endpoint_envelope"] <= m["optimized_envelope"]
    # Grid optimization is independent of the symbolic square-completion proof.
    for curvature_ratio in (1.01,1.2,1.9,2.,2.5,10.,80.):
        choices=np.linspace(1.,curvature_ratio,20001)
        maximum=np.maximum.reduce(choices*(curvature_ratio-choices))
        formula=curvature_ratio-1 if curvature_ratio <= 2 else curvature_ratio**2/4
        np.testing.assert_allclose(maximum,formula,rtol=5e-9)
    branch=vacuum["logarithmic_braiding"]
    np.testing.assert_allclose(branch["fixed_action_test"]["H_squared"],1,atol=2e-15)
    assert branch["selects_h"] is False
    assert [x["output_h_squared"] for x in branch["at_one_bare_vacuum_between_actions"]]==[.25,1.,4.]
    return dict(planck_forecast_grid_change=float(max_grid_change), surveyed_galaxies=observed["input_count"],
                most_informative_supported_Z=refined["windows"][1]["expected_Z_shared_fsky_approx"],
                shape_noise_area_deg2=optical["windows"][1]["needed_area_at_reported_density_for_Z3_deg2"],
                designer_first_crossing=instab["a"], designer_tensor_crossing=sign["a"],
                solution_status="absolute_scale_not_derived")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",type=Path)
    args=parser.parse_args()
    print("NEARBY_VACUUM_REPLAY",json.dumps(verify(args.results),separators=(",",":")))
