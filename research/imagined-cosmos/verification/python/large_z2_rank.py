"""Count velocity degrees of freedom and the forecast weight at risk from sparse spatial sampling."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq


def count_modes(L,kmax):
    top=int(np.ceil(kmax*L/(2*np.pi)))
    grid=np.arange(-top,top+1)
    n2=grid[:,None,None]**2+grid[None,:,None]**2+grid[None,None,:]**2
    k=np.sqrt(n2)*2*np.pi/L
    assert k[tuple([top]*3)]==0
    return np.sort(k[(k>0)&(k<=kmax)])

def radial_quadrature(lo,hi,n):
    x,w=np.polynomial.legendre.leggauss(n)
    k=(hi+lo)/2+(hi-lo)*x/2
    return k,w*(hi-lo)/2*k**2


def accessible_weight(design,edge):
    archived_k=np.asarray(design["k"])
    shape=np.asarray(design["normalized_spectral_shapes"])
    k,radial=radial_quadrature(.03,.10,len(archived_k))
    np.testing.assert_allclose(k,archived_k)
    p=radial/radial.sum()
    moments=np.array([p*(k/.1)**2,p*(k/.1)**4])@shape
    weighted=np.asarray(design["target_weights"])
    temporal=(weighted*moments).sum(axis=0)/(moments*moments).sum(axis=0)
    assert temporal.min()>0
    np.testing.assert_allclose(temporal.sum(),1,atol=1e-12)
    np.testing.assert_allclose(moments*temporal,weighted,atol=1e-13)
    np.testing.assert_allclose(np.sum(shape**2*p[:,None]*temporal[None,:]),1,atol=1e-12)
    if edge<=.03:
        return 0.
    if edge>=.1:
        return 1.
    ks,dk=radial_quadrature(.03,edge,40)
    new=CubicSpline(k,shape,axis=0)(ks)
    return float(np.sum(new**2*(dk/radial.sum())[:,None]*temporal[None,:]))

def run(root,L):
    design=json.loads((root/"verification/results/common-joint.json").read_text())["design"]
    real=count_modes(L,.10)
    support=int((real>=.03).sum())
    shape=design["rms_signal"]/design["internal_sigma"]
    residual=design["free_quadratic_quartic_D"]
    needed=((3-residual)/shape)**2
    threshold=brentq(lambda k:accessible_weight(design,k)-needed,.030001,.10)
    for_bound=count_modes(L,threshold)
    reach=dict(required_minimum_k_hmpc_inverse=float(threshold),required_minimum_squared_shape_weight=float(needed),
        optimistic_site_minimum_for_full_rank_to_required_k=int(np.ceil(len(for_bound)/3)),
        optimistic_site_minimum_science_band_at_required_k=int(np.ceil(np.sum(for_bound>=.03)/3)),
        caveat="A necessary condition for the cutoff strategy to reach D=3 in the earlier quarter-sky forecast. This bound allows perfect calibration below the cutoff and retains the entire full-band residual norm.")
    answer={}
    for r in range(1,5):
        state={}
        for label,n in [("split",4096*r),("combined",8192*r)]:
            rows=3*n
            # If every velocity component were an independent datum, achieving full
            # column rank below this k is only dimensionally possible. Actual geometry
            # can produce additional null directions.
            index=min(rows,len(real))-1
            last=real[index]
            digits=float(np.nextafter(last,0.0)) if index!=len(real)-1 else .1
            k_limit=.10 if rows>=len(real) else digits
            weight=accessible_weight(design,k_limit)
            state[label]=dict(sites=n,maximum_constraints=rows,
                minimum_unconstrained_real_modes_below_0p10=max(0,len(real)-rows),
                minimum_unconstrained_science_band_modes=max(0,support-rows),
                optimistic_full_rank_cut_hmpc_inverse=k_limit,
                squared_forecast_shape_weight_below_cut=weight,
                optimistic_forecast_D_upper_bound_for_cutoff=float(shape*np.sqrt(weight)+residual))
        answer[str(r)]=state
    data=dict(box_hmpc=L,real_longitudinal_modes_nonzero_to_0p10=len(real),
              real_longitudinal_modes_in_science_band=support,complex_science_band_pairs=support//2,
              rank_counts=answer,necessary_cutoff_for_forecast_D3=reach,explanation="One real longitudinal potential coefficient per real Fourier degree of freedom. Each site contributes at most three measured velocity averages. These are upper bounds on rank for the compressed site-mean data. They do not rule out recovering some moments, and the retained forecast-shape norm is not a significance.")
    return data

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--matter-plan",type=Path,required=True)
    a=p.parse_args()
    with np.load(a.matter_plan,allow_pickle=False) as source:
        L=float(source["box"])
    d=run(a.root,L);a.output.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    print("RANK",json.dumps(d),flush=True)
