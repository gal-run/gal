"""Exact limiting transfer, finite-width perturbations and nonlinear local universes."""
from math import cos, expm1, log1p, sin, sqrt
from pathlib import Path
import json

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from transient_response import B, CFG, M, background, local, paired


def twice_basis(s,k):
    if k==0:return np.array([[s*s,1/s],[2*s,-1/s**2]])
    x=k*s
    return np.array([[cos(x)-sin(x)/x,sin(x)+cos(x)/x],
                     [k*(-sin(x)-cos(x)/x+sin(x)/x**2),
                      k*(cos(x)-sin(x)/x-cos(x)/x**2)]])


def transfer(s,si,k):
    return twice_basis(s,k) @ np.linalg.solve(twice_basis(si,k),[1.,0.])


def limiting_check(si,k):
    exact=transfer(1,si,k)
    def ode(s,y):return [y[1],(2/s**2-k**2)*y[0]]
    sol=solve_ivp(ode,(si,1),[1.,0.],rtol=3e-12,atol=2e-13,method="DOP853")
    assert sol.success and max(abs(sol.y[:,-1]-exact))<2e-9
    return exact


def layer_row(d,kap):
    zi=CFG["layers"]["xi_start"]*d;si=1+zi/d
    k=kap/d if kap else 1.
    # Unit response in reduced Planck units per redshift-width. Actual perturbations scale linearly.
    seed=np.array([0.,0.,d,0.])
    z,s,checks=paired(zi,d,k,seed,rtol=8e-11)
    assert checks["max_error"]<2e-5,(d,kap,checks)
    end=s[-1]
    exact=limiting_check(si,kap)
    dq_limit=sqrt(B)*(2*exact[1]-exact[0])/3
    dq=local(end,background(0,d))["q_perturbation"]
    return dict(width=d,kappa=kap,k_H0=k,field_transfer=end[2]/d,
                field_limiting=exact[0],scaled_final_derivative=-end[3],derivative_limiting=exact[1],
                dq_per_initial_field_over_d=dq,dq_limiting=dq_limit,
                field_seed_at_linear_sign_flip_Mpl=-.1*d/dq,gauge_error=checks["max_error"],
                density=local(end,background(0,d))["scalar_density"],
                pressure=local(end,background(0,d))["scalar_pressure"])


def patch(d,seed_over_d):
    """Nonlinear curved FLRW patch evolved to the same dust proper age as the reference."""
    zi=CFG["layers"]["xi_start"]*d;ai=1/(1+zi);bi=background(zi,d)
    def pz(z):
        return -background(z,d).f/((1+z)*background(z,d).H)
    def V(z):return 3*(1-M+B*d*z/(d+z))-background(z,d).f**2/2
    eps=seed_over_d*d
    def offset(z):return quad(pz,zi,z,epsabs=5e-16,epsrel=2e-12)[0]-eps
    if eps==0: zfield=zi
    else:
        hi=zi+3*d
        while offset(hi)<0:hi=2*hi+d
        zfield=brentq(offset,-.6*d,hi,xtol=2e-16)
    curv=ai**2*(V(zfield)-V(zi))/3
    t=quad(lambda z:1/((1+z)*background(z,d).H),0,zi,epsabs=1e-14)[0]
    def current(a,zf,p):
        rho=bi.rho*(ai/a)**3
        H=sqrt((rho+p*p/2+V(zf))/3-curv/a**2)
        return rho,H
    def rhs(t,y):
        a,zf,p=y
        rho,H=current(a,zf,p)
        return [a*H,p/pz(zf),-3*H*p-background(zf,d).grad]
    sol=solve_ivp(rhs,(0.,t),[ai,zfield,bi.f],rtol=7e-13,atol=1e-15,method="DOP853",
                  max_step=t/45)
    if not sol.success:raise RuntimeError(sol.message)
    a,zf,p=sol.y[:,-1];rho,H=current(a,zf,p)
    return dict(q=(rho+2*p*p-2*V(zf))/(6*H*H),H=H,a=a,field_z=zf,curvature=curv)


def patch_test(d):
    base=patch(d,0.)
    assert abs(base["q"]-.1)<5e-9 and abs(base["H"]-1)<5e-11
    step=2e-6
    slope=(patch(d,step)["q"]-patch(d,-step)["q"])/(2*step)
    root=brentq(lambda e:patch(d,e)["q"],0,.1,xtol=5e-13)
    actual=patch(d,root)
    return dict(width=d,initial_field_over_d_at_sign_flip=root,initial_field_Mpl=root*d,
                derivative_at_zero=slope,unperturbed=base,at_sign_flip=actual,
                plus_seed=patch(d,1.1*root)["q"],minus_seed=patch(d,-root)["q"])


if __name__=="__main__":
    rows=[layer_row(d,k) for d in CFG["layers"]["widths"] for k in CFG["layers"]["kappa"]]
    patches=[patch_test(d) for d in (.003,.001,.0003,.0001)]
    for r in patches:
        y=next(x for x in rows if x["width"]==r["width"] and x["kappa"]==0)
        # k=H0 on a finite layer converges to k=0, with gradient response O((k*duration)^2).
        assert abs(r["derivative_at_zero"]-y["dq_per_initial_field_over_d"])/abs(r["derivative_at_zero"])<30*r["width"]**2+2e-7
    for k in CFG["layers"]["kappa"]:
        sub=[r for r in rows if r["kappa"]==k]
        errs=[abs(r["field_transfer"]-r["field_limiting"])/max(abs(r["field_limiting"]),1) for r in sub]
        assert errs[-1]<.012 and errs[-1]<errs[0]/20,(k,errs)
    print(json.dumps(dict(rows=rows,nonlinear_patches=patches,
        interpretation="Finite volume patch with independent scalar displacement, same initial matter density and expansion, correlated spatial curvature, and same elapsed proper time."),indent=2))
