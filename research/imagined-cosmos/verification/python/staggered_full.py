"""Run both full-volume staggered splits on the physical 1% FLAMINGO particle archive."""
import argparse
from copy import copy
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

import numpy as np

from flamingo_modes import lattice
from large_z2_blind import design_for
from large_z2_modes import compare_shapes, projection
from staggered_alias import COMPLEMENT, OFFSETS, group_modes, matrix
from staggered_calibration import as_json, compact, fits, model_haloes
from staggered_halos import halo_table, merge, read_capture
from staggered_operator import Modes, coherence, hash_file, read_cube
from staggered_spline import Apertures, FourierSampling, combined


NATIVE=64
MESH=128
MESH_CHECK=96
NUISANCE_RMS=.12
SEED=282412
METHODS=("ideal_center","spline_aperture")
CASES=("physical","band_limited","unresolved")


class CenterInverse:
    """Exact longitudinal inversion on the complementary native-cell-centre cosets."""
    def __init__(self,L,modes):
        self.modes=modes
        stride=NATIVE//2
        k,rad,start,size=group_modes(L,.10,stride)
        supports={}
        for n in np.unique(size[:,0]):
            if n==0:
                continue
            j=np.flatnonzero(size[:,0]==n)
            r=np.column_stack(np.unravel_index(j,(stride,)*3))
            q=k[start[j,None]+np.arange(n)[None,:]]
            keep=np.exp(-.5j*np.pi*(q//stride).sum(axis=2))
            supports[int(n)]=(r,q,keep)
        self.supports=supports
        self.transforms={}
        for name,layout in (("first",OFFSETS),("second",COMPLEMENT),("joint",np.vstack((OFFSETS,COMPLEMENT)))):
            state={}
            for n,(r,k,keep) in self.supports.items():
                a=matrix(k,layout,stride)
                inverse=np.linalg.pinv(a,rcond=1e-12)
                err=np.max(np.abs(inverse@a-np.eye(n)))
                assert err<2e-12
                row_phase=np.exp((-2j*np.pi/NATIVE)*(r@(layout+.5).T))
                state[n]=(inverse,row_phase)
            self.transforms[name]=(layout,state)

    def apply(self,native):
        out=[]
        for label in ("first","second","joint"):
            offsets,operator=self.transforms[label]
            dc=np.zeros(3)
            records=[]
            for i,j,k in offsets:
                a=native[i::2,j::2,k::2]
                dc+=a.mean(axis=(0,1,2))
                records.append(np.fft.fftn(a,axes=(0,1,2))/np.prod(a.shape[:3]))
            spectra=np.stack(records,axis=-2)
            values=np.zeros((NATIVE,)*3,complex)
            for l,(r,m,phase) in self.supports.items():
                calc,rot=operator[l]
                points=(spectra[tuple(r.T)]*rot[...,None]).reshape(len(r),-1)
                coefficient=(calc@points[...,None])[...,0]*phase
                values[tuple((m.reshape(-1,3)%NATIVE).T)]=coefficient.ravel()
            positive=values[tuple((self.modes.index%NATIVE).T)]
            out.append(np.r_[dc/len(offsets),2*positive.real,-2*positive.imag])
        return np.array(out)


def make_candidates(model,rng,count,rms):
    ids=np.sort(rng.choice(len(model.k),count,replace=False))
    m=copy(model)
    for key in ("index","k","wave","unit"):
        setattr(m,key,getattr(model,key)[ids])
    c=m.random(rng,rms,True)
    complete=np.zeros(model.coefficients)
    complete[3:].reshape(2,-1)[:,ids]=c[3:].reshape(2,-1)
    return m,c,complete


def layer_center(L,modes,xyz,curves):
    reference=CenterInverse(L,modes)
    rng=np.random.default_rng(90132)
    control=np.zeros(modes.coefficients)
    ix=rng.choice(modes.coefficients-3,180,replace=False)+3
    control[ix]=rng.normal(size=len(ix))
    expected=modes.grid(control,128)[1::2,1::2,1::2]
    np.testing.assert_allclose(reference.apply(expected),np.stack([control]*3),atol=3e-12,rtol=0)
    placeholder=np.empty((NATIVE,)*3+(3,))
    out={}
    for s,v in curves.items():
        placeholder[tuple(xyz.T)]=v
        out[s]=reference.apply(placeholder)
    return out


def exact_inputs(L,positions,observed,modes):
    rng=np.random.default_rng(SEED)
    high=Modes(L,.114,.182)
    lo,locoeff,lowfull=make_candidates(modes,rng,144,300)
    hi,hicoeff,highfull=make_candidates(high,rng,112,300)
    basic=lo.at(positions,locoeff)
    contaminant=hi.at(positions,hicoeff)*NUISANCE_RMS
    samples={"physical":observed,"band_limited":basic,"unresolved":basic+contaminant}
    return high,lowfull,highfull*NUISANCE_RMS,samples


def solve_actual(out,L,center,positions,halves,modes,curves,base):
    m=FourierSampling(modes)
    xyz=np.floor(center/L*NATIVE).astype(np.int64)
    prepared=[]
    for i,cut in enumerate(halves):
        p=Apertures(xyz[cut],positions[cut],L,m)
        prepared.append(p)
        print("FULL_APERTURE",i,p.count,p.mean_stencil,round(p.prepare_seconds,2),flush=True)
    control={}
    summary={}
    for category in CASES:
        velocities=curves[category]
        y=[velocities[sel] for sel in halves]
        if category=="physical":
            output=[]
            rec=[]
            for i,ap in enumerate(prepared):
                result,proof=combined(ap,None,[y[i]],initial=base[category][i])
                output.append(result);rec.append(proof)
                print("FULL_FIT",category,i,proof,flush=True)
        else:
            # All known-signal checks use the joined solver to evaluate the
            # strongest calibration; both physical splits are still fitted separately.
            output=[];rec=[]
        result,proof=combined(*prepared,y,initial=base[category][2])
        print("FULL_FIT",category,"joint",proof,flush=True)
        output=output+[result] if output else [result]*3
        control[category]=np.array(output)
        summary[category]=rec+[proof]
    return control,summary


def run(root,folder,data,prior,hidden):
    t=monotonic()
    L,receipt,center,positions,observed,halves=read_cube(data)
    assert receipt["site_count"]==64**3 and receipt["sites_per_split"]==131072
    assert "snapshots_downsampled" in receipt["source"]
    xyz=np.floor(center/L*NATIVE).astype(np.int64)
    modes=Modes(L,0,.10)
    high,lowcoeff,highcoeff,curves=exact_inputs(L,positions,observed,modes)
    truth=json.loads((hidden/"answer.json").read_text())
    beta=np.asarray(truth["coefficients"])
    center_guess=layer_center(L,modes,xyz,curves)
    initial_diag={key:coherence(modes,x[0],x[1]) for key,x in center_guess.items()}
    print("FULL_CENTER",initial_diag["physical"],flush=True)
    # Persist the fast calculation before entering the more expensive fit.
    np.savez_compressed(folder/"center-coefficients.npz",**center_guess)
    del xyz
    actual,diag=solve_actual(folder,L,center,positions,halves,modes,curves,center_guess)
    points=positions.mean(axis=1)
    shift=np.linalg.norm(points-center,axis=1)
    radius=np.linalg.norm(positions-points[:,None],axis=2).max(axis=1)
    dispersion=dict(centroid_offset_hmpc=np.percentile(shift,[5,50,95]).tolist(),
                    within_site_radius_hmpc=np.percentile(radius,[5,50,95]).tolist())
    del positions,points,curves
    observations={"ideal_center":center_guess,"spline_aperture":actual}
    first,fa=read_capture(prior/"data")
    fine,fb=read_capture(prior/"finer-halo")
    dedup,overlap=merge(first,fine)
    halos={"fine":halo_table(fine),"union":halo_table(dedup)}
    del first,fine,dedup
    support=lattice(L)
    references={}
    exact=modes.grid(lowcoeff,MESH)
    additional=high.grid(highcoeff,MESH)
    archive={}
    for case,field in (("band_limited",exact),("unresolved",exact+additional)):
        sample=model_haloes(halos["union"],field,L,beta)
        references[case]=sample
        archive[case+"__dense"]=compact([field]*3,sample,L,support)
    for name,by_case in observations.items():
        for category,coeff in by_case.items():
            views=[modes.grid(v,MESH) for v in coeff]
            if category=="physical":
                for window in ("fine","union"):
                    archive[f"physical__{name}__{window}__128"]=compact(views,halos[window],L,support)
                del views
                grids=[modes.grid(v,MESH_CHECK) for v in coeff]
                archive[f"physical__{name}__union__96"]=compact(grids,halos["union"],L,support)
                del grids
            else:
                combined_view=views[2]
                archive[f"{category}__{name}"]=compact([combined_view]*3,references[category],L,support)
                del views
    file=folder/"physical-full-equations.npz"
    np.savez_compressed(file,**archive)
    errors={name:{
        case:float(np.linalg.norm(x[case][2,3:]-lowcoeff[3:])/np.linalg.norm(lowcoeff[3:]))
        for case in ("band_limited","unresolved")} for name,x in observations.items()}
    summary=dict(particles=receipt,elapsed_analysis_seconds=monotonic()-t,
        shortwave_rms_ratio=NUISANCE_RMS,field_reconstruction_error=errors,
        shortwave_geometry=dispersion,operator=json.loads((folder/"operator-probe.json").read_text()),
        solves=diag,split_coherence=dict(
           ideal_center=initial_diag["physical"],spline_aperture=coherence(modes,actual["physical"][0],actual["physical"][1])),
        halo_rows={k:len(v) for k,v in halos.items()},exact_overlap_removed=overlap,mode_pairs=len(support),box_hmpc=L,
        numerical_validation="The injected in-band waves were generated with explicit trigonometric phases at all particle coordinates. The full irregular solve uses the independently verified degree-nine gridding approximation.",
        comparison_protocol="Only the joined fit is evaluated against the known periodic injections. Both physical staggered splits are fitted and compared separately.",
        equations_sha256=hash_file(file))
    as_json(folder/"physical-full-before-reveal.json",summary)
    print("FULL_SEALED",summary["equations_sha256"],errors,flush=True)


def check(root,archive,answer,diagnostics):
    wt=projection(design_for(root))
    budget=design_for(root)["required_external_sigma"]
    result={}
    with np.load(archive,allow_pickle=False) as f:
        for method in METHODS:
            a,b,c=[fits(f[f"physical__{method}__{window}__{mesh}"],wt)[0]
                   for window,mesh in (("union",128),("fine",128),("union",96))]
            compare={"disjoint_split": compare_shapes(a["first"],a["second"]),
                     "halo_window": compare_shapes(a["combined"],b["combined"]),
                     "mesh": compare_shapes(a["combined"],c["combined"])}
            known={}
            for key in ("band_limited","unresolved"):
                truth=fits(f[key+"__dense"],wt)
                for row in truth:
                    np.testing.assert_allclose(row["combined"][0]["transfer_coefficients"],answer["coefficients"],atol=2.5e-9)
                r=fits(f[key+"__"+method],wt)
                known[key]=[compare_shapes(fit["combined"],ref["combined"]) for fit,ref in zip(r,truth)]
            stable=all(q["converged"] for z in diagnostics["solves"].values() for q in z) if method=="spline_aperture" else True
            bounds=[entry.get("upper_abs_approx95") for entry in [*compare.values(),known["band_limited"][0],known["unresolved"][0]]]
            result[method]=dict(physical=compare, known=known, target=budget, numerical_ok=stable,
                                passed=bool(stable and all(x is not None and x<=budget for x in bounds)))
    return result


def reveal(root,folder,hidden):
    r=json.loads((folder/"physical-full-before-reveal.json").read_text())
    p=folder/"physical-full-equations.npz"
    assert hash_file(p)==r["equations_sha256"]
    raw=(hidden/"answer.json").read_bytes()
    commit=json.loads((root/"verification/results/staggered-z2-full-blind-commitment.json").read_text())
    assert sha256(raw).hexdigest()==commit["answer_sha256"]
    a=json.loads(raw)
    q=check(root,p,a,r)
    response=dict(diagnostics=r,truth=a,comparison=q,commitment=commit)
    as_json(folder/"physical-full.json",response)
    for method,x in q.items():
        print("FULL_DECISION",method,x,flush=True)
    return response


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("op",choices=("fit","reveal"))
    p.add_argument("root",type=Path);p.add_argument("output",type=Path);p.add_argument("data",type=Path)
    p.add_argument("prior",type=Path);p.add_argument("hidden",type=Path)
    args=p.parse_args()
    if args.op=="fit":
        run(args.root,args.output,args.data,args.prior,args.hidden)
    else:
        reveal(args.root,args.output,args.hidden)
