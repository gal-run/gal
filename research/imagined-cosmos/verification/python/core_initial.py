"""Growing initial data in a radius tied to the exactly conserved material rest mass."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import betainc
V=Path(__file__).resolve().parents[1]
S=.3
def read(tag):return json.loads((V/'results'/tag).read_bytes())
def write(tag,data):
    (V/'results'/('core-'+tag+'.json')).write_text(json.dumps(data,allow_nan=False,separators=(',',':'))+'\n')
def witness(width):
    return read('collapse-return.json')['witnesses'][f'{width:g}']
def taper(u):
    return 1-betainc(5,5,np.clip(u,0.,1.))
def shape(r,L,transition=1.):
    return taper((r/L-1)/transition)
def annulus(r,L,transition=1.):
    z=np.clip(r/L-(1+transition),0,1);return (4*z*(1-z))**5
def mean_ball(r,f):
    """Integrate a regular even field against 3 r² dr, using exact polynomial quadrature on each interval."""
    cs=CubicSpline(np.r_[-r[:2][::-1],r],np.r_[f[:2][::-1],f]);lo=np.r_[0.,r[:-1]]
    nodes,weights=np.polynomial.legendre.leggauss(3);points=lo[:,None]+(r-lo)[:,None]*(nodes+1)/2
    return np.cumsum(1.5*(r-lo)*((points**2)*cs(points)*weights).sum(axis=1))/r**3
def local(b,K,m0,p0,e):
    ratio=(m0+2*S*p0+2*e*b**3-K*b)/(1+e*b**3/p0)
    h=np.sqrt(1+ratio/b**3);t=ratio/(2*p0*(1+h));v=2*S-4*e*t*t
    return h,t,v
def phase(b,K,m0,p0,e):
    x,w=np.polynomial.legendre.leggauss(32);x=(x+1)/2
    b,K,m0,p0=np.broadcast_arrays(b,K,m0,p0);h,t,v=local(b[...,None]*x*x,K[...,None],m0[...,None],p0[...,None],e)
    return np.sum(w*v/(x*h),axis=-1)
def common_bang(ai,K,m0,p0,e,mu):
    target=phase(ai,0.,(1-S)*mu,mu/2,e)
    b=ai*((m0+2*S*p0)/mu)**(1/3)*np.ones_like(K)
    for _ in range(5):
        h,t,v=local(b,K,m0,p0,e);b-=((phase(b,K,m0,p0,e)-target)*b*h/v)
    return b
def build(g):
    r=g.r;ai=g.a0;e=g.e;mu=g.mu;L=g.L;u=r/L
    if g.profile=='uniform':F=np.ones_like(r)
    elif g.profile=='flat':F=np.zeros_like(r)
    else:F=shape(r,L,g.edge)
    K=g.K0*F;comp=annulus(r,L,g.edge) if g.profile=='core' else np.zeros_like(r)
    if min(1-r*r*K)<=0:raise ValueError('Requested areal chart extends beyond the equator')
    exterior=r>=(2+g.edge)*L
    # Charge in an outer ring compensates its own stress and any imposed core entropy. Material rest mass labels stay fixed.
    cvol=(r**3*mean_ball(r,comp))[-1]
    amp=-g.entropy*(r**3*mean_ball(r,F))[-1]/cvol if cvol else 0.
    hb,tb,vb=local(ai,0.,(1-S)*mu,mu/2,e);pb=mu/(2*ai**3)
    db=mu/ai**3/(1+hb)+2*e*tb
    for outer in range(4):
        delta=g.entropy*F+amp*comp;enc=mean_ball(r,delta)
        pe=mu*(1+enc)/2;me=mu*(1-S)*np.ones_like(r)
        b=common_bang(ai,K,me,pe,e,mu);Rp=b+r*g.grad(b);A=Rp/np.sqrt(1-r*r*K)
        m=(1-S)*mu/(b*b*Rp);p=mu*(1+delta)/(2*b*b*Rp)
        dh_seed=local(b,K,me,pe,e);dB=(dh_seed[0]-1)+2*e*dh_seed[1]
        # The integrated Hamiltonian + momentum constraints at zero tilt. Subtract the exact flat integrand to measure tiny tails.
        flat_integrand=ai**3*db*db/(pb+e)
        for _ in range(7):
            bar=dB+r*b/(3*Rp)*g.grad(dB);integrand=b*b*Rp*bar**2/(p+e)-flat_integrand
            integral=mean_ball(r,integrand)
            B2minus=mu*(1+S*enc)/b**3-K/b**2+2*e+e*(integral+flat_integrand)/b**3
            dB=B2minus/(1+np.sqrt(1+B2minus))
        exc=(S*mu*enc+e*integral)*r**3
        residual=exc[-1]
        if outer<3 and cvol:amp-=residual/(S*mu*cvol)
    bar=dB+r*b/(3*Rp)*g.grad(dB);t=bar/(2*(p+e));vol=A*b*b
    P=p*vol;M=m*vol
    exact=(1-S)*mu/np.sqrt(1-r*r*K)
    age_error=max(abs(phase(b,K,me,pe,e)/phase(ai,0.,(1-S)*mu,mu/2,e)-1))
    proof={'initial_mass_label_relative':float(np.max(abs(M/exact-1))),'common_phase_relative':float(age_error),
           'compensating_fractional_charge':float(amp),'outer_mass_tail_over_core_mass':float(residual/(mu*L**3)),
           'exterior_angular_rate_relative':float(max(abs(dB[exterior]/db-1))) if np.any(exterior) and g.profile!='uniform' else None}
    assert np.min(p)>0 and np.min(m)>0 and min(Rp)>0 and proof['initial_mass_label_relative']<2e-14
    if cvol:assert abs(residual/(mu*L**3))<2e-10
    return np.array([b,K,dB,t,P,M,np.zeros_like(r)]),proof
