"""Acquire checksummed subcube inputs, fit velocity fields, and reveal the sealed response."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from flamingo_modes import lattice
from large_z2_blind import design_for
from large_z2_modes import analyze, by_block, compare_shapes, projection, summarize_templates, templates
from large_z2_study import METHODS
from staggered_operator import Modes, coherence, hash_file, projects, read_cube


METHODS_FIELD=("ideal_center","measured_centroid","exact_aperture")
SPECTRAL_AMPLITUDES=(.00,.03,.12)
PHASE_SEEDS=(1724064,8016431)
MESH=96
MESH_CONTROL=64


def as_json(path, data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")


def archive_inputs(cube,directory,output):
    box,receipt,center,particles,velocity,halves=read_cube(cube)
    path=output/"subcube-inputs.npz"
    np.savez_compressed(path,box=np.array(box),ideal_centers=center,particles=particles,
        observed_velocities=velocity,first=halves[0],
        **{f"haloes_{k}":np.load(directory/f"haloes-{k}.npy",allow_pickle=False) for k in ("coarse","fine","union")})
    doc=dict(frozen_particles=receipt,compact_subcube_inputs_sha256=hash_file(path),
             shot="FLAMINGO native indices 16 through 31 on all axes")
    as_json(output/"subcube-receipts.json",doc)
    return doc


def load_archive(path):
    with np.load(path,allow_pickle=False) as data:
        values={k:data[k] for k in data.files}
    L=float(values["box"])
    halves=(values["first"],~values["first"])
    assert len(values["particles"])==4096
    assert [int(x.sum()) for x in halves]==[2048,2048]
    return L,halves,values


def field_signals(L,data):
    modes=Modes(L,0,.10)
    extra=Modes(L,.114,.182)
    pos=data["particles"]
    signals=[data["observed_velocities"]]
    cases=[]
    labels=["physical"]
    for phase,seed in enumerate(PHASE_SEEDS):
        r=np.random.default_rng(seed)
        low_coeff=modes.random(r,300,smooth=True)
        high_coeff=extra.random(r,300,smooth=False)
        low=modes.at(pos,low_coeff)
        high=extra.at(pos,high_coeff)
        for a in SPECTRAL_AMPLITUDES:
            labels.append(f"phase_{phase+1}_shortwave_{int(100*a):02d}")
            signals.append(low+a*high)
            cases.append((low_coeff,a*high_coeff))
    return modes,extra,labels,cases,np.stack(signals,axis=-1)


def compact(fields,haloes,L,modes):
    t,m=summarize_templates(fields,haloes,L,modes)
    return by_block(modes,t,m,L)[0]


def model_haloes(haloes,field,L,c):
    result=haloes.copy()
    mats=templates(field,haloes[:,:3],L)
    result[:,3:6]=mats[:,0]+np.einsum("pid,i->pd",mats[:,1:],c)
    return result


def geometry(data,halves,box):
    vertices=data["particles"]
    cent=vertices.mean(axis=1)
    shift=np.linalg.norm(cent-data["ideal_centers"],axis=1)
    radius=np.max(np.linalg.norm(vertices-cent[:,None],axis=2),axis=1)
    use=dict(centroid_shift_hmpc_percentiles=np.percentile(shift,[5,50,95]).tolist(),
             aperture_radius_hmpc_percentiles=np.percentile(radius,[5,50,95]).tolist(),
             out_of_center_fraction_beyond_quarter_cell=float((shift>box/64).mean()))
    for k,mask in enumerate(halves):
        use[f"split_{k}"]=np.percentile(shift[mask],[5,50,95]).tolist()
    return use


def perform(root,inputs,out,hidden):
    manifest=json.loads((out/"subcube-receipts.json").read_text())
    assert hash_file(inputs)==manifest["compact_subcube_inputs_sha256"]
    L,halves,values=load_archive(inputs)
    modes,extra,labels,cases,signals=field_signals(L,values)
    loc={"ideal_center":values["ideal_centers"],"measured_centroid":values["particles"].mean(axis=1),
         "exact_aperture":values["particles"]}
    answer=json.loads((hidden/"answer.json").read_text())
    coeff=np.asarray(answer["coefficients"])
    gen=np.random.default_rng(421223)
    check=gen.integers(0,MESH,size=(120,3))
    truth_low=cases[0][0]
    field=modes.grid(truth_low,MESH)
    np.testing.assert_allclose(modes.at(check*(L/MESH),truth_low),field[tuple(check.T)],atol=2e-9,rtol=0)
    physical_modes=lattice(L)
    results={}
    cache={}
    truth={}
    halo=values["haloes_union"]
    for label,(a,b) in zip(labels[1:],cases):
        dense=modes.grid(a,MESH)+extra.grid(b,MESH)
        sample=model_haloes(halo,dense,L,coeff)
        truth[label]=sample
        cache[label+"__dense"]=compact([dense,dense,dense],sample,L,physical_modes)
    for method in METHODS_FIELD:
        b,info=projects(modes,loc[method],halves,signals,independent_rhs=1 if method=="exact_aperture" else None)
        info["physical_mode_coherence_by_band"]=coherence(modes,b[0,:,0],b[1,:,0])
        info["field_relative_errors"]={}
        for j,(label,(target,_)) in enumerate(zip(labels[1:],cases),1):
            diag=np.linalg.norm(b[:,3:,j]-target[3:],axis=1)/np.linalg.norm(target[3:])
            info["field_relative_errors"][label]=diag.tolist()
            fields=[modes.grid(c,MESH) for c in b[:,:,j]]
            cache[label+"__"+method]=compact(fields,truth[label],L,physical_modes)
        if method=="exact_aperture":
            for j in (1,4):
                np.testing.assert_allclose(b[:,:,j], np.repeat(cases[j-1][0][None],3,axis=0),atol=3e-9,rtol=0)
        for mesh in (MESH,MESH_CONTROL):
            fields=[modes.grid(c,mesh) for c in b[:,:,0]]
            for catalog in ("fine","union"):
                cache[f"physical__{method}__{catalog}__{mesh}"]=compact(fields,values["haloes_"+catalog],L,physical_modes)
        results[method]=info
        print("METHOD_FIT",method,info["rank"], info["physical_mode_coherence_by_band"],flush=True)
    run=dict(subcube_box_hmpc=L,numerical_point_velocity_components=3*len(values["particles"]),
             exact_in_band_real_modes=2*len(modes.k),extra_real_modes=2*len(extra.k),
             physical_mode_pairs=len(physical_modes),methods=results,
             phase_seeds=list(PHASE_SEEDS),extra_to_inband_one_component_rms=list(SPECTRAL_AMPLITUDES),
             input_receipt=manifest,geometry=geometry(values,halves,L),
             scope="Fixed physical subcube of one periodic-volume simulation. The subcube transform uses a periodic approximation. The coherent known-field controls are intrinsically periodic.")
    archive=out/"sealed-coefficients.npz"
    np.savez_compressed(archive,**cache)
    run["sealed_coefficients_sha256"]=hash_file(archive)
    as_json(out/"sealed.json",run)
    print("STAGGERED_SEALED",run["sealed_coefficients_sha256"],flush=True)


def fits(stats,wt):
    return [dict(zip(METHODS,[analyze(state,wt) for state in m])) for m in stats]


def decide(payload,target):
    result={}
    for key,measured in payload["measurements"].items():
        tests={}
        for k,value in measured["consistency"].items():
            tests[k]=value.get("upper_abs_approx95")
        for name,summary in payload["known_signal"].items():
            if not name.endswith("_00"):
                tests[name]=summary[key][0]["combined"]["error_vs_dense"].get("upper_abs_approx95")
        result[key]=dict(checks=tests,passes=all(q is not None and q<=target for q in tests.values()))
    return dict(accuracy_target=target,results=result,passed=[k for k,v in result.items() if v["passes"]])


def reduce_archive(root,archive,answer):
    design=design_for(root)
    wt=projection(design)
    result={"measurements":{},"known_signal":{}}
    keys=[f"phase_{p+1}_shortwave_{int(100*f):02d}" for p in range(len(PHASE_SEEDS)) for f in SPECTRAL_AMPLITUDES]
    with np.load(archive,allow_pickle=False) as src:
        for key in METHODS_FIELD:
            by_case={f"{cat}_{n}":fits(src[f"physical__{key}__{cat}__{n}"],wt)
                     for cat in ("fine","union") for n in (MESH,MESH_CONTROL)}
            a=by_case[f"union_{MESH}"][0]
            b=by_case[f"fine_{MESH}"][0]
            c=by_case[f"union_{MESH_CONTROL}"][0]
            result["measurements"][key]=dict(
                estimates={k:[{m:r[0] for m,r in pop.items()} for pop in v] for k,v in by_case.items()},
                consistency=dict(disjoint_split=compare_shapes(a["first"],a["second"]),
                                 halo_window=compare_shapes(a["combined"],b["combined"]),
                                 mesh_change=compare_shapes(a["combined"],c["combined"])))
        for case in keys:
            dense=fits(src[case+"__dense"],wt)
            for row in dense:
                np.testing.assert_allclose(row["combined"][0]["transfer_coefficients"],answer["coefficients"],atol=2.5e-9)
            result["known_signal"][case]={}
            for key in METHODS_FIELD:
                candidate=fits(src[case+"__"+key],wt)
                values=[]
                for j,mass in enumerate(candidate):
                    values.append({m:dict(estimate=s[0],error_vs_dense=compare_shapes(s,dense[j]["combined"]))
                                   for m,s in mass.items()})
                result["known_signal"][case][key]=values
                if key=="exact_aperture" and case.endswith("_00"):
                    assert values[0]["combined"]["error_vs_dense"]["upper_abs_approx95"]<1e-9
    result["decision"]=decide(result,design["required_external_sigma"])
    return result


def reveal(root,out,hidden):
    signed=(hidden/"answer.json").read_bytes()
    commit=json.loads((hidden/"commitment.json").read_text())
    assert sha256(signed).hexdigest()==commit["answer_sha256"]
    registered=root/"verification/results/staggered-z2-blind-commitment.json"
    assert json.loads(registered.read_text())==commit
    known=json.loads(signed)
    base=json.loads((out/"sealed.json").read_text())
    file=out/"sealed-coefficients.npz"
    assert hash_file(file)==base["sealed_coefficients_sha256"]
    result=reduce_archive(root,file,known)
    result.update(diagnostics=base,truth=known,commitment=commit)
    as_json(out/"calibration.json",result)
    for k,v in result["decision"]["results"].items():
        print("CALIBRATION",k,v,flush=True)
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("archive","perform","reveal"))
    p.add_argument("root",type=Path);p.add_argument("output",type=Path)
    p.add_argument("input",type=Path);p.add_argument("aux",type=Path)
    a=p.parse_args()
    if a.mode=="archive":
        archive_inputs(a.input,a.aux,a.output)
    elif a.mode=="perform":
        perform(a.root,a.input,a.output,a.aux)
    else:
        reveal(a.root,a.output,a.aux)
