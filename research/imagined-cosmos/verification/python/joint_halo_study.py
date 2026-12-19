"""Sealed transfer tests and physical replication of the shared particle–halo fit."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

import numpy as np

from joint_halo_fit import JointFit, MODELS, paired, transfer
from joint_halo_operator import inspect, mode_multiplier
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import Modes, hash_file


PHASE_SEEDS={"large":3921004,"independent":600397}
KNOWN=("band_limited","shared_shortwave","tracer_specific")


def as_json(path,value):
    tmp=path.with_suffix(".part.json")
    tmp.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
    tmp.replace(path)


def scene(p):
    with np.load(p,allow_pickle=False) as f:
        return {k:f[k] for k in f.files}


def signals(d,phase,beta):
    L=float(d["box"])
    low=Modes(L,0.,.10)
    high=Modes(L,.114,.182)
    rng=np.random.default_rng(PHASE_SEEDS[phase])
    base=low.random(rng,300,True)
    mod=beta@mode_multiplier(low)
    hpos=d["halo"][:,:3]
    a=low.at(d["particles"],base)
    b=low.at(hpos,(1+mod)*base)
    short=high.random(rng,36,False)
    free=high.random(rng,9,False)
    pa=high.at(d["particles"],short)
    hb=high.at(hpos,short)
    lone=high.at(hpos,free)
    return {"band_limited":(a,b),"shared_shortwave":(a+pa,b+hb),"tracer_specific":(a+pa,b+hb+lone)}


def fit_one(model,data,u,v,pickp,pickh):
    report,field=model.fit(u,v,pickp,pickh)
    a=field[:model.n][3:].reshape(2,-1)
    if model.kind!="band":
        k=model.modes.k
        truth_band=(k>=.114)&(k<=.182)
        low=k<=.10
        report["model_conditional_high_to_low_velocity_rms"]=float(np.linalg.norm(a[:,truth_band])/np.linalg.norm(a[:,low]))
    return report


def perform(root,out,phase,hidden,pilot=False):
    paths=[out/f"{phase}-inputs{ext}" for ext in (".npz",".json")]
    receipt=json.loads(paths[1].read_text())
    assert hash_file(paths[0])==receipt["input_sha256"]
    d=scene(paths[0])
    L=float(d["box"])
    design=design_for(root)
    w=projection(design)
    u=d["velocity"];v=d["halo"][:,3:6]
    active=np.ones(len(u),dtype=bool)
    split=d["first"]
    masks={"all":(active,d["main"]),"first":(split,d["main"]),"second":(~split,d["main"]),
           "alternate":(active,d["alternate"])}
    fit_cache=out/(phase+"-fits")
    fit_cache.mkdir(exist_ok=True)
    answer=np.asarray(json.loads((hidden/"answer.json").read_text())["coefficients"])
    numbers=signals(d,phase,answer)
    actual={}
    controlled={}
    tests={}
    start=monotonic()
    rng=np.random.default_rng(2288)
    try_indices=rng.choice(len(u),256,replace=False)
    tests["particle"]=inspect(d["particles"][try_indices],L)
    try_indices=rng.choice(len(v),256,replace=False)
    tests["halo"]=inspect(d["halo"][try_indices,:3],L)
    for kind in (("shared",) if pilot else MODELS):
        model=JointFit(L,d["particles"],d["halo"][:,:3],kind,w)
        actual[kind]={}
        controlled[kind]={}
        for label in (("shared_shortwave",) if pilot else KNOWN):
            p=fit_cache/f"{kind}-{label}.json"
            if not p.exists():
                a,b=numbers[label]
                report=fit_one(model,d,a,b,*masks["all"])
                as_json(p,report)
            else:
                report=json.loads(p.read_text())
            controlled[kind][label]=report
            print("KNOWN_FIT",phase,kind,label,report["valid"],len(report["history"]),
                  round(report["wall_seconds"],2),max(q["steps"] for q in report["linear_solves"]),flush=True)
        for label in (() if pilot else masks):
            p=fit_cache/f"{kind}-physical-{label}.json"
            if not p.exists():
                report=fit_one(model,d,u,v,*masks[label])
                as_json(p,report)
            else:
                report=json.loads(p.read_text())
            actual[kind][label]=report
            print("PHYSICAL_FIT",phase,kind,label,report["valid"],len(report["history"]),
                  round(report["wall_seconds"],2),max(q["steps"] for q in report["linear_solves"]),flush=True)
        del model
    doc=dict(phase=phase,provenance=receipt,sampling_operator=tests,
             fitted=actual,known_fields=controlled,wall_seconds=monotonic()-start,
             note="Known fields are periodic injections at the measured particle apertures and halo coordinates. The physical cases fit the archived velocities directly in a cropped periodic approximation.")
    dest=out/f"{phase}-sealed.json"
    as_json(dest,doc)
    (out/f"{phase}-sealed-sha.txt").write_text(hash_file(dest)+"\n")
    print("JOINT_SEALED",phase,hash_file(dest),flush=True)


def assess(board,truth,budget):
    method={}
    for mode,rows in board["known_fields"].items():
        checks={}
        for k,v in rows.items():
            if v["valid"]:
                d=v["node_B"]-truth
                checks[k]=dict(valid=True,node_error=d,internal_sigma=v["internal_sigma"],
                               upper_abs_approx95=abs(d)+1.96*v["internal_sigma"])
            else:
                checks[k]=dict(valid=False,node_error=v["node_B"]-truth)
        raw=board["fitted"][mode]
        measured={}
        if raw:
            measured={k:paired(raw[a],raw[b]) for k,a,b in
                      (("particle_split","first","second"),("halo_window","all","alternate"))}
        required_known=("band_limited","shared_shortwave","tracer_specific")
        bounds=[checks.get(k,{}).get("upper_abs_approx95") for k in required_known]
        bounds.extend(measured.get(k,{}).get("upper_abs_approx95") for k in ("particle_split","halo_window"))
        passed=all(x is not None and x<=budget for x in bounds)
        method[mode]=dict(known=checks,physical=measured,passed=passed)
    return method


def reveal(root,out,hidden):
    dist=(hidden/"answer.json").read_bytes()
    commit=json.loads((root/"verification/results/joint-halo-velocity-commitment.json").read_text())
    assert sha256(dist).hexdigest()==commit["answer_sha256"]
    answer=json.loads(dist)
    ds=design_for(root)
    data=projection(ds)
    truth=transfer(np.array(answer["coefficients"]),data)[0]
    np.testing.assert_allclose(truth,answer["expected_node_B"],atol=2e-14)
    q={}
    limit=ds["required_external_sigma"]
    for phase in PHASE_SEEDS:
        f=out/f"{phase}-sealed.json"
        assert hash_file(f)==(out/f"{phase}-sealed-sha.txt").read_text().strip()
        phase_data=json.loads(f.read_text())
        q[phase]=dict(evidence=phase_data,decision=assess(phase_data,truth,limit),
                      sealed_sha256=hash_file(f))
        for name,t in q[phase]["decision"].items():
            print("DECISION",phase,name,t,flush=True)
    assert q["large"]["evidence"]["provenance"]["phase_label"]!=q["independent"]["evidence"]["provenance"]["phase_label"]
    report=dict(phases=q,known_response=answer,commitment=commit,signed_accuracy_budget=limit,
          passed_both=[k for k in MODELS if all(x["decision"][k]["passed"] for x in q.values())])
    as_json(out/"joint-result.json",report)
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("op",choices=("perform","reveal"))
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("hidden",type=Path)
    p.add_argument("--phase",choices=tuple(PHASE_SEEDS),default="large")
    p.add_argument("--pilot",action="store_true")
    a=p.parse_args()
    if a.op=="perform":
        perform(a.root,a.out,a.phase,a.hidden,a.pilot)
    else:
        reveal(a.root,a.out,a.hidden)
