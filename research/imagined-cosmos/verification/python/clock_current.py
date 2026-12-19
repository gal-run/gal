"""Check the pointwise shift charge and quantify loss of linear control before shell crossing."""
from itertools import product
import json
import mpmath as mp
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import brentq
from scipy.special import spherical_jn
from clock_lapse import PAIRS,grid,transfer,interp,state,power,V
def tensors():
    # Flat normal coordinates at a freely falling event, arbitrary field gradient and Hessian.
    mp.mp.dps=60;rng=np.random.default_rng(52571);eta=mp.diag([-1,1,1,1]);worst=mp.mpf(0)
    for _ in range(96):
        arr=lambda shape:np.round(rng.normal(size=shape),7).tolist()
        v=mp.mpf(str(rng.uniform(.05,.59)));sp=mp.matrix(arr(3));n=mp.matrix([mp.sqrt(1+mp.fdot(sp,sp)),*sp])
        grad=-v*n;A=mp.matrix(arr((4,4)));H=(A+A.T)/2;DX=-H*grad
        proj=eta+n*n.T;exp=-sum(proj[i,j]*H[i,j] for i,j in product(range(4),repeat=2))/v
        box=sum(eta[i,i]*H[i,i] for i in range(4));hs=mp.mpf('.71');gx=mp.mpf('.4')/mp.sqrt(mp.mpf('.6')-v)/v**2;kx=-3*hs*v*gx
        covector=eta*n;current=(kx-gx*box)*grad-gx*eta*DX
        charge=(covector.T*current)[0];aim=v*v*gx*(exp-3*hs)
        spatial=(mp.eye(4)+n*covector.T)*current
        correct=-gx*proj*DX
        worst=max(worst,abs(charge-aim),*(abs(x) for x in spatial-correct))
    assert worst<mp.mpf('1e-45');return {'hessians':96,'digits':60,'max_abs_error':float(worst)}
def turnaround():
    # Exact dust+Lambda separate-universe comparison. Units H_Lambda=1, m=1, kappa=3.
    mp.mp.dps=60;m=mp.mpf(1);kap=mp.mpf(3);a0=m/kap
    at=mp.findroot(lambda a:a**3-kap*a+m,(mp.mpf('.32'),mp.mpf('.37')))
    gap=at-a0
    def f(u):
        a=at-gap*u*u
        return 2*mp.sqrt(gap*a/(kap-a*a-a*at-at*at))
    dt=mp.quad(f,[0,1]);assert dt>0
    return dict(m=1,kappa=3,a_first_expansion_equals_Hstar=float(a0),a_turnaround=float(at),Hstar_delta_proper_time=float(dt))
def filters(m,kind):
    z,k,T,r,b=transfer(m,'fine');_,_,S,_,_=transfer(PAIRS[m],'fine')
    x=np.geomspace(.001,.084,1201);lx=np.log(x);p=state(m,x,kind)
    ar=interp(k,T[0],x);br=interp(k,S[0],x)
    spec=np.stack([2.1e-9*(x/.05)**-.035*power(g,h,p)/u**2 for g,h,u in zip(ar,br,r)])
    c=cumulative_trapezoid(spec,lx,axis=1,initial=0)
    now=np.sqrt(c[0]);today=now[-1]
    kcrit=float(np.exp(np.interp(1.,now,lx))) if today>=1 else None
    rms=np.sqrt(c[:,-1]);sel=np.flatnonzero((rms[:-1]-1)*(rms[1:]-1)<0)
    cross=[float(z[i]+(1-rms[i])*(z[i+1]-z[i])/(rms[i+1]-rms[i])) for i in sel]
    h=grid(m)[1]['H0']*299792.458/100
    def smooth(R):
        y=x*R/h;win=3*spherical_jn(1,y)/y if R>0 else np.ones_like(y)
        return float(np.sqrt(np.trapezoid(spec[0]*win*win,lx)))
    rr=brentq(lambda R:smooth(R)-1,0,200) if today>1 else None
    return dict(z=z.tolist(),rms=rms.tolist(),kcrit=kcrit,z_crossings=cross,
        spherical_tophat_Rcrit_Mpc_over_h=rr,cutoff_rms={str(v):float(np.interp(np.log(v),lx,now)) for v in (.015,.025,.042,.056,.070,.084)},
        top_hat_rms_at_R_Mpc_over_h={str(v):smooth(v) for v in (0,8,15,30,50,100)})
def patches():
    # Two homogeneous timelike patches with charge j=a^-3*j0 and the algebraic Friedman equation.
    # All parameters are in units of their common de Sitter scale. Both clocks are synchronized at a=1/2.
    from scipy.integrate import solve_ivp
    sets=[(.45,.3),(.65,.60),(.30,.16)]
    e=.002;s=.3
    def Ht(a,j0,bare):
        j=j0/a**3
        # h^2 = 1 + bare/a^3 + s*j - 2*eps*(2*t + j*t^2 - 1); h=1+j*t.
        D=j*j+2*e*j;B=2*j+4*e;C=-bare/a**3-s*j-2*e
        t=-2*C/(B+np.sqrt(B*B-4*D*C));return 1+j*t,t
    def one(par):
        def ode(phi,y):
            a=y[0];h,t=Ht(a,*par);v=2*s-4*e*t*t
            return [a*h/v]
        u=np.linspace(0,.19,21);sol=solve_ivp(ode,(0,.19),[.5],rtol=1e-11,atol=1e-13,t_eval=u)
        assert sol.success
        h,t=Ht(sol.y[0],*par);v=2*s-4*e*t*t;return h,t,v
    b=one(sets[0]);samples=[];err=0
    for par in sets[1:]:
        h,t,v=one(par);chi=t/b[1];r=2*e*b[1]**2/s;n=b[2]/v-1
        got=r*chi**2*(1-r)/(1-r*chi**2)
        err=max(err,float(max(abs(n+r-got))));samples.append(dict(j0=par[0],dust=par[1],n_min=float(min(n)),n_max=float(max(n))))
    assert err<1e-13;return dict(clock_interval=[0,.19],reference=sets[0],alternatives=samples,exact_sheet_max_error=err)
def main():
    ret=dict(tensors=tensors(),patches=patches(),turnaround=turnaround(),filters={})
    for m in PAIRS:
        for typ in ('adiabatic','smooth'):
            q=filters(m,typ);ret['filters'][m+'-'+typ]=q;print('CONTROL',m,typ,q['kcrit'],q['z_crossings'],q['spherical_tophat_Rcrit_Mpc_over_h'],q['cutoff_rms'],flush=True)
    print('LOCAL',ret['tensors'],ret['patches'],ret['turnaround'],flush=True)
    (V/'results/clock-current.json').write_text(json.dumps(ret,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
