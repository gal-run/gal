"""Test whether a staggered velocity lattice identifies low modes after marginalizing higher modes."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from large_z2_rank import radial_quadrature


OFFSETS = np.array(((0,0,0),(0,0,1),(0,1,0),(1,0,1)))
COMPLEMENT = np.array([p for p in itertools.product(range(2), repeat=3) if not np.any((OFFSETS==p).all(axis=1))])
EDGES = (.10,.12,.14,.16,.18)
TOL = 3e-12


def group_modes(box, kmax, stride):
    bound = int(np.ceil(kmax*box/(2*np.pi)))
    axis = np.arange(-bound,bound+1, dtype=np.int16)
    xyz = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), axis=-1).reshape(-1,3)
    rad = 2*np.pi/box * np.linalg.norm(xyz,axis=1)
    good = (rad>0)&(rad<=kmax)
    xyz,rad = xyz[good],rad[good]
    residue = np.ravel_multi_index((xyz % stride).T,(stride,)*3)
    order = np.lexsort((rad,residue))
    modes = xyz[order].astype(np.int64)
    radius = rad[order]
    multiplicity = np.bincount(residue,minlength=stride**3)
    ends = np.cumsum(multiplicity)
    begin = ends-multiplicity
    residue = residue[order]
    low = np.bincount(residue[radius<=.10], minlength=stride**3)
    counts = np.column_stack((low,multiplicity-low))
    return modes,radius,begin,counts


def weight_at(design,radius):
    grid = np.asarray(design["k"])
    psi = np.asarray(design["normalized_spectral_shapes"])
    wk = radial_quadrature(.03,.10,len(grid))[1]
    wk /= wk.sum()
    powers = np.array([wk*(grid/.10)**p for p in (2,4)])
    mom = powers@psi
    wz = (np.asarray(design["target_weights"])*mom).sum(axis=0)/(mom*mom).sum(axis=0)
    shape = psi**2@wz
    out = np.zeros_like(radius)
    use = radius>=.03
    out[use] = np.maximum(CubicSpline(grid,shape)(radius[use]),0)
    return out


def matrix(k, offsets, stride):
    direction = k / np.linalg.norm(k,axis=-1,keepdims=True)
    parity = (np.einsum("bsi,ai->bas",k//stride,offsets) % 2)
    signed = 1 - 2*parity
    return np.einsum("bas,bsj->bajs",signed,direction).reshape((len(k),3*len(offsets),k.shape[1]))


def project_out(signal,nuisance):
    if nuisance.shape[-1]==0:
        return signal
    u,s,_ = np.linalg.svd(nuisance,full_matrices=False)
    active = s > TOL*s[:,:1]
    u *= active[:,None,:]
    return signal-u@(np.swapaxes(u,1,2)@signal)


def witness(modes, radius, low, vec, a, b, stride, offsets):
    h = -np.linalg.pinv(b,rcond=TOL)@(a@vec)
    coeff = np.r_[vec,h]
    n = 2*stride
    phase = np.exp(-2j*np.pi/n*(modes@np.full(3,.5)))
    signed = (modes / np.linalg.norm(modes,axis=1,keepdims=True))*(coeff*phase)[:,None]
    rng = np.random.default_rng(191000)
    coords = np.vstack([2*rng.integers(0,stride,size=(12,3))+offset+.5 for offset in offsets])
    direct = np.exp((2j*np.pi/n)*(coords@modes.T)) @ signed
    no_nuisance = np.exp((2j*np.pi/n)*(coords@modes[:low].T)) @ signed[:low]
    rel = np.linalg.norm(direct)/np.linalg.norm(no_nuisance)
    assert rel<TOL
    return dict(mode_indices=modes.tolist(),mode_k_hmpc_inverse=radius.tolist(),
                coefficients_before_center_phase=coeff.tolist(),low_modes=int(low),
                low_science_rms=float(np.linalg.norm(vec[radius[:low]>=.03])),
                high_coefficient_norm=float(np.linalg.norm(h)),explicit_sample_relative_null=float(rel),
                checked_vector_sites=len(coords))


def evaluate(box, edge, stride, design):
    modes,rad,starts,counts = group_modes(box,edge,stride)
    report = {}
    offsets = {"first": OFFSETS, "second": COMPLEMENT, "joint": np.vstack((OFFSETS,COMPLEMENT))}
    for label, off in offsets.items():
        null, nnear, total = 0,0,0
        lost, weight, norm_first = 0.,0.,0.
        example = None
        for low,high in np.unique(counts[counts[:,0]>0],axis=0):
            begin=starts[(counts[:,0]==low)&(counts[:,1]==high)]
            for chosen in np.array_split(begin, max(1,(len(begin)+1023)//1024)):
                ids = chosen[:,None]+np.arange(low+high)[None,:]
                local = modes[ids]
                wave = rad[ids]
                cell = matrix(local,off,stride)
                a,b = cell[:,:,:low],cell[:,:,low:]
                left = project_out(a,b)
                _,s,vh=np.linalg.svd(left,full_matrices=False)
                max_sv=np.linalg.svd(a,compute_uv=False)[:,:1]
                relative = s/max_sv
                exact = relative<=TOL
                null += int(exact.sum())
                nnear += int(((relative>.0)&(relative<.10)&(~exact)).sum())
                total += len(chosen)*low
                w = weight_at(design,wave[:,:low])
                diagonal = np.einsum("bkj,bk->bj",vh*vh,exact.astype(float))
                lost += float((diagonal*w).sum())
                weight += float(w.sum())
                norm_first += float(np.sum(left**2))/len(off)
                if example is None and high:
                    # Select a normalized right-null direction with support in the science band.
                    support=((wave[:,:low]>=.03)[:,None,:]*vh**2).sum(axis=2)
                    indices = np.argwhere(exact&(support>.65))
                    if len(indices):
                        g,j = indices[0]
                        example=witness(local[g],wave[g],low,vh[g,j],a[g],b[g],stride,off)
        assert total == int((rad<=.10).sum())
        report[label]=dict(real_low_modes=int(total),null_directions=null,nonzero_under_tenth=nnear,
                           science_shape_weight_in_null_space=lost/weight,
                           average_projected_power_per_low_mode=norm_first/total,cancellation=example)
    return dict(high_limit_hmpc_inverse=edge,total_real_modes=len(rad),comparison=report)


def run(design, box, stride=32):
    return dict(box_hmpc=box,native_grid_side=2*stride,
        controls=[evaluate(box,edge,stride,design) for edge in EDGES],
        explanation="Exact alias projection for point samples, longitudinal periodic modes and arbitrary unconstrained high-wave coefficients. Shape weights only describe which low-mode directions are lost. The finite amplitudes in the injected-field test are a distinct question.")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("out",type=Path)
    args=p.parse_args()
    folder=args.root/"verification/results"
    low=json.loads((folder/"large-z2-reconstruction.json").read_text())
    d=json.loads((folder/"common-joint.json").read_text())["design"]
    r=run(d,low["observed"]["source"]["hmpc"])
    args.out.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    for s in r["controls"]:
        print("ALIAS",s["high_limit_hmpc_inverse"],{k:(v["null_directions"],v["science_shape_weight_in_null_space"]) for k,v in s["comparison"].items()},flush=True)
