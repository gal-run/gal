"""Analytic explanation of the signed interior response of a mixed rotating mode.

This calculation follows inspection of the signed-density experiment. The static
identity is established symbolically. The large-frequency limit is tested using
exact shell integrals and an independent two-time numerical contraction.
"""
from math import acos, pi, sqrt
from pathlib import Path
import json
import sys

import numpy as np
import sympy as sp
from scipy.integrate import simpson, quad


def moments(beta):
    amp=abs(3*beta)
    if amp<=1:return 0.,None
    negative=(sqrt(amp**2-1)-acos(1/amp))/pi
    return negative,(1+negative)/negative


def exact_density(m,e,t):
    # The unnormalized kernel is divided by the dust shell volume below.
    r=1-t;D=2*e/(1+e*e);phi=2*m*t;v=r**3/3;k=2*m;y=k*r
    c=np.empty_like(t);s=np.empty_like(t);small=np.abs(y)<.1
    c[small]=r[small]**3*(1/3-y[small]**2/60+y[small]**4/2520-y[small]**6/181440)
    s[small]=r[small]**3*(y[small]/12-y[small]**3/360+y[small]**5/20160-y[small]**7/1814400)
    c[~small]=2*(y[~small]-np.sin(y[~small]))/k**3
    s[~small]=(y[~small]**2+2*np.cos(y[~small])-2)/k**3
    return (1+3*D*np.cos(phi))*v-(3+D*np.cos(phi))*c+D*np.sin(phi)*s


def verify():
    F,G,J,st,ct=sp.symbols("F G J st ct",real=True)
    # X(t) and Y(t) at a later shell are a rotation of their values at the pulse.
    unexpanded=4*F*st**2-2*G*ct**2-2*J*st*ct
    expanded=(2*F-G)*(ct**2+st**2)-(2*F+G)*(ct**2-st**2)-J*(2*st*ct)
    assert sp.expand(unexpanded-expanded)==0
    errors=[]
    for m in (3.,29.):
        for e in (0.,1/3,-1/3):
            A=(1+e)/sqrt(1+e*e);B=(1-e)/sqrt(1+e*e)
            for s in (.1,.43,.71,.996):
                xs=A*np.cos(m*s)+1j*B*np.sin(m*s)
                ys=-A*np.sin(m*s)+1j*B*np.cos(m*s)
                def integrand(t):
                    v=m*(t-s)
                    yt=-xs*np.sin(v)+ys*np.cos(v)
                    return (1-t)**2*np.real(np.conj(yt)*(-2*ys*np.cos(v)-4*xs*np.sin(v)))
                direct=quad(integrand,s,1,epsabs=1e-14,limit=300)[0]
                errors.append(abs(direct-exact_density(m,e,np.array([s]))[0]))
    assert max(errors)<2e-13
    experiment=[]
    for m in (60.,600.,6000.):
        t=np.linspace(0,1,max(30000,int(100*m))+1)
        for e in (1/3,-1/3):
            y=exact_density(m,e,t);pos=12*simpson(np.maximum(y,0),x=t)
            neg=12*simpson(np.maximum(-y,0),x=t)
            experiment.append(dict(mass_times_depth=m,coherent_ratio=e,positive=pos,negative=neg,threshold=pos/neg))
    D=.6;N,R=moments(D)
    independent=quad(lambda t:max(0,-1-3*D*np.cos(t)),0,2*pi,points=[acos(-1/(3*D)),2*pi-acos(-1/(3*D))],epsabs=1e-13)[0]/(2*pi)
    assert abs(independent-N)<2e-14 and max(abs(r["threshold"]-R) for r in experiment[-2:])<.035
    return dict(max_two_time_contraction_error=max(errors),static_finite_windows=experiment,
                high_frequency_quadrature_negative=independent,limiting_mixed_negative_fraction_in_dust_units=N,
                limiting_critical_weight_ratio=R,sinusoidal_modulation_required_for_cancellation=2/(3*D))


def main(kernel,geometry,inputs,target):
    info=verify()
    prior=json.loads(geometry.read_text())["datasets"]["cmb_lensing_bao"]
    direct=prior["prescriptions"]["direct"]["neutrino_assumptions"]["thermal_pressure_only"]
    actual=direct["required_cold_if_alpha_zero"]
    reg=json.loads(inputs.read_text())["conditional_target"]
    assert prior["rows"]==reg["retained_draws"] and actual["median"]==reg["direct_cold_median"]
    assert actual["equal_tail_95"]==reg["direct_equal_tail_95"] and actual["range_in_retained_draws"][1]<0
    info["previous_geometry_check"]={"retained_rows":prior["rows"],"conditional_required_cold":actual}
    native=json.loads(kernel.read_text())
    info["expanding_high_mass_mixed"]=[dict(vacuum=r["vacuum"],counterrotation=r["initial_counterrotation_ratio"],
             critical_weight_ratio=r["results"]["inclusive"]["critical_max_over_min_weight"])
             for r in native["cases"] if r["mass_per_initial_H"]==108 and r["initial_counterrotation_ratio"]!=0]
    target.write_text(json.dumps(info,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("MIXING",json.dumps({k:v for k,v in info.items() if k not in ("static_finite_windows","previous_geometry_check")}))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
