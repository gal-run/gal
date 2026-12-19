"""Same-occupation return amplitudes for a free charged oscillator.

The inherited and instantaneous-reference detectors have a fixed definition on
each shell across the two histories. Gaussian configuration-space integration
provides a check on the canonical Bogoliubov matrix element for one and two
like-charged quanta. Every reported response is per incoming quantum.
"""
import json
from math import factorial
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad

from cold_charge_overlap import run


def number_phase(sample,scale):
    _,_,q,p,_,_,_=sample
    s,b=scale*q
    c,d=p/scale
    # u multiplies the annihilation operator. The vacuum-divided return is 1/u*.
    u=(s+d+1j*(c-b))/2
    if np.min(abs(u))<1-2e-10:raise ValueError("non-symplectic oscillator")
    return 1/np.conjugate(u),s+1j*b,(d-1j*c)/(s+1j*b)


def radial_ratio(width,stretch,n):
    def integral(j):
        def value(r):return r**(2*j+1)*np.exp(-(1+width)*r*r/2)
        return complex(quad(lambda r:value(r).real,0,np.inf,epsabs=2e-13,limit=180)[0],
                       quad(lambda r:value(r).imag,0,np.inf,epsabs=2e-13,limit=180)[0])
    return integral(n)/(factorial(n)*stretch**n*integral(0))


def detectors(m,cut,L,T,w,vol,area,shoot,reference):
    base=shoot(L);a=base[0]
    scales={"inherited":np.ones_like(a),"reference_instantaneous":(a/cut)**1.5}
    h=min(.00012,.004/m)
    primary={}
    for name,g in scales.items():
        amp,stretch,width=number_phase(base,g)
        radial_error=max(abs(radial_ratio(width[i],stretch[i],n)-amp[i]**n)
                         for i in (len(a)//3,2*len(a)//3,-1) for n in (1,2))
        estimates=[]
        for spacing in (h,h/2):
            mstate=shoot(L-spacing/2);pstate=shoot(L+spacing/2)
            neg=number_phase(mstate,g)[0];pos=number_phase(pstate,g)[0]
            phase=float(w@(area*np.angle(pos/neg)))/(m*spacing)
            wscale=float(w@(vol*(pstate[0]-mstate[0])))/spacing
            pressure=float(w@(vol*(pstate[5]-mstate[5])))/spacing
            estimates.append((pressure-phase)/wscale)
        if abs(estimates[1]-estimates[0])>2e-5 or radial_error>2e-10:raise ValueError((name,estimates,radial_error))
        primary[name]={"pressure_minus_return_response":estimates[1],"spacing_halving_change":abs(estimates[1]-estimates[0]),
                       "minimum_vacuum_divided_modulus":float(np.min(abs(amp))),
                       "maximum_radial_integral_error":float(radial_error)}
    return {"detectors":primary,"conformal_depth":T,"charged_radians_mass":m,
            "same_incoming_inclusive":reference["face"]/reference["world_tangent"]}


def main(inputs,binary,target):
    cfg=json.loads(inputs.read_text())["background"];rows=[]
    for L in cfg["vacua"]:
        for ratio,x in [(j,None) for j in (4,12,36,108)]+[(108,j) for j in (.3,2.7,8.)]:
            result=run(cfg,binary,ratio,0,L,x,number_detector=detectors)
            rows.append(dict(vacuum=L,mass_over_H=ratio,short_window=x,**result))
    def ranges(sample):
        return {k:[min(r["detectors"][k]["pressure_minus_return_response"] for r in sample),
                    max(r["detectors"][k]["pressure_minus_return_response"] for r in sample)]
                    for k in ("inherited","reference_instantaneous")}
    info=dict(cases=rows,count=len(rows),full_cone_ranges=ranges([r for r in rows if r["short_window"] is None]),
              high_mass_full_cone_ranges=ranges([r for r in rows if r["short_window"] is None and r["mass_over_H"]==108]),
              short_window_ranges={str(x):ranges([r for r in rows if r["short_window"]==x]) for x in (.3,2.7,8.)},
              max_radial_error=max(a["maximum_radial_integral_error"] for r in rows for a in r["detectors"].values()))
    target.write_text(json.dumps(info,indent=2,sort_keys=True,allow_nan=False)+"\n")
    print("NUMBER",json.dumps({k:v for k,v in info.items() if k!="cases"}))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
