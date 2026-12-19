"""Constrained spherical homogeneous solutions, Legendre continuation and acoustic characteristics."""
from pathlib import Path
import json
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
V=Path(__file__).resolve().parents[1]
S=.3
def write(name,record):
    (V/'results'/('collapse-'+name+'.json')).write_text(json.dumps(record,allow_nan=False,separators=(',',':'))+'\n')
def bump(A,q=.25):
    if A<=0:return 0.,0.,0.
    x=q/A;b=np.exp(-x)
    return A*A*b,A*b*(2+x),b*(2+2*x+x*x)
def state(a,h,e,lam=0.,m0=.7,p0=.5,K=3,T=1):
    p=p0/a**3;m=m0/a**3;t=(h-1)/(2*p);v=2*S-4*e*t*t;A=1-h
    f,fp,fpp=bump(A);curv=K/a**2
    Hphi=2*S*p+2*e*A+e*A*A/p+lam*f
    rho=2*S*p+2*e+e/p*(1-h*h)+lam*(f+h*fp)
    constraint=h*h+curv-T-m-rho
    # dC/dtau=0, divide by h analytically, smooth at h=0 for every smooth bump.
    dh=(2*curv-3*(m+2*S*p)+3*e/p*(1-h*h))/(2*(1+e/p)+lam*fpp)
    dt=dh/(2*p)+3*h*t
    ans=dict(a=a,h=h,p=p,m=m,t=t,v=v,C=constraint,dh=dh,dt=dt,Hphi=Hphi)
    if lam==0:
        # G and F for curvature perturbations after gravity and dust constraints; regular rational form.
        denom=4*h*t-v;G=3*v*v*(p+e)/(e*denom**2) if e else np.inf
        dv=-8*e*t*dt;invtheta=4*t/denom
        invdot=(4*dt*denom-4*t*(4*dh*t+4*h*dt-dv))/denom**2
        F=h*invtheta+invdot-1+(curv-1.5*m)*invtheta**2
        cs=e*(24*p*t*t+4*h*t-4*dt-v)/(3*v*(p+e))
        ans.update(covariant=cs,curvature=F/G,Gs=G,Fs=F)
    return ans
def h_background(a,e,m0=.7,p0=.5,K=3,T=1):
    p=p0/a**3;cb=1+(m0/a**3+2*S*p+2*e+T-1-K/a**2)/(1+e/p)
    return np.sqrt(cb)
def run(e,lam=0.,m0=.7,p0=.5,K=3,T=1):
    first=.20;params=(e,lam,m0,p0,K,T)
    def rhs(_,y):a,h,phi=y;r=state(a,h,*params);return [a*h,r['dh'],r['v']]
    def crossing(_,y):return y[1]-1
    def halt(_,y):return y[1]
    def end(_,y):return y[1]+.7
    end.terminal=True
    sol=solve_ivp(rhs,(0,.9),[first,h_background(first,e,m0,p0,K,T),0.],events=[crossing,halt,end],
        rtol=4e-12,atol=2e-13,dense_output=True,method='DOP853',max_step=.002)
    assert sol.success and all(len(a)==1 for a in sol.t_events),(sol.message,sol.t_events)
    rows=[state(a,h,*params) for a,h,_ in sol.y.T];events=[state(*y[0,:2],*params) for y in sol.y_events]
    assert max(abs(v['C']) for v in rows)<2e-9
    q=events[0];pc=q['p'];matter=q['m'];v=2*S
    # Independent zero-velocity condition uses the Hamiltonian directly at h=0, including the bump.
    turn=brentq(lambda a:state(a,0,*params)['C'],.31,.39,xtol=1e-15)
    ccrit=e*(matter-2*(T-1+(2+S)*e))/(6*S*(pc+e)**2)
    result=dict(eps=e,lambda_bump=lam,events=events,tau=[float(t[0]) for t in sol.t_events],turnaround_radius_independent=turn,
        maximum_constraint=max(abs(v['C']) for v in rows),min_v=min(v['v'] for v in rows),charge_at_start=p0,critical_cs2=ccrit)
    if lam==0:
        mp.mp.dps=60;E,mu,P,Kv,Tv=map(lambda v:mp.mpf(str(v)),[e,m0,p0,K,T]);ss=mp.mpf('.3')
        def h2(a):p=P/a**3;return 1+(mu/a**3+2*ss*p+2*E+Tv-1-Kv/a**2)/(1+E/p)
        middle=mp.findroot(lambda a:h2(a)-1,(mp.mpf('.32'),mp.mpf('.34')))
        top=mp.findroot(h2,(mp.mpf('.34'),mp.mpf('.36')))
        gap=top-middle
        def time(u):
            if u<mp.mpf('1e-24'):return 2*mp.sqrt(gap/(-mp.diff(h2,top)))/top
            a=top-gap*u*u;return 2*gap*u/(a*mp.sqrt(h2(a)))
        delay=mp.quad(time,[0,1]);result['independent_delay']=float(delay)
        result['symbol_speed_max_difference']=max(abs(v['covariant']-v['curvature']) for v in rows)
        result['minimum_cs2']=min(v['covariant'] for v in rows)
        assert abs(result['tau'][1]-result['tau'][0]-float(delay))<2e-10
        assert result['symbol_speed_max_difference']<2e-11
        assert abs(q['covariant']-ccrit)<1e-12
    assert abs(turn-events[1]['a'])<2e-11
    return result
def control_speeds():
    # Read back actual flat CLASS perturbation coefficients on the bright side, with radiation in the geometry.
    rows={}
    for name in ('bridge','cold'):
        f=np.load(V/'inputs/clock-background'/(name+'.npz'));st=json.loads(str(f['stats']))
        b=dict(zip(f['bg_names'],f['background'].T));a=1/(1+f['z']);hs=st['H0']*np.sqrt(st['L']);h=b['H']/hs;dh=b['Hprime']/(a*hs**2)
        e=st['eps'];p=st['j0']/(2*a**3);t=(h-1)/(2*p);v=2*S-4*e*t*t;dt=dh/(2*p)+3*h*t
        native=b['cs2'];formula=e*(24*p*t*t+4*h*t-4*dt-v)/(3*v*(p+e))
        rel=abs(formula/native-1);rows[name]=dict(max_rel=float(rel.max()),present_rel=float(rel[0]),redshifts=len(a))
        assert rel.max()<2e-5
    return rows
def main():
    out={'families':{},'controls':control_speeds()}
    for e in (.1,.002,2e-8):
        for lam in (0.,.35,-.35):
            r=run(e,lam);out['families'][f'{e:g},{lam:g}']=r
            print('CHART',e,lam,r['events'][0]['a'],r['events'][1]['a'],r['tau'][1]-r['tau'][0],r['critical_cs2'],r.get('minimum_cs2'),flush=True)
    # At h=1 choose K/a^2 from the constraint, choose p independent of dust, and test the local threshold.
    e=.002;critical=2*(2+S)*e;checks=[]
    for m in (critical*.5,critical,critical*2):
        p=.10;K=m+2*S*p+2*e;q=state(1.,1.,e,m0=m,p0=p,K=K)
        checks.append(dict(m=m,p=p,K=K,dh=q['dh'],cs2=q['covariant'],C=q['C'],curvature=q['curvature']))
    assert checks[0]['cs2']<0<checks[2]['cs2'] and abs(checks[1]['cs2'])<1e-14
    out['threshold_test']=checks;write('chart',out)
if __name__=='__main__':main()
