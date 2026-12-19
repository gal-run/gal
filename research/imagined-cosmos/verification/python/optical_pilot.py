import numpy as np
from local_horizon_pantheon import read_data
from scipy.linalg import cho_factor,cho_solve
from scipy.optimize import differential_evolution, minimize
from scipy.stats import chi2
d,c=read_data();z,zh,mag=d['zcmb'],d['zhel'],d['mb'];a=1/(1+z)
L=cho_factor(c);one=np.ones(len(z));v=cho_solve(L,one);gl=lambda n:np.polynomial.legendre.leggauss(n)
nodes,weights=gl(48);h=(1-a)/2;u=1-h[:,None]*(1+nodes)
def go(x,full=False):
 D,P,F=x
 v2=1+(u-1)*(2*D+P*(u+1)-F/2*(u+1)*(u*u+1))
 if min(v2.ravel())<1e-10:return 10000+max(0,-v2.min())*1e3
 out=h*((1/np.sqrt(v2))@weights)
 r=mag-5*np.log10(out*(1+zh));o=float(v@r/v.sum());r-=o
 return (float(r@cho_solve(L,r)),o,out) if full else float(r@cho_solve(L,r))
for B in [[(1e-8,2),(1e-7,3),(.01,3)],[(1e-7,2),(.01,4),(.5,5)],[(1e-6,2),(1e-6,4),(1e-8,5)],[(.08,2),(.01,4),(.001,3)]]:
 op=differential_evolution(go,B,seed=341,tol=1e-8,popsize=8,maxiter=110,polish=True)
 print('FIT',op.x,op.fun,'limit',chi2.ppf(.99,40),flush=True)
