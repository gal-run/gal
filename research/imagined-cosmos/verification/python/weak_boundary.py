"""Compare the independently calculated Casimir threshold to the four-dimensional reference density."""
import json
import numpy as np
from scipy.optimize import brentq
from phase_matrix import V,Phase,reference
from weak_circle import critical
from weak_heavy import save


def main():
    base=json.loads((V/"results/weak-circle.json").read_text())
    ref=reference();out={}
    for order in ("normal","inverted"):
        m=Phase(order);o={}
        for g in (2,4):
            rho0=next(r["rho_crit_eV4"] for r in base["cases"][order] if r["degrees_per_mass"]==g and r["lightest_eV"]==0)
            if rho0>ref:
                boundary=None
            else:
                inv=lambda light:critical(np.sqrt(light**2+m.offset),g,recheck=False)["rho_crit_eV4"]/ref-1
                boundary=brentq(inv,0.,.1,xtol=1e-13)
                assert abs(inv(boundary))<1e-9
            row=next(r for r in base["cases"][order] if r["degrees_per_mass"]==g and r["lightest_eV"]>.18)
            o[g]=dict(massless_minimum_density_over_reference=rho0/ref,upper_lightest_eV_under_radion_nonnegativity=boundary,
                    matched_density_over_reference=row["rho_crit_eV4"]/ref,matched_circumference_um=row["circumference_um"])
        out[order]=o
        print("BOUNDARY",order,o)
    six={k:dict(ratio=v["rho_crit_eV4"]/ref,circumference_um=v["circumference_um"]) for k,v in base["six_state_periodic"].items()}
    print("SIX",six)
    save("boundary",dict(reference_eV4=ref,cases=out,six_state_examples=six,
          caveat="Critical density is the lower edge of a half-line. Exactly saturating it would require an additional physical law. This test does not exclude a four-dimensional theory without assumptions on stability of the lower-dimensional vacuum."))


if __name__=="__main__":
    main()
