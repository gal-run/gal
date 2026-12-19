"""Directed Arb enclosures for the actual stationary branch and the full sign test.

Numerical approximations choose trial endpoints only. The tests that accept them
use Arb balls, positive spectral support and the analytic spherical tail bound.
"""
import argparse,json
from pathlib import Path
from flint import arb,acb,ctx
import mpmath as mp
from retarded_response import invariant

def suggested(m,w):
    with mp.workdps(460):
        e=m**2;seed=e/(32*mp.pi**2*(1-w))
        def f(x):
            d=x*seed;t=12+d;P,_=invariant(d);return 1-w*t/12-e*(P-mp.mpf(1469)/(15*t))/(192*mp.pi**2)
        x=mp.findroot(f,(mp.mpf('.9'),mp.mpf('1.1')))
        return mp.nstr(seed*x,420)

def moments(d):
    t=12+d;hi=arb('1.5')+(arb('2.25')-d).sqrt();D=d/hi
    pair=hi.digamma()+D.digamma()-t.log()
    tri=(acb(D).polygamma(1).real-acb(hi).polygamma(1).real)/(hi-D)-1/t
    P=(d-2)*pair+arb(40)/3
    return D,P,pair+(d-2)*tri

def at_state(m,w,p0,p1,label,internal=False):
    ctx.prec=1856
    with mp.workdps(460): mm=mp.mpf(m[0])/mp.mpf(m[1]);ww=mp.mpf(w);guess=suggested(mm,ww)
    e=(arb(m[0])/arb(m[1]))**2;wq=arb(w);pi=arb.pi();tol=arb('1e-290')
    lo=arb(guess)*(1-tol);hi=arb(guess)*(1+tol);d=lo.union(hi)
    def bg(x):
        _,P,_=moments(x);return 1-wq*(12+x)/12-e*(P-arb(1469)/(15*(12+x)))/(192*pi**2)
    assert bg(lo)<0 and bg(hi)>0
    t=12+d;k=e/t;D,P,dP=moments(d);s=2*D*(3-2*D)
    deriv=-wq/12-e*(dP+arb(1469)/(15*t**2))/(192*pi**2)
    assert deriv>0 and d>0 and d<arb(1)/16
    r=(arb('1.5')-D).gamma()**2*D.gamma()**2/(4*pi**(arb(5)/2)*(arb('1.5')-2*D).gamma()*(2*D).gamma())
    vol=8*pi**2/3;N=512
    def edge(n):
        return arb((n+1)*(n+2)*(n+3)*(2*n+4)**2)/(6*(n*(n+3)+d)**2*((n+1)*(n+4)+d)**2)
    W=sum((edge(n) for n in range(N)),arb(0))/(4*vol)-r/(s*(s+4))
    W=W.union(W+1/(12*vol*(N-1)**2));assert W>0
    c=arb('-3.5');a=arb(1469)/(1440*pi**2);Q0=(P-t*dP)/(192*pi**2);R=r*(t-c*s)/(3*s*(s+4))
    if internal:return d,t,k,c,s,R,Q0-R,W,a
    def inverse(p):
        L=p*(p+3);C=t+c*L;assert C>0
        reg=Q0-R;Qatom=reg+R*s/(s+L)
        low=-c*W;high=(-c+C/(arb('2.25')+L))*W
        return 1+k*(a-C*(Qatom-L*low.union(high)/3))
    left=inverse(arb(p0));right=inverse(arb(p1));static=1+k*(a-t*Q0)
    assert static<0 and left<0 and right>0 and 1+k*a>0,(label,str(left)[:180],str(right)[:180])
    critical=(1+k*a)/(-t/c)/k
    return dict(state=label,mass_numerator=m[0],mass_denominator=m[1],w=w,arb_precision_bits=ctx.prec,
                delta_candidate=guess,relative_radius='1e-290',mass_root_unique_within_bracket=True,
                stationary_slope=static.str(15),continuum_weight=W.str(18),
                growth_interval=[p0,p1],left_inverse=left.str(16),right_inverse=right.str(16),
                upper_contact_coefficient=critical.str(14),all_endpoint_signs_certified=True)
def run():
    v=Path(__file__).resolve().parents[1]
    o=json.loads((v/'results/massive-pole.json').read_text())['late_scale_comparison']
    return dict(tool='python-flint 0.8.0; Arb real/complex ball arithmetic',states=[
        at_state(('1','1'),'0','.79059','.79062','unit mass'),
        at_state(('.01','1'),'0','.79128777','.79128779','one percent Planck mass'),
        at_state(('.01','1'),'.5','.71735562','.71735564','half critical source'),
        at_state((o['required_mass_eV'],o['M_reduced_eV']),'0','.7912878474779199','.7912878474779201','nominal late scale')])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args();s=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(s)
    else:print(s,end='')
