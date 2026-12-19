"""Verify the spline gridding against direct waves at measured particle positions."""
import argparse
from copy import copy
import json
from pathlib import Path
from time import monotonic

import numpy as np

from staggered_operator import Modes, hash_file
from staggered_spline import Apertures, DEGREE, FourierSampling, GRID


def validate(cube, output):
    r=json.loads((cube/"receipt.json").read_text())
    L=r["full_box_hmpc"]
    rng=np.random.default_rng(601422)
    idx=[];pos=[]
    for entry in r["files"]:
        file=cube/entry["file"]
        assert hash_file(file)==entry["sha256"]
        with np.load(file,allow_pickle=False) as d:
            use=rng.choice(len(d["positions"]),16,replace=False)
            idx.append(d["native_indices"][use])
            pos.append(d["positions"][use])
    ijk=np.vstack(idx)
    x=np.vstack(pos).astype(float)
    q=Modes(L,0,.10)
    m=copy(q)
    eligible=np.flatnonzero(q.k>=.089)
    chosen=rng.choice(eligible,32,replace=False)
    for key in ("index","k","wave","unit"):
        setattr(m,key,getattr(q,key)[chosen])
    c=m.random(rng,200,False)
    exact=m.at(x,c)
    sites=Apertures(ijk,x,L,FourierSampling(m))
    t=monotonic()
    spline=sites.forward(c)
    sample=rng.normal(size=spline.shape)
    adjoint=sites.transpose(sample)
    reference=np.vdot(spline,sample)
    reverse=np.vdot(c,adjoint)
    err=float(np.linalg.norm(spline-exact)/np.linalg.norm(exact))
    adj=float(abs(reference-reverse)/max(1,abs(reference),abs(reverse)))
    assert err<1.5e-5 and adj<3e-12
    result=dict(direct_relative_rms=err,direct_max_kms=float(np.max(np.abs(spline-exact))),
                adjoint_relative_error=adj,actual_1pct_sites=len(x),dense_grid=GRID,spline_degree=DEGREE,
                validation_k_range_hmpc_inverse=[float(m.k.min()),float(m.k.max())],
                sample_exact_three_component_data=True)
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("PHYSICAL_OPERATOR_REPLAY",result,"seconds",round(monotonic()-t,2),flush=True)
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cube",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    validate(a.cube,a.output)
