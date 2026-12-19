"""A long-lived positive-sheet closed universe with an elliptic scalar principal part."""
import numpy as np
import mpmath as mp
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq,minimize_scalar
from collapse_background import V,S,write
def local(x,gamma,e):
    x=np.asarray(x);L=2*e;p=L/x**3;j=2*p;K=3*L*gamma/x**2;m=(1-S)*j
    Eminus=j/(j+L)*(j+L-K);h=np.sqrt(1+Eminus)
    # Conditioned formula avoids subtracting nearly equal H and Hstar.
    t=Eminus/((1+h)*j);v=2*S-4*e*t*t;dh=(2*K-3*j-3*e/p*Eminus)/(2*(1+e/p))
    dt=dh/(2*p)+3*h*t
    c=e*(24*p*t*t+4*h*t-4*dt-v)/(3*v*(p+e))
    invtheta=4*t/(4*h*t-v);vdot=-8*e*t*dt
    Q=3*v*v*(p+e)/(e*(4*h*t-v)**2)
    F=h*invtheta+(4*dt*(4*h*t-v)-4*t*(4*t*dh+4*h*dt-vdot))/(4*h*t-v)**2-1+(K-1.5*m)*invtheta**2
    return h,t,v,c,F/Q,Q
def exact_crossings(g):
    if g<1:return []
    if g==1:return [1.]
    return sorted(float(x.real) for x in np.roots([1.,0.,-3*g,2.]) if abs(x.imag)<1e-8 and x.real>0)
def windows(e,g):
    xs=np.geomspace(.015,24,2200)
    cs=local(xs,g,e)[3]
    zeros=[brentq(lambda z:local(z,g,e)[3],xs[i],xs[i+1],xtol=2e-14) for i in np.flatnonzero(cs[:-1]*cs[1:]<0)]
    cuts=[xs[0],*zeros,xs[-1]]
    neg=[(float(l),float(r)) for l,r in zip(cuts,cuts[1:]) if local(np.sqrt(l*r),g,e)[3]<0]
    return xs,cs,neg
def positive_witness(e,mu,hs):
    t0=1/40;g=1-2*t0-4*e*t0*t0;a_t=(mu/(4*e))**(1/3);K=6*e*a_t**2*g
    xs,cs,neg=windows(e,g);h,t,v,c,c2,Q=local(1.,g,e)
    exact=(44*e*t0*t0+4*t0-2*S)/(9*(2*S-4*e*t0*t0))
    assert len(neg)==1 and min(local(xs,g,e)[1])>0 and min(local(xs,g,e)[2])>0
    assert abs(c-exact)<1e-13 and abs(c-c2)<1e-13
    left,right=neg[0];xmin=minimize_scalar(lambda x:local(x,g,e)[3],bounds=(left,right),method='bounded').x
    integral=quad(lambda x:np.sqrt(max(0,-local(x,g,e)[3]))/(a_t*x*x*local(x,g,e)[0]),left,right,epsabs=1e-12)[0]
    delay=quad(lambda x:1/(x*local(x,g,e)[0]),left,right)[0]
    logr=quad(lambda x:1/(x*local(x,g,e)[0]),1/a_t,left)[0]
    def multipole(n):return np.sqrt(n*(n+2)*K)
    # Proper closed-universe scalar harmonics, and a WKB control on the interior where |cs| is finite.
    ncrit=int(np.ceil(-1+np.sqrt(1+(3/integral)**2/K)))
    lo=left+.2*(right-left);hi=right-.2*(right-left);interior=quad(lambda x:np.sqrt(-local(x,g,e)[3])/(a_t*x*x*local(x,g,e)[0]),lo,hi)[0]
    ode=[]
    for target in (9.,22.,45.):
        n=int(np.ceil(-1+np.sqrt(1+(target/interior)**2/K)));wave=multipole(n)
        def rate(x):return wave*np.sqrt(-local(x,g,e)[3])/(a_t*x*x*local(x,g,e)[0])
        # Principal normal-form test; different O(H) friction and dust mixing affect subleading finite-k growth.
        def rhs(x,y):return [y[1],rate(x)**2*y[0]]
        sol=solve_ivp(rhs,(lo,hi),[1.,rate(lo)],method='DOP853',rtol=3e-10,atol=1e-12)
        assert sol.success
        obs=np.log(sol.y[0,-1]);ode.append(dict(n=n,wkb=wave*interior,integrated=obs,relative=obs/(wave*interior)-1))
    assert abs(ode[-1]['relative'])<.02
    # Check the two independent reductions at finite positive t, away from the curvature coordinate pole.
    actual=local(xs,g,e);away=abs(4*actual[0]*actual[1]-actual[2])>.01
    err=float(max(abs(actual[3][away]-actual[4][away])));assert err<2e-9
    return dict(eps=e,gamma=g,a_touch_unit=a_t,curvature_over_Hstar2=K,mu=mu,at_x1=dict(t=float(t),h=float(h),cs2=float(c),exact=exact,Qs=float(Q)),
        negative_interval_x=[left,right],negative_interval_a=[a_t*left,a_t*right],redshifts=[1/(a_t*left)-1,1/(a_t*right)-1],
        Hstar_from_reference_a1=logr,Hstar_duration=delay,minimum_cs2=float(local(xmin,g,e)[3]),x_min=xmin,
        max_speed_disagreement=err,WKB_distance_Hstar_units=integral,n_min_3_efolds=ncrit,
        k_for_3_efolds_Mpc=3/integral*hs,three_efold_mode_Hubble_ratio_at_x1=multipole(ncrit)/(a_t*h),
        WKB_at_k_0p084=integral*.084/hs,interior_WKB=ode,
        x=xs[::12].tolist(),cs2=cs[::12].tolist(),reference_Hstar_per_Mpc=hs)
def main():
    import json
    ref=np.load(V/'inputs/clock-background/cold.npz');st=json.loads(str(ref['stats']))
    mu=st['j0'];hs=st['H0']*np.sqrt(st['L'])
    out={'witnesses':{},'curvature_sweep':{}}
    for e in (.1,.002,2e-8):
        w=positive_witness(e,mu,hs);out['witnesses'][f'{e:g}']=w
        def minc(g):
            grid=np.geomspace(.015,24,900);y=local(grid,g,e)[3]
            ix=np.flatnonzero((y[1:-1]<y[:-2])&(y[1:-1]<=y[2:]))+1
            candidates=[(float(y[-1]),float(grid[-1]))]
            for j in ix:
                opt=minimize_scalar(lambda x:local(x,g,e)[3],bounds=(grid[j-1],grid[j+1]),method='bounded',options={'xatol':1e-12})
                candidates.append((float(opt.fun),float(opt.x)))
            return min(candidates)
        # High-frequency sign in the late-time trough (early-time sound tends to zero from above).
        onset=brentq(lambda g:minc(g)[0],.15,1.,xtol=1e-11)
        rows=[]
        for g in (0.,.6,onset,.91,w['gamma'],1.,1.015,1.18):
            xs,cs,interval=windows(e,g);cross=exact_crossings(g)
            rows.append(dict(gamma=g,late_trough=minc(g),zeros=interval,contacts=cross,contact_cs2=[float(local(x,g,e)[3]) for x in cross],minimum_h=float(min(local(xs,g,e)[0]))))
        out['curvature_sweep'][f'{e:g}']=dict(first_gradient_zero_gamma=onset,checks=rows)
        print('WITNESS',e,w['gamma'],w['at_x1'],w['negative_interval_a'],w['minimum_cs2'],w['k_for_3_efolds_Mpc'],w['WKB_at_k_0p084'],onset,flush=True)
    write('return',out)
if __name__=='__main__':main()
