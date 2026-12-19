"""Compare the iterative field-profile calculation with an independent dense least-squares solve."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import lstsq

from joint_halo_fit import JointFit, RIDGE, transfer
from joint_halo_operator import mode_multiplier
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import Modes


def direct(p,h,yp,yh,blocks,w0,star):
    field=np.linalg.lstsq(np.vstack([p,h]),np.r_[yp,yh],rcond=None)[0]
    beta=np.zeros(3)
    penalty=np.eye(len(field))*np.sqrt(RIDGE)
    wp=np.ones(len(yp))/np.sqrt(len(yp)/3)
    hh=np.repeat(np.sqrt(w0),3)
    J=np.zeros((len(yp)+len(yh)+len(field),len(field)+3))
    for _ in range(7):
        fac=1+beta@blocks
        mod=p@field
        halo=h@(field*fac)
        tj=np.stack([h@(field*u) for u in blocks],axis=1)
        delta=np.r_[(yp-mod)*wp,(yh-halo)*hh,-penalty@field]
        end=len(yp)+len(yh)
        J[:len(yp),:len(field)]=p*wp[:,None]
        J[len(yp):end,:len(field)]=(h*fac)*hh[:,None]
        J[len(yp):end,len(field):]=tj*hh[:,None]
        J[end:,:len(field)]=penalty
        dx=lstsq(J,delta,lapack_driver="gelsy")[0]
        field+=dx[:len(field)];beta+=dx[len(field):]
        if np.linalg.norm(dx[len(field):])<1e-10:
            break
    fac=1+beta@blocks
    J[len(yp):end,:len(field)]=(h*fac)*hh[:,None]
    J[len(yp):end,len(field):]=np.stack([h@(field*u) for u in blocks],axis=1)*hh[:,None]
    a,b=np.split(J,[len(field)],axis=1)
    schur=b.T@(b-a@lstsq(a,b,lapack_driver="gelsy")[0])
    np.testing.assert_allclose(beta,star,atol=4e-6,rtol=0)
    return beta,schur


def run(root,source,output):
    rng=np.random.default_rng(75284117)
    with np.load(source,allow_pickle=False) as d:
        L=126.
        par=d["particles"][rng.choice(len(d["particles"]),360,replace=False)]*(L/float(d["box"]))
        hal=d["halo"][rng.choice(len(d["halo"]),620,replace=False),:3]*(L/float(d["box"]))
    model=Modes(L,0.,.182)
    field=model.random(rng,255,True)
    short=np.r_[np.zeros(3,bool),model.k>.10,model.k>.10]
    field[short]*=.8
    known=np.array([.0023,-.0109,.0081])
    scope=mode_multiplier(model)
    p=model.matrix(par)
    h=model.matrix(hal)
    yp=p@field; yh=h@(field*(1+known@scope))
    target=projection(design_for(root))
    probe=JointFit(L,par,hal,"shared",target,maxiter=250)
    outcome,_=probe.fit(yp.reshape(-1,3),yh.reshape(-1,3),np.ones(len(par),bool),np.ones(len(hal),bool))
    assert outcome["valid"],{n:outcome.get(n) for n in (
        "linear_solves","profile_solves","normalized_profile_information_eigenvalues","history","optimizer_stationary")}
    keys=probe.halo.cells
    count=np.bincount(keys,minlength=64)[keys]
    halo_fit_weights=1/count
    halo_fit_weights/=halo_fit_weights.sum()
    dense,curv=direct(p,h,yp,yh,scope,halo_fit_weights,known)
    control=np.array(outcome["projected_curvature"])
    coeff=float(np.linalg.norm(dense-np.asarray(outcome["beta"])))
    b=float(abs(transfer(dense,target)[0]-outcome["node_B"]))
    err=float(np.linalg.norm(control-curv)/np.linalg.norm(curv))
    assert coeff<6e-6 and b<1e-7 and err<3e-5, (coeff,b,err)
    degenerate=Modes(104.,0.,.182)
    poly=mode_multiplier(degenerate)
    shells=np.unique(np.round(degenerate.k[(degenerate.k>=.03)&(degenerate.k<=.10)],12))
    radial_rank=np.linalg.matrix_rank(poly,tol=1e-9)
    assert len(shells)==radial_rank==2
    result=dict(sites=[len(par),len(hal)],active_field_columns=model.coefficients,
                dense_beta=dense.tolist(),iterative_beta=outcome["beta"],
                coefficient_absolute_difference=coeff,signed_B_absolute_difference=b,
                profiled_curvature_relative_difference=err,
                two_shell_negative_control_rank=int(radial_rank),
                dense_solver="Direct trigonometric matrices and pivoted LAPACK DGELSY",
                model_solver="Matrix-free spline-aperture Gauss–Newton and projected curvature")
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("DENSE_PROOF",result,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();run(a.root,a.source,a.output)
