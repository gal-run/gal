"""Check real-FFT aperture and affine profiles against an independent dense solve."""
import argparse
from pathlib import Path

import numpy as np
from scipy.linalg import lstsq
from scipy.optimize import least_squares

from joint_halo_fit import transfer
from joint_halo_operator import restricted
from joint_halo_study import as_json, scene
from large_z2_blind import design_for
from large_z2_modes import projection
from staggered_operator import Modes
from window_velocity import Aperture, RealTransform, RIDGE, VelocityBasis, WindowFit


def affine_columns(points, box):
    xyz = points.reshape(len(points), -1, 3)/box - .5
    matrices = np.array([[[1,0,0],[0,0,0],[0,0,0]], [[0,0,0],[0,1,0],[0,0,0]],
                         [[0,0,0],[0,0,0],[0,0,1]], [[0,1,0],[1,0,0],[0,0,0]],
                         [[0,0,1],[0,0,0],[1,0,0]], [[0,0,0],[0,0,1],[0,1,0]]],float)
    matrices[3:] /= np.sqrt(2.)
    return np.einsum("dij,nkj->nkid",matrices,xyz).mean(axis=1).reshape(-1,6)


def dense(box, p, h, yp, yh, spectrum, project):
    pm = spectrum.matrix(p)
    hm = spectrum.matrix(h)
    pt, ht = affine_columns(p,box), affine_columns(h,box)
    k = np.r_[np.zeros(3),spectrum.k,spectrum.k]
    in_band = (k>=.03)&(k<=.10)
    degree = np.column_stack([in_band*(k/.10)**exponent for exponent in (0,2,4)])
    macro = np.minimum((h*4/box).astype(int),3)
    block = macro[:,0]*16+macro[:,1]*4+macro[:,2]
    w = 1/np.bincount(block)[block]
    pweight, hweight = np.full(3*len(p),len(p)**-.5), np.repeat(np.sqrt(w/w.sum()),3)
    linear = np.column_stack((np.vstack((pm*pweight[:,None],hm*hweight[:,None])),
                              np.vstack((pt*pweight[:,None],ht*hweight[:,None]))))
    penalty = np.eye(linear.shape[1])*np.sqrt(RIDGE)
    y = np.r_[yp.ravel()*pweight,yh.ravel()*hweight]
    m = spectrum.coefficients

    def equations(x, derivatives):
        c, tide, beta = x[:m],x[m:m+6],x[-3:]
        factor = 1+degree@beta
        px = pm @ c + pt @ tide
        hx = hm @ (c*factor) + ht @ tide
        if derivatives:
            particle_jacobian = np.pad(linear[:len(px)],((0,0),(0,3)))
            halo = np.column_stack((hm*factor,ht,hm@(c[:,None]*degree)))*hweight[:,None]
            return np.vstack((particle_jacobian,halo,np.pad(penalty,((0,0),(0,3)))))
        return np.r_[(px-yp.ravel())*pweight,(hx-yh.ravel())*hweight,penalty@x[:-3]]

    initial = lstsq(np.vstack((linear,penalty)),np.r_[y,np.zeros(len(penalty))],lapack_driver="gelsy")[0]
    result = least_squares(equations,np.r_[initial,0.,0.,0.],jac=lambda x,_:equations(x,True),
                           args=(False,),ftol=2e-13,xtol=2e-13,gtol=2e-12,max_nfev=18)
    assert result.success, result.message
    a,b=np.split(result.jac,[m+6],axis=1)
    schur = b.T @ (b - a @ lstsq(a,b,lapack_driver="gelsy")[0])
    bmoment = transfer(result.x[-3:],project)[0]
    return result.x,bmoment,schur


def wide_operator(data, rng):
    L = float(data["box"])
    spectrum = Modes(L,0.,.24)
    allowed = np.flatnonzero(spectrum.k>.216)
    select = np.zeros(len(spectrum.k),bool)
    select[rng.choice(allowed,25,replace=False)] = True
    narrow = restricted(spectrum,select)
    c = narrow.random(rng,255,False)
    cases = {"particle":data["particles"],"halo":data["halo"][:,:3]}
    result = {}
    for name, coords in cases.items():
        coords = coords[rng.choice(len(coords),200,replace=False)]
        op = Aperture(coords,RealTransform(narrow))
        prediction = op.forward(c)
        exact = narrow.at(coords,c)
        stress = rng.normal(size=prediction.shape)
        lhs = np.sum(stress*prediction)
        rhs = c @ op.transpose(stress)
        rel = float(np.linalg.norm(prediction-exact)/np.linalg.norm(exact))
        dot = float(abs(lhs-rhs)/max(abs(lhs),abs(rhs),1))
        assert rel < 1e-5 and dot < 3e-12,(name,rel,dot)
        result[name] = dict(grid=op.base.n, relative_rms=rel, adjoint_relative_error=dot)
    return result


def run(root, destination, plain=False):
    rng = np.random.default_rng(520237)
    assets = root/"verification/assets"
    collection = {mode:scene(assets/f"joint-halo-{mode}-inputs.npz") for mode in ("large","independent")}
    audit = {k:wide_operator(d,rng) for k,d in collection.items()}
    data = collection["large"]
    scale = 126./float(data["box"])
    box = 126.
    p = data["particles"][rng.choice(len(data["particles"]),340,replace=False)]*scale
    h = data["halo"][rng.choice(len(data["halo"]),600,replace=False),:3]*scale
    model = VelocityBasis(box,p,h,.24)
    m = model.modes
    inband = (m.k>=.03)&(m.k<=.10)
    beta = np.array([.002,.016,-.026])
    gain = inband*(beta[0]+beta[1]*(m.k/.10)**2+beta[2]*(m.k/.10)**4)
    c = m.random(rng,240,True)
    tide = np.array([60.,-170,90,57,130,95])
    vp = m.at(p,c) + (affine_columns(p,box)@tide).reshape(-1,3)
    vh = m.at(h,c*(1+np.r_[np.zeros(3),gain,gain]))+(affine_columns(h,box)@tide).reshape(-1,3)
    pick = np.ones(len(p),bool);hosts = np.ones(len(h),bool)
    validation = np.arange(len(h)) < 40
    w = projection(design_for(root))
    limit = float("inf") if plain else 1.5
    fm = WindowFit(model,model.views(pick,hosts,validation),"affine",w,maxiter=600,leverage_ratio=limit)
    assert bool(len(fm.heavy)) != plain
    fit,coef = fm.fit(vp,vh,pick,hosts)
    assert fit["valid"], {a:fit[a] for a in ("linear_solves","profile_solves","history")}
    target,expected,curvature = dense(box,p,h,vp,vh,m,w)
    err = abs(fit["node_B"]-expected)
    coeferr = float(np.linalg.norm(np.array(fit["beta"])-target[-3:]))
    curverr = float(np.linalg.norm(np.array(fit["projected_curvature"])-curvature)/np.linalg.norm(curvature))
    tide_error = float(np.linalg.norm(coef[-6:]-target[-9:-3]))
    assert err<1e-7 and coeferr<6e-6 and curverr<3e-5 and tide_error<.002,(err,coeferr,curverr,tide_error)
    record = dict(signed_moment_absolute_difference=err, response_coefficient_error=coeferr,
                  projected_curvature_relative_error=curverr, affine_coefficient_error_km_s=tide_error,
                  exact_aperture_checks=audit,
                  preconditioner_halo_rows=len(fm.heavy),
                  projected_columns=int(m.coefficients+6),
                  checked_particle_apertures=len(p), checked_halocenters=len(h))
    as_json(destination,record)
    print("WINDOW_DENSE_PROOF",record,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("result",type=Path)
    parser.add_argument("--plain", action="store_true", help="Reproduce the original direct CG check")
    args = parser.parse_args()
    run(args.root,args.result,args.plain)
