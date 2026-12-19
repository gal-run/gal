"""Determine the allowed unresolved velocity amplitude from quadratic normal statistics."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from large_z2_blind import design_for
from large_z2_modes import analyze, compare_shapes, projection
from staggered_calibration import as_json


MATCH={
    "standard":"dense",
    "projected":"dense",
    "projected_and_matched_halowindow":"dense_kept",
    "standard_filtered_halo":"dense_filtered_halo",
}


def series(file,phase,key):
    base,small,large=(file[f"phase_{phase}_shortwave_{val}__{key}"] for val in ("00","03","12"))
    d1=small-base
    d4=large-base
    square=(d4-4*d1)/12
    return base,d1-square,square


def at(q,t):
    z=t/.03
    return q[0]+z*(q[1]+z*q[2])


def bound(a,b,t,wt):
    r=compare_shapes(analyze(at(a,t)[0],wt),analyze(at(b,t)[0],wt))
    return r.get("upper_abs_approx95",float("inf"))


def table(root, archive, independent=None):
    design=design_for(root)
    weights=projection(design)
    budget=design["required_external_sigma"]
    cutoff=np.linspace(0,.12,241)
    result={}
    checked=[]
    with np.load(archive,allow_pickle=False) as file:
        for phase in (1,2):
            name=f"phase_{phase}"
            rows={}
            for key,ref in MATCH.items():
                a,b=series(file,phase,key),series(file,phase,ref)
                v=np.array([bound(a,b,f,weights) for f in cutoff])
                up=np.flatnonzero(v>budget)
                threshold=None
                if len(up):
                    i=int(up[0])
                    threshold=0. if i==0 else float(brentq(lambda x:bound(a,b,x,weights)-budget,cutoff[i-1],cutoff[i]))
                rows[key]=dict(first_exceedance_from_zero=threshold,
                    max_explored_unresolved_rms_ratio=float(cutoff[-1]),
                    bounds_at_0_3_6_9_12pct=[float(q) if np.isfinite(q) else None for q in v[::60]])
                if independent is not None:
                    def read(tag):
                        return independent[f"phase_{phase}_shortwave_06__{tag}"]
                    direct=compare_shapes(analyze(read(key)[0],weights),analyze(read(ref)[0],weights))
                    value=bound(a,b,.06,weights)
                    if direct["valid"]:
                        np.testing.assert_allclose(value,direct["upper_abs_approx95"],rtol=1e-8,atol=3e-11)
                        checked.append(abs(value-direct["upper_abs_approx95"]))
                    else:
                        assert not np.isfinite(value)
            result[name]=rows
    return dict(phase_results=result,threshold_budget=budget,independent_fraction=.06 if independent is not None else None,
                independent_checked=len(checked),independent_max_absolute_B_difference=max(checked,default=None),
                interpretation="Conditional interpolation of a two-phase controlled velocity nuisance. Particle and tracer velocity templates are linear in the out-of-band rms multiplier, so every archived normal statistic is exactly quadratic in that multiplier. This gives first budget crossings for the specified phase fields and halo positions.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("stats",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--independent",type=Path)
    a=p.parse_args()
    if a.independent is None:
        r=table(a.root,a.stats)
    else:
        with np.load(a.independent,allow_pickle=False) as known:
            r=table(a.root,a.stats,known)
    as_json(a.output,r)
    for phase,panel in r["phase_results"].items():
        print("SWEEP",phase,{k:v["first_exceedance_from_zero"] for k,v in panel.items()},flush=True)
    print("SWEEP_INDEPENDENT",r["independent_checked"],r["independent_max_absolute_B_difference"],flush=True)
