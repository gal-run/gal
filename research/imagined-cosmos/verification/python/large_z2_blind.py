"""Inject and recover a committed transfer under real survey geometry."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import secrets

import numpy as np
from scipy.optimize import brentq

from flamingo_modes import lattice
from large_z2_modes import (
    analyze, by_block, compare_shapes, cuts, endpoint, gather, projection,
    reconstruct, sample_grid, summarize_templates, templates,
)
from large_z2_study import CONFIGS, METHODS

def design_for(root):
    return json.loads((root/"verification/results/common-joint.json").read_text())["design"]

def issue(root,out):
    out.mkdir(parents=True,exist_ok=True)
    spec=out/"answer.json"
    if spec.exists():
        raise AssertionError("The blinded answer is already committed")
    design=design_for(root)
    x,w,p,_=projection(design)
    salt=secrets.token_hex(16)
    gen=np.random.default_rng(int(salt,16))
    a=design["required_external_sigma"]*gen.uniform(1.25,2.0)*gen.choice([-1,1])
    constant=gen.uniform(-.002,.002)
    # Give both terms support, while avoiding a near-zero signed projection.
    direction=p/np.linalg.norm(p)+.35*gen.uniform(-1,1,size=2)
    assert direction@p>0
    coeff=lambda scale: np.r_[constant,scale*direction]
    scale=brentq(lambda s:endpoint(coeff(s),x,w)-a,-.07,.07)
    b=coeff(scale)
    answer=dict(coefficients=b.tolist(),expected_node_B=endpoint(b,x,w),
                salt=salt,dense_field_seed=774312)
    raw=(json.dumps(answer,sort_keys=True)+"\n").encode()
    spec.write_bytes(raw)
    stamp=dict(answer_sha256=sha256(raw).hexdigest(),purpose="Hidden z=2-node response before evaluating reconstructed fields.")
    (out/"commitment.json").write_text(json.dumps(stamp,indent=2)+"\n")
    print("BLIND_COMMITMENT",stamp["answer_sha256"],flush=True)

def synthetic(n,L,seed,extra):
    """Periodic longitudinal field with a smooth large-scale velocity spectrum."""
    sf=np.fft.fftfreq(n)*n*2*np.pi/L
    sl=np.fft.rfftfreq(n)*n*2*np.pi/L
    ks=[sf[:,None,None],sf[None,:,None],sl[None,None,:]]
    k=np.sqrt(sum(q**2 for q in ks))
    gen=np.random.default_rng(seed)
    noise=np.fft.rfftn(gen.normal(size=(n,n,n)))
    shape=np.sqrt(np.maximum(k,.004)**-.98/(1+(k/.021)**2.4)**1.7)
    shape[(k==0)|(k>.105)]=0
    unit=np.where(k>0,k,1)
    base=np.empty((n,n,n,3))
    for i,q in enumerate(ks):
        base[...,i]=np.fft.irfftn(1j*(q/unit)*noise*shape,s=(n,)*3,axes=(0,1,2))
    base*=300/np.sqrt(np.mean(base**2))
    if extra:
        extra_band=(k>=.114)&(k<.182)
        new_noise=np.fft.rfftn(gen.normal(size=(n,n,n)))
        component=np.empty_like(base)
        for i,q in enumerate(ks):
            component[...,i]=np.fft.irfftn(1j*(q/unit)*new_noise*extra_band,s=(n,)*3,axes=(0,1,2))
        base+=component*(36/np.sqrt(np.mean(component**2)))
    return base

def sample_applied_field(data,rounds,halves,field,L):
    out=[[],[]]
    for r in range(2*rounds):
        for f in sorted(data.glob(f"matter-{r:02d}-*.npz")):
            with np.load(f,allow_pickle=False) as z:
                x=z["positions"][:,::16]
            sample=sample_grid(field,x.reshape(-1,3),L).reshape(x.shape)
            out[r%2].append(sample.mean(axis=1))
    reply=[]
    for (x,_,i,d),sample in zip(halves,out):
        v=np.concatenate(sample)
        assert len(x)==len(v)
        reply.append((x,v,i,d))
    return reply

def perform(root,data,out,rounds,design,pilot=False):
    version=design_for(root)
    wt=projection(version)
    box,halves=gather(data,rounds)
    rows,_=cuts(data)
    answer=json.loads((design/"answer.json").read_text())
    coefficients=np.array(answer["coefficients"])
    results={}
    kinds=(False,True)
    stats={}
    modes=lattice(box)
    for high in kinds:
        tag="aliased" if high else "restricted_spectrum"
        field=synthetic(128,box,int(answer["dense_field_seed"]),high)
        real=templates(field,rows[:,:3]%box,box)
        modeled=rows.copy()
        modeled[:,3:6]=real[:,0]+np.einsum("i,pid->pd",coefficients,real[:,1:])
        del real
        h=sample_applied_field(data,rounds,halves,field,box)
        dense,m=summarize_templates([field,field,field],modeled,box,modes)
        num,_=by_block(modes,dense,m,box)
        stats[f"{tag}_dense"]=num
        del m,dense,field
        configs=CONFIGS[:1] if pilot else CONFIGS
        for kind,mesh in configs:
            fields,diagnostics=reconstruct(h,mesh,box,kind)
            obs,sample=summarize_templates(fields,modeled,box,modes)
            b,co=by_block(modes,obs,sample,box)
            key=f"{tag}_{kind}_{mesh}"
            stats[key]=b
            results[key]=dict(field_diagnostics=diagnostics,matter_coherence=co)
            del fields,obs,sample
            print("BLIND_REDUCED",rounds,key,flush=True)
    result=dict(round_pairs=rounds,controls=results,
                commitment=json.loads((design/"commitment.json").read_text()))
    output=out/f"blind-{rounds}-stats.npz"
    np.savez_compressed(output,**stats)
    result["sealed_statistics_sha256"]=sha256(output.read_bytes()).hexdigest()
    (out/f"blind-{rounds}-sealed.json").write_text(json.dumps(result,indent=2)+"\n")
    print("BLIND_SEALED",sha256(output.read_bytes()).hexdigest(),flush=True)

def reveal(root,out,rounds,design):
    spec=(design/"answer.json").read_bytes()
    check=json.loads((design/"commitment.json").read_text())
    assert sha256(spec).hexdigest()==check["answer_sha256"]
    ans=json.loads(spec)
    record=json.loads((out/f"blind-{rounds}-sealed.json").read_text())
    assert sha256((out/f"blind-{rounds}-stats.npz").read_bytes()).hexdigest()==record["sealed_statistics_sha256"]
    data=design_for(root)
    wt=projection(data)
    fits={}
    reference={}
    with np.load(out/f"blind-{rounds}-stats.npz",allow_pickle=False) as file:
        for key in file.files:
            b=file[key]
            if key.endswith("_dense"):
                for i in range(2):
                    r=analyze(b[i,2],wt)
                    np.testing.assert_allclose(r[0]["transfer_coefficients"],ans["coefficients"],atol=2.5e-9)
                    reference[key,i]=r
        for key in file.files:
            if key.endswith("_dense"):
                continue
            tag="restricted_spectrum" if key.startswith("restricted") else "aliased"
            b=file[key]
            rows=[]
            for i in range(2):
                row={}
                for j,method in enumerate(METHODS):
                    reduced=analyze(b[i,j],wt)
                    row[method]={"estimate":reduced[0],"error_vs_dense":compare_shapes(reduced,reference[tag+"_dense",i])}
                rows.append(row)
            fits[key]=rows
    record["truth"]=ans
    record["recovered"]=fits
    record["full_B_accuracy_target"]=data["required_external_sigma"]
    (out/f"blind-{rounds}.json").write_text(json.dumps(record,indent=2,allow_nan=False)+"\n")
    for name,row in fits.items():
        print("BLIND_REVEAL",name,{m:v["error_vs_dense"] for m,v in row[0].items()},flush=True)
    return record

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("issue","perform","reveal"));p.add_argument("root",type=Path);p.add_argument("source",type=Path);p.add_argument("output",type=Path);p.add_argument("hidden",type=Path);p.add_argument("--rounds",type=int,default=4);p.add_argument("--pilot",action="store_true")
    a=p.parse_args()
    if a.command=="issue":
        issue(a.root,a.hidden)
    elif a.command=="perform":
        perform(a.root,a.source,a.output,a.rounds,a.hidden,pilot=a.pilot)
    else:
        reveal(a.root,a.output,a.rounds,a.hidden)
