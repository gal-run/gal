"""Causal homogeneous inverse response of a massive nonminimally coupled invariant de Sitter state."""
import argparse
import json
from pathlib import Path
import numpy as np
import mpmath as mp
from scipy.optimize import brentq
from retarded_spectrum import discrete,principal_density

THREE=mp.mpf(3)
def invariant(d):
    """Wick square 16π²Q/H², derivative w.r.t. t=m²/H² at fixed mass/coupling; ξ=-1."""
    t=12+d
    z=mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-d);low=d/z
    D=mp.digamma(z)+mp.digamma(low)-mp.log(t)
    dD=(mp.polygamma(1,low)-mp.polygamma(1,z))/(z-low)-1/t
    P=(d-2)*D+mp.mpf(40)/3
    return P,D+(d-2)*dD

def stationary_stress(d):
    P,_=invariant(d)
    return (12+d)*P-mp.mpf(1469)/15

def root_delta(e,w):
    seed=e/(32*mp.pi**2*(1-w))
    def f(d):
        t=12+d
        return 1-w*t/12-e*stationary_stress(d)/(192*mp.pi**2*t)
    return mp.findroot(f,(seed*.9,seed*1.1),solver='anderson',verify=False)

class Continuum:
    """Gauss–Legendre weights independent of the adaptive quadrature in the sphere control."""
    def __init__(self,D,order):
        x,g=np.polynomial.legendre.leggauss(order);ss=[];ws=[]
        breaks=(0,1,4,12,32,100,300,1000,3000,8192)
        for lo,hi in zip(breaks,breaks[1:]):
            l=(lo+hi)/2+(hi-lo)*x/2
            ws.extend((hi-lo)*g*np.array([principal_density(xi,D) for xi in l]));ss.extend(2.25+l*l)
        v=(x+1)/(2*breaks[-1]);ss.extend(2.25+1/v**2)
        ws.extend(g/(2*breaks[-1])/(8*np.pi**2*v**3))
        self.s=np.array(ss);self.w=np.array(ws)
    def correction(self,L,t,c):
        s=self.s
        return float(np.sum(self.w*(t-c*s)/(s*(s+4)*(s+L))))

class Response:
    def __init__(self,d,kappa,order=32):
        self.t=12+d;self.d=d;self.c=mp.mpf('-3.5')
        self.D=d/(mp.mpf('1.5')+mp.sqrt(mp.mpf('2.25')-d))
        self.s,self.r=discrete(self.D)
        self.a=mp.mpf(1469)/(1440*mp.pi**2)
        self.k=kappa
        P,dP=invariant(d)
        self.K0=(P-self.t*dP)/(192*mp.pi**2)
        self.R=self.r*(self.t-self.c*self.s)/(3*self.s*(self.s+4))
        self.reg=self.K0-self.R
        self.cont=Continuum(float(self.D),order)
    def inverse(self,L,zeta=0):
        L=mp.mpf(L)
        c0=self.cont.correction(float(L),float(self.t),float(self.c))
        Q=self.reg+self.R*self.s/(self.s+L)-L*mp.mpf(c0)/3
        return 1+self.k*(self.a-(self.t+self.c*L)*Q)-mp.mpf(zeta)*L
    def crossover(self,zeta=0):
        Lstar= -self.t/self.c
        if self.inverse(0,zeta)>=0 or self.inverse(Lstar,zeta)<=0:return None
        L=brentq(lambda x:float(self.inverse(x,zeta)),0,float(Lstar),xtol=5e-15,rtol=1e-15)
        return L,(np.sqrt(9+4*L)-3)/2

def sci(x,digits=14):return mp.nstr(x,digits)
def describe(mass,w,latest=False):
    e=mass**2;delta=root_delta(e,w);t=12+delta;k=e/t
    C=Response(delta,k);high=Response(delta,k,48)
    assert delta>0 and abs(1-w*t/12-e*stationary_stress(delta)/(192*mp.pi**2*t))<mp.mpf('1e-28')
    Lstar=-t/C.c
    # A separate derivative of the energy constraint. The mp derivative at tiny delta
    # needs a step much smaller than delta, specified by its own decimal precision.
    Sd=mp.diff(stationary_stress,delta,addprec=max(30,int(-mp.log10(delta))*4+40))
    static=1-k*(2*stationary_stress(delta)-t*Sd)/(192*mp.pi**2)
    assert abs(static-C.inverse(0))<mp.mpf('1e-25')*(1+abs(static))
    endpoint=1+k*C.a;assert abs(C.inverse(Lstar)-endpoint)<mp.mpf('1e-25')
    solution=C.crossover();assert solution
    lr,p=solution;other=high.crossover()
    assert abs(other[1]-p)<1e-10
    # The infrared limit follows from the coupled Klein-Gordon and Einstein constraints.
    s=1-w;classical=(mp.sqrt(9+96*s/(1+7*s))-3)/2
    classical_difference=abs(p-float(classical))
    rows=[]
    for zeta in [-1.,0.,.1,.25,.29,.3,1.]:
        v=C.crossover(zeta)
        rows.append(dict(beta3_times_H2_over_M2=zeta,inverse_endpoint=float(C.inverse(Lstar,zeta)),
                         sign_bracket_growth_exponent=None if v is None else v[1]))
    zcrit=endpoint/Lstar
    return dict(m_over_M=sci(mass),w=sci(w),delta=sci(delta),kappa=sci(k),composite_gap=sci(C.s),
                inverse_static=sci(static),inverse_trace_endpoint=sci(endpoint),trace_zero_L=sci(Lstar),
                trace_zero_p=float((mp.sqrt(9+4*Lstar)-3)/2),
                critical_beta3=sci(zcrit/k),critical_beta3_times_H2_over_M2=sci(zcrit),
                pole_L=lr,pole_growth_efolds_inverse=p,doubling_efolds=float(np.log(2)/p),
                homogeneous_scalar_limit=float(classical),difference_from_small_mass_limit=classical_difference,
                passes_uniform_classical_0p006_check=bool(classical_difference<.006),quadrature_growth_change=abs(other[1]-p),
                width_check={str(v):float(C.inverse(v)) for v in (.25,1.,2.,3.,3.35)},
                contact_terms=rows,late_reference=latest)
def run():
    v=Path(__file__).resolve().parents[1]
    inp=json.loads((v/'inputs/retarded-inputs.json').read_text())
    previous=json.loads((v/'results/massive-pole.json').read_text())['late_scale_comparison']
    with mp.workdps(95):
        grid=[describe(mp.mpf(m),mp.mpf(w)) for m in inp['m_over_M'] for w in inp['critical_source_fractions']]
    with mp.workdps(305):
        m=mp.mpf(previous['required_mass_eV'])/mp.mpf(previous['M_reduced_eV'])
        example=describe(m,mp.mpf(0),True)
    return dict(convention='p is a real Laplace growth rate in e-folds, L=p(p+3), beta3 is the coefficient of box R on the stress side, matched beta1=beta2=0.',grid=grid,late_scale_comparison=example,
                interpretation='A pole of the constrained homogeneous metric response for the specified free field and invariant state. Finite preparations and other finite local gravity terms can represent different systems.')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('path',nargs='?');a=parser.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(data)
    else:print(data,end='')
