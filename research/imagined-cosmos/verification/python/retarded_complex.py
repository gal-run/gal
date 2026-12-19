"""Count poles of the *full* analytic response when a local curvature term hides real crossings.

Arb bounds cover an entire coefficient interval. A direct complex spectral evaluation
and winding number independently exercise the poles for representative values.
"""
import argparse,json
from pathlib import Path
from flint import arb,ctx
import mpmath as mp
import numpy as np
from scipy.optimize import root
from retarded_balls import at_state
from retarded_response import Response,root_delta

def count_enclosure(pair,upper):
    d,t,k,c,s,R,reg,W,a=at_state(pair,'0','.79128777','.79128786','contour',internal=True)
    A=R*s
    coeff0=(1+k*a-k*t*reg)*s-k*t*A
    coeff1=1+k*a-k*t*reg-k*c*reg*s-k*c*A
    coeff2=-k*c*reg
    # P(L)=-24+(8-ζs)L-ζL². Rectangle 0 < Re L < 40, |Im L|<40.
    # Stieltjes support s_cont >=9/4, so its analytic transform is bounded on the closed half-plane.
    radius=arb(57);Z=7/s if upper=='gap' else arb(upper)
    slope=8-Z*s
    full_error=abs(coeff0+24)+abs(coeff1-8)*radius+abs(coeff2)*radius**2+k/3*(t+abs(c)*radius)*radius*(s+radius)*(abs(c)+t/arb('2.25'))*W
    small=(arb(12)/Z).sqrt()
    lower_im=slope*small
    assert slope>arb('.999999') and full_error<12 and full_error<lower_im and full_error<56
    assert Z>=arb('.25') and 40**2/4-8*40-24==56
    return dict(max_zeta=Z.str(15),max_beta3=(Z/k).str(15),min_polynomial_im_axis_small_y=12,
                min_polynomial_im_axis_large_y=lower_im.str(15),min_polynomial_outer_edges=56,
                global_error_on_contour=full_error.str(16),number_of_right_half_L_plane_zeros_with_multiplicity=2,
                spectrum_gap=s.str(17))
def direct(R,zeta):
    k,t,c,s=map(float,(R.k,R.t,R.c,R.s))
    A=R.R*R.s
    b0,b1,b2=map(float,((1+R.k*R.a-R.k*R.t*R.reg)*R.s-R.k*R.t*A,
                  1+R.k*R.a-R.k*R.t*R.reg-R.k*R.c*R.reg*R.s-R.k*R.c*A,-R.k*R.c*R.reg))
    def F(z):
        sc=R.cont.s
        J=np.sum(R.cont.w*(t-c*sc)/(sc*(sc+4)*(sc+z)))
        return b0+(b1-zeta*s)*z+(b2-zeta)*z*z+k/3*(t+c*z)*z*(s+z)*J
    corners=[-40j,40-40j,40+40j,40j,-40j]
    path=np.concatenate([np.linspace(v,w,801)[:-1] for v,w in zip(corners,corners[1:])]+[[-40j]])
    values=np.array([F(z) for z in path]);steps=np.angle(values[1:]/values[:-1]);winding=np.sum(steps)/(2*np.pi)
    assert abs(winding-2)<1e-8 and np.max(abs(steps))<np.pi/2
    roots=[]
    if abs(zeta-2/3)>1e-8:
        for init in np.roots([b2-zeta,b1-zeta*s,b0]):
            fun=lambda u:np.array([F(complex(*u)).real,F(complex(*u)).imag])
            sol=root(fun,[init.real,init.imag],tol=1e-11)
            l=complex(*sol.x);p=(-3+np.sqrt(9+4*l))/2
            assert abs(F(l))<2e-11 and p.real>0
            roots.append(dict(L_real=l.real,L_imag=l.imag,p_real=p.real,p_imag=p.imag,residual=abs(F(l))))
    return dict(zeta=zeta,winding=float(winding),maximum_phase_increment=float(max(abs(steps))),roots=roots)
def run():
    v=Path(__file__).resolve().parents[1];old=json.loads((v/'results/massive-pole.json').read_text())['late_scale_comparison']
    pair=(old['required_mass_eV'],old['M_reduced_eV'])
    enc=count_enclosure(pair,'gap');moderate=count_enclosure(('.01','1'),'10')
    with mp.workdps(320):
        e=(mp.mpf(pair[0])/mp.mpf(pair[1]))**2;d=root_delta(e,mp.mpf(0));R=Response(d,e/(12+d))
        cases=[direct(R,z) for z in (.25,.3,2/3,1.,10.,100.)]
    return dict(nominal_late_scale=enc,one_percent_Planck=moderate,zero_source=True,
                real_endpoint_covers='all zeta <= 1/4 for the two states; overlap at 1/4',
                contour_covers='1/4 <= zeta <= max_zeta, full retarded determinant with local beta3 in the stated scheme',
                direct_complex_checks=cases,
                scope='No stability verdict for coefficients above the certified interval. Other effective-action terms, quantum gravity, other states and order reduction define different systems.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();s=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(s)
    else:print(s,end='')
