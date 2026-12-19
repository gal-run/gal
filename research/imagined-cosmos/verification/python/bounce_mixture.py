"""Curvature inferred from synchronous patches of a sextic/octic condensate.

Three computations use different variables: closed proper-volume derivatives,
rational Taylor series derived from scalar-time radial acceleration and the
lapse, and full trajectories in scalar and proper time using DOP853.
"""
import argparse
import json
import math
from fractions import Fraction as F
from pathlib import Path
from random import Random

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def mean(w, values):
    return sum(a*b for a,b in zip(w, values, strict=True))


def mul(x, y):
    return [sum(x[k]*y[n-k] for k in range(n+1)) for n in range(len(x))]


def power(x, n):
    out = [F(1)] + [F(0)]*(len(x)-1)
    if n < 0:
        inv = [1/x[0]]
        for i in range(1, len(x)):
            inv.append(-sum(x[j]*inv[i-j] for j in range(1,i+1))/x[0])
        return power(inv,-n)
    for _ in range(n):
        out = mul(out,x)
    return out


def compose(p, x):
    out = [F(0)]*len(x)
    for coeff in reversed(p):
        out = mul(out,x)
        out[0] += coeff
    return out


def at_proper_time(volume, t_of_chi):
    # Triangular inversion: the coefficient of chi_n in t(chi) is t_1.
    x = [F(0)]*len(volume)
    for n in range(1,len(x)):
        x[n] = (int(n==1)-compose(t_of_chi,x)[n])/t_of_chi[1]
    return compose(volume,x)


def radial_series(z, omega, g, h, mass, v, order=8):
    # r/r_b begins at 1. Conserved charge Q_i = omega_i r_b^2.
    y = [F(1)]+[F(0)]*order
    for n in range(order-1):
        terms = [omega**2*power(y,-3)[n],mass*y[n],g*z**2*power(y,5)[n],-h*z**3*power(y,7)[n]]
        y[n+2] = sum(terms)/((n+1)*(n+2))
    volume = mul(y,y)
    time = [F(0)]+[v*volume[n]/(omega*(n+1)) for n in range(order)]
    return volume,time


def coefficients(z, omega, g, h, mass, v):
    k2 = (omega/v)**2
    return 4*k2*mass/9, 4*k2*omega**2/9, 4*k2*g*z**2/27, k2*h*z**3/9


def volume_jets(A, B, C, D):
    u = F(9,2)*(A+B+3*C-4*D)
    b = -9*(A+2*B+2*D)
    c = F(9,2)*(6*A+18*B+6*C-12*D)
    return u,b*u,b*b*u+3*c*u*u


def curvature(jets):
    u,v,w = jets
    return 2*u, 2*v-F(10,3)*u*u, 2*w+28*u**3-F(58,3)*u*v


def inferred(A, B, u, v):
    s = 2*u/9
    D = (-v/(9*u)-A-2*B)/2
    return (s-A-B+4*D)/3,D


def jets_from_series(series):
    return tuple(math.factorial(n)*series[n] for n in (2,4,6))


def columns(w, rows):
    return tuple(mean(w,col) for col in zip(*rows))


def state(zs, omegas, g, h, mass, v, *, independent=True):
    w = [z/sum(zs) for z in zs]
    coeff = [coefficients(z,o,g,h,mass,v) for z,o in zip(zs,omegas,strict=True)]
    local = [volume_jets(*c) for c in coeff]
    jets = columns(w,local)
    A,B,C,D = columns(w,coeff)
    slopes = [j[0]*F(2,9) for j in local]
    assert min(slopes)>0
    s = mean(w,slopes)
    K = [a+2*b for a,b,_,_ in coeff]
    cov = mean(w,[ss*k for ss,k in zip(slopes,K)])-s*mean(w,K)
    cd = inferred(A,B,*jets[:2])
    signed = 2*s*cd[1]-cov
    assert signed==2*mean(w,[ss*c[3] for ss,c in zip(slopes,coeff)])
    assert (signed>0)==any(c[3]>0 for c in coeff)
    result=dict(sextic=g,octic=h,local_coefficients=coeff,bounce_slopes=slopes,mean_coefficients=(A,B,C,D),
                volume_jets=jets,curvature_jets=curvature(jets),homogeneous_inferred=cd,
                clock_covariance=cov,signed_null=signed)
    alpha = 4*mass**2/(9*v*v)
    var_A = mean(w, [(c[0]-A)**2 for c in coeff])
    assert B-A**2/alpha == var_A/alpha
    result['excess_second_clock_moment'] = B-A**2/alpha
    if independent:
        pairs=[radial_series(z,o,g,h,mass,v) for z,o in zip(zs,omegas)]
        proper_series=columns(w,[at_proper_time(x,t) for x,t in pairs])
        assert jets_from_series(proper_series)==jets
        if len(set(omegas))==1:
            scalar=columns(w,[x for x,_ in pairs])
            # V_total/Q_total = (v/omega) X on this common scalar slice.
            time=columns(w,[t for _,t in pairs])
            scalar_jets=jets_from_series(at_proper_time(scalar,time))
            scalar_fit=inferred(A,B,*scalar_jets[:2])
            variance=mean(w,[ss**2 for ss in slopes])-s*s
            assert scalar_fit[1]==cd[1]-variance/s
            result.update(scalar_slice_inferred=scalar_fit,scalar_slice_curvature=curvature(scalar_jets))
        if not h and len(set(omegas))==1:
            single=volume_jets(A,B,C,D)
            assert jets[:2]==single[:2]
            delta=curvature(jets)[2]-curvature(single)[2]
            u_values=[j[0] for j in local]
            u=jets[0]
            var=mean(w,[(q-u)**2 for q in u_values])
            exact=12*mean(w,[(q-u)**2*(q+2*u) for q in u_values])+(108*A+432*B)*var
            bound=(24*u+108*A+432*B)*var
            assert exact==delta and delta>=bound
            result.update(pure_sextic_fourth_curvature_gap=delta,lower_bound=bound)
    return result


def octic_partner(zs, omegas, g0, mass, v):
    w=[z/sum(zs) for z in zs]
    lower=[coefficients(z,o,F(1),F(1),mass,v) for z,o in zip(zs,omegas)]
    A,B,p,d=zip(*lower)
    k=[a+2*b for a,b in zip(A,B)]
    s0=[a+b+3*cg*g0 for a,b,cg in zip(A,B,p)]
    dg=4*mean(w,d)/(3*mean(w,p))
    ell=[3*pi*dg-4*di for pi,di in zip(p,d)]
    lin=mean(w,[l*ki+2*si*di for l,ki,si,di in zip(ell,k,s0,d)])
    quad=2*mean(w,[l*di for l,di in zip(ell,d)])
    if not quad:
        raise ValueError("Degenerate quadratic for this input")
    h=-lin/quad
    return g0+dg*h,h,lin,quad


def trajectories(zs, omegas, g, h, mass, v, times):
    w=np.asarray(zs,dtype=float)/float(sum(zs))
    scalar_results=[]
    proper_results=[]
    max_energy_error=0.
    for z,omega in zip(zs,omegas):
        z,omega,g,h,mass,v=map(float,(z,omega,g,h,mass,v))
        def radial(_, y):
            r,rp,_=y
            return rp,omega**2/r**3+mass*r+g*z*z*r**5-h*z**3*r**7,v*r*r/omega
        max_t=max(times)
        def stop(_,y):
            return y[2]-max_t*1.002
        stop.terminal=True
        sol=solve_ivp(radial,(0,max_t*omega/v*4),[1,0,0],rtol=3e-13,atol=2e-15,
                      method='DOP853',dense_output=True,events=stop)
        if not sol.success or not len(sol.t_events[0]):
            raise RuntimeError(sol.message)
        r,rp,_=sol.y
        energy=(rp**2-mass*r*r+omega**2/r**2)/2-g*z*z*r**6/6+h*z**3*r**8/8
        max_energy_error=max(max_energy_error,float(max(abs(energy-energy[0]))/max(1.,abs(energy[0]))))
        positions=[]
        for t in times:
            chi=brentq(lambda c: sol.sol(c)[2]-t,0,sol.t[-1],xtol=5e-15)
            positions.append(float(sol.sol(chi)[0])**2)
        scalar_results.append(positions)
        A,B,C,D=coefficients(z,omega,g,h,mass,v)
        def volume(t,y):
            x,xp=y
            return xp,4.5*((A-B+C-D)/x**2+2*B/x**3+2*C*x-3*D*x*x)
        alt=solve_ivp(volume,(0,max_t),[1,0],method='DOP853',rtol=3e-13,atol=2e-15,t_eval=times)
        if not alt.success:
            raise RuntimeError(alt.message)
        proper_results.append(alt.y[0])
    sc=w@np.array(scalar_results)
    pr=w@np.array(proper_results)
    residual=float(np.max(np.abs(sc-pr)))
    assert residual<1e-10 and max_energy_error<1e-9
    return dict(times=times,volume_scalar_clock=sc.tolist(),volume_proper_ode=pr.tolist(),
                max_volume_error=residual,max_scaled_energy_drift=max_energy_error)


def ensemble(mass, v):
    counts = {}
    for n in range(2,7):
        total = regular = ranked = 0
        for dz in (F(-1,2),F(1,10),F(1,2),F(1),F(2)):
            z=[1+dz*F(i,n-1) for i in range(n)]
            for dom in (F(-1,2),F(-1,10),F(1,10),F(1,2),F(1),F(2)):
                om=[1+dom*F(i,n-1) for i in range(n)]
                for g0 in (F(1,10),F(1,2),F(1)):
                    total+=1
                    g,h,_,_=octic_partner(z,om,g0,mass,v)
                    if min(g,h)<=0:
                        continue
                    coeff=[coefficients(zz,oo,g,h,mass,v) for zz,oo in zip(z,om)]
                    if min(volume_jets(*c)[0] for c in coeff)<=0:
                        continue
                    regular+=1
                    a=state(z,om,g0,F(0),mass,v,independent=False)
                    b=state(z,om,g,h,mass,v,independent=False)
                    assert a['curvature_jets'][:2]==b['curvature_jets'][:2]
                    ranked+=a['curvature_jets'][2]!=b['curvature_jets'][2]
        counts[str(n)]=dict(cases=total,distinct_regular_partner=regular,split_by_fourth_curvature=ranked)
    return counts


def decic_family():
    # A=B=1, C=1, D=1/10. Inverting A,B at v=r_b=1 fixes
    # omega^2=3/2 and mass^2=3/2. The positive decic coefficient is h10.
    A=B=C=F(1)
    D=F(1,10)
    x=F(2)
    base=A*(x**-2-x**-3)+B*(x**-3-x**-4)+C*(1-x**-3)-D*(x-x**-3)
    rows=[]
    omega=math.sqrt(1.5)
    for e in (F(0),F(1,100),F(1,50),F(3,100),F(1,25)):
        c,d=C-5*e/3,D-5*e/2
        assert c>0 and d>=0
        point=A*(x**-2-x**-3)+B*(x**-3-x**-4)+c*(1-x**-3)-d*(x-x**-3)-e*(x**2-x**-3)
        assert point-base == -e*(x-1)**3*(6*x*x+3*x+1)/(6*x**3)
        # Direct original radial equation in scalar time with r_b=v=1.
        sg,oh,dh=float(27*c/6),float(9*d/F(3,2)),float(45*e/6)
        def radial(_,y):
            r,rp=y
            return rp,1.5/r**3+1.5*r+sg*r**5-oh*r**7-dh*r**9
        def stop(_,y):
            return y[0]**2-2.
        stop.terminal=True
        run=solve_ivp(radial,(0,2),[1,0],method='DOP853',rtol=3e-13,atol=2e-15,events=stop)
        if not run.success or len(run.y_events[0])!=1:
            raise RuntimeError(run.message)
        r,rp=run.y_events[0][0]
        direct=(2*omega*rp/(3*r**3))**2
        assert abs(direct-float(point))<2e-10
        rows.append(dict(decic=e,sextic_coefficient=c,octic_coefficient=d,rate_squared=point,direct=direct))
    return dict(A=A,B=B,C=C,D=D,fixed_volume_ratio=x,cases=rows,
                separation_per_decic_unit=F(31,48))


def main(inputs):
    plan=json.loads(inputs.read_text())
    mass,v=F(plan['mass_squared']),F(plan['quantum_volume'])
    base=plan['rival']
    zs=list(map(F,base['bounce_radii_squared']))
    om=list(map(F,base['initial_clock_rates']))
    g0=F(base['attractive_sextic'])
    times=plan['trajectory_proper_times']
    g,h,lin,quad=octic_partner(zs,om,g0,mass,v)
    assert g>0 and h>0
    pure=state(zs,om,g0,F(0),mass,v)
    octic=state(zs,om,g,h,mass,v)
    assert pure['curvature_jets'][:2]==octic['curvature_jets'][:2]
    diff=octic['curvature_jets'][2]-pure['curvature_jets'][2]
    assert diff!=0
    R_b = pure['curvature_jets'][0]
    observable = [st['curvature_jets'][2]/R_b**3 for st in (pure,octic)]
    assert observable[1]-observable[0] == diff/R_b**3
    pure['trajectory']=trajectories(zs,om,g0,F(0),mass,v,times)
    octic['trajectory']=trajectories(zs,om,g,h,mass,v,times)
    gaps=[b-a for a,b in zip(pure['trajectory']['volume_scalar_clock'],octic['trajectory']['volume_scalar_clock'])]
    sixth_gap=octic['volume_jets'][2]-pure['volume_jets'][2]
    leading=float(sixth_gap)*times[0]**6/math.factorial(6)
    assert abs(gaps[0]/leading-1)<.06
    u=plan['uniform_clock']
    control=state(list(map(F,u['bounce_radii_squared'])),list(map(F,u['initial_clock_rates'])),
                  F(u['attractive_sextic']),F(u['stabilizing_octic']),mass,v)
    mild=[]
    for contrast in map(F,plan['mild_clock_contrasts']):
        trial=state([F(1),F(1)],[F(1),1+contrast],F(1),F(0),mass,v)
        assert trial['homogeneous_inferred'][1]>0 and trial['signed_null']==0
        mild.append(dict(contrast=contrast,apparent_octic=trial['homogeneous_inferred'][1],
                         scaled_by_contrast_squared=trial['homogeneous_inferred'][1]/contrast**2))
    rng=Random(plan['random_seed'])
    valid=0
    for _ in range(120):
        cells=rng.randint(2,6)
        z=[F(rng.randint(1,5),3) for _ in range(cells)]
        o=[F(rng.randint(2,6),3) for _ in range(cells)]
        state(z,o,F(1,4),F(rng.choice([0,1]),500),mass,v,independent=False)
        valid+=1
    print(json.dumps(dict(inputs=inputs.name,units='synthetic; no late acceleration input',
                         pure_sextic=pure,positive_octic=octic,common_clock_control=control,
                         proper_volume_difference=gaps,
                         second_constraint=dict(linear=lin,quadratic=quad,roots=['0',str(h)]),
                         curvature_fourth_difference=diff,half_separation_precision=abs(diff)/2,
                         dimensionless_shape=dict(pure=float(observable[0]),octic=float(observable[1]),
                                                  half_separation=float(abs(diff)/(2*R_b**3))),
                         mild_clock_contrasts=mild,random_families=valid,structured_grid=ensemble(mass,v),decic_family=decic_family()),
                     default=lambda x:str(x) if isinstance(x,F) else None,indent=2,allow_nan=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--inputs',type=Path,default=Path(__file__).resolve().parents[1]/'inputs'/'bounce-mixture.json')
    main(parser.parse_args().inputs)
