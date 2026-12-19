"""Causal futures with identical observable histories and positive acceleration for all future time."""
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp
from scipy.special import expit
from galaxy_profiles import store
def main():
    k=.55;X=2.;mp.mp.dps=65
    def weight(x):
        if x<=1:return 0.
        if x>=2:return 1.
        y=x-1
        return expit(1/(1-y)-1/y)
    def g(x,branch):
        one=k/(1+k*x);two=k/(1+k*x/2)
        return one if branch=='A' else one+weight(x)*(two-one)
    common=[]
    for branch in ['A','B']:
        sol=solve_ivp(lambda x,y:[g(x,branch),np.exp(-y[0])],(0,X),[0.,0.],rtol=5e-13,atol=2e-14,method='DOP853',dense_output=True)
        common.append(sol.sol(np.linspace(0,1,101)))
        if branch=='B':logU,dist=sol.y[:,-1]
    C=np.exp(logU)/(1+k*X/2)**2;total=dist+2/(C*k*(1+k*X/2))
    mt=mp.mpf('.55')
    def gm(x):
        z=x-1;p=mt/(1+mt*x);q=mt/(1+mt*x/2)
        if z<=0:return p
        if z>=1:return q
        return p+(q-p)/(1+mp.exp(1/z-1/(1-z)))
    # Independent quadrature and a high-order Chebyshev antiderivative of g in the transition.
    from numpy.polynomial import Chebyshev
    x=Chebyshev.interpolate(lambda y:np.array([float(gm(q)) for q in y]),140,domain=[1,2]).integ(lbnd=1)
    from scipy.integrate import quad
    D1=np.log1p(k)/k;integral=quad(lambda z:np.exp(-x(z))/(1+k),1,2,epsabs=2e-14)[0]
    C2=(1+k)*np.exp(x(2))/(1+k)**2
    total2=D1+integral+2/(C2*k*(1+k))
    identical=float(np.max(abs(common[0]-common[1])));assert identical<5e-10 and abs(total-total2)<5e-10
    xs=[0.,1.,2.,5.,10.,50.,100.,1000.]
    curves=[]
    for z in xs:
        if z<=2:
            w=solve_ivp(lambda x,y:[g(x,'B'),np.exp(-y[0])],(0,max(z,1e-12)),[0.,0.],method='DOP853',rtol=5e-13,atol=1e-14)
            B=float(w.y[1,-1]) if z else 0.
        else:B=total-2/(C*k*(1+k*z/2))
        curves.append(dict(log_a=z,A=float(np.log1p(k*z)/k),B=B,q_A=-g(z,'A'),q_B=-g(z,'B')))
    destination=5.;xarr=float(np.expm1(k*destination)/k)
    store('horizon',dict(k=k,shared_until_a=float(np.e),H0_units='distance c/H0; same H0 and q0',finite_reach=total,independent=total2,uniform_p2_reach=2/k,
         largest_checked_common_error=identical,example_destination=destination,arrival_log_a_unbounded=xarr,curves=curves))
    print('HORIZONS',total,total2,identical,xarr)
if __name__=='__main__':main()
