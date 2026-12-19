"""Check which input sets the Octic background's absolute acceleration."""

import argparse
import json
from pathlib import Path

import numpy as np
from same_note_growth import background
from survey_prediction import distance_shapes

C_KM_S = 299792.458
MPC_KM = 3.0856775814913673e19


def demonstration():
    """Two expansion histories at one dimensionless shape and one ruler product."""
    matter, octic = .31, .25
    z = np.array([.15, .30, .50, 1., 2.])
    kinds = np.tile(["DM_over_rs", "DH_over_rs", "DV_over_rs"], len(z))
    unit = distance_shapes(np.repeat(z, 3), kinds, np.array([matter]), np.array([octic]))[0]
    derivative = float(background(1., matter, octic)[1])
    q = -1 - derivative
    fixed_product = 10000.
    control = C_KM_S * unit / fixed_product
    cases = []
    for h0 in (60., 70., 80.):
        rd = fixed_product / h0
        # Apply the scale to the dimensional distance first, then divide by the ruler.
        observable = ((C_KM_S / h0) * unit) / rd
        np.testing.assert_allclose(observable, control, rtol=3e-15, atol=0)
        cases.append(dict(H0_km_s_Mpc=h0, ruler_mpc=rd, omega_m=matter*(h0/100)**2,
                          acceleration_s_inverse_squared=-q*(h0/MPC_KM)**2,
                          max_absolute_distance_residual=float(max(abs(observable-control)))))
    relative = cases[-1]["acceleration_s_inverse_squared"] / cases[0]["acceleration_s_inverse_squared"]
    np.testing.assert_allclose(relative, 16/9, rtol=3e-15)
    return dict(
        setup="Illustrative retrospective structural check. Hold dimensionless densities, octic shape and H0*rd fixed. No measured acceleration or survey likelihood was used.",
        condition="An externally fixed physical density or ruler breaks this rescaling. An inference using that calibration is distinct from a mechanism fixing the acceleration scale.",
        omega_m_fraction=matter, octic_coefficient=octic, present_q=q,
        H0_times_ruler_km_per_sec=fixed_product, test_cases=cases,
        high_to_low_acceleration_ratio=relative, theoretical_scale_power=2,
        status="scale_requires_external_input",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    d = demonstration()
    args.output.write_text(json.dumps(d, indent=2, allow_nan=False)+"\n")
    print("SCALE_AUDIT", json.dumps(d, separators=(",", ":")))
