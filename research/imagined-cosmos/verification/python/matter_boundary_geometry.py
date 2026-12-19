"""Weights for comparing two explicitly specified null boundary prescriptions."""
import numpy as np


def weights(k,u,r,prescription):
    if prescription=="published":
        return r**3,k*r**2*(2*r/3+u)
    # Vectorized closed/open FLRW radial distance and shell volume.
    root=np.sqrt(abs(k))
    arg=root*r
    safe=np.where(abs(arg)>1e-12,arg,1.0)
    sinc=np.where(k>=0,np.sin(arg),np.sinh(arg))/safe
    sinc=np.where(abs(arg)>1e-12,sinc,1.)
    sn=r*sinc
    cs=np.where(k>=0,np.cos(arg),np.cosh(arg))
    x=k*r*r
    volume=np.where(abs(x)<.001,
                    r**3*(1/3-x/15+2*x*x/315-x**3/2835),
                    (r-sn*cs)/(2*np.where(k==0,1.,k)))
    s=u-r
    lograte=np.where(k>=0,root*np.tan(root*s/2),-root*np.tanh(root*s/2))
    geom=2*k*volume+sn**2*lograte
    if prescription=="explicit_face_plus_area":
        # One stated nonlinear continuation of the boundary term required at
        # first order. Its normalization is a sensitivity choice.
        geom=geom+k*(u+r)*sn**2/2
    elif prescription!="explicit_face":
        raise ValueError(prescription)
    return 3*volume,geom
