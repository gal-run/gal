"""Li–Miao critical action, analytic distances and a flat GR comparison.

The scale factor is one today. Distances below use c=1 and time unit
1/sqrt(B_m), so M=1 and B_r/B_m is the same fixed number in both models.
"""
from functools import lru_cache
import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

RADIATION_TO_DUST = 1/3400
OMEGA_RANGE = (0.02, 0.95)
ROOT = dict(xtol=2e-14, rtol=2e-14)

def response(s):
    """Radiation and dust Green functions, stable at the radiation bang."""
    x = 3*s
    radiation = -math.expm1(-x)/3
    if abs(x)<0.005:
        dust = x*x*(1/2+x*(-1/3+x*(1/8+x*(-1/30+x/144))))/9
    else:
        dust = (-math.expm1(-x)-x*math.exp(-x))/9
    return radiation,dust

def state(s,length,matter=1.,radiation=RADIATION_TO_DUST):
    v=math.sqrt(radiation)*length**2
    f=matter*length**3/2
    rad,dust=response(s)
    radius=v*rad+f*dust
    speed=(v+f*s)*math.exp(-3*s)
    a=radius*math.exp(s)/length
    return a,radius,speed

def epoch(a,length,radiation):
    return brentq(lambda s:state(s,length,radiation=radiation)[0]-a,0,40,**ROOT)

def hubble(radius,speed):
    return (radius+speed)/radius**2

def matter_fraction(length,radiation):
    s=epoch(1,length,radiation)
    _,radius,speed=state(s,length,radiation=radiation)
    return 1/hubble(radius,speed)**2

@lru_cache(maxsize=12000)
def present(omega,radiation):
    length=brentq(lambda length:matter_fraction(length,radiation)-omega,
                  0.08,5000,**ROOT)
    s=epoch(1,length,radiation)
    return length,s

def distances(model,omega,radiation,z,zhel):
    if model=='horizon':
        length,s_now=present(float(omega),float(radiation))
        s=np.array([epoch(1/(1+t),length,radiation) for t in z])
        chi=(length*math.exp(-s_now))*np.expm1(s_now-s)/math.sqrt(omega)
    elif model=='lcdm':
        vac=1-omega*(1+radiation)
        def integrand(z):
            return 1/math.sqrt(vac+omega*(1+z)**3*(1+radiation*(1+z)))
        chi=np.array([quad(integrand,0,t,epsabs=4e-13,epsrel=4e-13)[0] for t in z])
    else:
        raise ValueError(model)
    return (1+zhel)*chi
