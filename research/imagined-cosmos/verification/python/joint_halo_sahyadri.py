"""Stress the joint response with short wavelengths from a measured dense velocity field."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from typing import NamedTuple

import numpy as np

from joint_halo_fit import JointFit, transfer
from joint_halo_operator import mode_multiplier
from joint_halo_study import as_json
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import Modes, hash_file


L=200.
SNAP=25
MESH=96


class Support(NamedTuple):
    label:str
    true_limit:float
    fit_limit:float


CASES=(Support("measured_cut_field",.182,.182),
       Support("physical_shortwave_left_out",.24,.182),
       Support("physical_shortwave_included",.24,.24))


def modal(ft,n,m):
    indices=tuple((m.index%n).T)
    coef=np.sum(np.stack([ft[k][indices] for k in range(3)],axis=1)*m.unit,axis=1)
    zero=np.array([ft[k,0,0,0].real for k in range(3)])
    return np.r_[zero,2*coef.real,-2*coef.imag]


def prepare(provenance,pfile):
    with np.load(pfile,allow_pickle=False) as s:
        pdata=s["particles"]*(L/float(s["box"]))
    f=provenance/f"field-{SNAP}-{MESH}.npy"
    with np.load(provenance/f"haloes-{SNAP}.npz",allow_pickle=False) as h:
        h=h["tracers"]
    cut=(h[:,8]==1)&(h[:,6]>=5e11)&(h[:,6]<1e12)
    halos=h[cut,:3]%L
    # Cap arbitrarily dense regions while preserving every occupied macrocell.
    local=np.ravel_multi_index((halos/L*4).astype(int).T,(4,)*3)
    rng=np.random.default_rng(600825)
    order=rng.permutation(len(halos))
    use=np.concatenate([order[local[order]==i][:256] for i in range(64)])
    v=np.fft.fftn(np.load(f),axes=(1,2,3)) / MESH**3
    z=json.loads((provenance/"epochs.json").read_text())[str(SNAP)]
    return pdata,halos[use],v,dict(z=z,mesh=MESH,field_sha256=hash_file(f),
                                  parent_halo_count=len(halos),used_halo_count=len(use),
                                  particle_sites=len(pdata),halo_mass="Sahyadri central Mvir")


def fit(root,out,source,geometry,hidden):
    p,h,ft,doc=prepare(source,geometry)
    y=json.loads((hidden/"answer.json").read_text())
    b=np.array(y["coefficients"])
    w=projection(design_for(root))
    all_p=np.ones(len(p),bool);all_h=np.ones(len(h),bool)
    fits={}
    cache={}
    for test in CASES:
        if test.true_limit not in cache:
            m=Modes(L,0.,test.true_limit)
            c=modal(ft,MESH,m)
            u=m.at(p,c);v=m.at(h,c*(1+b@mode_multiplier(m)))
            cache[test.true_limit]=(u,v)
        a,d=cache[test.true_limit]
        solve=JointFit(L,p,h,"shared",w,maxiter=240,max_k=test.fit_limit)
        r,_=solve.fit(a,d,all_p,all_h)
        fits[test.label]=dict(known_support_hmpc_inverse=test.true_limit,fitted_support_hmpc_inverse=test.fit_limit,fit=r)
        print("SAHYADRI_SUPPORT",test.label,r["valid"],round(r["wall_seconds"],2),flush=True)
    r=dict(provenance=doc,cases=fits,
       scope="Controlled halo transfer applied to the measured longitudinal Sahyadri velocity field. Particle sampling locations are the FLAMINGO apertures rescaled to the Sahyadri box. The dense spectrum and catalogue positions are measured.")
    path=out/"sahyadri-sealed.json"
    as_json(path,r)
    (out/"sahyadri-sealed-sha.txt").write_text(hash_file(path)+"\n")


def reveal(root,out,hidden):
    answer=(hidden/"answer.json").read_bytes()
    control=json.loads((root/"verification/results/joint-halo-velocity-commitment.json").read_text())
    assert sha256(answer).hexdigest()==control["answer_sha256"]
    src=out/"sahyadri-sealed.json"
    assert hash_file(src)==(out/"sahyadri-sealed-sha.txt").read_text().strip()
    signed=json.loads(answer)["expected_node_B"]
    doc=json.loads(src.read_text())
    for label,entry in doc["cases"].items():
        f=entry["fit"]
        shift=f["node_B"]-signed
        item=dict(signed_error=shift,valid=f["valid"])
        if f["valid"]:
            item["upper_abs_approx95"]=abs(shift)+1.96*f["internal_sigma"]
        entry["check"]=item
        print("SAHYADRI_TRANSFER",label,item,flush=True)
    as_json(out/"sahyadri-result.json",doc)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("fit","reveal"));p.add_argument("root",type=Path)
    p.add_argument("out",type=Path);p.add_argument("source",type=Path);p.add_argument("geometry",type=Path)
    p.add_argument("hidden",type=Path)
    a=p.parse_args()
    if a.mode=="fit":
        fit(a.root,a.out,a.source,a.geometry,a.hidden)
    else:
        reveal(a.root,a.out,a.hidden)
