"""Compare the complete three-dimensional static-patch resolvent with its cylindrical projection."""
import argparse
import json
import math
from pathlib import Path

import sympy as S
import numpy as np
from scipy.integrate import quad

x,y,z,b,t=S.symbols("x y z b t",real=True)
xyz=(x,y,z)
u=S.symbols("u",nonnegative=True)


def D3(poly):
    euler=sum(q*S.diff(poly,q) for q in xyz)
    return S.expand(-sum(S.diff(poly,q,2) for q in xyz)+sum(q*S.diff(euler,q) for q in xyz)+3*euler)


def D2(poly):
    return S.expand(-4*u*(1-u)*S.diff(poly,u,2)-(4-10*u)*S.diff(poly,u))


def solve_poly(source,mass,variables,operator,degree):
    residual=S.Poly(source,*variables);solution=0
    # The principal part lowers degree by two. Eliminate highest degree first.
    while not residual.is_zero:
        highest=residual.total_degree()
        homogeneous=sum(a*math.prod(q**i for q,i in zip(variables,powers))
                        for powers,a in residual.terms() if sum(powers)==highest)
        ell=degree*highest
        term=homogeneous/(mass+ell*(ell+3))
        solution+=term
        residual=S.Poly(residual.as_expr()-mass*term-operator(term),*variables)
    return S.expand(solution)


def project(poly):
    out=0
    for (i,j,k),a in S.Poly(poly,*xyz).terms():
        if any(n%2 for n in (i,j,k)):
            continue
        angular=S.factorial2(i-1)*S.factorial2(j-1)/S.factorial2(i+j)
        out+=a*angular*u**((i+j)//2)*(1-u)**(k//2)/(k+1)
    return S.expand(out)


def aperture(poly,R):
    f=S.lambdify(u,poly,"numpy")
    return quad(lambda v:np.sqrt(1-v)*f(v),0,R*R,epsabs=2e-13)[0]


def run():
    rad=x*x+y*y+z*z
    sources=[(1-rad)**2*(1+x*y+x*x/3-z*x/5),
             2+(x-y+z)**4/23+z**2*x*y,
             (1-x*x-y*y)**3*(1+z/4+x*y/2),x*x+y*y]
    rows=[]
    for n,source in enumerate(sources):
        pr=project(source)
        assert S.expand(project(D3(source))-D2(pr))==0
        for s in [S.Rational(1,8),S.Integer(3),S.Integer(19)]:
            full=solve_poly(source,s,xyz,D3,1)
            lower=solve_poly(pr,s,(u,),D2,2)
            assert S.expand(project(full)-lower)==0
            for radius in (.22,.62,.91):
                pair=aperture(pr-s*lower,radius)
                rows.append(dict(source=n,s_over_K=float(s),radius=radius,
                                 detector_minus_resolvent=pair))
    assert all(q["detector_minus_resolvent"]>0 for q in rows if q["source"] in (0,2))
    assert all(q["detector_minus_resolvent"]<0 for q in rows if q["source"]==3)
    # Distinct centered windows on a genuinely non-diagonal reversible Markov chain.
    from scipy.linalg import expm
    rates=np.array([.7,1.3,.3,2.1]);diag=np.r_[rates,0]+np.r_[0,rates]
    D=np.diag(diag)-np.diag(rates,1)-np.diag(rates,-1)
    src=np.array([5.,3.4,2,1.2,.1]);det=np.array([1.,1.,.8,.1,0.])
    checks=[]
    for duration in (.025,.4,3.):
        for loss in (0.,.3):
            P=expm(-duration*(D+loss*np.eye(5)))
            lhs=det@(np.eye(5)-P)@src
            rhs=.5*np.sum(P*(det[:,None]-det)*(src[:,None]-src))+np.sum((1-P.sum(axis=1))*det*src)
            assert abs(lhs-rhs)<3e-14 and lhs>0
            checks.append(dict(time=duration,killing=loss,left=lhs,pairwise=rhs))
    # Pointwise curvature geometry in the conformal static 3-metric and its lapse.
    K,R,Phi,Psi,dph,dps,ddph,ddps=S.symbols("K R Phi Psi dph dps ddph ddps",nonzero=True)
    A=1-K*R**2
    lap=lambda first,second:A*second+(2/R-3*K*R)*first
    drift=lambda first:-K*R*first
    adm=24*K*Psi+2*lap(2*dps-dph,2*ddps-ddph)+2*drift(dps-2*dph)
    div=24*K*Psi+2*(lap(2*dps-dph,2*ddps-ddph)+drift(2*dps-dph))-2*drift(dps+dph)
    assert S.expand(adm-div)==0
    return dict(field_solves=rows,exact_projection_identities=12,ordered_and_killed=checks,
                increasing_source_counterexample=next(q for q in rows if q["source"]==3),
                curvature_budget="deltaR = -2 D (2 Psi - Phi) + 24 K Psi + 2 K r dot grad(Phi + Psi).",
                scope="Unit-curvature de Sitter static patch with regular horizon. Exact rational polynomial fields include nonaxisymmetric sources. The observation uses the conditional mean over angle and each full chord.")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path)
    a=p.parse_args();a.out.write_text(json.dumps(run(),indent=2)+"\n")
