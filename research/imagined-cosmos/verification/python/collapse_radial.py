"""Einstein, dust and scalar-charge evolution in spherical scalar-clock coordinates, before shell crossing."""
from pathlib import Path
import argparse,json,time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from collapse_background import S,V
def grow(a,K,e):
    # Simultaneous big-bang time in the long-wavelength dust limit; include exact finite-width homogeneous dynamics.
    x,w=np.polynomial.legendre.leggauss(40);x=(x+1)/2;w=w/2;u=a*x*x
    age0=2*np.arcsinh(a**1.5)/3
    mu=1+.6*a*K
    for _ in range(6):
        m=mu[:,None];j=m/u**3;f=j/(j+2*e);D=m+u**3-K[:,None]*u*f
        dD=1-K[:,None]*u*2*e*u**3/(m+2*e*u**3)**2
        age=2*a**1.5*((w*x*x)/np.sqrt(D)).sum(axis=1)
        der=-a**1.5*(w*x*x*dD/D**1.5).sum(axis=1)
        mu-=(age-age0)/der
    p=mu/(2*a**3);h=np.sqrt(1+2*p-K/a**2/(1+e/p));return h+e*(h-1)/p,mu
class Radial:
    def __init__(self,n,L,e,a0=.035,extent=5.,K0=3.,profile='compact',reltol=.8,scheme='free'):
        self.n=n;self.L=L;self.e=e;self.a0=a0;self.extent=extent;self.K0=K0;self.reltol=reltol
        self.fl=np.linspace(0,L*extent,n+1);self.dr=self.fl[1];self.r=(self.fl[1:]+self.fl[:-1])/2
        self.cell=np.diff(self.fl**3)/3;self.profile=profile;self.scheme=scheme
    def grad(self,y,odd=False):
        ex=np.r_[(-1 if odd else 1)*y[1::-1],y,y[-1:-3:-1]*(-1 if odd else 1)]
        return (ex[:-4]-8*ex[1:-3]+8*ex[3:-1]-ex[4:])/(12*self.dr)
    def lap_radial(self,y):
        ex=np.r_[y[1::-1],y,y[-1:-3:-1]]
        return (-ex[:-4]+16*ex[1:-3]-30*y+16*ex[3:-1]-ex[4:])/(12*self.dr**2)+2*self.grad(y)/self.r
    def momentum_projection(self,b,bar,dust):
        # Integrate (R^3 B_perp)'=(R^3)' B_bar+1.5 R^3 S_m,r from a regular center.
        r=self.r;lo=self.fl[:-1];hi=self.fl[1:];q=b**3*(self.grad(bar)-1.5*dust)/r;dq=self.grad(q)
        def inner(x):
            moment=(x**5-lo**5)/5
            return (q-r*dq)*moment+dq*(x**6-lo**6)/6
        integral=np.r_[0.,np.cumsum(inner(hi))[:-1]]+inner(r)
        return bar-integral/(r*b)**3
    def average(self,y):return np.r_[y[0],(y[1:]+y[:-1])/2,y[-1]]
    def gradient_faces(self,y):return np.r_[0,np.diff(y)/self.dr,0]
    def initial(self):
        r=self.r;a=self.a0;e=self.e;y=r/self.L
        if self.profile=='homogeneous':K=np.zeros_like(r)+self.K0
        else:
            K=np.zeros_like(r);i=y<3;K[i]=self.K0*np.exp(-y[i]**2/(2*(1-(y[i]/3)**2)))
        B,mu=grow(a,K,e);bar=B+r*self.grad(B)/3
        W=1/.5*.7+2*S
        C=(K+r*self.grad(K)/3)/a**2+B*B+2*r*B*self.grad(B)/3-1-2*e
        discr=(C+W*e)**2-4*W*e*(bar-1)**2
        p=(C-W*e+np.sqrt(discr))/(2*W);m=1.4*p
        t=(bar-1)/(2*(p+e));volume=a**3/np.sqrt(1-r*r*K)
        return np.array([np.full(self.n,a),K,B,t,p*volume,m*volume,np.zeros_like(r)]),mu
    def geo(self,Y):
        b,K,B,t,P,M,U=Y;r=self.r;e=self.e
        Rp=b+r*self.grad(b);Gam=np.sqrt(1-r*r*K);A=Rp/Gam;vol=A*b*b;p=P/vol;u=U/A;W=np.sqrt(1+u*u);m=M/(vol*W)
        h=1+2*p*t
        if self.scheme=='constrained':B=self.momentum_projection(b,h+2*e*t,M*U/vol)
        ht=B-2*e*t;hr=3*h-2*ht
        v=2*S-4*e*t*t;N=2*S/v;tr=self.grad(t);logNr=8*e*t*tr/v;k=-2*e+4*e*t
        return b,K,B,t,P,M,U,Rp,Gam,A,vol,p,u,W,m,h,ht,hr,v,N,tr,logNr,k
    def rate(self,Y,diagnostics=False):
        r=self.r;e=self.e
        b,K,B,t,P,M,U,Rp,G,A,vol,p,u,W,m,h,ht,hr,v,N,tr,lnN,k=self.geo(Y);R=b*r
        red=N*U/(A*A*W);Srad=M*U/vol
        Dt=(18*t*p*h-(hr*hr+2*ht*ht)-1.5*(m*(1+2*u*u)-2+v*p+2*k)+8*e/v*(tr/A)**2)/(6*(p+e))
        dB=N*(-1.5*ht*ht-K/(2*b*b)+G/(A*R)*lnN-1.5*(m*u*u-1+k))
        dK=-2*N*G*b/(r*A)*(ht*lnN-2*e*tr+1.5*Srad)
        # Fluxes are outward per coordinate area and scalar-clock time. Boundary flux at r=0 vanishes.
        scalar=-4*e/3*self.average(N*vol/(v*A*A))*self.gradient_faces(t)
        dust=self.average(M)*self.average(red);dust[0]=dust[-1]=0.
        dP=-np.diff(self.fl**2*scalar)/self.cell;dM=-np.diff(self.fl**2*dust)/self.cell
        if self.scheme=='constrained':
            # Point-value method independent of the free ADM finite-volume scheme. Enclosed budgets are tested separately.
            coeff=4*e/3*N*vol/(v*A*A)
            dP=coeff*self.lap_radial(t)+self.grad(coeff)*tr
            f=M*red;dM=-self.grad(f,odd=True)-2*f/r
        dU=-self.grad(N*W)
        if diagnostics:
            # Analytic R^(3)/6 for Gamma^2=1-r^2 K: K/(3b^2)+(2K+rK')/(3b Rp).
            R3=K/(3*b*b)+(2*K+r*self.grad(K))/(3*b*Rp)
            C=R3+(2*hr*ht+ht*ht)/3-1-m*W*W-v*p+k
            Cm=2*(self.grad(B)-(Rp/R)*(hr-ht))-3*Srad
            # Principal metric in local scalar orthonormal frame.
            amp=e/(3*v*(p+e));cr=amp*(8*(3*h-hr-1.5)*t-4*Dt-v);ct=amp*(8*(3*h-ht-1.5)*t-4*Dt-v);drift=-4*amp*tr/A
            # Regular central estimate of matter divergence and its moving shell's angular expansion.
            mater=ht+u*G/(W*R)
            mexp=3*h*W+(U*dU/N/A**2-u*u*hr)/W+(self.grad(red*vol/N*W,odd=True)+2*red*vol/N*W/r+lnN*red*vol/N*W)/vol
            return dict(angular_defect=(Y[2]-B)/(1+abs(B)),C=C,Crel=C/(1+abs(R3)+m*W*W+abs(v*p-k)+hr*hr+ht*ht),
                Mrel=Cm/(1+abs(self.grad(B))+abs(Rp/R*(hr-ht))+3*abs(Srad)),h=h,hm=mexp/3,ht=ht,
                material_angular=mater,p=p,m=m,tilt=u/W,cr=cr,ct=ct,radical=cr+drift*drift,v=v,
                scalar=scalar,dust=dust,red=red,Dt=Dt,A=A,R=R,vol=vol)
        return np.array([N*b*ht,dK,dB,N*Dt,dP,dM,dU]),scalar,red
    def mass(self,dens,rb):
        i=np.clip(np.searchsorted(self.fl,rb)-1,0,self.n-1)
        return np.sum(self.cell[:i]*dens[:i])+(rb**3-self.fl[i]**3)/3*dens[i]
    def evaluate(self,x,state):
        Y=state[:7*self.n].reshape(7,self.n);z=state[7*self.n:];rb=z[:3]
        RHS,flux,red=self.rate(Y);v=2*S-4*self.e*((np.sqrt(1+np.exp(-3*x))-1)*np.exp(3*x))**2
        factor=v/(2*S*np.sqrt(1+np.exp(-3*x)))
        # Evolve independent swept flux, for three material spheres, including moving-boundary advection.
        vel=np.interp(rb,self.r,red);net=rb**2*(np.interp(rb,self.fl,flux)-np.interp(rb,self.r,Y[4])*vel)
        return np.r_[RHS.ravel(),vel,net]*factor
    def integrate(self,end=.74):
        a=self.a0;Y,mu=self.initial();rb=self.L*np.array([.35,.8,1.4]);start=np.r_[Y.ravel(),rb,[0.,0.,0.]]
        qi=np.array([self.mass(Y[4],q) for q in rb]);mi=np.array([self.mass(Y[5],q) for q in rb])
        x=np.log(a);xe=np.log(end);state=start;record=[];profiles=[];snapx=np.linspace(x,xe,86)
        targets=list(snapx);stepcount=0;idx=np.arange(self.n)<int(self.n*min(3.0/self.extent,.85))
        def center(y):return float((9*y[0]-y[1])/8)
        def save(x,state):
            Y=state[:7*self.n].reshape(7,self.n);rb=state[7*self.n:7*self.n+3];out=state[-3:]
            d=self.rate(Y,True);get=lambda k:np.array([self.mass(Y[k],q) for q in rb])
            rec=dict(a=float(np.exp(x)),central_scalar=center(d['h']),central_matter=center(d['hm']),central_p=center(d['p']),
                angular_integrated_linf=float(max(abs(d['angular_defect'][idx]))),hamiltonian_linf=float(max(abs(d['Crel'][idx]))),momentum_linf=float(max(abs(d['Mrel'][idx]))),absolute_tilt_max=float(max(abs(d['tilt'][idx]))),
                min_normal_speed=float(min(d['v'][idx])),min_tangential_cs2=float(min(d['ct'][idx])),min_radial_discriminant=float(min(d['radical'][idx])),
                min_R_prime=float(min(d['A'][idx]*np.sqrt(1-self.r[idx]**2*Y[1][idx]))),rb=rb.tolist(),
                fraction_charge_exported=(out/qi).tolist(),volume_charge_change=(get(4)/qi-1).tolist(),
                charge_balance=((get(4)+out)/qi-1).tolist(),rest_mass_change=(get(5)/mi-1).tolist(),
                shell_scalar=np.interp(rb,self.r,d['h']).tolist(),shell_material_expansion=np.interp(rb,self.r,d['hm']).tolist(),
                shell_material_angular=np.interp(rb,self.r,d['material_angular']).tolist())
            record.append(rec)
            if len(record)%8==1 or len(record)==len(snapx):
                profiles.append(dict(a=rec['a'],**{k:d[k].tolist() for k in ['h','hm','tilt','p','m','Crel','Mrel','radical','ct']}))
        save(x,state)
        for target in targets[1:]:
            while x<target-1e-13:
                a=np.exp(x);speed=.07 if self.e>.0001 else .006
                step=min(target-x,.004*self.reltol,.23*self.reltol*self.dr*a*np.sqrt(1+a**-3)/speed)
                y=state;k1=self.evaluate(x,y);k2=self.evaluate(x+step/2,y+k1*step/2)
                k3=self.evaluate(x+step/2,y+k2*step/2);k4=self.evaluate(x+step,y+k3*step)
                state=y+step*(k1+2*k2+2*k3+k4)/6;x+=step;stepcount+=1
                if not np.all(np.isfinite(state)):raise ValueError(('nonfinite',self.n,self.L,self.e,np.exp(x)))
            save(x,state)
        return dict(e=self.e,n=self.n,L=self.L,start=self.a0,end=end,extent=self.extent,K=self.K0,profile=self.profile,
            scheme=self.scheme,steps=stepcount,r=self.r.tolist(),initial_gr_mass=mu.tolist(),records=record,profiles=profiles)
def name(n,L,e,a0,extent,K,profile):
    return f'{profile}-k{K:g}-L{L:g}-w{e:g}-a{a0:g}-b{extent:g}-n{n}'
def run(n,L,e,a0=.035,extent=5.,K=3.,profile='compact',end=.74,reltol=.8,scheme='free'):
    key=name(n,L,e,a0,extent,K,profile);key+=('-ind' if scheme=='constrained' else '');g=Radial(n,L,e,a0,extent,K,profile,reltol,scheme);t=time.monotonic();q=g.integrate(end)
    d=V/'inputs/collapse-radial';d.mkdir(exist_ok=True);dest=d/(key+'.json');dest.write_text(json.dumps(q,separators=(',',':'),allow_nan=False)+'\n')
    z=q['records'][-1];print('RADIAL',key,'secs',round(time.monotonic()-t,1),'last',z['central_scalar'],z['central_matter'],z['hamiltonian_linf'],z['momentum_linf'],z['absolute_tilt_max'],z['fraction_charge_exported'],flush=True)
    return q
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('n',type=int);a.add_argument('L',type=float);a.add_argument('e',type=float);a.add_argument('--a0',type=float,default=.035)
    a.add_argument('--extent',type=float,default=5.);a.add_argument('--K',type=float,default=3.);a.add_argument('--profile',default='compact');a.add_argument('--end',type=float,default=.74);a.add_argument('--scheme',choices=['constrained','free'],default='free')
    run(**vars(a.parse_args()))
