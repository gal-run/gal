"""Forecast an amplitude-independent growth ratio with posterior weights from public BAO."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp, trapezoid
from scipy.special import logsumexp, xlogy

from survey_prediction import (MASS, OMEGA_LIMITS, RADIATION, distance_shapes, scale_posterior,
                               uniform_rule)

TARGETS = np.array([.35,.50,.80,1.10,1.50,2.00])
ANCHOR = .10


def log_growth_ratio(om, beta, targets=TARGETS, start_z=49, radiation_ratio=RADIATION/MASS, gravity_response=0.):
    """Grow conserved dust in GR with smooth dark energy. Use dD/dln(a) = fD."""
    n = len(om)
    rad = om*radiation_ratio
    de = 1-om-rad
    a0 = 1/(1+start_z)
    def rhs(x, y):
        a = np.exp(x)
        m, r, d = om/a**3, rad/a**4, de*(1+beta*(1-a**3))
        rate2 = m+r+d
        slope = (-3*m - 4*r - 3*de*beta*a**3)/(2*rate2)
        D, v = y[:n], y[n:]
        return np.r_[v, -(2+slope)*v + 1.5*(1+gravity_response*a**3)*m/rate2*D]
    z = np.r_[ANCHOR, targets]
    times = -np.log1p(z[::-1])
    path = solve_ivp(rhs, (np.log(a0),-np.log1p(ANCHOR)), np.full(2*n,a0),
                     method="DOP853", t_eval=times, rtol=2e-9, atol=4e-12)
    if not path.success: raise ArithmeticError(path.message)
    v=path.y[n:, ::-1]
    return np.log(v[:,1:] / v[:,[0]])


def posterior(data, maximum, order, start):
    wm, mw = uniform_rule(*OMEGA_LIMITS,order)
    bs, bw = uniform_rule(0,maximum,order//2) if maximum else (np.array([0.]),np.array([1.]))
    mm, bb = np.meshgrid(wm,bs)
    om,beta=mm.ravel(),bb.ravel()
    shape=distance_shapes(np.asarray(data["z"]),data["kind"],om,beta)
    likelihood,*_ = scale_posterior(shape,np.asarray(data["value"]),np.asarray(data["cov"]))
    joint = likelihood + np.log(np.outer(bw,mw).ravel())
    weights=np.exp(joint-logsumexp(joint))
    return log_growth_ratio(om,beta,start_z=start), weights


def mixture(grid, means, weights, error):
    total=np.zeros_like(grid)
    for i in range(0,len(weights),128):
        diff=(grid[:,None]-means[None,i:i+128])/error
        total += np.exp(-.5*diff**2) @ weights[i:i+128]
    return total/(error*np.sqrt(2*np.pi))


def utility(one,two,error,points):
    m1,w1=one
    m2,w2=two
    grid=np.linspace(min(m1.min(),m2.min())-9*error,max(m1.max(),m2.max())+9*error,points)
    a,b=mixture(grid,m1,w1,error),mixture(grid,m2,w2,error)
    midpoint=(a+b)/2
    mass=[trapezoid(v,grid) for v in (a,b)]
    if max(abs(v-1) for v in mass)>1e-6: raise ArithmeticError(mass)
    # Apply the 0 log 0 convention explicitly in the far tails.
    info=(xlogy(a,a)-xlogy(a,midpoint)+xlogy(b,b)-xlogy(b,midpoint))/2
    bits=float(trapezoid(info,grid)/np.log(2))
    if not -1e-12<=bits<=1+1e-12: raise ArithmeticError(bits)
    return bits


def forecasts(data,order,start,points):
    base,bw=posterior(data,0,order,start)
    rows={}
    for limit in (.25,.5,1.):
        alt,aw=posterior(data,limit,order,start)
        items=[]
        for j,z in enumerate(TARGETS):
            a,b=(base[:,j],bw),(alt[:,j],aw)
            items.append(dict(z=float(z),constant_mean_ratio=float(bw@np.exp(a[0])),
                              octic_mean_ratio=float(aw@np.exp(b[0])),
                              bits_1pct=utility(a,b,.01,points),bits_2pct=utility(a,b,.02,points)))
        rows[str(limit)]=items
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bao",type=Path);parser.add_argument("output",type=Path)
    args=parser.parse_args();raw=args.bao.read_bytes();d=json.loads(raw)
    c=forecasts(d,80,49,801);fine=forecasts(d,112,49,1201)
    def diff(a,b,keys):
        return max(abs(x[k]-y[k]) for key in a for x,y in zip(a[key],b[key]) for k in keys)
    quadrature=diff(c,fine,["bits_1pct","bits_2pct"])
    if quadrature>0.001: raise ArithmeticError(quadrature)
    om=np.array([.17,.30,.47]);beta=np.array([0.,.3,.95])
    start_shift=float(np.max(abs(log_growth_ratio(om,beta,start_z=29)-log_growth_ratio(om,beta,start_z=69))))
    if start_shift>.0003: raise ArithmeticError(start_shift)
    # Independent exact growing solution for flat matter + Lambda in the radiation-free control.
    om0=.30
    def he(a):return np.sqrt(om0/a**3+1-om0)
    def velocity(z):
        a=1/(1+z);integ=quad(lambda t:1/(t*he(t))**3,0,a,epsabs=1e-12)[0]
        return -1.5*om0/a**3/he(a)*integ+1/(a*a*he(a)**2)
    exact=np.log([velocity(z)/velocity(ANCHOR) for z in TARGETS])
    independent=float(np.max(abs(log_growth_ratio(np.array([om0]),np.array([0.]),radiation_ratio=0)[0]-exact)))
    if independent>5e-7: raise ArithmeticError(independent)
    result=dict(anchor=ANCHOR, targets=TARGETS.tolist(), variants=fine, input_sha256=hashlib.sha256(raw).hexdigest(),
                max_quadrature_bit_change=quadrature, max_start_epoch_log_ratio_shift=start_shift,
                pure_lcdm_integral_max_log_ratio_error=independent, prior_model_probabilities=[.5,.5],
                observable="log[(fD)(z)/(fD)(0.1)]", forecast_only=True)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
    for key,rows in fine.items():
        print(key,"1%/2% best",[(r["z"], r[k]) for k in ["bits_1pct","bits_2pct"] for r in [max(rows,key=lambda v:v[k])]])
    print("Convergence",quadrature,start_shift,independent)


if __name__=="__main__":
    main()
