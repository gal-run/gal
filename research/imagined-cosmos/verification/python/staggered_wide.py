"""Test a wider nuisance basis on the measured, irregular particle apertures."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from flamingo_modes import lattice
from large_z2_blind import design_for
from large_z2_modes import compare_shapes, projection
from staggered_calibration import (MESH, MESH_CONTROL, as_json, compact, field_signals, fits,
                                   load_archive, model_haloes)
from staggered_operator import Modes, coherence, hash_file, projects


MAXIMUM=.14


def perform(root,out,hidden):
    inputs=out/"subcube-inputs.npz"
    L,halves,data=load_archive(inputs)
    low,extra,labels,cases,signals=field_signals(L,data)
    wide=Modes(L,0,MAXIMUM)
    measured=data["particles"]
    wt=projection(design_for(root))
    coeff=np.asarray(json.loads((hidden/"answer.json").read_text())["coefficients"])
    lo,hi=cases[2]
    allowed=hi.copy()
    allowed[3:].reshape(2,-1)[:,extra.k>MAXIMUM]=0
    contained=low.at(measured,lo)+extra.at(measured,allowed)
    signals=np.concatenate((signals,contained[...,None]),axis=2)
    cases.append((lo,allowed))
    label_contained="phase_1_within_fitted_support"
    labels.append(label_contained)
    b,rank=projects(wide,measured,halves,signals)
    mode_pairs=lattice(L)
    stage=out/"wide-sealed.npz"
    output={}
    fields=[wide.grid(c,MESH) for c in b[:,:,0]]
    for mesh in (MESH,MESH_CONTROL):
        vel=fields if mesh==MESH else [wide.grid(c,mesh) for c in b[:,:,0]]
        for window in ("union","fine"):
            output[f"physical__{window}__{mesh}"]=compact(vel,data["haloes_"+window],L,mode_pairs)
    for j,(name,(lo,hi)) in enumerate(zip(labels[1:],cases),1):
        ref=low.grid(lo,MESH)+extra.grid(hi,MESH)
        halo=model_haloes(data["haloes_union"],ref,L,coeff)
        recovered=[wide.grid(c,MESH) for c in b[:,:,j]]
        output[name+"__dense"]=compact([ref,ref,ref],halo,L,mode_pairs)
        output[name+"__wide"]=compact(recovered,halo,L,mode_pairs)
    inside=wide.k<=.10
    result=dict(box_hmpc=L,upper_hmpc_inverse=MAXIMUM,coefficients_per_field=wide.coefficients,
        conditioning=rank,short_wave_relative_rms=[
            float(np.linalg.norm(c[3:].reshape(2,-1)[:,~inside])/np.linalg.norm(c[3:].reshape(2,-1)[:,inside]))
            for c in b[:,:,0]],
        source_low_band_coherence=coherence(wide,b[0,:,0],b[1,:,0]),
        interpretation="The wider fitted coefficients use the measured cropped simulation and can contain aperture leakage or crop boundary power. The high/low fitted rms is conditional on the model through 0.14 h/Mpc.",
        input_sha256=hash_file(inputs))
    np.savez_compressed(stage,**output)
    result["archive_sha256"]=hash_file(stage)
    as_json(out/"wide-before-reveal.json",result)
    print("WIDE_SEALED",rank["rank"],result["short_wave_relative_rms"],flush=True)


def reduce(root,path,answer):
    wt=projection(design_for(root))
    q={}
    with np.load(path,allow_pickle=False) as src:
        main=fits(src["physical__union__96"],wt)[0]
        main2=fits(src["physical__union__64"],wt)[0]
        change=fits(src["physical__fine__96"],wt)[0]
        q["physical"]=dict(disjoint_split=compare_shapes(main["first"],main["second"]),
                           halo_window=compare_shapes(main["combined"],change["combined"]),
                           mesh_change=compare_shapes(main["combined"],main2["combined"]),
                           estimate=main["combined"][0])
        cases=sorted(set(key.split("__")[0] for key in src.files if key.startswith("phase_")))
        q["known"]={}
        for label in cases:
            full,alt=[fits(src[label+"__"+k],wt) for k in ("dense","wide")]
            for record in full:
                np.testing.assert_allclose(record["combined"][0]["transfer_coefficients"],answer["coefficients"],atol=2.5e-9)
            q["known"][label]=[compare_shapes(test["combined"],ref["combined"]) for test,ref in zip(alt,full)]
            if label.endswith("within_fitted_support"):
                assert q["known"][label][0]["upper_abs_approx95"]<1e-9
    return q


def reveal(root,out,hidden):
    raw=(hidden/"answer.json").read_bytes()
    expected=json.loads((root/"verification/results/staggered-z2-blind-commitment.json").read_text())
    assert sha256(raw).hexdigest()==expected["answer_sha256"]
    r=json.loads((out/"wide-before-reveal.json").read_text())
    file=out/"wide-sealed.npz"
    assert hash_file(file)==r["archive_sha256"]
    r["reduction"]=reduce(root,file,json.loads(raw))
    as_json(out/"wide.json",r)
    print("WIDE_REAL",r["reduction"]["physical"],flush=True)
    print("WIDE_INJECTED",{k:v[0].get("upper_abs_approx95") for k,v in r["reduction"]["known"].items()},flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("op",choices=("perform","reveal"))
    p.add_argument("root",type=Path);p.add_argument("output",type=Path);p.add_argument("hidden",type=Path)
    a=p.parse_args()
    if a.op=="perform":
        perform(a.root,a.output,a.hidden)
    else:
        reveal(a.root,a.output,a.hidden)
