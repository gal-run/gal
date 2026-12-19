"""Retest transfer and split agreement with the corrected halo measurement."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from flamingo_modes import lattice
from large_z2_blind import design_for
from large_z2_modes import analyze, compare_shapes, projection
from staggered_calibration import as_json
from staggered_full import exact_inputs, solve_actual
from staggered_halos import halo_table, merge, read_capture
from staggered_mesh import PROBE_MESH, equations, evaluate_halo_points, templates
from staggered_operator import Modes, hash_file, read_cube


def check(root,archive,answer,mesh):
    design=design_for(root)
    w=projection(design)
    with np.load(archive,allow_pickle=False) as f:
        r={}
        for i,label in enumerate(("lower_mass","higher_mass")):
            a=analyze(f["physical_first"][i],w)
            b=analyze(f["physical_second"][i],w)
            result=dict(physical_split=compare_shapes(a,b),
                        mesh_change=mesh["measured"]["pcs_interlaced"][label]["mesh_change"],
                        halo_window=mesh["measured"]["pcs_interlaced"][label]["halo_window"])
            for case in ("band_limited","unresolved"):
                a=analyze(f[case+"_dense"][i],w)
                b=analyze(f[case+"_corrected"][i],w)
                np.testing.assert_allclose(a[0]["transfer_coefficients"],answer["coefficients"],atol=3e-9)
                result[case]=compare_shapes(b,a)
            b=design["required_external_sigma"]
            bounds=[x.get("upper_abs_approx95") for x in result.values()]
            result["numerical_checks_meet_budget"]=all(q is not None and q<=b for q in bounds)
            r[label]=result
    return r


def run(root,out,prior):
    L,receipt,center,pos,observed,halves=read_cube(out/"full-downsample")
    model=Modes(L,0,.10)
    hi,lo_coef,hi_coef,signal=exact_inputs(L,pos,observed,model)
    with np.load(out/"center-coefficients.npz",allow_pickle=False) as f:
        init={k:f[k] for k in f.files}
    actual,fit=solve_actual(out,L,center,pos,halves,model,signal,init)
    assert all(row["converged"] for case in fit.values() for row in case)
    del observed,pos,center,signal
    first,_=read_capture(prior/"data")
    second,_=read_capture(prior/"finer-halo")
    dedup,_=merge(first,second)
    halo=halo_table(dedup)
    del first,second,dedup
    ws=lattice(L)
    stages={}
    for i,key in enumerate(("first","second")):
        t=templates(model,actual["physical"][i],halo)
        stages["physical_"+key]=equations(halo,t,ws,L,128,"pcs_interlaced")
        print("CORRECTED_SPLIT",key,flush=True)
    raw=(out/"full-blind/answer.json").read_bytes()
    commit=json.loads((root/"verification/results/staggered-z2-full-blind-commitment.json").read_text())
    assert sha256(raw).hexdigest()==commit["answer_sha256"]
    answer=json.loads(raw)
    beta=np.asarray(answer["coefficients"])
    base=templates(model,lo_coef,halo)
    long=halo[:,3:6]-base[:,0]
    short=evaluate_halo_points(hi.grid(hi_coef,PROBE_MESH),halo[:,:3],L)
    base[:,0]=np.einsum("pid,i->pd",base[:,1:],beta)
    for key,add in (("band_limited",0),("unresolved",short)):
        sample=halo.copy()
        sample[:,3:6]=long+base[:,0]+add
        reduced=templates(model,actual[key][2],sample)
        stages[key+"_corrected"]=equations(sample,reduced,ws,L,128,"pcs_interlaced")
        stages[key+"_dense"]=equations(sample,base,ws,L,128,"pcs_interlaced")
        print("CORRECTED_SIGNAL",key,flush=True)
    path=out/"corrected-halo-equations.npz"
    np.savez_compressed(path,**stages)
    mesh=json.loads((out/"halo-mesh.json").read_text())
    result=dict(comparison=check(root,path,answer,mesh),fits=fit,asset_sha256=hash_file(path),
        scope="Fixed full-volume aperture reconstruction with the known response reused as a consistency check. Both measured splits and both periodic templates use the corrected halo interpolation and Fourier assignment.")
    as_json(out/"corrected-halo.json",result)
    print("CORRECTED_DECISION",result["comparison"]["lower_mass"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("prior",type=Path)
    a=p.parse_args();run(a.root,a.out,a.prior)
