"""Measure the redshift change of the matched halo-momentum cross transfer."""

import argparse
import json
from pathlib import Path

import numpy as np

from flamingo_fit import quadrants
from sahyadri_projection import jackknife


def run(folder, output):
    if not all((folder / f"shared-{s}.npz").is_file() for s in (37, 48)):
        return None
    with np.load(folder / "shared-37.npz", allow_pickle=False) as hi, np.load(
        folder / "shared-48.npz", allow_pickle=False
    ) as lo:
        np.testing.assert_array_equal(hi["modes"], lo["modes"])
        np.testing.assert_allclose(hi["k"], lo["k"], atol=5e-13)
        k = hi["k"]
        groups = quadrants(hi["modes"])
        records = {}
        for name in hi.files:
            if not name.startswith("direct_"):
                continue
            band_results = []
            for minimum, maximum in zip(
                (0.03, 0.05, 0.07, 0.085), (0.05, 0.07, 0.085, 0.10)
            ):
                use = (k >= minimum) & (k < maximum)

                def transfer(raw, select):
                    reference = raw[select, 1]
                    return float(
                        (raw[select, 0] * reference.conj()).sum().real
                        / (abs(reference) ** 2).sum()
                    )

                def change(mask):
                    return transfer(hi[name], mask) - transfer(lo[name], mask)

                observed = change(use)
                se = jackknife(
                    [change(use & (groups != block)) for block in np.unique(groups)]
                )
                band_results.append(
                    dict(
                        k_range=[minimum, maximum],
                        mode_pairs=int(use.sum()),
                        difference=observed,
                        paired_mode_sigma=se,
                    )
                )
            records[name.removeprefix("direct_")] = band_results
    ans = dict(
        redshifts=[1.45, 2.0],
        interpretation="Change of cross-transfer between two epochs in one set of initial phases. It is differential hydro-minus-gravity halo momentum on the matched catalogue, not an absolute tracer-matter response.",
        redshift_differential=records,
    )
    output.write_text(json.dumps(ans, indent=2, allow_nan=False) + "\n")
    print("PAIRED_Z_DIFFERENCE", records["mesh_96_radius_0.20_mass_0"][-1])
    return ans


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    run(a.folder, a.output)
