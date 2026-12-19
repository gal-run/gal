"""Check the light–acceleration closure and its precision for the archived gravity rival."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import minimize_scalar

from gravity_bench import integrate, response, shape
from joint_halo_study import as_json
from same_note_growth import background, solution
from staggered_operator import hash_file


REDSHIFTS=(.10,.35,.70,1.,1.5,2.)
K=(.03,.05,.08,.10)


def response_from_growth(log_a, D, background_at):
    """Infer the Euler force using sampled growth, with no force-law evaluation here."""
    dx=6e-4
    def growth_rate(x):
        d,d_log=D(x)
        return d_log/d
    slope=(growth_rate(log_a-2*dx)-8*growth_rate(log_a-dx)+8*growth_rate(log_a+dx)
           -growth_rate(log_a+2*dx))/(12*dx)
    f=growth_rate(log_a)
    omega,h=background_at(log_a)
    return float(2*(slope+f*f+(2+h)*f)/(3*omega))


def check_profile_identity():
    # A mock covariance tests the algebra with strongly correlated channels.
    C=np.array([[.017,.014],[.014,.019]])
    L=np.linalg.cholesky(C)
    direction=np.array([1.,-1.])
    q=.071
    def direct(log_sigma):
        residual=np.array([log_sigma,log_sigma-q])
        whitened=solve_triangular(L,residual,lower=True)
        return whitened@whitened
    brute=minimize_scalar(direct,method="bounded",bounds=(-1,1),options={"xatol":1e-13})
    expected=q*q/(direction@C@direction)
    np.testing.assert_allclose(brute.fun,expected,atol=4e-13,rtol=0)
    return dict(direct_profile_minimum=float(brute.fun),contrast_formula=float(expected),
                scope="Algebra control with constructed covariance. The physical report uses no covariance forecast.")


def run(root,destination):
    archive=root/"verification/results/gravity-bench.json"
    a0=json.loads(archive.read_text())["caps"]["0.0001"]["roots"][0]
    m=np.array([.31])
    designer_profile=shape(m)
    gr=solution(m,np.array([0.]))
    rows=[]
    for j in K:
        def at(x):
            s,d=designer_profile(x)
            return [float(a[0]) for a in response(np.exp(x),m,a0,j,s,d)[:3]]
        def rhs(x, y):
            om,dh=background(np.exp(x),m,0)
            return np.array((y[1],(1.5*om[0]*at(x)[0]*y[0]-(2+dh[0])*y[1])))
        d=integrate(rhs,np.log(.02),np.array([.02,.02]),tol=4e-12)

        # A GR tracer may have the same measured acceleration if its velocity
        # ratio evolves. Hold it at unity at one anchor and solve the exact
        # first-order degeneracy in this shared fiducial expansion.
        anchor=-np.log1p(.70)
        def bias_rhs(x, b):
            d_gr,v_gr=gr(x)
            om,_=background(np.exp(x),m,0)
            return (1.5*om*d_gr/v_gr)*(at(x)[0]-b)
        late=integrate(bias_rhs,anchor,np.ones(1),tol=5e-12)
        early=integrate(bias_rhs,anchor,np.ones(1),final=-np.log(3.05),tol=5e-12)
        def bias(x):
            return float((late if x>=anchor else early)(x)[0])

        for z in REDSHIFTS:
            x=-np.log1p(z)
            mu,sigma,slip=at(x)
            predicted=response_from_growth(x,d,lambda t:[float(a[0]) for a in background(np.exp(t),m,0)])
            null=response_from_growth(x,gr,lambda t:[float(a[0]) for a in background(np.exp(t),m,0)])
            ratio=sigma/mu
            np.testing.assert_allclose(ratio,(1+slip)/2,atol=5e-15,rtol=0)
            np.testing.assert_allclose(predicted,mu,atol=2e-7,rtol=0)
            np.testing.assert_allclose(null,1,atol=2e-7,rtol=0)
            lmu=np.log(mu)
            lower=abs(lmu)/2
            d_gr,v_gr=gr(x)
            omega,_=background(np.exp(x),m,0)
            slope_coefficient=float(2*v_gr/(3*omega[0]*d_gr))
            step=1e-4
            slope=(bias(x+step)-bias(x-step))/(2*step)
            np.testing.assert_allclose(bias(x)+slope_coefficient*slope,mu,atol=2e-7,rtol=0)

            assert max(abs(np.log(sigma)),abs(np.log(ratio)))>=lower
            rows.append(dict(z=z,k_hmpc=j,mu=mu,sigma=sigma,potential_ratio=ratio,
                        reconstructed_mu=predicted,gr_null_from_growth=null,
                        gr_tracer_velocity_ratio_mimicking_force=bias(x),
                        gr_tracer_slope_if_ratio_unity_here=float((mu-1)/slope_coefficient),
                        gr_slope_multiplier=slope_coefficient,
                        force_mimicked_by_gr_tracer=bias(x)+slope_coefficient*slope,
                        unavoidable_max_abs_log_deviation=float(lower),
                        three_sigma_log_contrast_error_max=float(abs(lmu)/3)))
    data=dict(scope="Linear subhorizon theoretical values at fixed Omega_m0. Geometry, density normalization and matter Euler motion are assumed. No survey projection or observational precision is inferred.",
              prior_amplitude=a0,tracer_ratio_unity_anchor_z=.70,omega_m0=float(m[0]),source_sha256=hash_file(archive),
              independent_covariance_check=check_profile_identity(),nodes=rows)
    as_json(destination,data)
    best=max(rows,key=lambda d:d["unavoidable_max_abs_log_deviation"])
    high=[a for a in rows if a["z"]==2. and a["k_hmpc"]==.1][0]
    print("POTENTIAL_CLOSURE",best,high,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("destination",type=Path)
    a=p.parse_args();run(a.root,a.destination)
