"""Dimensionless Klein–Gordon stress on de Sitter, with the finite m²R coefficient explicit."""
import argparse
import json
import math
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.special import digamma as binary_digamma

def stress_components(t,xi=0):
    t,xi=mp.mpf(t),mp.mpf(xi)
    shift=12*xi-2
    nu=mp.sqrt(mp.mpf(9)/4-t-12*xi)
    # Rationalization protects the small complementary-series argument.
    plus=mp.mpf(3)/2+nu
    minus=(t+12*xi)/plus
    D=mp.re(mp.digamma(plus)+mp.digamma(minus))-mp.log(t)
    p=t*(t+shift)
    local=(-12*xi+mp.mpf(4)/3)*t+mp.mpf(1)/15-(shift**2)/2
    return D,p,local

def stress(t,xi=0,alpha=0):
    D,p,local=stress_components(t,xi)
    return p*D+local-3*mp.mpf(alpha)*t

def paper_g(t):
    y=t-mp.mpf(9)/4
    return (2*mp.re(mp.digamma(mp.mpf(3)/2+1j*mp.sqrt(y)))-mp.log(y+mp.mpf(9)/4)
            +48/(4*y+1)*(-29/(45*(4*y+9))+mp.mpf(1)/9))

def independent_d(t,xi=0,n=32,order=12):
    # Shift both arguments by n and use the independently generated Euler–Maclaurin series.
    t,xi=mp.mpf(t),mp.mpf(xi)
    h=t+12*xi
    b=h+n*(n+3);a=2*n+3
    powers=[mp.mpf(2),a/b]
    for k in range(2*order):powers.append((a*powers[-1]-powers[-2])/b)
    d=mp.log1p((12*xi+n*(n+3))/t)-powers[1]/2
    d-=sum(mp.bernpoly(2*k,0)*powers[2*k]/(2*k) for k in range(1,order+1))
    return d-sum((2*j+3)/(h+j*(j+3)) for j in range(n))

def output():
    mp.mp.dps=115
    cases=[]
    for k in ('.00001','.0625','.5','1','2','2.25','4','8','100','1000','1e6','1e10','14691200000002.25','1e16','1e24'):
        t=mp.mpf(k);D,P,L=stress_components(t);s=P*D+L
        independent=P*independent_d(t)+L
        cases.append(dict(t=k,stress=float(s),t_stress=float(t*s),raw_eq12=None if t==2 else float(s/(t*(t-2))),
                          independent_absolute_difference=float(abs(s-independent))))
        assert abs(s-independent)<mp.mpf('1e-25')*(1+abs(s))
    t=mp.mpf('14691200000002.25');s=stress(t);g=paper_g(t);assert abs(g-s/(t*(t-2)))<mp.mpf('1e-95')
    tf=float(t);z=1.5+1j*math.sqrt(tf-2.25)
    d64=2*binary_digamma(z).real-np.log(tf)
    precision=[]
    for prec in (16,25,40,60,90,115):
        with mp.workdps(prec):
            q=mp.mpf('14691200000002.25');precision.append(dict(decimal_digits=prec,g=mp.nstr(paper_g(q),24)))
    return dict(convention='t=m²/H², Λgeom=3H²; stress is coefficient of g_ab in 64π² T_ab/H⁴, at ξ=α=0',
                reported_y='1.46912e13',paper_ratio_mass2_over_lambda='4.89707e12',reported_g='-9.23706e-14',
                quoted=dict(t=str(t),g=mp.nstr(g,60),stress=mp.nstr(s,60),t_stress=mp.nstr(t*s,60),
                            normalized_limit='74/63',alpha_to_force_a_zero=mp.nstr(s/(3*t),45),
                            scipy_binary64_g=float(d64+(4*tf/3-29/15)/(tf*(tf-2))),precision=precision),
                values=cases)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('path',nargs='?');args=parser.parse_args()
    body=json.dumps(output(),indent=2)+'\n'
    if args.path:Path(args.path).write_text(body)
    else:print(body,end='')
