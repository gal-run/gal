"""Store undershoot, overshoot and the end of the real planar superpotential branch."""
import numpy as np
from holonomy_circle import DATA, save
from holonomy_decay import Radion
from holonomy_shoot import shoot


def main():
    rows={}
    for name in ("one_keV","electron_yukawa"):
        rad=Radion(name,850)
        plane=rad.planar()
        crosscheck=Radion(name,1250).planar()
        assert abs(plane["turning_h_eV"]/crosscheck["turning_h_eV"]-1)<2e-7
        row=dict(planar=plane,refined_planar=crosscheck)
        if name=="one_keV":
            tests=[shoot(rad,R) for R in (5,8,12,14,18)]
            assert tests[2]["event"]=="turned" and tests[3]["event"]=="crossed"
            row["regular_shoots"]=tests
        rows[name]=row
    save("scan",dict(cases=rows,meaning="The real superpotential branch via the positive root from the false AdS extremum ends when C+w^2 reaches zero. The sign-change bracket comes from regular curvature-carrying trajectories, separate from the planar equation."))
    print("Planar turning points",[(k,v["planar"]["turning_h_eV"]) for k,v in rows.items()])


if __name__=="__main__":main()
