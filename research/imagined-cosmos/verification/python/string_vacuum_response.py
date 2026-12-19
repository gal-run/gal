"""Finite uplift stress test along the physical volume direction of the deposited vacua.

Hold the complex-structure solution, axions and shape fixed, and scale the real Kähler
coordinates by t/t0. Repeat the minimization in two intervals to check edge dependence.
"""
import argparse
import json
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.optimize import minimize_scalar, brentq

from string_vacua_source import read_examples
from string_vacuum_audit import functions
from toric_vacuum_geometry import Geometry


def ray_test(row, funcs):
    geometry=Geometry(row,'dS')
    gs=row['gs']
    t=np.asarray(row['kahler dS'])
    p=np.asarray(row['phi dS'])
    args=(np.asarray(row['rigid divisors']),np.asarray(row['dual coxeter numbers']),
          abs(row['W0']),gs,np.asarray(row['Pfaffians']))
    sky=dict(GV=np.asarray(row['GVs dS']),bfield=np.asarray(row['bfield']))
    def terms(scale):
        volume=funcs['compute_corrected_cy_volume'](geometry,scale*t,gs,**sky)
        base=funcs['potential_km'](geometry,scale*t,p,*args,**sky,vtilde=row['volTilde'],uplift=False)
        uplift=row['c uplift']/volume**(4/3)+gs**3*row['CSFterm']/volume**2
        return base,uplift
    def zero_cut(scale):
        base,uplift=terms(scale)
        return 1+base/uplift
    def minimum(fun,width):
        res=minimize_scalar(fun,bounds=(1-width,1+width),method='bounded',options={'xatol':2e-12})
        if not res.success:
            raise RuntimeError(res.message)
        return float(res.x),float(res.fun)
    sample=[]
    for width in (.02,.04):
        scale,cut=minimum(zero_cut,width)
        def lowest(cut_value):
            def energy(x):
                base,up=terms(x)
                return (base+(1-cut_value)*up)/row['V dS']
            return minimum(energy,width)[1]
        root=brentq(lowest,0,1,xtol=1e-10)
        if abs(root-cut)>1e-8 or not (1-width+1e-5<scale<1+width-1e-5):
            raise ValueError(('slice minimum',row['paper name'],scale,cut,root,width))
        sample.append(dict(fractional_half_width=width,scale_at_zero=scale,critical_cut=cut,
                           independent_reminimized_zero=root))
    if abs(sample[0]['critical_cut']-sample[1]['critical_cut'])>1e-7:
        raise ValueError('Slice crossing is sensitive to interval endpoints.')
    # The existing project's 2.24 meV reference is for comparison after the calculation.
    # M is the four-dimensional reduced Planck mass used in the 2025 paper.
    reference=(2.24e-3/2.435e27)**4
    _,up_at_crossing=terms(sample[-1]['scale_at_zero'])
    return dict(example=row['paper name'],fixed_coordinate_cut=zero_cut(1.),volume_ray=sample,
                reference_density_reduced_Planck_units=reference,
                energy_over_reference=row['V dS']/reference,
                cut_resolution_for_one_reference_energy=reference/up_at_crossing)


def bounce_control():
    with mp.workdps(65):
        A,B,C,D=map(mp.mpf,('1.7','0.4','0.13','0.024'))
        def rate(x):
            return A*(x**-2-x**-3)+B*(x**-3-x**-4)+C*(1-x**-3)-D*(x-x**-3)
        one=mp.mpf(1)
        first=mp.diff(rate,one)
        # R=12F+9xF', with x''=9F'/2 at the nonsingular bounce.
        ric=lambda x:12*rate(x)+9*x*mp.diff(rate,x)
        r0=ric(one)
        rtt=mp.diff(ric,one)*9*first/2
        s=r0/9
        second=(2*rtt/(9*s)-21*s)/9
        L=s-A-B
        J=second+6*A+8*B
        c,d=-L-J/3,-L-J/4
        assert max(abs(c-C),abs(d-D))<mp.mpf('1e-55')
        return dict(A=float(A),B=float(B),C=float(C),D=float(D),bounce_R=float(r0),
                    proper_time_second_derivative_R=float(rtt),inferred_C=float(c),inferred_D=float(d))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',type=Path)
    opt=p.parse_args()
    rows=list(read_examples(opt.cache))
    funcs=functions(opt.cache)
    print(json.dumps(dict(bounce=bounce_control(),rays=[ray_test(r,funcs) for r in rows]),indent=2))
