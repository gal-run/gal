"""Compare halo weights and matched coverage in the two released FLAMINGO crops."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from joint_halo_study import as_json, scene
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import hash_file
from window_cutoff_study import lineage, run_case, signals
from window_velocity import VelocityBasis, WindowFit


FLOOR = 32
ROLES = ("all", "first", "second", "alternate")
SEEDS = {"uniform":782941,"matched_1":468562,"matched_2":325713}
POLICIES = {"equal":0,"floor":FLOOR}
CASES = ("dense","uniform","matched_1","matched_2","large")


def blocks(data):
    h=data["halo"][:,:3]
    box=float(data["box"])
    pos=np.minimum((4*h/box).astype(int),3)
    return pos[:,0]*16+pos[:,1]*4+pos[:,2]


def membership(b, main, alternate):
    rows=(main&~alternate,alternate&~main,main&alternate)
    return np.stack([np.bincount(b[part],minlength=64) for part in rows],axis=1)


def weight(mask, b, floor):
    count=np.bincount(b[mask],minlength=64)
    weights=np.zeros(len(mask),float)
    weights[mask]=1/np.maximum(count[b[mask]],floor)
    return weights/weights.sum()


def choose(data, template, kind):
    b=blocks(data)
    gen=np.random.default_rng(SEEDS[kind])
    counts=template.copy()
    if kind=="uniform":
        counts[:]=template.sum(axis=0)//64
        for i,n in enumerate(template.sum(axis=0)%64):
            counts[gen.permutation(64)[:n],i]+=1
    pool=(data["main"]|data["alternate"])&~data["held"]
    main=np.zeros(len(pool),bool)
    alt=np.zeros(len(pool),bool)
    for i,(a,c,shared) in enumerate(counts):
        eligible=np.flatnonzero(pool&(b==i))
        assert len(eligible)>=a+c+shared
        j=gen.choice(eligible,a+c+shared,replace=False)
        main[j[:a]]=True
        alt[j[a:a+c]]=True
        main[j[a+c:]]=True
        alt[j[a+c:]]=True
    np.testing.assert_array_equal(membership(b,main,alt),counts)
    np.testing.assert_array_equal(counts.sum(axis=0),template.sum(axis=0))
    return main,alt


def population(data, main, alt):
    b=blocks(data)
    summary={}
    for label,mask in (("main",main),("alternate",alt)):
        counts=np.bincount(b[mask],minlength=64)
        summary[label]=dict(count=int(mask.sum()),occupied=int(np.count_nonzero(counts)),
                           by_block=counts.tolist(),weights={})
        for label_weight,floor in POLICIES.items():
            w=weight(mask,b,floor)
            summary[label]["weights"][label_weight]=dict(effective_count=float(1/(w@w)),
                                                        highest_fraction=float(w.max()))
    assert not ((main|alt)&data["held"]).any()
    return dict(windows=summary,paired_memberships=membership(b,main,alt).tolist(),
                masks_sha256=sha256(np.stack((main,alt)).tobytes()).hexdigest())


class WeightedFit(WindowFit):
    def __init__(self, basis, view, project, floor):
        self.occupancy_floor=floor
        super().__init__(basis,view,"periodic",project,mix_steps=True)

    def halo_weight(self, pick):
        return weight(pick,self.halo.cells,self.occupancy_floor)


def fit_case(model, values, masks, held):
    out=run_case(model,*values,masks,held)
    out["occupancy_floor"]=model.occupancy_floor
    return out


def sources(root):
    raw, receipts={},{}
    for phase in ("independent","large"):
        f,r=lineage(root,phase)
        raw[phase]=scene(f)
        receipts[phase]=r
    return raw,receipts


def run(root, out, hidden, selected):
    stamp=json.loads((root/"verification/results/halo-weighting-commitment.json").read_text())
    assert stamp["answer_sha256"]==hash_file(hidden/"answer.json")
    truth=json.loads((hidden/"answer.json").read_text())
    src,receipts=sources(root)
    small=src["large"]
    s=membership(blocks(small),small["main"],small["alternate"])
    prior_path=root/"verification/results/window-cutoff-calibration.json"
    prior=json.loads(prior_path.read_text())
    project=projection(design_for(root))
    for phase,cases in (("independent",["dense",*SEEDS]),("large",["large"])):
        cases=[k for k in cases if k in selected]
        if not cases:
            continue
        data=src[phase]
        p,h=data["particles"],data["halo"][:,:3]
        v=(data["velocity"],data["halo"][:,3:6])
        held=data["held"]
        control,meta=signals(data,phase,np.asarray(truth["coefficients"]))
        signal=control["benign"]
        basis=VelocityBasis(float(data["box"]),p,h,.182)
        meta["role_velocity_arrays_sha256"]={"benign":meta["role_velocity_arrays_sha256"]["benign"]}
        meta.pop("affine_coefficients_km_s")
        meta["known_control_modes"]=meta["known_control_modes"][:2]
        both=np.ones(len(p),bool)
        split=data["first"]
        for case in cases:
            if case in SEEDS:
                main,alt=choose(data,s,case)
            else:
                main,alt=data["main"],data["alternate"]
            pop=population(data,main,alt)
            assert pop["windows"]["main"]["count"]>0 and pop["windows"]["alternate"]["count"]>0
            same=all(np.array_equal(weight(mask,blocks(data),0),weight(mask,blocks(data),FLOOR))
                     for mask in (main,alt))
            masks={"all":(both,main),"first":(split,main),"second":(~split,main),
                   "alternate":(both,alt),"injection":(both,main)}
            cache=out/(case+"-fits")
            cache.mkdir(exist_ok=True)
            board={name:{} for name in POLICIES}
            for role,mask in masks.items():
                views=basis.views(*mask,held)
                for method in POLICIES:
                    if method=="floor" and same:
                        board[method][role]=board["equal"][role]
                        continue
                    saved=cache/f"{method}-{role}.json"
                    if saved.exists():
                        r=json.loads(saved.read_text())
                    elif case=="dense" and role in ROLES:
                        r=prior["phases"]["independent"]["evidence"]["fits"]["narrow_periodic"][role]
                        assert r["valid"]
                    else:
                        print("WEIGHT_START",case,method,role,flush=True)
                        obj=WeightedFit(basis,views,project,POLICIES[method])
                        r=fit_case(obj,signal if role=="injection" else v,mask,held)
                        as_json(saved,r)
                    board[method][role]=r
                    last=r["linear_solves"]+r["profile_solves"]
                    print("WEIGHT_FIT",case,method,role,r["valid"],round(r["wall_seconds"],2),
                          len(r["history"]),max(x["steps"] for x in last),flush=True)
                del views
            record=dict(source=receipts[phase],case=case,same_weight_vectors=same,geometry=pop,
                        control=meta,weights=POLICIES,fit=board,
                        prior_reference_sha256=hash_file(prior_path) if case=="dense" else None)
            receipt=out/f"halo-weight-{case}-sealed.json"
            as_json(receipt,record)
            receipt.with_suffix(".sha256").write_text(hash_file(receipt)+"\n")
            print("WEIGHT_SEALED",case,hash_file(receipt),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("hidden",type=Path)
    p.add_argument("cases",nargs="+",choices=CASES)
    a=p.parse_args();run(a.root,a.out,a.hidden,a.cases)
