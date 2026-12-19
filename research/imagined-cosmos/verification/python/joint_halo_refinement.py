"""Measure convergence refinement and explicit ridge sensitivity without changing the pass threshold."""
import argparse
import json
from pathlib import Path

import numpy as np

from joint_halo_fit import JointFit, paired
from joint_halo_study import as_json, fit_one, scene, signals
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import hash_file


def run(root,out,phase,hidden):
    data_file=out/f"{phase}-inputs.npz"
    d=scene(data_file)
    L=float(d["box"])
    y=d["velocity"];v=d["halo"][:,3:6]
    p=d["first"]
    all_particles=np.ones(len(p),bool)
    design=design_for(root)
    wt=projection(design)
    opts=dict(maxiter=240,max_outer=24)
    if phase=="large":
        opts=dict(maxiter=360,max_outer=12,ridge=2e-4)
    m=JointFit(L,d["particles"],d["halo"][:,:3],"shared",wt,**opts)
    fixed={}
    roles={"all":(all_particles,d["main"]),"first":(p,d["main"]),
           "second":(~p,d["main"]),"alternate":(all_particles,d["alternate"])}
    if phase=="large":
        roles={"all":roles["all"]}
    for label,bits in roles.items():
        a=fit_one(m,d,y,v,*bits)
        fixed[label]=a
        print("REFINED_REAL",phase,label,a["valid"],len(a["history"]),round(a["wall_seconds"],2),flush=True)
    known={}
    if phase=="large":
        truth=json.loads((hidden/"answer.json").read_text())
        archive=signals(d,phase,np.array(truth["coefficients"]))
        for label in ("band_limited","shared_shortwave"):
            known[label]=fit_one(m,d,*archive[label],all_particles,d["main"])
            v=known[label]
            print("REFINED_KNOWN",phase,label,v["valid"],round(v["wall_seconds"],2),flush=True)
    pair={}
    if phase=="independent":
        pair={"particle_split":paired(fixed["first"],fixed["second"]),
              "halo_window":paired(fixed["all"],fixed["alternate"])}
    r=dict(phase=phase,fitted=fixed,pairs=pair,known=known,settings=opts,input_sha256=hash_file(data_file),
           scope="Additional solver runs after the initial registered set. The independent phase keeps the original ridge and increases the outer budget. The sparse large-volume crop tests an explicit stronger spectral ridge.")
    as_json(out/f"{phase}-refinement.json",r)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path)
    p.add_argument("phase",choices=("large","independent"));p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.out,a.phase,a.hidden)
