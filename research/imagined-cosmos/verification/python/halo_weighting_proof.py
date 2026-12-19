"""Verify the two joint weighting objectives with an exact trigonometric design."""
import argparse
from pathlib import Path

import numpy as np
from scipy.linalg import lstsq
from scipy.optimize import least_squares

from halo_weighting_study import WeightedFit, sources
from joint_halo_fit import transfer
from joint_halo_operator import mode_multiplier
from joint_halo_study import as_json
from large_z2_blind import design_for
from large_z2_modes import projection
from window_velocity import RIDGE, VelocityBasis
from staggered_operator import Modes


def dense(p, h, u, v, m, floor):
    A,B=m.matrix(p),m.matrix(h)
    q=mode_multiplier(m).T
    grid=np.minimum((h*4/m.L).astype(np.int64),3)
    cell=grid[:,0]*16+grid[:,1]*4+grid[:,2]
    w=1/np.maximum(np.bincount(cell)[cell],floor)
    rp=np.repeat(len(p)**-.5,3*len(p))
    rh=np.repeat(np.sqrt(w/w.sum()),3)
    matrix=np.vstack((A*rp[:,None],B*rh[:,None]))
    r=np.eye(A.shape[1])*np.sqrt(RIDGE)
    y=np.r_[u.ravel()*rp,v.ravel()*rh,np.zeros(len(r))]
    start=lstsq(np.vstack((matrix,r)),y,lapack_driver="gelsy")[0]

    def residual(x):
        c,beta=x[:-3],x[-3:]
        p_act=A@c
        h_act=B@(c*(1+q@beta))
        return np.r_[p_act*rp,h_act*rh,r@c]-y

    def derivative(x):
        c,beta=x[:-3],x[-3:]
        halo=np.column_stack((B*(1+q@beta),B@(c[:,None]*q)))*rh[:,None]
        return np.vstack((np.pad(A*rp[:,None],((0,0),(0,3))),halo,np.pad(r,((0,0),(0,3)))))

    fit=least_squares(residual,np.r_[start,0.,0.,0.],jac=derivative,
                      gtol=2e-12,xtol=2e-13,ftol=2e-13,max_nfev=30)
    assert fit.success
    D,E=np.split(fit.jac,[len(start)],axis=1)
    cov=E.T @ (E-D@lstsq(D,E,lapack_driver="gelsy")[0])
    return fit.x[-3:],cov


def run(root,destination):
    data=sources(root)[0]["large"]
    rng=np.random.default_rng(859543)
    L=130.
    factor=L/float(data["box"])
    p=factor*data["particles"][rng.choice(len(data["particles"]),320,replace=False)]
    h=factor*data["halo"][rng.choice(len(data["halo"]),510,replace=False),:3]
    m=Modes(L,0.,.182)
    val=m.random(rng,250.,True)
    poly=np.array([.0002,-.0071,.0065])
    u=m.at(p,val)
    v=m.at(h,val*(1+poly@mode_multiplier(m)))+rng.normal(0.,.6,(len(h),3))
    wt=projection(design_for(root))
    basis=VelocityBasis(L,p,h,.182)
    pf=np.ones(len(p),bool); hf=np.ones(len(h),bool);held=np.arange(len(h))<37
    observed={}
    for k in (0,32):
        obj=WeightedFit(basis,basis.views(pf,hf,held),wt,k)
        f,c=obj.fit(u,v,pf,hf)
        assert f["valid"], (k,f["linear_solves"],f["history"])
        b,kernel=dense(p,h,u,v,m,k)
        db=abs(f["node_B"]-transfer(b,wt)[0])
        rel=float(np.linalg.norm(np.asarray(f["projected_curvature"])-kernel)/np.linalg.norm(kernel))
        assert db<1e-7 and rel<3e-5,(k,db,rel)
        observed[str(k)]=dict(B_absolute_error=db,curvature_relative_error=rel,
                              actual_node_B=f["node_B"],weights_effective=float(1/(obj.halo_weight(hf)@obj.halo_weight(hf))))
    assert abs(observed["0"]["actual_node_B"]-observed["32"]["actual_node_B"])>1e-6
    receipt=dict(conditions=observed,particle_apertures=len(p),halo_centers=len(h),Fourier_columns=m.coefficients)
    as_json(destination,receipt)
    print("WEIGHT_DENSE_PROOF",receipt,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("destination",type=Path)
    a=p.parse_args();run(a.root,a.destination)
