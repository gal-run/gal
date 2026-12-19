"""Scale-independent subhorizon growth and lensing of the Ganz–Lin curvature constraint."""
from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from scipy.integrate import solve_ivp,quad
from scipy.interpolate import CubicSpline,PchipInterpolator
from local_horizon import present,epoch,RADIATION_TO_DUST

V=Path(__file__).resolve().parents[1]
R=RADIATION_TO_DUST
FID=.3111     # The exact survey fiducial is read from the survey reference in the forward model.


class Background:
    def __init__(self,omega,kind,grid=1301,radiation=R):
        self.omega=omega
        self.kind=kind
        self.r=radiation
        self.vac=1-omega*(1+radiation)
        if kind!='lcdm':
            self.L,self.today=present(omega,radiation)
            first=epoch(1/1501,self.L,radiation)
            s=np.geomspace(first,self.today,grid)
            x=3*s
            A=-np.expm1(-x)
            # Matter Green function loses precision if evaluated as 1-(1+x)e^-x.
            B=np.where(x<.01,x**2*(.5+x*(-1/3+x*(.125-x/30))),A-x*np.exp(-x))
            v0=np.sqrt(radiation)*self.L**2;F=self.L**3/2
            rad=v0*A/3+F*B/9
            v=(v0+F*s)*np.exp(-x)
            vp=F*np.exp(-x)-3*v
            a=rad*np.exp(s)/self.L
            H=(rad+v)/rad**2
            u=((v+vp)/(rad+v)-2*v/rad)/(1+v/rad)
            Om=a**-3/H**2
            Or=radiation*a**-4/H**2
            mu=1+u+1.5*Om+2*Or
            X=6/rad**2
            Q=3*(H**2-a**-3-radiation*a**-4)
            self.muidentity=float(max(abs(mu-(1-(2*Q-X)/(3*H**2)))))
            assert self.muidentity<2e-11
            t=np.log(a)
            self.state_spline=CubicSpline(t,np.stack([np.log(H*np.sqrt(omega)),u,Om,mu,s],axis=-1))
            self.cs_spline=CubicSpline(t,4*(2*Q-X)/(5*X))
        else:self.muidentity=0.

    def state(self,t):
        if self.kind=='lcdm':
            a=np.exp(t)
            dust=self.omega*a**-3;rad=dust*self.r/a
            e2=self.vac+dust+rad
            return np.sqrt(e2),(-3*dust-4*rad)/(2*e2),dust/e2,1+0*np.asarray(t)
        log_h,u,om,mu,_=np.moveaxis(self.state_spline(t),-1,0)
        return np.exp(log_h),u,om,mu

    @lru_cache(maxsize=32768)
    def _chi_lcdm(self,z):
        return quad(lambda x:np.exp(x)/self.state(-x)[0],0,np.log1p(z),epsabs=2e-10,epsrel=2e-10)[0]

    def chi(self,z):
        z=np.asarray(z,dtype=float)
        if self.kind=='lcdm':
            # Dimensionless H0 chi/c. Integrate in log scale factor at high redshift.
            return np.vectorize(self._chi_lcdm,otypes=[float])(z)
        s=self.state_spline(-np.log1p(z))[...,4]
        return self.L*np.exp(-self.today)*np.expm1(self.today-s)/np.sqrt(self.omega)


def growth(bg,z,free=False,initial_z=100,riccati=False):
    t0=-np.log1p(initial_z)
    t=np.asarray(-np.log1p(z))
    f0=1/(1+2*bg.r*np.exp(-t0)/3)
    def rhs(x,y):
        _,u,om,mu=bg.state(x)
        g=1 if free else mu
        if riccati:return [y[1],1.5*om*g-y[1]*(y[1]+2+u)]
        return [y[1],1.5*om*g*y[0]-(2+u)*y[1]]
    init=[0.,f0] if riccati else [1.,f0]
    sol=solve_ivp(rhs,(t0,0),init,dense_output=True,method='DOP853',rtol=4e-9,atol=4e-11)
    assert sol.success
    D,F=sol.sol(t)
    if riccati:return np.exp(D-sol.y[0,-1]),F
    return D/sol.y[0,-1],F/D


def weight_shape(k,omega,tilt=.965,h=.6766):
    """Smooth zero-baryon transfer template of Eisenstein and Hu, used only for weights."""
    q=k/(omega*h*h)*(2.7255/2.7)**2
    l=np.log(2*np.e+1.8*q)
    C=14.2+731/(1+62.5*q)
    return k**tilt*(l/(l+C*q*q))**2


def windows(window,delta=1,cap=None,weighted=True):
    edge=np.asarray(window['edges']);z=(edge[1:]+edge[:-1])/2
    wt=sum(np.asarray(a['weighted' if weighted else 'unweighted']) for a in window['caps'] if cap is None or a['cap']==cap)
    if delta!=1:
        begins=np.arange(0,len(wt),delta);ends=np.r_[begins[1:],len(wt)]
        z=np.array([(edge[a]+edge[b])/2 for a,b in zip(begins,ends)])
        widths=np.array([edge[b]-edge[a] for a,b in zip(begins,ends)])
        wt=np.add.reduceat(wt,begins)
    else:widths=np.diff(edge)
    return z,wt/wt.sum()/widths,widths


def project(bg,fid,sample,z_eff,ells,free=False,bias_slope=0,initial_z=100,
            riccati=False,delta=1,cap=None,tilt=.965,match_rsd=False):
    z,n,dz=windows(sample,delta=delta,cap=cap)
    Hz=np.r_[z,z_eff]
    E,_,_,mu=bg.state(-np.log1p(Hz))
    if free:mu=np.ones_like(E)
    sig=(1+mu)/2
    D,f=growth(bg,Hz,free=free,initial_z=initial_z,riccati=riccati)
    chi=bg.chi(z);star=float(bg.chi(1089.));cf=fid.chi(z);sf=float(fid.chi(1089.))
    geo=chi*(1-chi/star)/(cf*(1-cf/sf))
    wfac=n*n*dz/chi**2
    fidw=n*n*dz/cf**2
    effective=float(np.average(z,weights=fidw))
    Ef=fid.state(-np.log1p(z_eff))[0]
    bias=np.exp(bias_slope*(z-z_eff))
    beta=np.average(f[:-1]/bias,weights=fidw) if match_rsd else f[-1]
    g=bg.omega*Ef/beta*geo*sig[:-1]/(E[:-1]*bias)
    # Pointwise bounds cover every positive linear power spectrum with this b(z).
    bound=[float(min(g)),float(max(g))]
    curve=[]
    for ell in ells:
        k=(ell+.5)/chi*(100*.6766/299792.458)
        weight=wfac*E[:-1]*bias**2*D[:-1]**2*weight_shape(k,bg.omega,tilt)
        curve.append(float(np.average(g,weights=weight)))
    point=float(bg.omega*sig[-1]/f[-1])
    assert all(bound[0]-1e-12<=p<=bound[1]+1e-12 for p in curve)
    x=(min(ells)+.5)*(1+z)/(chi*E[:-1])
    csx=None if bg.kind=='lcdm' else float(np.min(x*np.sqrt(bg.cs_spline(-np.log1p(z)))))
    return dict(projection=curve,bounds=bound,point=point,mu=float(mu[-1]),sigma=float(sig[-1]),
                f=float(f[-1]),effective_z=effective,subhorizon_min=float(min(x)),
                parent_sound_horizon_min=csx,ells=list(ells))
