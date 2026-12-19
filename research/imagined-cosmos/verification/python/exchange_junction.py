"""Compute the invariant mass and the normal energy current in a spherical matching problem."""
from itertools import product
from math import pi,sqrt
import json
import numpy as np
import sympy as sp

def curvature():
    v,r,theta,phi=coord=sp.symbols("v r theta phi",real=True);m=sp.Function("m")(v,r)
    f=1-2*m/r
    g=sp.Matrix([[-f,1,0,0],[1,0,0,0],[0,0,r*r,0],[0,0,0,r*r*sp.sin(theta)**2]])
    inv=g.inv()
    Q={}
    for a,i,j in product(range(4),repeat=3):
        Q[a,i,j]=sp.factor(sum(inv[a,h]*(sp.diff(g[h,j],coord[i])+sp.diff(g[h,i],coord[j])-sp.diff(g[i,j],coord[h])) for h in range(4))/2)
    def R(k,l,i,j):
        return sp.factor(sp.diff(Q[k,j,l],coord[i])-sp.diff(Q[k,i,l],coord[j])+sum(Q[k,i,n]*Q[n,j,l]-Q[k,j,n]*Q[n,i,l] for n in range(4)))
    Ric=sp.Matrix(4,4,lambda i,j:sp.simplify(sum(R(k,i,k,j) for k in range(4))))
    scalar=sp.factor((inv*Ric).trace())
    E=(inv*Ric-sp.eye(4)*scalar/2).applyfunc(sp.factor)
    expect=sp.diag(-2*sp.diff(m,r)/r**2,-2*sp.diff(m,r)/r**2,-sp.diff(m,r,2)/r,-sp.diff(m,r,2)/r)
    expect[1,0]=2*sp.diff(m,v)/r**2
    assert (E-expect).applyfunc(sp.trigsimp)==sp.zeros(4)
    # Weyl component in a tangent two-plane. Spherical symmetry fixes the electric Weyl amplitude.
    K=sp.simplify(R(2,3,2,3)/g[3,3])
    Weyl=sp.factor(K-(Ric[2,2]/g[2,2]+Ric[3,3]/g[3,3])/2+scalar/6)
    earned=sp.factor(r**3*Weyl/2)
    assert sp.simplify(earned-(m-2*r*sp.diff(m,r)/3+r*r*sp.diff(m,r,2)/6))==0
    M=sp.Function("M")(v);L=sp.symbols('Lambda')
    special={m:M+L*r**3/6}
    assert sp.simplify(earned.subs(special).doit()-M)==0
    assert sp.simplify(r*(1-inv[1,1])/2-m)==0
    # A radial unit timelike trajectory and its outward normal in the ingoing chart.
    V,U,F=sp.symbols('V U F',nonzero=True);uv=sp.Matrix([V,U]);normal=sp.Matrix([V,F*V-U])
    metric=sp.Matrix([[-F,1],[1,0]]);assert sp.simplify((uv.T*metric*normal)[0])==0
    assert sp.simplify((uv.T*metric*uv)[0]+(normal.T*metric*normal)[0])==0
    return dict(mixed_Einstein=str(E),ricci_scalar=str(scalar),sectional_angular_Riemann=str(K),weyl_mass=str(earned),
                normal_current="For m=M(v)+Lambda*r^3/6, T_ab u^a n^b = M'(v) (dv/dtau)^2 /(4 pi r^2) in G=c=1. It vanishes on a smooth junction to a comoving perfect fluid.")
def static_shell(u,v):
    a,b=sqrt(1-v),sqrt(1-u)
    s=a-b;p=(1-u/2)/b-(1-2*v)/a
    core=-v*b/a;shell=b*(s+p)
    # Direct radial integration of the lapse-weighted active density on the proper-volume slice.
    from scipy.integrate import quad
    integral=quad(lambda r:4*pi*r*r*((b/a)*sqrt(1-v*r*r))*(-2*3*v/(8*pi))/sqrt(1-v*r*r),0,1)[0]
    assert abs(integral-core)<1e-13 and abs(core+shell-u/2)<1e-13
    return dict(u=u,v=v,sigma_4piR=s,P_8piR=p,P_over_sigma=p/(2*s) if s else None,dominant=s>=0 and 2*s+1e-14>=abs(p),
                Komar_core_over_R=core,Komar_layer_over_R=shell,Komar_total_over_R=core+shell,ADM_over_R=u/2)
def run():
    examples=[static_shell(u,v) for u,v in ((.4,.1),(.5,.5),(.9,.05),(.96,0.),(.99,.05))]
    # roots of the shell dominant-energy inequality at given core compactness
    domains=[]
    from scipy.optimize import brentq
    for v in (0,.05,.1,.2,.25,.27):
        A=sqrt(1-v);S=8*A-2/A
        if S*S<20:continue
        bmin=2/(S+sqrt(S*S-20));umax=1-bmin*bmin
        def residual(u):
            row=static_shell(u,v)
            return row['P_8piR']-2*row['sigma_4piR']
        assert abs(residual(umax))<2e-13
        direct=brentq(residual,umax-1e-5,umax+1e-5)
        assert abs(direct-umax)<1e-11
        domains.append(dict(v=v,max_u=umax))
    return dict(field_equations=curvature(),shells=examples,global_maximum_u=24/25,
                largest_admissible_v=(19-sqrt(105))/32,domain=domains,
                assumptions="Static de Sitter interior, Schwarzschild exterior, timelike isotropic layer with the usual outward orientation and asymptotically flat time normalization. This compactness bound is known for this shell class. Nonstationary, rotating, anisotropic and nonlocal completions have additional dynamics.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
