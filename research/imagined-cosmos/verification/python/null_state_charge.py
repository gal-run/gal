"""Test the vacuum stationarity of a fixed-charge P(X)=X^2 scalar on a past cone."""

import json
from pathlib import Path
import sys

import mpmath as mp
import numpy as np
from scipy.integrate import quad, solve_ivp

from matter_boundary_audit import f, radial
from null_state_geometry import interval


def solution(K, L, T):
    def rhs(t,y):
        a,v,z,dz=y
        return v,2*L*a**3-K*a,dz,(6*L*a*a-K)*z+2*a**3
    sol=solve_ivp(rhs,(0,T),(0,1,0,0),method="DOP853",rtol=1e-13,atol=2e-15,
                  max_step=T/32,dense_output=True)
    assert sol.success and min(sol.y[1])>0
    return sol.sol


def stationarity(K, L, T):
    eta,wt=interval(90,0,T)
    r=T-eta
    S,C,V,_=radial(r,K)
    b=K*f(K,2*eta-T)/2
    def primitive(value):
        a,v,_,_=solution(K,value,T)(eta)
        # The shift-current selects phi'=sqrt(2), so its Lagrangian
        # contributes one unit to a^4 P. Evaluate each term of the action.
        add=2*value*a**3-K*a
        EH=3*(a*add+K*a*a)*V
        vacuum=-3*value*a**4*V
        scalar=V
        face=a*a*(2*S*C+S*S*b)-3*a*v*S*S
        return float(wt@(EH+vacuum+scalar+face))
    a,v,z,_=solution(K,L,T)(eta)
    stable=float(wt@(2*a*z*(2*K*V+S*S*b)))
    explicit=float(wt@(-3*V*a**4))
    response=float(wt@((-6*S*S*v+4*a*S*C+2*a*S*S*b)*z))
    delta=.001
    first=(primitive(L+delta)-primitive(L-delta))/(2*delta)
    second=(primitive(L+delta/2)-primitive(L-delta/2))/delta
    diff=(4*second-first)/3
    assert max(abs(stable-response-explicit),abs(stable-diff))<4e-10
    # A different construction differentiates eta=integral da/sqrt(D) at fixed eta.
    inverse_errors=[]
    for j in (21,55,83):
        at=a[j]
        def D(x):
            return 1-K*x*x+L*x**4
        inv=np.sqrt(D(at))*quad(lambda x:x**4/D(x)**1.5,0,at,epsabs=1e-15)[0]/2
        inverse_errors.append(abs(inv-z[j])/z[j])
    assert max(inverse_errors)<2e-9
    assert np.sign(stable)==np.sign(K) and (K==0 or abs(stable)>1e-9)
    return dict(K=K,L=L,T=T,minimum_expansion_velocity=float(np.min(v)),
                stationarity=stable,explicit_vacuum=explicit,boundary_response=response,
                full_action_finite_difference=diff,max_tangent_inverse_relative_error=max(inverse_errors))


def high_spatial(x,k):
    if not k:
        return x,mp.mpf(1),x,x**3/3
    d=mp.sqrt(abs(k))
    if k>0:
        S,C,chart=mp.sin(d*x)/d,mp.cos(d*x),2*mp.tan(d*x/2)/d
    else:
        S,C,chart=mp.sinh(d*x)/d,mp.cosh(d*x),2*mp.tanh(d*x/2)/d
    return S,C,chart,(x-S*C)/(2*k)


def positive_kernel():
    errors=[]
    smallest=mp.inf
    count=0
    for T in map(mp.mpf,(".65","1","1.4")):
        for shape in [-16,-2,mp.mpf("-.04"),mp.mpf("-1e-12"),
                      mp.mpf("1e-12"),mp.mpf(".04"),2,(mp.mpf(".96")*mp.pi)**2]:
            k=shape/T**2
            for j in range(101):
                eta=T*j/101
                r=T-eta
                S,C,chart,V=high_spatial(r,k)
                q=eta-r
                fq=high_spatial(q,k)[2]
                kernel=2*V+S*S*fq/2
                lower=(r-S)/k
                positive_gap=S*S*(fq+chart)/2
                errors.append(abs(kernel-lower-positive_gap)/kernel)
                assert lower>0 and positive_gap>=0 and kernel>0
                if j in (0,61,100):
                    vol_integral=mp.quad(lambda x:(r-x)*high_spatial(x,k)[0],[0,r])
                    errors.append(abs(lower-vol_integral)/lower)
                smallest=min(smallest,kernel/r**3)
                count+=1
    assert max(errors)<mp.mpf("1e-30")
    return dict(points=count,dimensionless_KT2_bounds=[-16,float((.96*mp.pi)**2)],
                maximum_relative_identity_error=float(max(errors)),
                minimum_W_over_Kr3_in_grid=float(smallest))


def scale_series(k,L,order):
    c=[mp.mpf(0)]*(order+1)
    c[1]=1
    for n in range(order-1):
        cubic=sum(c[i]*c[j]*c[n-i-j] for i in range(n+1) for j in range(n-i+1))
        c[n+2]=(2*L*cubic-k*c[n])/((n+1)*(n+2))
    dc=[i*c[i] for i in range(1,len(c))]
    ddc=[i*dc[i] for i in range(1,len(dc))]
    return [list(reversed(a)) for a in (c,dc,ddc)]


def mixed_response():
    # At nonzero K and L the Taylor coefficients solve the scalar background.
    # Use direct metric second derivatives in the action and change both inputs.
    nodes,weights=mp.gauss_quadrature(35,"legendre")
    def raw(k,L,order):
        ca,cv,cc=scale_series(k,L,order)
        raw_total=mp.mpf(0)
        printed_total=mp.mpf(0)
        for x,w in zip(nodes,weights):
            t=(x+1)/2
            r=1-t
            a,v,dd=(mp.polyval(p,t) for p in (ca,cv,cc))
            S,C,_,V=high_spatial(r,k)
            fq=high_spatial(2*t-1,k)[2]
            raw=V*(3*a*dd+3*k*a*a-3*L*a**4+1)
            raw+=a*a*(2*S*C+S*S*k*fq/2)-3*a*v*S*S
            printed=k*a*a*(2*r**3/3+t*r*r)
            raw_total+=w*raw/2
            printed_total+=w*printed/2
        return raw_total,printed_total
    series=[]
    for h in map(mp.mpf,(".02",".002",".0002")):
        def cross(order):
            vals=[(sk*sl,raw(sk*h,sl*h,order)) for sk in (-1,1) for sl in (-1,1)]
            return [sum(sign*v[i] for sign,v in vals)/(4*h*h) for i in range(2)]
        c=cross(36)
        check=cross(52)
        assert max(abs(x-y) for x,y in zip(c,check))<mp.mpf("1e-17")
        series.append(check)
    extrap=[(100*series[-1][i]-series[-2][i])/99 for i in range(2)]
    targets=[mp.mpf(1)/3150,mp.mpf(1)/1400]
    assert max(abs(x-y) for x,y in zip(targets,extrap))<mp.mpf("1e-15")
    return dict(primitive_and_published_steps=[[float(i) for i in v] for v in series],
           extrapolation=[mp.nstr(x,21) for x in extrap],exact=["1/3150","1/1400"],
           published_minus_bare="1/2520")


def main(dest):
    mp.mp.dps=52
    grid=[stationarity(k,L,T) for T in (.75,1.) for k in (-.8,-.05,0.,.05,.9)
          for L in (-.07,0.,.16)]
    dest.write_text(json.dumps(dict(microscopic_action="P(X)=X^2; kappa=1, phi'=sqrt(2), fixed comoving charge, L=Lambda/3",
        exact_kernel_grid=positive_kernel(),expanding_histories=grid,mixed_response=mixed_response(),
        scope="Homogeneous pressure-action matter with independently fixed early state, regular endpoints and no extra boundary phase. The actual baryon action of the Shaw-Barrow proposal lies outside the scalar example."),
        indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
