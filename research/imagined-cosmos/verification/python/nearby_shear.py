"""Translate the nearby lensing contrast into an optical shape-noise requirement."""

import argparse
from pathlib import Path
import json

import numpy as np

from nearby_lensing import compare

AREA_SQUARE_DEGREES = 433.48
N_PER_SQUARE_ARCMINUTE = 19.9
ELLIPTICITY_PER_COMPONENT = .27
SOURCE_PLANE = .70


def study(catalogue):
    ell = np.arange(161)
    shear_noise = ELLIPTICITY_PER_COMPONENT**2 / (N_PER_SQUARE_ARCMINUTE*(60*180/np.pi)**2)
    # gamma_E_lm / kappa_lm = sqrt((l+2)(l-1)/(l(l+1))).
    kap_noise = np.ones_like(ell, dtype=float)*shear_noise
    kap_noise[2:] *= (ell[2:]*(ell[2:]+1))/((ell[2:]+2)*(ell[2:]-1))
    area = AREA_SQUARE_DEGREES/(4*np.pi*(180/np.pi)**2)
    synthetic_noise = np.column_stack((ell,kap_noise,kap_noise))
    rows = compare(synthetic_noise, catalogue, True, source_plane=SOURCE_PLANE)["windows"]
    return dict(
        hsc_y3_reported_area_square_degrees=AREA_SQUARE_DEGREES,
        hsc_y3_reported_source_number_per_square_arcminute=N_PER_SQUARE_ARCMINUTE,
        model_fixed_source_plane=SOURCE_PLANE, assumed_per_component_ellipticity=ELLIPTICITY_PER_COMPONENT,
        shape_noise_kappa_high_ell=float(shear_noise),
        optimistic_full_overlap_fraction=area,
        windows=[dict(z_range=r["z_range"], expected_Z_shape_noise_only=float(area**.5*r["expected_Z_full_sky"]),
                      needed_area_at_reported_density_for_Z3_deg2=float(
                          AREA_SQUARE_DEGREES * 9 / (area*r["expected_Z_full_sky"]**2)),
                      kappa_model_diff_ell_8_to_160=r["squared_model_difference_cl"])
                 for r in rows],
        scope=("Exploratory shape-noise-only forecast. All reported area assigned to SDSS overlap; "
               "one background plane; perfect clocks and known unrelated lensing. No optical data vector was scored."),
    )


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalogue",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    r=study(json.loads(args.catalogue.read_text()))
    args.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print("OPTICAL",json.dumps([{k:v for k,v in row.items() if not k.startswith("kappa")}
                               for row in r["windows"]]))
