"""Collisionless kernels, shell counting and the exact dust-plus-vacuum mode control."""
import json
import math
from pathlib import Path
import sys

import numpy as np
import sympy as sy
from scipy.integrate import quad, solve_ivp


def particle_checks():
    a,m,q=sy.symbols("a m q",positive=True)
    E=sy.sqrt(q*q+(m*a)**2)
    v2=q*q/E**2
    expected=[m*a/E*(1+2*v2/3),m*a/E*(1-v2/3)]
    integrands=[E-2*q*q/(3*E),E+q*q/(3*E)]
    assert all(sy.simplify(sy.diff(r,a)/m-k)==0 for r,k in zip(integrands,expected))
    u=sy.symbols("u",real=True)
    particle_max=(1+2*u/3)*sy.sqrt(1-u)
    assert sy.simplify(sy.diff(particle_max,u)-(1-6*u)/(6*sy.sqrt(1-u)))==0
    assert sy.simplify(particle_max.subs(u,sy.Rational(1,6))-10*sy.sqrt(sy.Rational(5,6))/9)==0
    # A deliberately changing scale factor and relativistic tail exercise both endpoints.
    qs=np.array([0.,.08,.45,1.2,3.,8.]); weights=np.array([.15,.1,.35,.15,.15,.1])
    def vals(u,shift):
        a=.37+.6*u+shift*(.11+.9*u*u);e=np.sqrt(qs**2+a*a)
        return a,e
    def actions(u,l):
        a,e=vals(u,l); vol=(1-u)**3/3
        return np.array([vol*np.dot(weights,e-2*qs**2/(3*e)),vol*np.dot(weights,e+qs**2/(3*e))])
    def kin(u,j):
        a,e=vals(u,0); b=qs**2/e**2
        h=a/e*(1+2*b/3 if j==0 else 1-b/3)
        return (1-u)**3/3*(.11+.9*u*u)*np.dot(weights,h)
    pred=[];errors=[]
    for j in (0,1):
        want=quad(lambda u:kin(u,j),0,1,epsabs=1e-13)[0]
        step=1e-4
        integ=lambda l:quad(lambda u:actions(u,l)[j],0,1,epsabs=1e-13)[0]
        got=(integ(-2*step)-8*integ(-step)+8*integ(step)-integ(2*step))/(12*step)
        pred.append(want);errors.append(abs(want-got))
    # Legendre-transform each classical trajectory before comparing it with the momentum kernel.
    def history(t,l,q):
        def pieces(u):
            a=.37+.6*u+l*(.11+.9*u*u);E=math.hypot(q,a)
            return E,q/E,-a*a/E
        return [quad(lambda u:pieces(u)[i],0,t)[0] for i in range(3)]
    matched=[];wrong=[];cone=[]
    for l in (-.04,0,.11):
        for qv in (.15,2.1):
            en,dx,sx=history(1,l,qv)
            matched.append(abs(sx-qv*dx+en));wrong.append(abs(sx+en))
            shell=quad(lambda t:(1-t)**2*history(t,l,qv)[0],0,1)[0]
            volume=quad(lambda u:(1-u)**3/3*math.hypot(qv,.37+.6*u+l*(.11+.9*u*u)),0,1)[0]
            cone.append(abs(volume-shell))
    assert max(errors)<2e-11 and max(matched)<2e-13 and min(wrong)>1e-3 and max(cone)<1e-12
    return {"distribution_momenta_over_mass":qs.tolist(),"positive_weights":weights.tolist(),
            "distribution_raw_gradients":pred,"direct_derivative_errors":errors,
            "worldline_max_per_rest_mass":10/9*math.sqrt(5/6),"argmax_speed_squared":1/6,
            "projected_max_per_rest_mass":1,"massless_scale_response":0,
            "same_state_worldline_fourier_mismatch":max(matched),
            "unsubtracted_endpoint_difference_minimum":min(wrong),"volume_vs_shell_mismatch":max(cone)}


def dust_modes():
    # Spatially flat expanding dust + vacuum. Exact substitution removes Hubble friction.
    rows=[];H0=1.3
    for L in (.04,.30):
        for m in (2.,8.,32.):
            b=1.5*math.sqrt(L);w=math.sqrt(m*m-2.25*L)
            def background(t):
                s=np.cosh(b*t)+H0/math.sqrt(L)*np.sinh(b*t)
                sp=b*(np.sinh(b*t)+H0/math.sqrt(L)*np.cosh(b*t))
                return s**(2/3),2*sp/(3*s)
            def fun(t,y):
                _,H=background(t)
                return [y[1],-3*H*y[1]-m*m*y[0]]
            tt=np.linspace(0,2,321)
            numerical=solve_ivp(fun,(0,2),[1+0j,1j*m],t_eval=tt,method="DOP853",rtol=3e-13,atol=2e-14)
            a,_=background(tt)
            exact=(np.cos(w*tt)+(1j*m+1.5*H0)/w*np.sin(w*tt))/a**1.5
            error=float(np.max(abs(exact-numerical.y[0])))
            assert numerical.success and error<2e-11
            rows.append({"vacuum":L,"mass":m,"maximum_absolute_mode_error":error})
    return rows


if __name__=="__main__":
    results={"particles":particle_checks(),"flat_dust_exact_modes":dust_modes()}
    Path(sys.argv[1]).write_text(json.dumps(results,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("PARTICLES",json.dumps(results))
