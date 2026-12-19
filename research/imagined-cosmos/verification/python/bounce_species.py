"""Uniform Gibbs entropy bound for any product of free conformal scalars, Weyl fermions and photons."""
import json
import math
from fractions import Fraction
import mpmath as mp
import numpy as np
from scipy.optimize import brentq
from bounce_maxwell import modes, wind

CASIMIR={'scalar':1/240,'weyl':17/960,'maxwell':11/120}

def direct(key,beta):
    n=np.arange(1,max(100,math.ceil(95/beta)),dtype=float)
    if key=='maxwell':return modes(beta)
    if key=='scalar':
        energy=n;g=n*n;sign=1
    else:
        energy=n+.5;g=2*n*(n+1);sign=-1
    q=np.exp(-beta*energy)
    return float(-sign*(g@np.log1p(-sign*q))),float((energy*g)@(q/(1-sign*q)))

def winding(key,beta):
    q=mp.exp(-mp.mpf(beta))
    if key=='maxwell':return wind(beta)[0]
    vals=[]
    for j in range(1,int(mp.ceil(98/beta))+1):
        v=q**j
        if key=='scalar':val=v*(1+v)/(1-v)**3
        else:val=(-1)**(j+1)*4*v**mp.mpf('1.5')/(1-v)**3
        vals.append(val/j)
    return mp.fsum(vals)

def optimum(counts):
    def free(b):
        return sum(n*(direct(k,b)[0]-b*CASIMIR[k]) for k,n in counts.items())
    beta=brentq(free,.5,8.,xtol=1e-14)
    L=U=E0=0
    individual=[]
    for k,n in counts.items():
        l,u=direct(k,beta);c=CASIMIR[k]
        L+=n*l;U+=n*u;E0+=n*c
        individual.append((n*(u+c),3*(beta*u+l)/(16*(u+c))))
    ratio=3*(beta*U+L)/(16*(U+E0))
    assert abs(ratio-3*beta/16)<3e-15
    assert abs(ratio-sum(a*b for a,b in individual)/sum(a for a,_ in individual))<3e-15
    return dict(counts=counts,beta=beta,sharp_hemisphere_max=ratio,zero_point=E0)

def main():
    mp.mp.dps=70
    beta=Fraction(21,5); q=Fraction(1,65)
    exp_lower=sum(beta**j/math.factorial(j) for j in range(12))
    assert exp_lower>65
    upper={'scalar':q*(1+q)/(1-q)**4,
           'weyl':4*q*Fraction(1,8)/(1-q)**3,
           'maxwell':2*q*q*(3-q)/((1-q)**3*(1-q*q))}
    c0={'scalar':Fraction(1,240),'weyl':Fraction(17,960),'maxwell':Fraction(11,120)}
    rows=[]
    for k in c0:
        l,u=direct(k,float(beta));bound=upper[k]
        x=optimum({k:1})
        l2=winding(k,float(beta))
        assert l<float(bound)<float(beta*c0[k]) and abs(l/float(l2)-1)<1e-14
        rows.append(dict(species=k,logZ_at_witness=l,rational_upper=str(bound),beta_E0=float(beta*c0[k]),
                         maximum=x))
    mixtures=[optimum(v) for v in ({'scalar':6,'weyl':4,'maxwell':1},
              {'scalar':1,'weyl':200,'maxwell':3},{'scalar':130,'weyl':1,'maxwell':1},
              {'scalar':600,'weyl':400,'maxwell':100})]
    sharp=max(x['maximum']['sharp_hemisphere_max'] for x in rows)
    assert all(x['sharp_hemisphere_max']<=sharp for x in mixtures)
    assert abs(mixtures[0]['sharp_hemisphere_max']-mixtures[-1]['sharp_hemisphere_max'])<1e-14
    print(json.dumps(dict(witness_beta=float(beta),rational_exp_lower=str(exp_lower),universal_rational_upper=63/80,
                         sharp_uniform_max=sharp,species=rows,mixtures=mixtures,
                         interpretation='Independent free modes. Physical singlet projection can only lower the fixed-beta partition function at the same vacuum energy.'),
                    indent=2))
if __name__=='__main__':main()
