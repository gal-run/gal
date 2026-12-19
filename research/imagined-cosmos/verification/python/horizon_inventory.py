"""Flat horizon dynamics, Hubble calibration, and a gas-mass likelihood in the published native units."""
from functools import lru_cache
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import cho_factor,cho_solve
from scipy.special import logsumexp
from scipy.optimize import minimize,minimize_scalar,brentq

LIGHT=299792.458
COEFF=np.sqrt(8*np.pi/3)
def source():return json.loads(Path('inputs/inventory-measurements.json').read_text())
@lru_cache(maxsize=2048)
def background(m,c):
    """Return E and dimensionless line-of-sight distance at log(1+z); c=0 denotes Lambda."""
    def rhs(x,y):
        o,e,d=y
        if c>0:
            s=np.sqrt(max(0.,o))/c
            do=-o*(1-o)*(1+2*s);de=1.5-.5*o-o*s
        else:do=-3*o*(1-o);de=1.5*(1-o)
        return [do,de,np.exp(x-e)]
    nodes=np.linspace(0,np.log(3.5),151)
    sol=solve_ivp(rhs,(0,nodes[-1]),[1-m,0.,0.],t_eval=nodes,method='DOP853',rtol=8e-11,atol=2e-12)
    assert sol.success
    return CubicSpline(nodes,sol.y[1:].T,axis=0)
def E_D(z,m,c):
    raw=background(float(m),float(c))(np.log1p(z))
    return np.exp(raw[...,0]),raw[...,1]

class Survey:
    def __init__(self):
        p=Path('inputs/rolling-pantheon')
        self.z,self.zh,self.mb,ds=np.loadtxt(p/'lcparam_DS17f.txt.gz',usecols=(1,2,4,5)).T
        a=np.loadtxt(p/'sys_DS17f.txt.gz')
        self.cov=a[1:].reshape(len(ds),len(ds))+np.diag(ds**2)
        self.L=cho_factor(self.cov)
        self.g=cho_solve(self.L,np.ones(len(ds)))
        lo=(self.z>=.025)&(self.z<=.08);hi=(self.z>=.2)&(self.z<=.60)
        self.w=hi/sum(hi)-lo/sum(lo)
        self.base=5*np.log10((1+self.zh)*np.log1p(self.z))
        self.measured=self.w@(self.mb-self.base);self.sigma=np.sqrt(self.w@self.cov@self.w)
    def stats(self,m,c):
        _,d=E_D(self.z,m,c);mod=5*np.log10((1+self.zh)*d)
        res=self.mb-mod;offset=res@self.g/sum(self.g);res-=offset
        return float(res@cho_solve(self.L,res)),float(self.w@(mod-self.base))

class Masers:
    def __init__(self,data,order=544):
        tab=data['masers'];self.dm=np.array([r['D_Mpc'] for r in tab])
        lower=self.dm-np.array([r['minus_Mpc'] for r in tab]);upper=self.dm+np.array([r['plus_Mpc'] for r in tab])
        self.logerr=.5*np.log(upper/lower)
        v=np.array([r['velocity_CMB_kms'] for r in tab]);sv=np.hypot(data['maser_peculiar_sigma_kms'],[r['sigma_v_kms'] for r in tab])
        from scipy.special import roots_legendre
        x,w=roots_legendre(order)
        left=np.maximum(-9,-v/sv);right=np.full(6,9.)
        vel=.5*((right-left)[:,None]*x+(right+left)[:,None])
        self.z=(v[:,None]+sv[:,None]*vel)/LIGHT
        self.lw=np.log(w*(right-left)[:,None]/2)-vel**2/2-.5*np.log(2*np.pi)
    def deviance(self,m,h,c):
        _,d=E_D(self.z,m,c);D=d*LIGHT/(100*h*(1+self.z))
        logp=-.5*(np.log(D/self.dm[:,None])/self.logerr[:,None])**2-np.log(D)
        return float(-2*sum(logsumexp(self.lw+logp,axis=1)))

class Clusters:
    def __init__(self,data,full=False):
        with ZipFile('inputs/inventory-fgas.zip') as z:raw=z.read('data/fgas.dat')
        tab=np.loadtxt(BytesIO(raw),dtype=str,skiprows=1)
        if not full:tab=tab[tab[:,1].astype(float)<data['clusters']['low_z_limit']]
        self.names=tab[:,0].tolist();a=tab[:,1:].astype(float).T
        self.z,self.rpp,_,_,self.gas,self.eg,self.mass,self.em,self.corr,self.da0,self.rc0=a
        self.d=data['clusters']
        mh=6.64465620/1.67262158;Y=self.d['helium_mass_fraction'];nhe=Y/((1-Y)*mh)
        self.ne=1+2*nhe;self.nt=1+(1+nhe)/self.ne;self.mu=(1+mh*nhe)/(self.ne*self.nt)
    def components(self,m,h,b,c,pars):
        U,K,alpha,scat,U1,K1,ef,em=pars
        E,d=E_D(self.z,m,c);da=LIGHT*d/(100*h*(1+self.z));dl=da*(1+self.z)**2
        rhoc=3*(100*h*E)**2/(8*np.pi*4.30091e-9)
        mp=8.4089e-58;G=5.340e43;gmp=G*mp*self.mu;one_mpc=3.0857e24
        mt=gmp/(self.rpp*da)
        mg=(1+self.z)/(2e7*np.sqrt(one_mpc**5*np.pi*self.ne*(self.rpp*da)**3)*self.nt*self.mu*mp*dl)
        r2=da**2*gmp*rhoc/(self.da0**2*self.rc0)
        f=np.maximum(U*(1+self.z*U1)*r2**(ef/2)*b/(h*h*m),.001)
        pred=f*K*(1+self.z*K1)*mg/mt*(self.mass/(mt*3e14*r2**(em/2)))**alpha
        var=scat**2+self.eg**2+(alpha*self.em)**2-2*alpha*self.corr*self.eg*self.em
        resid=np.log(pred/self.gas)
        return resid,var,da,dl,rhoc
    def deviance(self,m,h,b,c,pars):
        residual,var,*_=self.components(m,h,b,c,pars)
        return float(sum(residual**2/var+np.log(var)))
    def nuisance_penalty(self,pars):
        U,K,alpha,scat,U1,K1,ef,em=pars
        return ((K-.93)/.11)**2+((ef-.39)/.024)**2+((em-1.065)/.016)**2

class Fit:
    def __init__(self):
        self.data=source();self.sn=Survey();self.ma=Masers(self.data);self.cl=Clusters(self.data)
        self.b0,self.sb=self.data['bbn']['omega_b'],self.data['bbn']['sigma']
        self.k0=[.79,.93,0.,.07,0.,0.,.39,1.065]
        self.bounds=[(.71,.87),(.04,1.9),(-1,1),(.001,.5),(-.05,.05),(-.05,.05),(.27,.51),(.985,1.145)]
    def run(self,c,cluster='none',use_sn=True,floor=True,free_c=False,held_m=None,wide=False):
        has_raw=cluster=='raw';init=[.24,.739,0.];bounds=[(.0 if floor else .001,.88),(.45,1.25),(-8,8)]
        if has_raw:
            init+=self.k0;bounds+=list(self.bounds)
            if wide:bounds[3]=(.05,1.)
        if free_c:init+=[1.];bounds+=[(.3,5.)]
        def evaluate(x,details=False):
            base,h,ns=x[:3];b=self.b0+self.sb*ns
            m=held_m if held_m is not None else base+(b/h**2 if floor else 0.)
            coeff=x[-1] if free_c else c
            if not .00001<m<1. or (floor and m+1e-10<b/h**2):return 1e7
            A=self.ma.deviance(m,h,coeff);S,t=self.sn.stats(m,coeff);K=0.;P=ns**2
            if has_raw:
                pars=x[3:11];K=self.cl.deviance(m,h,b,coeff,pars);P+=self.cl.nuisance_penalty(pars)
            elif cluster=='compressed':
                K=((b/(np.sqrt(h)*m)-.096)/.013)**2
            total=A+(S if use_sn else 0)+K+P
            if not details:return total
            return dict(Omega_m=m,h=h,omega_b=b,coefficient=coeff,baryon_fraction_of_critical=b/h**2,
                 dark_matter_fraction_of_critical=m-b/h**2,maser_deviance=A,
                 SN_chi2=S,cluster_deviance=K,calibration_penalty=P,
                 total_deviance=total,SN_predicted_contrast=t,cluster_nuisance=x[3:11].tolist() if has_raw else None)
        if use_sn and cluster=='none':init[0]=.09
        opt=minimize(evaluate,init,bounds=bounds,method='L-BFGS-B',options={'ftol':1e-11,'maxiter':540,'maxls':45})
        if not opt.success:raise RuntimeError(opt.message)
        return evaluate(opt.x,True)
def run():
    f=Fit();out={}
    for name,c in [('event',COEFF),('LCDM',0.)]:
        result={}
        opt=minimize_scalar(lambda m:f.sn.stats(m,c)[0],bounds=(.0001,.99),method='bounded');msn=opt.x
        result['SN_only']={'Omega_m':msn,'chi2':opt.fun,'h_min_for_baryons_at_BBN_central':np.sqrt(f.b0/msn)}
        for k,cl,use,floor in [('maser_bbn','none',False,True),('floor','none',True,True),
               ('compressed_anchors','compressed',False,True),('compressed_joint','compressed',True,True),
               ('raw_anchors','raw',False,True),('raw_joint','raw',True,True)]:
            if k=='maser_bbn':continue # m has insufficient information without other anchors.
            result[k]=f.run(c,cl,use,floor)
        ma=minimize_scalar(lambda h:f.ma.deviance(.3,h,c),bounds=(.54,1.),method='bounded')
        res=lambda h:f.ma.deviance(.3,h,c)-ma.fun-1
        result['maser_only_at_m0p3']=dict(h=ma.x,lower=brentq(res,.4,ma.x),upper=brentq(res,ma.x,1.05))
        result['raw_anchor_SN_consistency_deviance']=result['raw_joint']['total_deviance']-result['raw_anchors']['total_deviance']-opt.fun
        out[name]=result
    out['free_coefficient']=f.run(COEFF,'raw',True,True,free_c=True)
    out['event_wider_depletion_prior']=f.run(COEFF,'raw',True,True,wide=True)
    return dict(fits=out,clusters=f.cl.names,preselected_contrast=[f.sn.measured,f.sn.sigma],
         raw_joint_delta_deviance=out['event']['raw_joint']['total_deviance']-out['LCDM']['raw_joint']['total_deviance'],
         assumptions='Six geometric posterior summaries approximated by lognormals and a 250 km/s peculiar velocity distribution integrated in true redshift. Six low-redshift relaxed clusters use independent K0 calibration and the corrected published depletion range. X-ray mass-fraction covariance and geometry both included. Nuisance profiles are not posterior marginalizations; cross-model differences are descriptive.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
