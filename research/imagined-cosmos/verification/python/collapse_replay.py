"""A 65-digit independent constraint differentiation at general curved states and physical input hashes."""
from hashlib import sha256
import json,random
import mpmath as mp
from collapse_background import V,write

def main():
    rng=random.Random(18392);mp.mp.dps=65;u=lambda lo,hi:mp.mpf(str(rng.uniform(lo,hi)));worst=mp.mpf(0);cases=0
    for i in range(120):
        p=u(.03,2);h=u(.72,1.3);m=u(.06,3);e=u(.00001,.01);s=mp.mpf('.3');T=u(1.,1.5);z=(1-h)/p
        F=lambda z:2*s+2*e*z+e*z*z
        B=lambda z:2*e*(1+z)
        def energy(pp,hh):zz=(1-hh)/pp;return pp*F(zz)+hh*B(zz)
        K=T+m+energy(p,h)-h*h
        def H(a):
            pp=p/a**3
            return mp.sqrt(1+(m/a**3+2*s*pp+T-1+2*e-K/a**2)/(1+e/pp))
        def zeta_recip(a):
            hh=H(a);zz=(1-hh)/(p/a**3);vv=2*s-e*zz*zz
            return 2*zz/(2*hh*zz+vv)
        v=2*s-e*z*z
        if v<=0 or abs(2*h*z+v)<mp.mpf('.02'):continue
        Y=zeta_recip(1);G=3*v*v*(1+p/e)/(2*h*z+v)**2;curv=(h*Y+h*mp.diff(zeta_recip,mp.mpf(1))-1+(K-3*m/2)*Y**2)/G
        def local(pp):
            hh=1-pp*z
            return (6*hh*pp*z+2*hh**2+m-2*T+v*pp-2*B(z))/(2*pp+2*e)
        current=-2*e/(3*v)*mp.diff(local,p)
        q=abs(current-curv);worst=max(worst,q);cases+=1
    assert cases>=100 and worst<mp.mpf('1e-52')
    paths=['inputs/clock-background/'+n+'.npz' for n in ['cold','bridge']]
    paths+=['results/clock-sky.json']
    pins={n:sha256((V/n).read_bytes()).hexdigest() for n in paths}
    write('replay',dict(random_seed=18392,accepted=cases,digits=65,max_discrepancy=float(worst),inputs=pins))
    print('REPLAY',cases,float(worst),len(pins))
if __name__=='__main__':main()
