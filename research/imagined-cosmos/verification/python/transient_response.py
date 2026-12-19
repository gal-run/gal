"""Linear dust and canonical-field response in two gauges, with c=M_Pl=H0=1."""
from dataclasses import dataclass
from math import exp, expm1, log1p, sqrt
from pathlib import Path
import json

import numpy as np
from scipy.integrate import solve_ivp

BASE=Path(__file__).resolve().parents[1]
CFG=json.loads((BASE/"inputs/transient-response.json").read_text())
M=CFG["background"]["omega_m"]
B=CFG["background"]["B"]


@dataclass
class Background:
    a: float
    H: float
    rho: float
    f: float
    f_t: float
    grad: float
    mass2: float
    q: float


def background(z,d):
    """Exact cosmic time derivatives from the analytic field velocity and Friedmann law."""
    A=1+z
    rho=3*M*A**3
    if d==0:
        h2=rho/3+1-M
        return Background(1/A,sqrt(h2),rho,0.,0.,0.,0.,rho/(2*h2)-1)
    C=d+z
    h2=rho/3+1-M+B*d*z/C
    H=sqrt(h2)
    f=-sqrt(B*A)*d/C
    hN=-(rho+f*f)/(2*h2)
    L=A/C-.5
    f_t=H*f*L
    grad=-H*f*(3+L)
    mass2=-h2*((hN+L)*(3+L)+(A/C)*(A/C-1))
    return Background(1/A,H,rho,f,f_t,grad,mass2,-1-hN)


def newton_background(z,d):
    """Independent redshift derivatives from V(z) and phi_z, without differentiating f(t)."""
    A=1+z;C=d+z
    rho=3*M*A**3
    if d==0:return background(z,d)
    r=1-M+B*d*z/C
    rp=B*(d/C)**2
    rpp=-2*rp/C
    rppp=6*rp/C**2
    h2=rho/3+r;H=sqrt(h2)
    hz2=rho/A+rp
    phi_z=sqrt(rp/(A*h2))
    phi_zz_phi_z=(rpp/rp-1/A-hz2/h2)/2
    vz=(5*rp-A*rpp)/2
    vzz=(4*rpp-A*rppp)/2
    grad=vz/phi_z
    mass=(vzz-vz*phi_zz_phi_z)/phi_z**2
    f=-A*H*phi_z
    return Background(1/A,H,rho,f,-3*H*f-grad,grad,mass,A*hz2/(2*h2)-1)


def to_newton(state,b,k):
    D,P,X,Y=state
    K2=(k/b.a)**2
    T=(1.5*b.f*X-P)/K2
    Phi=-(b.rho*D+b.f*Y+(b.grad+3*b.H*b.f)*X)/(2*K2)
    return np.array([D-3*b.H*T,T,Phi,X+b.f*T,Y+b.f_t*T+b.f*Phi])


def from_newton(state,b,k):
    delta,T,Phi,S,V=state
    X=S-b.f*T
    D=delta+3*b.H*T
    P=-(k/b.a)**2*T+1.5*b.f*X
    Y=V-b.f_t*T-b.f*Phi
    return np.array([D,P,X,Y])


def growing_seed(z,d,k):
    b=background(z,d)
    D=b.a
    # The exact regular forced matter-era large-scale particular solution is
    # X=(f/H)*D/17. For finite subhorizon k use the corresponding leading
    # forced estimate, and check sensitivity by doubling the starting redshift.
    K2=(k/b.a/b.H)**2
    X=b.f/b.H*D/(17+K2)
    Y=b.H*X*(3-K2/(17+K2))
    return np.array([D,b.H*D,X,Y])


def sample_grid(zi,d):
    if d==0: zs=np.geomspace(1e-6,zi,100)
    else: zs=np.geomspace(min(d/100,1e-5),zi,115)
    return np.unique(np.r_[0.,zs,zi, min(zi,.067), min(zi,10*d)])[::-1]


def sync_solution(zi,d,k,seed,redshifts,rtol=2e-10):
    def rhs(n,y):
        z=expm1(-n);b=background(z,d)
        D,P,X,Y=y
        return [P/b.H, -2*P+(.5*b.rho*D+2*b.f*Y-b.grad*X)/b.H,
                Y/b.H, -3*Y-(((k/b.a)**2+b.mass2)*X-b.f*P)/b.H]
    start=-log1p(zi);N=-np.log1p(redshifts);N[0]=start;N[-1]=0.
    sol=solve_ivp(rhs,(start,0.),seed,method="DOP853",rtol=rtol,atol=rtol*1e-6,
                  t_eval=N,max_step=.14)
    if not sol.success:raise RuntimeError(sol.message)
    return sol.y.T


def newton_solution(zi,d,k,seed,redshifts,rtol=1e-10):
    def rhs(z,y):
        b=newton_background(z,d)
        delta,T,Phi,S,V=y
        K2=(k/b.a)**2
        pd=-b.H*Phi+.5*(b.rho*T+b.f*S)
        return np.array([-K2*T+3*pd,Phi,pd,V,
            -3*b.H*V-(K2+b.mass2)*S+4*b.f*pd-2*b.grad*Phi])/(-(1+z)*b.H)
    first=to_newton(seed,newton_background(zi,d),k)
    sol=solve_ivp(rhs,(zi,0.),first,t_eval=redshifts,rtol=rtol,atol=rtol*1e-6,method="DOP853")
    if not sol.success:raise RuntimeError(sol.message)
    return sol.y.T


def local(state,b):
    D,P,X,Y=state
    delta_rho=b.f*Y+b.grad*X
    delta_p=b.f*Y-b.grad*X
    dq=(b.rho*D+delta_rho+3*delta_p)/(6*b.H**2)+2*b.q*P/(3*b.H)
    return dict(dust=D,dust_N=P/b.H,field=X,field_t=Y,
                scalar_density=delta_rho/(3*b.H**2),scalar_pressure=delta_p/(3*b.H**2),
                q_perturbation=dq)


def paired(zi,d,k,seed,rtol=2e-10):
    z=sample_grid(zi,d)
    s=sync_solution(zi,d,k,seed,z,rtol)
    n=newton_solution(zi,d,k,seed,z,rtol/2)
    y=[];cres=[];cterm=[];q=[]
    for i,zii in enumerate(z):
        b=newton_background(zii,d)
        state=from_newton(n[i],b,k)
        y.append(state);q.append(local(s[i],b)["q_perturbation"])
        D,P,X,Y=state; phi=n[i,2]
        # Preserve the comoving Poisson equation independently of time stepping.
        terms=np.array([2*(k/b.a)**2*phi,b.rho*D,b.f*Y,(b.grad+3*b.H*b.f)*X])
        cres.append(abs(sum(terms)));cterm.append(sum(abs(terms)))
    y=np.asarray(y)
    natural=np.maximum(np.max(abs(s),axis=0),np.max(abs(y),axis=0))
    # Absolute scale is explicit when a component is physically zero.
    err=np.max(abs(s-y),axis=0)/np.maximum(natural,1e-7)
    constraint=max(cres)/max(max(cterm),1e-12)
    return z,s,dict(component_errors=err.tolist(),constraint=constraint,
                    max_error=max(max(err),constraint),q_max=max(abs(np.array(q))))


def long_mode(d,k,zinit):
    seed=growing_seed(zinit,d,k)
    z,states,checks=paired(zinit,d,k,seed)
    assert checks["max_error"]<2e-5,(d,k,zinit,checks)
    p=CFG["planck"]
    km=k*CFG["background"]["H0_km_s_Mpc"]/CFG["c_km_s"]
    R=sqrt(exp(p["ln_1e10_As"])*1e-10*(km/p["k_pivot_Mpc"])**(p["n_s"]-1))
    # In the assumed dust-era matter transfer T(k)=1, D/a=2 k^2 R/(5 Omega_m).
    norm=2*k*k*R/(5*M)
    row=local(states[-1]*norm,background(0,d))
    return dict(width=d,k_H0=k,z_initial=zinit,curvature_rms_per_logk=R,
                today=row,max_abs_dq_per_logk=norm*checks["q_max"],gauge_tests=checks)


if __name__=="__main__":
    widths=(0.,*CFG["background"]["widths"])
    rows=[long_mode(d,k,zi) for d in widths for k in CFG["long_modes"] for zi in CFG["growth"]["initial_z"]]
    print(json.dumps(dict(rows=rows,initial_condition="Growing dust, driven scalar, common curvature amplitude; unit large-scale matter transfer."),indent=2))
