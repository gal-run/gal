"""Independent cold checks of the field equations, light rays and reported boundaries."""
from pathlib import Path
import gzip
import json
import math

import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def symbolic():
    a,h,acc,hd,k,g,J,D,R,b,u=sp.symbols("a H Acc Hdot k gamma J D R b u",nonzero=True,real=True)
    rhs=g/(a*a*u*u)+J/(6*a**4)+D/a**3+R/a**4+b-k/a**2
    pres=g/(a*a*u*u)-J/(6*a**4)-R/a**4+3*b-k/a**2
    expected=D/2+2*b*a**3+g*a/u**2-k*a
    from_pressure=sp.factor(a**3*(rhs+pres)/2-expected)
    deriv=sp.diff(rhs,a)*a*h+sp.diff(rhs,u)*(-1/a)+sp.diff(rhs,J)*(-12*g*a/u**3)
    from_friedmann=sp.factor(a**3*(2*rhs+deriv/(2*h))-expected)
    assert from_pressure==from_friedmann==0
    x,r=sp.symbols("x r",positive=True)
    trig={}
    for sign,S in ((1,sp.sin),(-1,sp.sinh)):
        W=sp.diff(S(r*x),x)*S(x)-S(r*x)*sp.diff(S(x),x)
        res=sp.simplify(sp.diff(W,x)-sign*(1-r**2)*S(r*x)*S(x))
        assert res==0
        trig[str(sign)]=str(res)
    return dict(trace_residual=str(from_pressure),differentiated_constraint_residual=str(from_friedmann),wronskian_derivative_residuals=trig)


def integrated():
    g,D,R,b,u,J=1.68,.32,.018,-.65,1.2,.25
    points=np.linspace(0.,.43,51)
    checks=[]
    for k in [-.24,0.,.24]:
        def rate(a,j,chi):
            return np.sqrt(g/(a*(u+chi))**2+j/(6*a**4)+D/a**3+R/a**4+b-k/a**2)
        def constrained(chi,z):
            a,j=z
            return [-a*a*rate(a,j,chi),12*g*a*a/(u+chi)**3]
        first=solve_ivp(constrained,(0,points[-1]),[1.,J],t_eval=points,method='DOP853',rtol=1e-12,atol=1e-14)
        def radial(sign):
            def ode(chi,z):
                a,v=z
                return [v,D/2+2*b*a**3+g*a/(u+chi)**2-sign*k*a]
            s=solve_ivp(ode,(0,points[-1]),[1.,-rate(1.,J,0.)],t_eval=points,method='Radau',rtol=2e-12,atol=2e-14)
            assert s.success
            return s.y[0]
        assert first.success
        good=max(abs(first.y[0]-radial(1.)))
        wrong=max(abs(first.y[0]-radial(-1.)))
        transverse=points if k==0 else (np.sin if k>0 else np.sinh)(np.sqrt(abs(k))*points)/np.sqrt(abs(k))
        mapping_gap=max(abs(transverse-points))
        assert good<3e-11 and (k==0 or (wrong>.01 and mapping_gap>.001))
        checks.append(dict(k=k,scale_factor_disagreement=float(good),wrong_curvature_sign_error=float(wrong),omitted_transverse_mapping_error=float(mapping_gap)))
    return checks


def catalogue_z():
    with gzip.open(ROOT/"inputs/optical-catalog/lcparam_full_long.txt.gz","rt") as f:
        return [r.split()[1] for r in f if r.strip() and not r.lstrip().startswith("#")]


def independent_caps(abs_b,width,angle,sign,z,lob=(.25,.5),hib=(.82,.96),maxz=1.70):
    # Work in metres. Solve the pair intersection first, using its complementary
    # distance 1-x rather than the production expression for the normalized slope.
    # Endpoints use literal sine or hyperbolic sine, with the flat case handled exactly.
    D=mp.mpf("3.085677581491367e16");hc=mp.mpf("1.973269804e-7")
    zlo=[mp.mpf(t) for t in z if lob[0]<=float(t)<=lob[1]]
    zhi=[mp.mpf(t) for t in z if hib[0]<=float(t)<=hib[1]]
    al=1/(1+max(zlo));ah=1/(1+max(zhi));ae=1/(1+mp.mpf(str(maxz)))
    eta=hc**2*(10/(mp.sqrt(3)*ae*width**2)+(angle/D)**2)/(2*abs_b)
    lam=eta/ae**2;floor=al**2-(ah**3+eta*ah)/al-eta
    if floor<=0:return None
    err=(eta+lam)/(2*floor**mp.mpf("1.5"))
    if (min(zhi)-max(zlo))/mp.sqrt(1+lam)<=err:return None
    w=width/D
    total=mp.mpf(0)
    for h in zhi:
        for l in zlo:
            r=l/h;slope=(h-l)/mp.sqrt(1+lam)
            shared=(1-r)/slope
            x=min(mp.mpf(1),r+2*w+err*shared)
            distance=mp.sin(x*angle)/mp.sin(angle) if sign=="closed" and angle!=0 else x
            total+=mp.log(distance/r)
    guard=(mp.sinh(angle)/mp.sinh(angle/(1+w)) if sign=="open" and angle!=0 else 1+w)
    return 5*total/(mp.log(10)*len(zlo)*len(zhi)),5*mp.log10(guard)


def reference():
    res=json.loads((ROOT/'results/curved-optics.json').read_text());z=catalogue_z()
    checks=[];lo=res['lower_supports_99_mag']
    with mp.workdps(48):
        M=lambda x:mp.mpf(str(x))
        for row in res['designs']:
            W=M(row['width_m']);B=M(res['external_abs_b_eV2'])
            for sign,record in row['signs'].items():
                p=independent_caps(B,W,M(.1),sign,z)
                err=max(abs(float(v)-c) for v,c in zip(p,record['at_delta_point_one']['caps_mag']))
                assert err<1e-12
                t=M(record['sufficient_abs_b_at_delta_point_one_eV2'])
                around=[]
                for f in ['0.9999999','1.0000001']:
                    pt=independent_caps(t*M(f),W,M(.1),sign,z)
                    around.append(min(M(a)-v for a,v in zip(lo,pt)))
                assert around[0]<0<around[1]
                cov=record['continuous_coverage']
                u=M(cov['delta_supremum'])
                if cov['entire_registered_domain']:
                    pt=independent_caps(B,W,mp.pi/2,sign,z);assert min(M(a)-v for a,v in zip(lo,pt))>0
                else:
                    # An independent high-precision evaluation at the published root.
                    pt=independent_caps(B,W,u,sign,z)
                    assert abs(min(M(a)-v for a,v in zip(lo,pt)))<2e-13
                checks.append(dict(sign=sign,width_m=float(W),max_projection_error_mag=err,
                                   lower_b_bracket_margin=float(around[0]),upper_b_bracket_margin=float(around[1])))
    return checks


def run():
    result=dict(symbolic=symbolic(),independent_ode=integrated(),multiprecision=reference(),digits=48)
    (ROOT/'results/curved-checks.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    run()
