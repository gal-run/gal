"""Forward radial velocity fields for confined rolling clocks and common-bang GR dust."""
from pathlib import Path
import argparse, json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.stats import qmc
from core_initial import S, annulus, build, common_bang, local, mean_ball, shape, witness
from core_sphere import Core

V=Path(__file__).resolve().parents[1]
C=299792.458
CAL=witness(2e-8)
H=CAL['reference_Hstar_per_Mpc']
MU=CAL['mu']
RGRID=np.linspace(0,5.5,221)
def store(name,obj):
    (V/'results'/('flow-'+name+'.json')).write_text(json.dumps(obj,allow_nan=False,separators=(',',':'))+'\n')
def tilted(g,velocity):
    if velocity==0:return build(g)
    r,ai,e,mu,L=g.r,g.a0,g.e,g.mu,g.L
    F=shape(r,L,g.edge);K=g.K0*F;ring=annulus(r,L,g.edge);cvol=(r**3*mean_ball(r,ring))[-1]
    # Smooth compact odd radial proper velocity at the initial scalar time.
    u=velocity/C*np.sqrt(np.e)*(r/L)*np.exp(-.5*(r/L)**2)*F
    W=np.hypot(1,u);G=np.sqrt(1-r*r*K)
    amp=-g.entropy*(r**3*mean_ball(r,F))[-1]/cvol
    hb,tb,_=local(ai,0.,(1-S)*mu,mu/2,e)
    flat=ai**3*(hb-1+2*e*tb)**2/(mu/(2*ai**3)+e)
    for outer in range(6):
        delta=g.entropy*F+amp*ring;enc=mean_ball(r,delta)
        pe=mu*(1+enc)/2;me=mu*(1-S)
        b=common_bang(ai,K,me,pe,e,mu);Rp=b+r*g.grad(b);A=Rp/G
        if min(Rp)<=0 or min(1+delta)<=0:raise ValueError('initial chart or charge')
        p=mu*(1+delta)/(2*b*b*Rp);M=me/G;P=p*A*b*b;U=A*u
        Sd=M*U/(A*b*b)
        hs,ts,_=local(b,K,me,pe,e);B=hs-1+2*e*ts
        for _ in range(8):
            bar=B+r*b/(3*Rp)*(g.grad(B)-1.5*Sd)
            chi=mean_ball(r,b*b*Rp*bar**2/(p+e)-flat)
            excess=(S*mu*enc+e*chi+me*mean_ball(r,W-1)+mean_ball(r,b**3*r*(1+B)*Sd))
            square=(mu+excess+e*flat)/b**3-K/b**2+2*e
            B=square/(1+np.sqrt(1+square))
        tail=excess[-1]*r[-1]**3
        if outer<5:amp-=tail/(S*mu*cvol)
    bar=B+r*b/(3*Rp)*(g.grad(B)-1.5*Sd);t=bar/(2*(p+e))
    if abs(tail/(mu*L**3))>3e-9:raise ValueError('initial compensation')
    return np.array([b,K,B,t,P,M,U]),dict(outer_mass_tail_over_core_mass=float(tail/(mu*L**3)))
def clock(L,amp,entropy,kick,edge,n=96,scheme='constrained',width=2e-8,dt=.016):
    q=witness(width);g=Core(n,H*L,width,q['mu'],CAL['curvature_over_Hstar2']*amp,extent=max(4.2,edge+2.35),scheme=scheme,edge=edge,entropy=entropy,dt=dt)
    row=dict(family='clock',radius=L,curvature=amp,entropy=entropy,initial_km_s=kick,edge=edge,n=n,scheme=scheme,width=width)
    x=np.log(g.a0);steps=0
    try:
        Y,ini=tilted(g,kick);v0=g.rate(Y,True)
        row.update(tail=ini['outer_mass_tail_over_core_mass'],initial_H=float(max(abs(v0['Hsub']))))
        y=np.r_[Y.ravel(),g.L*np.array([.5,1,1.65]),[0.,0.,0.]]
        use=g.r<g.L*(g.extent-.18)
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            while True:
                z=g.rate(y[:7*n].reshape(7,n),True)
                if not all(np.all(np.isfinite(z[k])) for k in ('t','ct','rad','Hsub')):raise ValueError('nonfinite')
                bad=next((k for k in ('t','ct','rad') if min(z[k][use])<=0),None)
                if bad:raise ValueError(bad)
                if x>=-1e-13:break
                a=np.exp(x);hb=np.sqrt(1+g.mu/a**3);nb=2*S/(2*S-4*width/(1+hb)**2)
                vmax=max(max((z['N']/z['A']*(abs(z['drift'])+np.sqrt(np.maximum(z['rad'],0))))[use]),max(abs(z['red'][use])),1e-12)
                st=min(-x,dt,.21*g.dr*hb*nb/vmax)
                if st<1e-8 or steps>28000:raise ValueError('stiff')
                f=g.evaluate;k1=f(x,y);k2=f(x+st/2,y+st*k1/2);k3=f(x+st/2,y+st*k2/2);k4=f(x+st,y+st*k3)
                y+=st*(k1+2*k2+2*k3+k4)/6;x+=st;steps+=1
        u=z['tilt_u'];R=z['R']/H
        vel=C*(np.hypot(1,u)*z['hperp']*z['R']+u*z['Rp']/z['A']);zmax=R[use][-1]
        exterior_rate=C*H*np.sqrt(1+g.mu)
        if abs(vel[use][-1]-exterior_rate*zmax)>1.:raise ValueError('exterior mismatch')
        pred=np.interp(RGRID,np.r_[0,R[use]],np.r_[0,vel[use]])
        pred[RGRID>zmax]=RGRID[RGRID>zmax]*exterior_rate
        row.update(status='regular',v=np.round(pred,6).tolist(),H_residual=float(max(abs(z['Hsub'][use]))))
    except (FloatingPointError,ValueError,AssertionError) as exc:row['status']=str(exc) or 'initial constraints'
    row.update(a=float(np.exp(x)),steps=steps);return row
def designs():
    seed=[(L,k,0.,0.,1.) for L in (.8,1.25,1.7,2.4,3.3) for k in (0.,40.,80.,120.,155.,200.)]
    for L,k,f,v,e in qmc.Sobol(5,scramble=True,seed=20261129).random_base2(6):
        seed.append((.72+2.95*L,275*k, .36*(f-.5),600*(v-.5),.58+1.04*e))
    seed.extend([(1.5,60.,0.,v,1.) for v in (-1000.,-100.,100.,1000.)])
    return seed
def gr_grid():
    """A common proper bang time fixes initial b(K) before integrating across turnaround."""
    ai=.002;age=2*np.arcsinh(1/np.sqrt(MU))/3;ti=2*np.arcsinh(ai**1.5/np.sqrt(MU))/3
    def evolve(kk):
        b=common_bang(ai,kk,(1-S)*MU,MU/2,0.,MU)
        vel=np.sqrt(b*b+MU/b-kk);n=len(kk)
        def rhs(t,y):return np.r_[y[n:],y[:n]-.5*MU/y[:n]**2]
        def event(t,y):return min(y[:n])-.015
        event.terminal=True;event.direction=-1
        sol=solve_ivp(rhs,(ti,age),np.r_[b,vel],events=event,method='DOP853',atol=3e-12,rtol=8e-11)
        return sol.t[-1],sol.y[:,-1]
    def safe(top):return abs(evolve(np.array([top]))[0]-age)<1e-11
    lo,hi=.6,4.
    for _ in range(24):
        mid=(lo+hi)/2
        if safe(mid):lo=mid
        else:hi=mid
    kk=np.linspace(0,lo*.9999,901);tt,state=evolve(kk);assert abs(tt-age)<2e-11
    b,vel=np.split(state,2);assert abs(b[0]-1)<3e-7
    bfun=PchipInterpolator(kk,b);vfun=PchipInterpolator(kk,vel);rows=[]
    for L in np.geomspace(.55,5.8,16):
        r=np.linspace(0,max(7,L*3.7),801)
        for edge in (.65,1.,1.45):
            for k in np.linspace(0,kk[-1],40):
                kr=k*shape(r,L,edge);R=r*bfun(kr);vd=C*H*r*vfun(kr)
                if np.min(np.diff(R))<=0:continue
                rows.append(dict(family='GR',radius=float(L),K=float(k),edge=edge,v=np.round(np.interp(RGRID,R,vd),6).tolist()))
    store('gr',dict(radius=RGRID.tolist(),max_curvature=float(kk[-1]),age=age,tabulation=dict(K=kk[::15].tolist(),b=b[::15].tolist(),bdot=vel[::15].tolist()),rows=rows))
    print('GR',len(rows),kk[-1],age,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage');a.add_argument('--n',type=int,default=96);a.add_argument('--start',type=int,default=0);a.add_argument('--end',type=int,default=10000);args=a.parse_args()
    if args.stage=='gr':gr_grid()
    else:
        rows=[]
        for i,pars in enumerate(designs()[args.start:args.end],args.start):
            row=clock(*pars,n=args.n);row['index']=i;rows.append(row)
            if i%8==0:print('CLOCK',i,row['status'],row['steps'],flush=True)
            store(args.stage,dict(radius=RGRID.tolist(),rows=rows))
