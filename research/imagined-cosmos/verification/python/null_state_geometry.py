"""Independent finite-curvature and regulated-flux checks on exact FLRW cones."""

import json
from math import sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre

from matter_boundary_audit import f, inverse, radial


def interval(n, low, high):
    x, w = roots_legendre(n)
    return (high+low+(high-low)*x)/2, w*(high-low)/2


def background(s, m, L, k, end=1.01):
    # a'^2 = s^2 + 4ma + L a^4 - Ka^2. The second order equation is regular at a=0.
    def rhs(eta, y):
        a, ad = y
        return ad, 2*m+2*L*a**3-k*a
    sol = solve_ivp(rhs, (0,end), (0,s), method="DOP853", rtol=2e-13,
                    atol=2e-15, dense_output=True, max_step=end/24)
    assert sol.success
    def evaluate(eta):
        x = np.asarray(eta)
        a, ad = sol.sol(x.ravel()).reshape((2,*x.shape))
        return a, ad, 2*m+2*L*a**3-k*a
    return evaluate


def metric(t, r, k, evolve):
    p, q = t+r, t-r
    gp, gq = 1/(1+k*p*p/4), 1/(1+k*q*q/4)
    gpp, gqq = -k*p*gp**2/2, -k*q*gq**2/2
    E = (inverse(k,p)+inverse(k,q))/2
    a, ad, add = evolve(E)
    H = ad/a
    Hp = add/a-H**2
    sp = H*gp/2-k*p*gp/4
    sq = H*gq/2-k*q*gq/4
    spp = Hp*gp**2/4+H*gpp/2-k*(gp+p*gpp)/4
    sqq = Hp*gq**2/4+H*gqq/2-k*(gq+q*gqq)/4
    spq = Hp*gp*gq/4
    return a*a*gp*gq, sp+sq, sp-sq, spp+sqq+2*spq, spp+sqq-2*spq


def evaluate(k, s, m, L, n, cuts=(0,1), *, fixed_chart=False):
    upper = 1.0 if fixed_chart else f(k,1.0)
    T = inverse(k,upper)
    evolve = background(s,m,L,k,max(1.01,1.01*T))
    lo, hi = (u*upper for u in cuts)
    t, wt = interval(n,lo,hi)
    x, wx = interval(n,0,1)
    t2=t[:,None]
    R=upper-t
    r=R[:,None]*x
    C2, st, sr, stt, srr = metric(t2,r,k,evolve)
    def bulk_integral(d):
        return float(wt @ (R*(d@wx)))
    # Angular Einstein equation with an on-shell pressure reference.
    angular = C2*r*r*(stt-srr-4*sr/r+2*(st*st-sr*sr))
    volume_bulk = bulk_integral(angular)
    tilt = 2*(srr-sr/r-sr*sr)
    scalar_published = -srr-4*sr/r-3*sr*sr
    source = bulk_integral(C2*r*r*(scalar_published+tilt))
    compressed = bulk_integral(-2*C2*r*sr)
    Cb, bt, br, _, _ = metric(t, R, k, evolve)
    # -dA/dt - A D sigma on the face, A=C^2 R^2.
    face = float(wt@(Cb*(2*R-3*R*R*(bt-br))))
    def cut(t0):
        if t0 == 0 or t0 == upper:
            return 0.0, 0.0
        R0=upper-t0
        C0, st0, _, _, _=metric(t0,R0*x,k,evolve)
        area0=metric(t0,R0,k,evolve)[0]*R0*R0
        flux0=R0*float(wx@(-C0*(R0*x)**2*st0))
        return float(area0),flux0
    A0,F0=cut(lo)
    A1,F1=cut(hi)
    correction=A0-A1+F0-F1
    # A separate comoving calculation has a different integrand and endpoint
    # labels. It applies to the entire cone terminating at the same event.
    eta, we=interval(n,0,T)
    a, ad, add=evolve(eta)
    S, Sp, V, _=radial(T-eta,k)
    b=radial(2*eta-T,k)[3]
    bulk_c=(ad*ad+a*add+2*k*a*a)*V
    face_c=a*a*(2*S*Sp+S*S*b)-3*a*ad*S*S
    total_c=float(we@(bulk_c+face_c))
    total=volume_bulk+face
    scale=abs(volume_bulk)+abs(face)
    assert scale > 0
    residual=abs(total-compressed-correction)/scale
    assert residual<8e-10, (cuts,k,residual)
    if cuts==(0,1):
        assert abs(total-total_c)/scale<8e-10,(k,s,m,L,total,total_c)
    return dict(bare=total,comoving_full=total_c,volume_scalar=source,
                compressed=compressed,cap_and_area_correction=correction,
                normalized_flux_error=residual,raw_bulk=volume_bulk,raw_face=face)


def observers():
    # Independently measure the second proper-time derivative of the separation
    # using only first-order expanding Friedmann trajectories, at common a=1.
    results = []
    s,m,k=.30,.20,.015
    for L in (0,.8):
        def rhs(t,y):
            a=y[0]
            return [sqrt(s*s/a**2+4*m/a+L*a*a-k)]
        h=1e-3
        endpoint=[]
        for dt in (-h,h):
            sol=solve_ivp(rhs,(0,dt),[1.0],method="DOP853",rtol=1e-13,atol=1e-15)
            endpoint.append(sol.y[0,-1])
        numeric=(sum(endpoint)-2)/h**2
        prediction=L-s*s-2*m
        assert abs(numeric-prediction)<8e-7
        results.append(dict(input_L=L,at_a=1,ddot_a_over_a=prediction,proper_clock_difference=numeric))
    return results


def main(dest):
    models={"radiation":(1.,0.,0.),"dust":(0.,1.,0.),
            "mixed_with_vacuum":(1.,.24,.12)}
    controls=[]
    slopes=[]
    for name,args in models.items():
        for k in (-.032,0.,.032):
            for cuts in ((0,1),(.11,.82)):
                row=evaluate(k,*args,72,cuts)
                other=evaluate(k,*args,48,cuts)
                scale=abs(row["raw_bulk"])+abs(row["raw_face"])
                assert abs(other["bare"]-row["bare"])/scale<1e-9
                controls.append(dict(history=name,K=k,chart_fraction=cuts,**row))
        series=[]
        for h in (.01,.001,.0001):
            pair=[evaluate(sign*h,*args,64) for sign in (-1,1)]
            chart=[evaluate(sign*h,*args,64,fixed_chart=True) for sign in (-1,1)]
            series.append(dict(step=h,bare=(pair[1]["bare"]-pair[0]["bare"])/(2*h),
                source=(pair[1]["volume_scalar"]-pair[0]["volume_scalar"])/(2*h),
                same_chart_label=(chart[1]["compressed"]-chart[0]["compressed"])/(2*h)))
        t,wt=interval(96,0,1)
        a,ad,_=background(*args,0)(t)
        R=1-t
        direct=float(wt@(a*a*(R**3/6+t*R**2/2)))
        published=float(wt@(a*a*(2*R**3/3+t*R**2)))
        geometric=float(wt@((a*a+t*a*ad)*5*R**3/6))
        assert abs(geometric/direct-2.5)<2e-11
        for field,target in [('bare',direct),('same_chart_label',direct),('source',geometric)]:
            assert abs(series[-1][field]/target-1)<2e-7, (name,field,series[-1],target)
        slopes.append(dict(history=name,bare=direct,native_volume_definition=geometric,
                           published_leading=published,curvature_steps=series))
    dest.write_text(json.dumps(dict(controls=controls,curvature_slopes=slopes,
        freely_falling_observers=observers(),units="4 pi/kappa, unit ordinary conformal depth; clocks in the same freely chosen time unit"),
        indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
