"""Use both staggered lattices to project aliased high modes out of each joint Fourier bin."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np

from flamingo_fit import quadrants
from flamingo_modes import lattice
from large_z2_blind import design_for
from large_z2_modes import analyze, compare_shapes, normal, projection, summarize_templates
from staggered_alias import TOL
from staggered_calibration import PHASE_SEEDS, SPECTRAL_AMPLITUDES, as_json, model_haloes
from staggered_halos import halo_table, merge, read_capture
from staggered_operator import Modes, hash_file


NATIVE=64
MESH=128
HIGH_CAP=.182


class JointInverse:
    def __init__(self, modes, high_cut):
        self.low=modes
        self.index=tuple((modes.index%NATIVE).T)
        self.phase=np.exp((-1j*np.pi/NATIVE)*modes.index.sum(axis=1))
        offsets=np.array([p for p in itertools.product((-1,0,1),repeat=3) if p!=(0,0,0)])
        shifted=modes.index[:,None,:]+NATIVE*offsets[None,:,:]
        q=np.linalg.norm(shifted,axis=-1)
        admitted=q*(2*np.pi/modes.L)<=high_cut
        direction=shifted/np.maximum(q,1)[...,None]*admitted[...,None]
        u,s,_=np.linalg.svd(np.swapaxes(direction,1,2),full_matrices=False)
        u*= (s>TOL*s[:,:1])[:,None,:]
        projected=modes.unit-np.einsum("nij,nj->ni",u,np.einsum("nji,nj->ni",u,modes.unit))
        gain=np.einsum("ni,ni->n",projected,projected)
        self.identified=np.sqrt(gain)>TOL
        self.dual=np.divide(projected,gain[:,None],out=np.zeros_like(projected),where=self.identified[:,None])
        assert np.max(np.abs(self.dual[~self.identified]))==0 if (~self.identified).any() else True

    def apply(self,native):
        assert native.shape==(NATIVE,)*3+(3,)
        spectrum=np.fft.fftn(native,axes=(0,1,2))/NATIVE**3
        v=spectrum[self.index]*self.phase[:,None]
        result=[]
        for candidate in (self.low.unit,self.dual):
            m=np.einsum("ni,ni->n",candidate,v)
            result.append(np.r_[native.mean(axis=(0,1,2)), 2*m.real, -2*m.imag])
        return result

    def restrict(self,c):
        v=c.copy()
        flat=v[3:].reshape(2,-1)
        flat[:,~self.identified]=0
        # The mean is a nuisance coordinate. A zero-mean periodic truth is used here.
        v[:3]=0
        return v


def single_statistics(field,haloes,L,modes):
    spec,_=summarize_templates([field],haloes,L,modes)
    blocks=quadrants(modes)
    records=[]
    for obs in spec[0]:
        result=[]
        for j in range(32):
            q=obs[blocks==j]
            gram,r=normal(q[:,1:],q[:,0])
            result.append(np.vstack((gram,r)))
        records.append(result)
    return np.array(records)


def compact_stats(root,out,prior,blind):
    source=root/"verification/results"
    ref=json.loads((source/"large-z2-reconstruction.json").read_text())
    L=ref["observed"]["source"]["hmpc"]
    mats=Modes(L,0,.10)
    high=Modes(L,.114,HIGH_CAP)
    floor=JointInverse(mats,HIGH_CAP)
    previous=JointInverse(mats,.18)
    alias=json.loads((out/"alias.json").read_text())
    exported=next(x for x in alias["controls"] if x["high_limit_hmpc_inverse"]==.18)
    assert int((~previous.identified).sum())*2==exported["comparison"]["joint"]["null_directions"]
    first,ap=read_capture(prior/"data")
    second,bp=read_capture(prior/"finer-halo")
    assert ap["source"]==bp["source"]
    combined,_=merge(first,second)
    shapes=halo_table(combined)
    pairs=lattice(L)
    inject=np.asarray(json.loads((blind/"answer.json").read_text())["coefficients"])
    archive={}
    field_errors={}
    for i,key in enumerate(PHASE_SEEDS,1):
        rng=np.random.default_rng(key)
        low_coeff=mats.random(rng,300,True)
        high_coeff=high.random(rng,300,False)
        low_grid=mats.grid(low_coeff,MESH)
        high_grid=high.grid(high_coeff,MESH)
        limited=mats.grid(floor.restrict(low_coeff),MESH)
        clean=model_haloes(shapes,low_grid,L,inject)
        matched=model_haloes(shapes,limited,L,inject)
        for amplitude in SPECTRAL_AMPLITUDES:
            name=f"phase_{i}_shortwave_{int(100*amplitude):02d}"
            native=(low_grid[1::2,1::2,1::2]+amplitude*high_grid[1::2,1::2,1::2])
            plain, projected=floor.apply(native)
            h=low_grid+amplitude*high_grid
            raw=model_haloes(shapes,h,L,inject)
            a=mats.grid(plain,MESH)
            b=mats.grid(floor.restrict(projected),MESH)
            # Baseline closure on the full spectrum and recovery on the identifiable subspace.
            if amplitude==0:
                np.testing.assert_allclose(plain,low_coeff,atol=2e-9,rtol=0)
            np.testing.assert_allclose(floor.restrict(projected),floor.restrict(low_coeff),atol=3e-8,rtol=0)
            for label,vel,hosts in (
                ("dense",h,raw), ("standard",a,raw), ("projected",b,raw),
                ("dense_kept",limited,matched), ("projected_and_matched_halowindow",b,matched),
                ("standard_filtered_halo",a,clean), ("dense_filtered_halo",low_grid,clean),
            ):
                archive[f"{name}__{label}"]=single_statistics(vel,hosts,L,pairs)
            norm=np.linalg.norm(low_coeff[3:])
            field_errors[name]=dict(ordinary_low_velocity_error=float(np.linalg.norm(plain[3:]-low_coeff[3:])/norm),
                 projected_low_velocity_error_including_removed=float(np.linalg.norm(projected[3:]-low_coeff[3:])/norm),
                 projected_velocity_error_at_identified=float(np.linalg.norm(floor.restrict(projected)-floor.restrict(low_coeff))/norm))
            print("JOINT_FIELD",name,field_errors[name],flush=True)
    stats=out/"joint-sealed.npz"
    np.savez_compressed(stats,**archive)
    result=dict(box_hmpc=L,sites=NATIVE**3,prior_halo_hosts=len(shapes),science_mode_pairs=len(pairs),
        native_velocity_components=NATIVE**3*3,exact_nuisance_cap_hmpc_inverse=HIGH_CAP,
        low_modes=2*len(mats.k),retained_low_modes=2*int(floor.identified.sum()),
        retained_science_modes=2*int((floor.identified&(mats.k>=.03)).sum()),
        field_errors=field_errors,stat_sha256=hash_file(stats),
        scope="Periodic synthetic fields sampled at every ideal native-cell centre. The same real halo positions are used for all models. The matched halo control is generated only from the recoverable low modes and excludes true power discarded by the particle operator.")
    as_json(out/"joint-before-reveal.json",result)


def reduce(root,src,truth):
    wt=projection(design_for(root))
    comparison={}
    with np.load(src,allow_pickle=False) as file:
        for key in sorted(set(k.split("__",1)[0] for k in file.files)):
            rows={}
            for label in ("dense","standard","projected","dense_kept","projected_and_matched_halowindow",
                          "standard_filtered_halo","dense_filtered_halo"):
                rows[label]=[analyze(b,wt) for b in file[f"{key}__{label}"]]
            for label in ("dense","dense_kept","dense_filtered_halo"):
                for row,_ in rows[label]:
                    np.testing.assert_allclose(row["transfer_coefficients"],truth["coefficients"],atol=2.5e-9)
            paired=dict(standard="dense",projected="dense",
                        projected_and_matched_halowindow="dense_kept",standard_filtered_halo="dense_filtered_halo")
            comparison[key]={a:[dict(estimate=l[0],error_vs_dense=compare_shapes(l,r)) for l,r in zip(rows[a],rows[b])]
                for a,b in paired.items()}
    return comparison


def reveal(root,out,blind):
    answer=(blind/"answer.json").read_bytes()
    commit=json.loads((blind/"commitment.json").read_text())
    assert json.loads((root/"verification/results/staggered-z2-blind-commitment.json").read_text())==commit
    from hashlib import sha256
    assert sha256(answer).hexdigest()==commit["answer_sha256"]
    o=json.loads((out/"joint-before-reveal.json").read_text())
    path=out/"joint-sealed.npz"
    assert o["stat_sha256"]==hash_file(path)
    o["comparison"]=reduce(root,path,json.loads(answer))
    as_json(out/"joint.json",o)
    for k,rows in o["comparison"].items():
        print("JOINT_BOUND",k,{x:y[0]["error_vs_dense"].get("upper_abs_approx95") for x,y in rows.items()},flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("fit","reveal"))
    p.add_argument("root",type=Path);p.add_argument("output",type=Path)
    p.add_argument("prior",type=Path);p.add_argument("hidden",type=Path)
    args=p.parse_args()
    if args.mode=="fit":
        compact_stats(args.root,args.output,args.prior,args.hidden)
    else:
        reveal(args.root,args.output,args.hidden)
