#!/usr/bin/env python3
"""Compare the frozen strong-interaction readout with an external reference."""

import argparse
import json
import math
from pathlib import Path


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("prediction", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--reference-mev", required=True, type=float)
args = parser.parse_args()
prediction = json.loads(args.prediction.read_text())
assert not prediction["late_time_cosmology_inputs"]
assert args.reference_mev > 0
expansion = prediction["expansion"]
reference_density = (args.reference_mev * 1e-3)**4
rho_unit = expansion["density_unit_eV4"]
coefficient = math.sqrt(reference_density / rho_unit)
dimensionless_curvature = 0.01
noise_amplification = prediction["curvature_combination"]["independent_equal_noise_amplification"]

result = {
    "scope": "External comparison only, added after the fixed-input computation.",
    "reference_energy_scale_meV": args.reference_mev,
    "reference_density_eV4": reference_density,
    "de_Sitter_H_eV_at_reference": coefficient * expansion["H_unit_eV"],
    "coefficient_required_if_other_vacuum_terms_cancel": coefficient,
    "signed_zero_mass_weight_required_in_tested_family":
        coefficient / prediction["spectrum"]["pure_gluon_coefficient"],
    "curvature_measurement_design_example": {
        "min_H_over_Lambda": dimensionless_curvature,
        "max_equal_independent_stress_std_over_Lambda4_for_3sigma":
            coefficient * dimensionless_curvature / (3 * noise_amplification),
        "interpretation": "Conditional precision target. Estimate the actual four-radius covariance.",
    },
}
args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
print("REFERENCE", json.dumps(result, separators=(",", ":")))
