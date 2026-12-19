"""Test the regular endpoint for arbitrary strictly convex local Legendre shapes on the expanding side."""
import json
import numpy as np
import mpmath as mp
from scipy.optimize import minimize_scalar
from collapse_background import V,write

def evaluate(name,shape):
    mp.mp.dps=65;D=mp.mpf
    p=D('.16');T=D('1.01');v0=shape(0);B0=mp.diff(shape,0);L=T-1+B0;m=2*L-v0*p
    assert min(m,p,L,v0)>0
    def Fp(z):return mp.diff(shape,z)
    def Fpp(z):return mp.diff(shape,z,2)
    def vals(p,z,m):h=1-p*z;v=shape(z)-z*Fp(z);return h,v
    def zdot(p,z,m):
        h,v=vals(p,z,m)
        return (6*h*p*z+2*h*h+m-2*T+v*p-2*Fp(z))/(2*p+Fpp(z))
    def invtheta(p,z):h,v=vals(p,z,m);return 2*z/(2*h*z+v)
    def C(h,p,m,K):z=(1-h)/p;return h*h+K-T-m-p*shape(z)-h*Fp(z)
    rows=[]
    for z in map(D,['-.1','-.025','-.00625','-.0001','-.000001','0']):
        h,v=vals(p,z,m);B=Fp(z);J=Fpp(z);K=T+m+p*shape(z)+h*B-h*h
        pd=-3*h*p;md=-3*h*m;zd=zdot(p,z,m)
        hd=-pd*z-p*zd
        # Independent differential of the implicit Friedmann constraint as the local scale grows.
        ha=lambda a:mp.findroot(lambda hh:C(hh,p/a**3,m/a**3,K/a**2),h)
        hind=h*mp.diff(ha,D(1))
        Y=invtheta(p,z);Yd=mp.diff(lambda pp:invtheta(pp,z),p)*pd+mp.diff(lambda zz:invtheta(p,zz),z)*zd
        grad=h*Y+Yd-1+(K-3*m/2)*Y*Y
        G=3*v*v*(1+2*p/J)/(v+2*h*z)**2
        # Separate Raychaudhuri/charge characteristic. The derivative holds z and m fixed.
        cs=-J*mp.diff(lambda pp:zdot(pp,z,m),p)/(3*v)
        altY=lambda a:invtheta(p/a**3,(1-ha(a))/(p/a**3))
        grad2=h*Y+h*mp.diff(altY,D(1))-1+(K-3*m/2)*Y**2
        resid=max(abs(hd-hind),abs(grad-grad2),abs(grad/G-cs),abs(C(h,p,m,K)))
        assert resid<D('1e-50') and min(J,G,v,K)>0
        rows.append({k:float(vv) for k,vv in dict(z=z,h=h,p=p,m=m,K=K,J=J,G=G,F=grad,cs2=cs,charge_rate=zd,residual=resid).items()})
    expected=-Fpp(0)/(3*(2*p+Fpp(0)))
    assert abs(rows[-1]['F']+1)<1e-14 and abs(rows[-1]['cs2']-float(expected))<1e-14
    assert all(q['F']<0 and q['h']>1 for q in rows[-3:-1])
    print('FAMILY',name,'gradient',rows[-1]['F'],'sound',rows[-1]['cs2'],'positive-side',rows[-2]['cs2'],'residual',max(q['residual'] for q in rows),flush=True)
    return dict(shape=name,v0=float(v0),B0=float(B0),vacuum=float(T),grazing_density=float(L),rows=rows)
def main():
    D=mp.mpf;mp.mp.dps=65
    shapes={'quadratic':lambda z:D('.6')+D('.12')*z+D('.04')*z**2,
        'exponential':lambda z:D('.6')+D('.12')*z+D('.16')*(mp.exp(z)-1-z),
        'quartic':lambda z:D('.6')+D('.12')*z+D('.20')*z*z-D('.15')*z**3+D('.2')*z**4,
        'logcosh':lambda z:D('.6')+D('.12')*z+D('.015')*mp.log(mp.cosh(3*z))}
    write('family',{key:evaluate(key,sh) for key,sh in shapes.items()})
if __name__=='__main__':main()
