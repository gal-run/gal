"""Fit the frozen cutoff and crop-boundary experiment on two FLAMINGO phases."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from joint_halo_study import as_json, scene
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import Modes, hash_file
from window_velocity import BOUNDARY, CUTOFF, RIDGE, VelocityBasis, WindowFit, affine_basis
from joint_halo_operator import mode_multiplier, restricted


PHASE_SEED = {"large": 589224, "independent": 730847}
PRIMARY = ("all", "first", "second", "alternate")
CONTROL = ("benign", "combined")
ARM = tuple(f"{cutoff}_{edge}" for cutoff in CUTOFF for edge in BOUNDARY)
INPUT = "joint-halo-{}-inputs.npz"
REPORT = "window-cutoff-{}-sealed.json"


def signals(d, phase, beta):
    """Inject deterministic, independently evaluated Fourier modes and a common tide."""
    L = float(d["box"])
    rng = np.random.default_rng(PHASE_SEED[phase])
    p, h = d["particles"], d["halo"][:,:3]

    def components(lo, hi, rms, count, smooth):
        full = Modes(L,lo,hi)
        use = rng.choice(len(full.k), min(len(full.k),count), replace=False)
        mode = restricted(full, use)
        c = mode.random(rng,rms,smooth)
        return mode,c

    low,c = components(0.,.10,300.,144,True)
    mid,g = components(.114,.182,300*.551,224,False)
    high,f = components(.182,.24,300*.374,320,False)
    mat = low.at(p,c) + mid.at(p,g)
    hal = low.at(h,c*(1.+beta@mode_multiplier(low))) + mid.at(h,g)
    tide = rng.standard_normal(6)
    tide *= (45.*6) / np.linalg.norm(tide)
    overp = high.at(p,f) + affine_basis(p.mean(axis=1),L)@tide
    overh = high.at(h,f) + affine_basis(h,L)@tide
    return ({"benign": (mat,hal), "combined": (mat+overp,hal+overh)},
            {"reproducible_seed":PHASE_SEED[phase], "known_control_modes":[len(low.k),len(mid.k),len(high.k)],
             "affine_coefficients_km_s":tide.tolist(),
             "role_velocity_arrays_sha256":{key:sha256(np.concatenate(value).tobytes()).hexdigest()
                   for key,value in {"benign":(mat,hal),"combined":(mat+overp,hal+overh)}.items()}})


def lineage(root, phase):
    base = json.loads((root/"verification/results/joint-halo-calibration.json").read_text())
    assert all(base["phase_audit"]["disjoint_octree_regions_by_axis"])
    file = root/"verification/assets"/INPUT.format(phase)
    digest = hash_file(file)
    assert digest == base["asset_sha256"][file.name]
    phase_meta = base["phases"][phase]["evidence"]["provenance"]
    assert digest == phase_meta["input_sha256"] and phase_meta["declared_epoch"] == 2.
    return file, dict(phase_label=phase_meta["phase_label"], z=phase_meta["declared_epoch"],
                      box_hmpc=phase_meta["box_hmpc"], sha256=digest, particle_sites=phase_meta["matter_sites"],
                      halo_windows=phase_meta["halo_windows"])


def run_case(model, u, v, masks, heldout):
    p,h = masks
    result,field = model.fit(u[p],v[h],np.ones(p.sum(),bool),np.ones(h.sum(),bool))
    # Recompute validation for the same explicitly excluded halos in each arm.
    pred = model.heldout(field,np.array(result["beta"]))
    z = pred-v[heldout]
    result["disjoint_halo_rms_km_s"] = float(np.sqrt(np.mean(z*z)))
    result["disjoint_halo_count"] = len(z)
    if model.affine:
        result["affine_coefficients_km_s"] = field[model.n:].tolist()
        result["affine_rms_km_s_uniform_cube"] = float(np.linalg.norm(field[model.n:])/6)
    return result


def perform(root, out, hidden, phase):
    file,source = lineage(root,phase)
    d = scene(file)
    p,h = d["particles"],d["halo"][:,:3]
    held = d["held"]
    assert not (held&(d["main"]|d["alternate"])).any()
    assert d["first"].sum() == len(p)//2
    L=float(d["box"])
    assert len(p)==source["particle_sites"] and len(h)>0
    assert source["halo_windows"]==[int(d[key].sum()) for key in ("main","alternate","held")]
    params = json.loads((hidden/"answer.json").read_text())
    commitment = json.loads((root/"verification/results/window-cutoff-commitment.json").read_text())
    assert commitment["answer_sha256"]==hash_file(hidden/"answer.json")
    controls,record = signals(d,phase,np.array(params["coefficients"]))
    obs = (d["velocity"],d["halo"][:,3:6])
    design = projection(design_for(root))
    both = np.ones(len(p),bool)
    masks={"all": (both,d["main"]), "first": (d["first"],d["main"]),
           "second": (~d["first"],d["main"]), "alternate": (both,d["alternate"])}
    target = out/(phase+"-fits")
    target.mkdir(exist_ok=True)
    fits = {k:{} for k in ARM}
    for label,k in CUTOFF.items():
        basis = VelocityBasis(L,p,h,k)
        for role in ("benign","combined",*PRIMARY):
            mask = masks["all"] if role in CONTROL else masks[role]
            view = basis.views(*mask,held)
            values = controls[role] if role in CONTROL else obs
            for edge in BOUNDARY:
                mode = f"{label}_{edge}"
                if role=="benign" and mode!="narrow_periodic":
                    continue
                expected = target/f"{mode}-{role}.json"
                if expected.exists():
                    report = json.loads(expected.read_text())
                else:
                    print("WINDOW_START",phase,mode,role,"particle_rows",mask[0].sum(),
                          "halo_rows",mask[1].sum(),flush=True)
                    model = WindowFit(basis,view,edge,design)
                    report = run_case(model,*values,mask,held)
                    as_json(expected,report)
                fits[mode][role] = report
                logs=report["linear_solves"]+report["profile_solves"]
                print("WINDOW_FIT",phase,mode,role,report["valid"],round(report["wall_seconds"],2),
                      len(report["history"]),max(q["steps"] for q in logs),
                      f"{max(q['relative_residual'] for q in logs):.3g}",flush=True)
            del view
        del basis
    payload = dict(source=source, controls=record, fits=fits,
                   cutoff=CUTOFF, boundary_choices=list(BOUNDARY), ridge=RIDGE)
    sealed = out/REPORT.format(phase)
    as_json(sealed,payload)
    sealed.with_suffix(".sha256").write_text(hash_file(sealed)+"\n")
    print("WINDOW_SEALED",phase,hash_file(sealed),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("hidden",type=Path)
    p.add_argument("phase",choices=tuple(PHASE_SEED))
    args=p.parse_args()
    perform(args.root,args.out,args.hidden,args.phase)
