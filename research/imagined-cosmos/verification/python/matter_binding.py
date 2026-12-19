"""Compare an independently defined flat scalar ruler with the published quenched mass measurements."""
from collections import defaultdict
from pathlib import Path
import json
import numpy as np
from matter_ensemble import ruler
ROOT=Path(__file__).resolve().parents[1]
def run():
    x=json.loads((ROOT/'inputs/matter-observations.json').read_text())
    groups=defaultdict(list)
    for r in x['quenched_mass_points']:
        groups[r['N']].append(r)
    scans=[];lookup={}
    for n,points in sorted(groups.items()):
        points=sorted(points,key=lambda r:r["bare"])
        xx=np.array([p["bare"] for p in points]);yy=np.array([p["renormalized"] for p in points])
        high=(xx>=.025)&(xx<=.05)
        slope,intercept=np.polyfit(xx[high],yy[high],1)
        cases={}
        for m in (.005,.01,.02,.04):
            k=int(np.argmin(abs(xx-m)));v=points[k]
            ref=ruler(v["bare"]**2)["flat_mass_times_dual_edge"]
            cases[str(m)]=dict(actual_bare=v["bare"],m=v["renormalized"],marginal_sigma=v["sigma"],flat_m=ref,ratio=v["renormalized"]/ref)
        scans.append(dict(N=n,points=len(xx),mass_range=[xx.min(),xx.max()],high_range_linear_slope=slope,
                          high_range_intercept=intercept,examples=cases))
        lookup[n]={p['bare']:(p['renormalized'],p['sigma']) for p in points}
    common=sorted(set.intersection(*(set(v) for v in lookup.values())))
    unit_calibration=x["calibrations"]["binding_Planck_length_in_fiducial_dual_links"]
    return dict(curves=scans,shared_mass_values=len(common),largest_volume_curvature_input="The simulations fix a target volume and retune kappa2 along beta=0; a matter propagator probes each geometry without reweighting it. No bare-to-physical curvature inference follows from these mass fits alone.",
                published_ell_Planck_over_fiducial_link=unit_calibration,
                published_all_ensemble_configurations=sum(q["configs"] for q in x["quenched_ensembles"]),
                common_mass_min_max=[min(common),max(common)])
if __name__=="__main__":print(json.dumps(run(),indent=2))
