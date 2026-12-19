"""Eliminate the homogeneous ADM lapse for a trace-free shear at fixed scalar clock."""
import json
import mpmath as mp
from clock_lapse import grid,PAIRS,V
def control(m):
    mp.mp.dps=80
    cv=lambda x:mp.mpf(str(x))
    q,st,_,_=grid(m);H=1/mp.sqrt(cv(st['L']));e=cv(st['eps']);s=cv(st['s']);j=cv(st['j0'])
    t=(H-1)/j;v=2*s-4*e*t*t;r=1-v/(2*s)
    k=lambda x:-2*e+2*mp.sqrt(e*(2*s-x))
    un=lambda N:(N-H)*k(v/N)-H**2/N
    rho=mp.diff(un,1);f=lambda N:un(N)-N*rho
    d2=mp.diff(f,1,2);direct=(1-H)*v*v*mp.diff(k,v,2)-2*H*v*mp.diff(k,v)-2*H**2
    assert abs(d2-direct)<mp.mpf('1e-55')*max(abs(d2),1)
    u=r*mp.mpf('1e-12')*min(1,abs(d2))
    effective=lambda N:f(N)+u/(3*N)
    pred=u/(3*d2);n=mp.findroot(lambda x:mp.diff(effective,1+x),(0,pred))
    actual=(effective(1+n)-f(1)-u/3)/u**2
    expect=-1/(18*d2);err=abs(actual/expect-1)
    assert err<mp.mpf('1e-9')
    return dict(F_second=float(d2),quartic_shear_coefficient=float(expect),constraint_relative=float(abs(n/pred-1)),
        eliminated_action_relative=float(err),dimensionless_shear_squared=float(u),dimensionless_bare_density=float(rho),higher_lapse=[float(mp.diff(f,1,k)) for k in (3,4)])
def main():
    out={m:control(m) for m in PAIRS};print('ADM',out)
    (V/'results/clock-constraint.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
