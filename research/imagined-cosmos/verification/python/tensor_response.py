"""Exercise every sign branch using the full subtracted spin-two spectral integral."""
import argparse
import json
from pathlib import Path
import mpmath as mp
import numpy as np
from scipy.optimize import brentq
from retarded_response import Response,root_delta
from tensor_spectrum import quadrature

def study(m,label,prec):
    with mp.workdps(prec):
        d=root_delta(m*m,mp.mpf(0));t=12+d;k=m*m/t;g=Response(d,k)
        D4=float(g.inverse(4));s,w=quadrature(float(mp.sqrt(mp.mpf('2.25')-d)),60)
        rate=16*np.pi**2*float(k);measure=w/(s*s*(s-2))
        def J(L):return np.sum(measure/(s+L))
        def dmoment(L):return np.sum(measure*s/(s+L)**2)
        rows=[]
        for zeta,mark in ((0.,'zero contact'),(.49,'below transition'),(D4/4,'endpoint equality'),(.6,'above transition'),(1.,'unit contact')):
            A=0. if mark=='endpoint equality' else D4-4*zeta
            if A>=0:
                if A==0:L=4.
                else:L=brentq(lambda v:float(g.inverse(v,zeta)),0,4)
                p=2*L/(3+np.sqrt(9+4*L))
                rows.append(dict(case=mark,zeta=zeta,scalar_endpoint=A,sector='scalar',p=p,L=L,curvature_of_resonant_mode_over_H2=30 if A==0 else None))
                continue
            for fac in (0.,.5,.505,1.,10.):
                b=-A*fac;T0=A+2*b
                if fac==.5:T0=0.
                def T(L):return A+(L+2)*(b+rate*L*J(L))
                row=dict(case=mark,zeta=zeta,b=b,scalar_endpoint=A,tensor_at_zero=T0)
                if T0<0:
                    row.update(sector='negative massless residue',residue=1/T0)
                elif T0==0:
                    coeff=2*(-A/4+rate*dmoment(0))
                    row.update(sector='double massless pole',inverse_quadratic_coefficient=coeff)
                    assert coeff>0
                else:
                    L=brentq(T,-2,0,xtol=1e-14)
                    p=2*L/(3+np.sqrt(9+4*L))
                    derivative=L*(L+2)*(-A/(L+2)**2+rate*dmoment(L))
                    residual=abs(T(L))
                    assert -2<L<0 and -1<p<0 and derivative<0 and residual<2e-12*(1+abs(b))
                    row.update(sector='negative massive residue',L=L,p=p,m2_over_H2=-L,
                               inverse_slope=derivative,residue=1/derivative,normalized_to_massless=T0/derivative,residual=residual)
                rows.append(row)
        return dict(state=label,xi=-1,w=0,exceptional_inverse_at_no_contact=D4,rows=rows,
                    spectral_integral_at_minus_one=float(J(-1)),max_direct_quadrature_in_gap=float(J(-2)))
def run():
    path=Path(__file__).resolve().parents[1]
    v=json.loads((path/'results/massive-pole.json').read_text())['late_scale_comparison']
    with mp.workdps(330):m=mp.mpf(v['required_mass_eV'])/mp.mpf(v['M_reduced_eV'])
    studies=[study(m,'nominal late scale',300),study(mp.mpf('.01'),'one percent Planck mass',90),study(mp.mpf(1),'Planck-mass stress test',80)]
    # R + positive R² has a positive trace inverse and a healthy scalaron in this local example.
    controls=[]
    for alpha in (0.,.01,.3):
        D0=1.;D4=1+48*alpha;T0=D4
        controls.append(dict(einstein_plus_R2_alpha_times_kappa=alpha,static_scalar_inverse=D0,massless_residue=1/T0,
                             scalaron_mass_over_H_squared=1/(12*alpha) if alpha else None))
    return dict(studies=studies,healthy_local_controls=controls,interpretation='Negative-residue exchange and a tachyonic growth rate are distinct failures. A sub-Higuchi pole can decay in this homogeneous time coordinate.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();data=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(data)
    else:print(data,end='')
