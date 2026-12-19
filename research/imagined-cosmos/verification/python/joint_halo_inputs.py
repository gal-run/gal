"""Verify physical aperture data and select deterministic particle–halo views."""
import argparse
import json
from pathlib import Path

import numpy as np

from staggered_operator import hash_file


MASK_LIMIT=256
LOW=(5e11,1e12)
SEED=829312
PHASES={"large":"Flamingo_Gpc2p8","independent":"Flamingo_Gpc1"}
PHASE_SOURCE="https://doi.org/10.1093/mnras/stad2419"


def cells(x,L):
    return np.ravel_multi_index(np.minimum((x*4/L).astype(np.int64),3).T,(4,)*3)


def initial_halo_read(f,L):
    x=f[:,:3]
    assert np.min(x)>=-4e-5 and np.max(x)<=L+4e-5
    f[:,:3]=np.clip(x,0.,np.nextafter(L,0.))
    return f


def packed_set(rows):
    rows=np.ascontiguousarray(rows)
    return rows.view(np.dtype(f"V{rows.shape[1]*rows.dtype.itemsize}")).reshape(-1)


def select_haloes(halo,other,L,phase):
    rng=np.random.default_rng(SEED)
    xyz=halo[:,:3]
    key=cells(xyz,L)
    held=rng.integers(0,7,len(halo))==0
    if phase=="large":
        assert len(np.unique(packed_set(halo)))==len(halo)
        other=np.isin(packed_set(halo),packed_set(other))
        a=~held
        b=(~held)&other
    else:
        family=rng.integers(0,2,len(halo))==0
        a=(~held)&family
        b=(~held)&(~family)
    order=rng.permutation(len(halo))
    def limit(mask,count):
        sample=[]
        for j in range(64):
            rows=order[mask[order]&(key[order]==j)][:count]
            sample.extend(rows.tolist())
        return np.array(sorted(sample),dtype=np.int64)
    aa,bb=limit(a,MASK_LIMIT),limit(b,MASK_LIMIT)
    validation=limit(held,64)
    union=np.union1d(np.union1d(aa,bb),validation)
    one=np.isin(union,aa);two=np.isin(union,bb)
    valid=np.isin(union,validation)
    assert min(one.sum(),two.sum(),valid.sum())>=128 and not ((one|two)&valid).any()
    return halo[union],one,two,valid


def archived_large(root,original,limits):
    doc=json.loads((root/"verification/results/staggered-z2-calibration.json").read_text())
    base=doc["physical"]["diagnostics"]["input_receipt"]
    assert hash_file(original)==base["compact_subcube_inputs_sha256"]
    with np.load(original,allow_pickle=False) as f:
        particles=f["particles"].copy();velocity=f["observed_velocities"].copy()
        first=f["first"].copy();L=float(f["box"])
        h=f["haloes_union"].copy();c=f["haloes_fine"].copy()
    tags=(h[:,6]>=limits[0])&(h[:,6]<limits[1])
    thin=(c[:,6]>=limits[0])&(c[:,6]<limits[1])
    return L,particles,velocity,first,h[tags],c[thin],dict(previous_receipt=base,parent_halo_rows=int(tags.sum()))


def verified_banks(directory,receipt):
    for row in receipt["files"]:
        f=directory/row["name"]
        assert hash_file(f)==row["sha256"]
        with np.load(f,allow_pickle=False) as data:
            yield {k:data[k] for k in data.files}


def independent(directory,limits):
    def read(n):
        return json.loads((directory/n).read_text())
    source=read("matter-receipt.json")
    h=read("haloes-receipt.json")
    z=source["redshift"]
    assert z==h["redshift"] and abs(z-2)<1e-10
    assert source["phase_label"]==h["phase_label"]==PHASES["independent"]
    L=source["crop_box_hmpc"]
    assert abs(h["crop_box_hmpc"]-L)<1e-9
    assert hash_file(directory/"matter-plan.npz")==source["plan_sha256"]
    raw=list(verified_banks(directory,source))
    p=np.concatenate([i["positions"] for i in raw])
    assert np.min(p)>=-5e-5 and np.max(p)<=L+5e-5
    p=np.clip(p.astype(float),0.,np.nextafter(L,0.))
    v=np.concatenate([i["velocities"].mean(axis=1,dtype=float) for i in raw])
    first=np.concatenate([i["first"] for i in raw])
    with np.load(directory/"matter-plan.npz",allow_pickle=False) as plan:
        for n in ("indices","native_ijk","starts","first"):
            np.testing.assert_array_equal(plan[n],np.concatenate([x[n] for x in raw]))
    assert len(np.unique(np.concatenate([x["indices"] for x in raw])))==len(p)==22**3
    assert first.sum()==len(first)//2
    halo=[]
    idx=[]
    for r in verified_banks(directory,h):
        mag=(r["mass"]>=limits[0])&(r["mass"]<limits[1])
        if mag.any():
            halo.append(np.column_stack((r["position"][mag],r["velocity"][mag],r["mass"][mag])))
            idx.append(r["index"][mag])
    assert len(np.unique(np.concatenate(idx)))==sum(map(len,idx))
    h_pos=np.vstack(halo)
    return L,p,v,first,h_pos,None,dict(particle_receipt=source,halo_receipt=h,parent_halo_rows=len(h_pos))


def archive(root,out,source,phase,upper=False):
    limits=(1e12,2e12) if upper else LOW
    suffix=phase+"-upper" if upper else phase
    values=archived_large(root,source,limits) if phase=="large" else independent(source,limits)
    L,p,v,first,h,c,d=values
    hs,main,alt,held=select_haloes(initial_halo_read(h,L),c,L,phase)
    selected=out/f"{suffix}-inputs.npz"
    np.savez_compressed(selected,box=L,particles=p,velocity=v,first=first,
        halo=hs,main=main,alternate=alt,held=held)
    doc=dict(phase_label=PHASES[phase],phase_provenance=PHASE_SOURCE,declared_epoch=2.0,
        input_sha256=hash_file(selected),box_hmpc=L,matter_sites=len(p),
        halo_mass_h_msun=list(limits),halo_windows=[int(main.sum()),int(alt.sum()),int(held.sum())],source=d)
    (out/f"{suffix}-inputs.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    print("JOINT_INPUTS",phase,doc["matter_sites"],doc["halo_windows"],len(h),round(L,6),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("source",type=Path)
    p.add_argument("phase",choices=tuple(PHASES))
    p.add_argument("--upper",action="store_true")
    a=p.parse_args();archive(a.root,a.out,a.source,a.phase,a.upper)
