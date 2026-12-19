"""Independent tests of the constant-source and spin-projector resolvents.

K is de Sitter curvature, x is Euclidean momentum squared and s is pole mass
squared. Finite-x resolvents are defined kernel combinations; Cassini has its
own position-space light-time and orbital-calibration window.
"""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json
import math
import random
import numpy as np
from scipy.optimize import brentq, linprog

def coefficients(K, x, s, spin):
    f = x / (x + s)
    if spin == 2:
        return f, f * s / (3 * (s - 2 * K)), -2 * K / (s - 2 * K)
    return 0, 2 * f, 24 * K / s

def rational_checks():
    rng = random.Random(5819)
    records = []
    for _ in range(96):
        K, x = F(rng.randrange(1, 13), 7), F(rng.randrange(1, 200), 11)
        G, B, V, rem = F(3, 5), F(0), F(3, 5), F(0)
        for spin in (0, 2, 2, 0, 2):
            s = F(10)**rng.randrange(-12, 16) + (2*K if spin==2 else 0)
            weight = F(rng.randrange(1, 15), rng.randrange(1, 19))
            g, b, v = coefficients(K, x, s, spin)
            G += weight*g
            B += weight*b
            V += weight*v
            if spin==0:
                rem += weight*(24*K/s+6*(x+2*K)/(x+s))
        assert V-G+3*(1+2*K/x)*B == rem and rem >= 0
        records.append(float(rem/G))
    return dict(mixtures=len(records),minimum_normalized_scalar_remainder=min(records))

def optimize():
    rows=[]
    for x in (.1, 1., 10., 1000.):
        s2=2+np.geomspace(.01,2e3,52)
        s0=np.geomspace(.01,2e3,46)
        data=np.array([(1,0,1)]+[coefficients(1,x,s,2) for s in s2]
                      +[coefficients(1,x,s,0) for s in s0]).T
        G,B,V=data
        for epsilon in (.0001,.02,.12):
            opt=linprog(V,A_ub=[B],b_ub=[epsilon],A_eq=[G],b_eq=[1.],
                        bounds=(0,None),method='highs')
            assert opt.success, opt.message
            boundary=1-3*(1+2/x)*epsilon
            assert abs(opt.fun-boundary)<1e-8 and abs(G@opt.x-1)<1e-10
            rows.append(dict(x_over_K=x,trace_allowance=epsilon,lp_minimum=float(opt.fun),
                             analytic_lower_bound=boundary,scalar_weight=float(sum(opt.x[-len(s0):]))))
    return rows

def run():
    examples=[]
    for u in (6.,15.,30.,60.,120.):
        # Set K=1 and evaluate at r=0.01 (curvature radius = 1).
        r=.01
        s=(u/r)**2
        w=(s-2)/2
        G,B,V=coefficients(1.,1/r**2,s,2)
        examples.append(dict(mass_times_radius=u,s_over_K=s,weight=w,
                     constant_source_response=1+w*V,
                     real_space_force_kernel_times_weight=w*(1+u)*math.exp(-u),
                     momentum_trace_fraction=w*B/(1+w*G)))
    mean,sd=2.1e-5,2.3e-5
    delta=-(mean-1.96*sd)
    target=3*delta/(2-delta)
    u=brentq(lambda t:(1+t)*math.exp(-t)-target,1,40)
    gamma=lambda y:2/(1+(1+y)*math.exp(-y)/3)-1
    assert abs(gamma(u)-1+delta)<1e-13 and gamma(0)==.5
    return dict(exact=rational_checks(),optimizations=optimize(),heavy_exchange=examples,
                cassini_control=dict(measured_gamma_minus_one=mean,one_sigma=sd,gaussian_95_lower=-delta,
                        long_range_gamma=gamma(0),force_window_threshold=target,
                        mass_times_orbital_radius_at_threshold=u,
                        scope='One unscreened, conformally coupled scalar and a single circular orbit used to fix GM. The published fit uses spacecraft and planetary tracking; the finite-range value is an illustration, not a reanalysis.'),
                scope='Exact finite-x algebra for the two resolvents specified in the input. Their published leading short-distance identification with conserved-source exchange is asymptotic. No universal finite-radius observable is identified here.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(data)
    else:print(data,end='')
