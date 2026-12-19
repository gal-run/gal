"""Self-gravitating finite curvature cores. Stop at the first characteristic, sheet, or material boundary."""
import json,numpy as np
from collapse_radial import Radial
from core_initial import S,V,build,witness,read

class Core(Radial):
    def __init__(self,n,L,e,mu,K,ai=.01,extent=4.,scheme='constrained',profile='core',edge=1.,entropy=0.,dt=.008):
        super().__init__(n,L,e,ai,extent,K,profile,1.,scheme)
        self.mu=mu;self.edge=edge;self.entropy=entropy;self.dt=dt
    def rate(self,Y,diag=False):
        r=self.r;e=self.e;b,K,B,t,P,M,U=Y
        Rp=b+r*self.grad(b);GG=1-r*r*K
        if min(Rp)<=0 or min(GG)<=0:raise FloatingPointError('areal chart')
        G=np.sqrt(GG);A=Rp/G;vol=A*b*b;p=P/vol;u=U/A;W=np.sqrt(1+u*u);m=M/(vol*W)
        v=2*S-4*e*t*t;N=2*S/v;tr=self.grad(t);lnN=8*e*t*tr/v;k=-2*e+4*e*t
        if min(p)<=0 or min(v)<=0:raise FloatingPointError('scalar density or clock speed')
        dh=2*p*t;h=1+dh;Sd=M*U/vol;Bfree=B
        if self.scheme=='constrained':B=self.momentum_projection(b,2*(p+e)*t,Sd)
        ht=B-2*e*t;hr=3*dh-2*ht;R=r*b;red=N*U/(A*A*W)
        Dt=(6*p*t+18*t*p*dh-hr*hr-2*ht*ht-1.5*(m*(1+2*u*u)+v*p+2*k)+8*e/v*(tr/A)**2)/(6*(p+e))
        Bd=N*(-1.5*(2*ht+ht*ht)-K/(2*b*b)+G/(A*R)*lnN-1.5*(m*u*u+k))
        Kd=-2*N*G*b/(r*A)*((1+ht)*lnN-2*e*tr+1.5*Sd)
        flux=-4*e/3*self.average(N*vol/(v*A*A))*self.gradient_faces(t);dust=self.average(M)*self.average(red);dust[0]=dust[-1]=0
        Pd=-np.diff(self.fl**2*flux)/self.cell;Md=-np.diff(self.fl**2*dust)/self.cell
        if self.scheme=='constrained':
            coeff=4*e*N*vol/(3*v*A*A);Pd=coeff*self.lap_radial(t)+self.grad(coeff)*tr
            f=M*red;Md=-self.grad(f,odd=True)-2*f/r
        # Subtract the spatially constant lapse*Lorentz-factor before taking derivatives.
        NWminus=(4*e*t*t/(2*S))*N+N*(u*u/(1+W))
        Ud=-self.grad(NWminus)
        amp=e/(3*v*(p+e));cr=amp*(8*(.5+3*dh-hr)*t-4*Dt-v);ct=amp*(8*(.5+3*dh-ht)*t-4*Dt-v);drift=-4*amp*tr/A
        rad=cr+drift*drift
        if diag:
            R3=K/(3*b*b)+(2*K+r*self.grad(K))/(3*b*Rp)
            C=R3+2*dh+(2*hr*ht+ht*ht)/3-m*W*W-v*p+k
            Sh=abs(R3)+abs(2*dh)+abs((2*hr*ht+ht*ht)/3)+m*W*W+abs(v*p)+abs(k)
            Cm=2*(self.grad(B)-(Rp/R)*(hr-ht))-3*Sd
            normalization=1+abs(self.grad(B))+abs(Rp/R*(hr-ht))+3*abs(Sd)
            scales=abs(self.grad(B))+abs(Rp/R*(hr-ht))+3*abs(Sd)
            # Rest-matter volume divergence and its material angular component.
            mexp=3*h*W+(U*Ud/(N*A*A)-u*u*(1+hr))/W+(self.grad(red*vol/N*W,odd=True)+2*red*vol/N*W/r+lnN*red*vol/N*W)/vol
            return dict(cr=cr,ct=ct,rad=rad,t=t,h=h,dh=dh,b=b,hperp=1+ht,hr=1+hr,hm=mexp/3,p=p,m=m,u=u/W,
                        C=C,Hrel=C/(1+Sh),Hsub=C/np.maximum(Sh,1e-250),Cm=Cm,Mrel=Cm/normalization,Mscale=scales,
                        Mangular=(Bfree-B)/(1+abs(B)),shear_r=hr-dh,grad_t=tr/A,lapse_grad=lnN/A,tilt_u=u,ht_minus=ht,R=R,A=A,Rp=Rp,vol=vol,V=v,N=N,flux=flux,red=red,Dt=Dt,drift=drift)
        return np.array([N*b*(1+ht),Kd,Bd,N*Dt,Pd,Md,Ud]),flux,red
    def evaluate(self,x,y):
        a=np.exp(x);Y=y[:7*self.n].reshape(7,self.n);bound=y[7*self.n:7*self.n+3];RHS,flux,red=self.rate(Y)
        hb=np.sqrt(1+self.mu/a**3);tb=1/(1+hb);factor=(2*S-4*self.e*tb*tb)/(2*S*hb)
        vel=np.interp(bound,self.r,red);net=bound**2*(np.interp(bound,self.fl,flux)-np.interp(bound,self.r,Y[4])*vel)
        return np.r_[RHS.ravel(),vel,net]*factor
    def run(self,end):
        n=self.n;Y,initial=build(self);bound=self.L*np.array([.5,1.,1.65]);x=np.log(self.a0)
        qi=np.array([self.mass(Y[4],z) for z in bound]);mi=np.array([self.mass(Y[5],z) for z in bound])
        y=np.r_[Y.ravel(),bound,[0.,0.,0.]];stop=np.log(end);grid=np.unique(np.sort(np.r_[np.linspace(x,stop,80),0.]));grid=grid[(grid>x+1e-12)&(grid<=stop)]
        reports=[];profiles=[];floors=[];steps=0;region=self.r<self.L*(self.extent-.18)
        def center(q):return float((9*q[0]-q[1])/8)
        def summarize(x,y,detail=False):
            a=np.exp(x);Y=y[:7*n].reshape(7,n);arr=self.rate(Y,True);bounds=y[7*n:7*n+3];out=y[-3:];hB=np.sqrt(1+self.mu/a**3)
            ic=np.flatnonzero(region);rads=arr['rad'][ic];ang=arr['ct'][ic];sheet=arr['t'][ic]
            core=self.r<=self.L*.8
            # Relative dust density and background clock rate are measured on the same scalar slicing.
            def lens(field):return [float(q) for q in np.interp(self.L*np.array([0,.5,1,1.3,1.7,2.3,3.2]),self.r,field)]
            z=dict(a=float(a),rad=float(min(rads)),ct=float(min(ang)),t=float(min(sheet)),
                   rrad=float(self.r[ic[np.argmin(rads)]]/self.L),rct=float(self.r[ic[np.argmin(ang)]]/self.L),
                   rmin_t=float(self.r[ic[np.argmin(sheet)]]/self.L),min_Rp=float(min(arr['Rp'][ic])),
                   center_t=center(sheet),center_cs2=center(arr['ct']),core_cs2_min=float(min(arr['ct'][core])),
                   center_h=center(arr['h']),center_dh=center(arr['dh']),center_matter=center(arr['m']),center_p=center(arr['p']),
                   center_density_ratio=center(arr['m'])/((1-S)*self.mu/a**3),center_b=center(arr['b']),
                   max_H=float(max(abs(arr['Hrel'][ic]))),max_Hsub=float(max(abs(arr['Hsub'][ic]))),
                   max_M=float(max(abs(arr['Mrel'][ic]))),max_Mscale=float(max(abs(arr['Cm'][ic]))/max(1e-25,max(arr['Mscale'][ic]))),
                   angular_linf=float(max(abs(arr['Mangular'][ic]))),tilt=float(max(abs(arr['u'][ic]))),
                   vmax=float(max(arr['N'][ic]/arr['A'][ic]*(abs(arr['drift'][ic])+np.sqrt(np.maximum(0,rads))))),
                   dust_speed=float(max(abs(arr['red'][ic]))),
                   export=(out/qi).tolist(),mass_err=[self.mass(Y[5],v)/mm-1 for v,mm in zip(bounds,mi)],
                   charge_err=[(self.mass(Y[4],v)+o)/qq-1 for v,o,qq in zip(bounds,out,qi)],
                   shell_h=lens(arr['h']),shell_tilt=lens(arr['u']),shell_density=lens(arr['m']/((1-S)*self.mu/a**3)))
            def tensor(j):
                pg=arr['p'][j];tg=arr['t'][j];vg=arr['V'][j];sg=arr['shear_r'][j];mg=arr['m'][j];ug=arr['tilt_u'][j];gg=arr['grad_t'][j]
                flux=-4*self.e*gg/(3*vg);floor=2*(2+S)*self.e
                Fr=(sg-4*(pg+self.e)*tg)**2+mg*(1+2*ug*ug)+12*self.e*tg*(1-self.e*tg)-floor
                Fa=(sg+2*(pg+self.e)*tg)**2+12*pg*(pg+2*self.e)*tg*tg+12*self.e*tg+mg*(1+2*ug*ug)-floor-16*self.e*gg*gg/(3*vg)
                fac=self.e/(3*vg*(pg+self.e)**2)
                return dict(m=float(mg),p=float(pg),v=float(vg),t=float(tg),shear=float(sg),gradient=float(gg),flux=float(flux),u=float(ug),density_over_floor=float(mg/floor) if floor else None,
                            lower_angular_margin=float(mg-floor-16*self.e*gg*gg/(3*vg)),radial_factor_error=float(abs(fac*Fr-arr['rad'][j])),angular_factor_error=float(abs(fac*Fa-arr['ct'][j])))
            z['worst_angular_state']=tensor(ic[np.argmin(ang)]);z['worst_radial_state']=tensor(ic[np.argmin(rads)])
            z['sheet_state']=tensor(ic[np.argmin(sheet)])
            if detail:
                use=np.arange(n)[::max(1,n//180)]
                profiles.append(dict(a=z['a'],r=(self.r[use]/self.L).tolist(),**{key:arr[key][use].tolist() for key in ['ct','rad','t','dh','m','p','u','b','Hsub','Mrel']}))
            return z
        def advance(x,y,step):
            k1=self.evaluate(x,y);k2=self.evaluate(x+step/2,y+step*k1/2)
            k3=self.evaluate(x+step/2,y+step*k2/2);k4=self.evaluate(x+step,y+step*k3)
            return y+step*(k1+2*k2+2*k3+k4)/6
        status='end';bracket=None;last=summarize(x,y,True);reports.append(last)
        for target in grid:
            while x<target-2e-14:
                a=np.exp(x);hb=np.sqrt(1+self.mu/a**3);Nb=2*S/(2*S-4*self.e/(1+hb)**2)
                step=min(self.dt,target-x,.22*self.dr*hb*Nb/max(last['vmax'],last['dust_speed'],1e-10))
                if step<1e-9:status='step_floor';break
                try:
                    new=advance(x,y,step);now=summarize(x+step,new)
                except (ValueError,FloatingPointError,OverflowError) as er:
                    status='numerical_'+str(er);break
                if not np.all(np.isfinite(new)) or not all(np.isfinite(now[k]) for k in ['rad','ct','t','max_Hsub']):status='nonfinite';break
                def mark(z):
                    if z['t']<=0:return 'sheet'
                    if z['ct']<=0:return 'angular'
                    if z['rad']<=0:return 'radial'
                    return ''
                if mark(now):
                    lo=0.;hi=step
                    for _ in range(22):
                        mid=(lo+hi)/2;test=advance(x,y,mid);u=summarize(x+mid,test)
                        if mark(u):hi=mid
                        else:lo=mid
                    new=advance(x,y,hi);now=summarize(x+hi,new,True);status=mark(now);bracket=[float(np.exp(x+lo)),float(np.exp(x+hi))]
                    y=new;x+=hi;last=now;reports.append(now);break
                y=new;x+=step;steps+=1;last=now
            if status!='end':break
            reports.append(summarize(x,y,len(reports)%10==0 or target==0 or target==grid[-1]))
        return dict(width=self.e,mu=self.mu,K=self.K0,L=self.L,n=n,ai=self.a0,extent=self.extent,scheme=self.scheme,profile=self.profile,
                    edge=self.edge,entropy=self.entropy,max_log_step=self.dt,status=status,steps=steps,bracket=bracket,initial=initial,last=last,records=reports,profiles=profiles)
def run(case,e,size,n,scheme='constrained',ai=.01,extent=4.,profile='core',edge=1.,entropy=0.,dt=.008,gamma_scale=1.,end=None):
    q=witness(e);r=read('collapse-environment.json')['models']['cold' if e<1e-6 else 'bridge'][1]['scalar']['chiH']
    L=size*r;g=Core(n,L,e,q['mu'],q['curvature_over_Hstar2']*gamma_scale,ai,extent,scheme,profile,edge,entropy,dt)
    with np.errstate(over='raise',invalid='raise',divide='raise'):
        v=g.run(end or q['negative_interval_a'][0]*1.35)
    v['acoustic_radius_multiple']=size;v['curvature_multiple']=gamma_scale
    d=V/'inputs/core-runs';d.mkdir(exist_ok=True);(d/(case+'.json')).write_text(json.dumps(v,allow_nan=False,separators=(',',':'))+'\n')
    z=v['last'];print('CORE',case,v['status'],v['steps'],z['a'],z['rrad'],z['rct'],z['center_t'],z['center_cs2'],z['max_Hsub'],z['max_M'],v['initial']['outer_mass_tail_over_core_mass'],flush=True)
    return v
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('case');a.add_argument('width',type=float);a.add_argument('size',type=float);a.add_argument('n',type=int)
    a.add_argument('--scheme',default='constrained');a.add_argument('--ai',type=float,default=.01);a.add_argument('--extent',type=float,default=4.)
    a.add_argument('--profile',default='core');a.add_argument('--edge',type=float,default=1.);a.add_argument('--entropy',type=float,default=0.);a.add_argument('--dt',type=float,default=.008);a.add_argument('--gamma-scale',type=float,default=1.);a.add_argument('--end',type=float)
    c=a.parse_args();run(c.case,c.width,c.size,c.n,c.scheme,c.ai,c.extent,c.profile,c.edge,c.entropy,c.dt,c.gamma_scale,c.end)
