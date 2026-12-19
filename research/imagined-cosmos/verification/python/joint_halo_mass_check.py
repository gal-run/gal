"""Check transport of the same joint estimator to the higher halo mass interval."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from joint_halo_fit import JointFit
from joint_halo_study import as_json, fit_one, scene, signals
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import hash_file


def run(root,out,phase,hidden):
    file=out/f"{phase}-upper-inputs.npz"
    r=json.loads((out/f"{phase}-upper-inputs.json").read_text())
    assert hash_file(file)==r["input_sha256"]
    d=scene(file)
    y=(hidden/"answer.json").read_bytes()
    commit=json.loads((root/"verification/results/joint-halo-velocity-commitment.json").read_text())
    assert sha256(y).hexdigest()==commit["answer_sha256"]
    w=projection(design_for(root))
    box=float(d["box"])
    model=JointFit(box,d["particles"],d["halo"][:,:3],"shared",w,maxiter=240)
    fit_mask=(np.ones(len(d["velocity"]),bool),d["main"])
    ref=np.asarray(json.loads(y)["coefficients"])
    simulated=signals(d,phase,ref)["shared_shortwave"]
    effect=fit_one(model,d,*simulated,*fit_mask)
    physical=fit_one(model,d,d["velocity"],d["halo"][:,3:6],*fit_mask)
    info=dict(phase=phase,provenance=r,known=effect,physical=physical)
    dest=out/f"{phase}-upper-sealed.json"
    as_json(dest,info)
    (out/f"{phase}-upper-sha.txt").write_text(hash_file(dest)+"\n")
    print("UPPER_MASS",phase,r["halo_windows"],effect["valid"],physical["valid"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path)
    p.add_argument("phase",choices=("large","independent"));p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.out,a.phase,a.hidden)
