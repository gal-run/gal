"""Inflation, late conformal distances, and primordial gravitational waves for the exact event-horizon prescription."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import hankel1, h1vp
from horizon_inventory import LIGHT, COEFF

class Late:
    def __init__(self,m,h,c=COEFF):
        self.m=m;self.h=h;self.c=c;self.r=4.18e-5/h**2;self.o=1-m-self.r
        def rhs(n,state):
            o=state[0];a=np.exp(n);mf=self.m*a;rf=self.r/(self.r+mf)
            E=a**-2*np.sqrt((self.r+mf)/(1-o))
            return [o*(1-o)*(1+2*np.sqrt(max(o,0))/c+rf),-LIGHT/(100*h*a*E)]
        self.sol=solve_ivp(rhs,(0,-33),[self.o,0.],method='DOP853',rtol=3e-11,atol=[1e-15,2e-9],dense_output=True)
        assert self.sol.success
        self.de0=c*LIGHT/(100*h*np.sqrt(self.o))
        self.chipost0=float(self.sol.sol(-33)[1]+LIGHT/(100*h)*np.exp(-33)/np.sqrt(self.r))
        self.post=self.chipost0+self.de0
        self.chistar=float(self.sol.sol(-np.log(1091))[1])
    def values(self,n):
        a=np.exp(n);o,chi=self.sol.sol(n);fr=self.r/(self.r+self.m*a)
        E=a**-2*np.sqrt((self.r+self.m*a)/(1-o))
        eps=(1-o)*(1.5+.5*fr)+o*(1-np.sqrt(np.maximum(o,0))/self.c)
        return E,eps,chi
    def report(self):
        return dict(Omega_m=self.m,h=self.h,Omega_r=self.r,Omega_horizon=self.o,
          early_to_today_Mpc=self.chipost0,event_today_Mpc=self.de0,post_Mpc=self.post,
          last_scattering_Mpc=self.chistar,Omega_horizon_at_a_1em9=float(self.sol.sol(np.log(1e-9))[0]),
          scalar_fractional_k_precision_for_1pct_rho=.005*self.de0/self.post)
class Inflation:
    def __init__(self,c=COEFF):
        self.c=c
        def rhs(n,state):
            y=np.exp(state[0]);return [1-1/np.hypot(y,c)]
        self.s=solve_ivp(rhs,(27,-170),[np.log1p(np.exp(27))],rtol=1e-12,atol=1e-13,method='DOP853',dense_output=True)
        assert self.s.success
    def vals(self,n):
        y=np.exp(self.s.sol(n)[0]);L=np.hypot(y,self.c);E=L/y
        return E,(self.c/L)**2*(1-1/L)
    def crossing(self,k,x):
        return brentq(lambda n:n+np.log(self.vals(n)[0])-np.log(k/x),-166,26)
    def spectrum(self,k,xstart=86,canonical=False):
        n=self.crossing(k,xstart);end=self.crossing(k,1e-5)
        E,e=self.vals(n);s=xstart/(1-e);nu=(3-e)/(2*(1-e))
        B=np.sqrt(np.pi*s/2)*hankel1(nu,s)
        Bs=B/(2*s)+np.sqrt(np.pi*s/2)*h1vp(nu,s)
        if canonical:init=[B,-xstart*Bs]
        else:
            factor=k*np.exp(-n);init=[factor*B,-factor*(B+xstart*Bs)]
        def rhs(t,Y):
            E,ep=self.vals(t);X=k*np.exp(-t)/E
            if canonical:return [Y[1],-(1-ep)*Y[1]-(X*X-(2-ep))*Y[0]]
            return [Y[1],-(3-ep)*Y[1]-X*X*Y[0]]
        sol=solve_ivp(rhs,(n,end),np.array(init,dtype=complex),method='DOP853',rtol=3e-9,atol=2e-12)
        assert sol.success
        amp=abs(sol.y[0,-1])*(k*np.exp(-end) if canonical else 1.)
        return float(amp**2)
def run():
    m=json.loads(Path('results/inventory-fit.json').read_text())['fits']['event']
    late=Late(m['raw_anchors']['Omega_m'],m['raw_anchors']['h']);l=late.report()
    L2=Late(m['raw_joint']['Omega_m'],m['raw_joint']['h']).report()
    infl=Inflation();cases=[]
    for k in [.012,.022,.04,.08,.15,.3,.6,1.,2.,3.,5.,10.,30.,100.,600.]:
        p=infl.spectrum(k);v=infl.spectrum(k,156,True)
        cases.append(dict(k_Dpost=k,h_power=p,v_power=v,relative_check=abs(p/v-1)))
    err=max(x['relative_check'] for x in cases);assert err<.001,err
    num=np.log(cases[1]['h_power']/cases[0]['h_power'])/np.log(cases[1]['k_Dpost']/cases[0]['k_Dpost'])
    K2=brentq(lambda k:infl.spectrum(k)-2.,.2,50.,xtol=.00001)
    t=6-2*COEFF
    eps_bounds=[]
    for ep in (.001,.01,.03,.1):
        O=brentq(lambda o:o*(1-np.sqrt(o)/COEFF)-ep,0,1)
        threshold=COEFF/np.sqrt(O)-1/(1-ep)
        eps_bounds.append(dict(eps_cap=ep,Omega_max=O,min_k_Dpost=threshold,min_k_Mpc=threshold/l['post_Mpc'],
          min_projected_ell=threshold*l['last_scattering_Mpc']/l['post_Mpc']))
    cut=[]
    for ri in (1e-3,1e-5,1e-8,1e-10):
        n=brentq(lambda n:np.log(infl.vals(n)[0]*ri),-150,15)
        k=np.exp(n)/ri
        cut.append(dict(HI_over_reduced_Mpl=ri,k_Dpost_at_planck_H=k,
                     k_Mpc_at_limit=k/l['post_Mpc'],IR_fraction_relative_to_K_1_if_pure_power=k**t))
    return dict(coefficient=COEFF,late_from_anchors=l,late_from_joint=L2,
      early_tensor_tilt=-2*(COEFF-1),numerical_IR_tilt=num,IR_integral_power=t,
      IR_decade_fraction=10**-t,IR_ten_decades_fraction=10**(-10*t),epsilon_floor_at_Omega1=1-1/COEFF,
      analytic_bounds=eps_bounds,spectrum=cases,max_independent_relative_error=err,
      twice_plateau_k_Dpost=K2,twice_plateau_k_Mpc=K2/l['post_Mpc'],twice_plateau_projected_ell=K2*l['last_scattering_Mpc']/l['post_Mpc'],
      high_curvature=cut,
      assumptions='Inflationary vacuum constant, exact future-horizon relation during inflation, flat Einstein tensor dynamics, adiabatic short-wave state, abrupt transition to radiation at very large a H_I Dpost/c. Late background calibrated for illustrating k in Mpc, not a prediction of the present acceleration. A k-to-ell projection is a scale only.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
