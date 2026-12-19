"""Measure held-out halo motion using two disjoint matter-only aperture reconstructions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.sparse.linalg import LinearOperator, cg

from halo_weighting_study import blocks, sources
from joint_halo_operator import mode_multiplier, restricted
from joint_halo_study import as_json, scene
from staggered_operator import Modes, hash_file
from window_velocity import Aperture, RealTransform, RIDGE


EDGES=(.03,.05,.075,.10)
SEEDS={"large":549903,"independent":664047}


def solve(op, values):
    size=op.base.modes.coefficients
    n=len(values)
    rhs=op.transpose(values)/n
    def multiply(c):
        return op.transpose(op.forward(c))/n+RIDGE*c
    steps=[0]
    def track(_):
        steps[0]+=1
    field,flag=cg(LinearOperator((size,size),matvec=multiply,dtype=float),
                  rhs,rtol=2e-7,maxiter=560,callback=track)
    relative=float(np.linalg.norm(multiply(field)-rhs)/np.linalg.norm(rhs))
    return field,dict(valid=bool(flag==0 and relative<=2.001e-7),
                      residual=relative,iterations=steps[0],apertures=n)


def columns(op, c):
    m=op.base.modes
    n=len(op.centroid)
    dc=np.broadcast_to(np.eye(3),(n,3,3))
    sides=[]
    for lo,hi in zip((0.,*EDGES[:-1]),EDGES):
        inside=(m.k>=lo)&(m.k<(hi) if hi<.10 else m.k<=hi)
        sides.append(op.forward(c*np.r_[np.zeros(3,bool),inside,inside]))
    return np.concatenate((dc,np.stack(sides,axis=-1)),axis=-1)


def block_stats(predictor, refs, data, mask, common):
    halo=data["halo"][mask,3:6]
    by=blocks(data)[mask]
    a,b=[columns(predictor,c) for c in refs]
    aa,bb=[predictor.forward(c)-halo for c in refs]
    power=[];rhs=[];cross=[];rms=[]
    for index in common:
        keep=by==index
        x,y=a[keep],b[keep]
        v=halo[keep]
        N=int(keep.sum())
        cross_products=np.einsum("sij,sik->jk",x,y)/N
        power.append(.5*(cross_products+cross_products.T))
        rhs.append(np.einsum("sij,si->j",.5*(x+y),v)/N)
        cross.append(float(np.mean(aa[keep]*bb[keep])))
        rms.append(float(np.mean((.5*(aa[keep]+bb[keep]))**2)))
    return dict(gram=power,rhs=rhs,cross_residual_power=cross,mean_prediction_residual_power=rms)


def regression(c, d):
    c=np.asarray(c)
    s=np.sqrt(np.maximum(c.diagonal(),0.))
    if np.any(s==0):
        return None,None
    eig=np.linalg.eigvalsh(c/s[:,None]/s[None,:])
    if eig[0]<=1e-8:
        return None,float(eig[0])
    return np.linalg.solve(c,d),float(eig[0])


def summarize(blocks):
    M=np.asarray(blocks["gram"])
    y=np.asarray(blocks["rhs"])
    sum_M,sum_y=M.sum(axis=0),y.sum(axis=0)
    coef,eigenvalue=regression(sum_M,sum_y)
    loo=[]
    for mat,vector in zip(M,y):
        values,_=regression(sum_M-mat,sum_y-vector)
        if values is None:
            loo=[]
            break
        loo.append(values[-3:].tolist())
    return dict(coefficients=None if coef is None else coef.tolist(),
                normalized_min_eigenvalue=eigenvalue, delete_one=loo,
                cross_residual_km2_s2=float(np.mean(blocks["cross_residual_power"])),
                mean_prediction_residual_rms_km_s=float(np.sqrt(np.mean(blocks["mean_prediction_residual_power"]))))


def compare_mass(a,b):
    if a["coefficients"] is None or b["coefficients"] is None or len(a["delete_one"])!=len(b["delete_one"]):
        return {"valid":False}
    loo=np.subtract(b["delete_one"],a["delete_one"])
    if len(loo)<2:
        return {"valid":False}
    point=np.subtract(b["coefficients"][-3:],a["coefficients"][-3:])
    centered=loo-loo.mean(axis=0)
    se=np.sqrt((len(loo)-1)/len(loo)*np.sum(centered**2,axis=0))
    return dict(valid=True,high_minus_low=point.tolist(),internal_sigma=se.tolist(),
                approximate95=np.stack((point-1.96*se,point+1.96*se),axis=-1).tolist())


def run(root,out,hidden):
    low,source=sources(root)
    previous=json.loads((root/"verification/results/joint-halo-calibration.json").read_text())
    answer_path=hidden/"answer.json"
    stamp=json.loads((root/"verification/results/halo-weighting-commitment.json").read_text())
    assert hash_file(answer_path)==stamp["answer_sha256"]
    beta=np.asarray(json.loads(answer_path.read_text())["coefficients"])
    payload={}
    for phase,d in low.items():
        path=root/"verification/assets"/f"joint-halo-{phase}-upper-inputs.npz"
        assert hash_file(path)==previous["asset_sha256"][path.name]
        upper=scene(path)
        assert np.array_equal(upper["particles"],d["particles"])
        assert np.array_equal(upper["first"],d["first"])
        assert np.array_equal(upper["velocity"],d["velocity"])
        pair={"low":d,"high":upper}
        L=float(d["box"])
        b={key:blocks(z) for key,z in pair.items()}
        common=np.intersect1d(b["low"][d["held"]],b["high"][upper["held"]])
        assert len(common)>=12
        held={key:z["held"] & np.isin(b[key],common) for key,z in pair.items()}
        m=Modes(L,0.,.10)
        f=RealTransform(m)
        apertures=Aperture(d["particles"],f)
        sample=[d["first"],~d["first"]]
        ops=[apertures.take(p) for p in sample]
        h={k:Aperture(z["halo"][held[k],:3],f) for k,z in pair.items()}
        gen=np.random.default_rng(SEEDS[phase])
        truth=restricted(m,gen.choice(len(m.k),144,replace=False))
        v=truth.random(gen,300.,True)
        injected_p=truth.at(d["particles"],v)
        injected_h={k:truth.at(z["halo"][held[k],:3],v*(1+beta@mode_multiplier(truth))) for k,z in pair.items()}
        tests={}
        for kind,u in (("physical",d["velocity"]),("common_injection",injected_p)):
            fits=[solve(op,u[p]) for op,p in zip(ops,sample)]
            receipt={"matter_solves":[r for c,r in fits]}
            tests[kind]=receipt
            if not all(r["valid"] for c,r in fits):
                receipt["mass_contrast"]={"valid":False}
                continue
            models={}
            for label,info in pair.items():
                q={"halo":info["halo"][held[label]],"box":info["box"]}
                if kind=="common_injection":
                    q["halo"][:,3:6]=injected_h[label]
                stats=block_stats(h[label],[c for c,r in fits],q,np.ones(len(q["halo"]),bool),common)
                summary=summarize(stats)
                models[label]=dict(
                    held_haloes=int(held[label].sum()),summary=summary,
                    statistics={k:np.asarray(v).tolist() for k,v in stats.items()})
            receipt["mass_bins"]=models
            a,beta_fit=[models[k]["summary"] for k in ("low","high")]
            receipt["mass_contrast"]=compare_mass(a,beta_fit)
            result=receipt["mass_contrast"]
            print("HALO_RESIDUAL",phase,kind,len(common),[models[k]["held_haloes"] for k in models],
                  result.get("high_minus_low"),result.get("approximate95"),
                  [round(models[k]["summary"]["mean_prediction_residual_rms_km_s"],3) for k in models],flush=True)
        payload[phase]=dict(source=source[phase],upper_sha256=hash_file(path),common_macrocell_ids=common.tolist(),
                            edges_hmpc=list(EDGES),tests=tests)
    as_json(out,payload)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("output",type=Path)
    p.add_argument("hidden",type=Path)
    a=p.parse_args();run(a.root,a.output,a.hidden)
