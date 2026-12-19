"""Nonlinear vacuum branches and independent stress-based sound gradient.

The exact equilibrium radius is the unit of length. DOP853 evolves scaled
perturbations to avoid losing late crossings to round-off at R=1.
"""
from pathlib import Path
import math,json
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp

ROOT=Path(__file__).resolve().parents[1]
def experiment(c,amp,phase):
    k=2-c/3;freq2=-2*k-9/4
    span=12 if freq2<=0 else min(70,4*math.pi/math.sqrt(freq2))
    def rhs(s,z):
        x,v=z
        return [v,-3*v+k*x*(2+3*amp*x+(amp*x)**2)]
    def crossing(s,z):return z[0]
    sol=solve_ivp(rhs,(0,span),[phase,-.4*phase],method='DOP853',rtol=1e-12,atol=2e-38,
                  dense_output=True,max_step=min(.04,span/200),events=crossing)
    assert sol.success
    mp.mp.dps=70
    checks=[]
    for s,(xx,vv) in zip(sol.t_events[0],sol.y_events[0]):
        y=mp.mpf(str(amp))*mp.mpf(str(vv));C=mp.mpf(str(c))
        # At R=R*, H=1+y; the Friedmann constraint fixes the signed Y.
        X=C/3;vac=1-C/6;Y=(1+y)**2-vac-X
        stress=2*C*(X+2*Y)/(3*X)
        normal=8*y+4*y*y
        assert abs(stress-normal)<mp.mpf('1e-62')
        checks.append(dict(s=float(s),v=float(y),beta_cs2=float(normal),stress=float(stress)))
    tt=np.linspace(0,min(span,10),501)
    x,v=sol.sol(tt)*amp
    yy=np.array([rhs(t,(a/amp,b/amp))[1]*amp for t,a,b in zip(tt,x,v)])
    rr=1+x
    grad=-2*((yy-v)-2*v**2/rr)/rr  # -2 R² dot H in radius units
    if freq2>0:
        assert len(checks)>=3 and all(a['beta_cs2']*b['beta_cs2']<0 for a,b in zip(checks,checks[1:]))
    return dict(c=c,initial_amplitude=amp,orientation=phase,linear_frequency_squared=freq2,response=1/(1-c/6),crossings=checks,trace=dict(s=tt[::5].tolist(),x=(x[::5]/amp).tolist(),grad=(grad[::5]/amp).tolist()))
def main():
    cases=[experiment(c,a,p) for c in [7.5,9,9.5,12,12.25,18,60] for a in [1e-3,1e-8] for p in [-1,1]]
    result=dict(cases=cases,redirection='Scalar-gradient loss in the original two-derivative EFT. No UV lifetime bound is imposed.',crossings=sum(len(q['crossings']) for q in cases))
    (ROOT/'results/local-horizon-focus.json').write_text(json.dumps(result,indent=2)+'\n')
    print('NONLINEAR',len(cases),'CROSSINGS',result['crossings'])
    for q in cases[::4]:print(q['c'],q['response'],len(q['crossings']),[v['beta_cs2'] for v in q['crossings'][:2]])
if __name__=='__main__':
    main()
