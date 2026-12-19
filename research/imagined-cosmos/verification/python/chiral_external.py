"""Test the frozen supernova cycle with an unrelated galaxy redshift and an SDSS/eBOSS acoustic ruler."""
import gzip
import hashlib
import io
import json
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import differential_evolution, minimize, minimize_scalar

from chiral_distances import Fit, closed, read_sample
from chiral_harmonics import ROOT

GALAXY_Z = 14.1793
GALAXY_SIGMA = 0.0007
Z_LIMIT = GALAXY_Z - 3 * GALAXY_SIGMA

class AcousticLikelihood:
    def __init__(self):
        meta = json.loads((ROOT/'inputs/chiral-lya-provenance.json').read_text())
        raw = gzip.decompress((ROOT/'inputs/chiral-lya-grid.txt.gz').read_bytes())
        assert hashlib.sha256(raw).hexdigest() == meta['sha256'] == '946c6e0ab0005c77a46132c0e821131dec506370fd8896a99b2346828d7ddfa0'
        dm, dh, likelihood = np.loadtxt(io.BytesIO(raw)).T
        self.z = meta['zeff']
        self.m, self.h = np.unique(dm), np.unique(dh)
        assert len(dm) == len(self.h)*len(self.m) == 2500
        table = np.zeros((len(self.m),len(self.h)))
        table[np.searchsorted(self.m,dm),np.searchsorted(self.h,dh)] = likelihood
        assert table.min() > 0
        self.grid = RegularGridInterpolator((self.m,self.h), -2*np.log(table/table.max()),
                                             bounds_error=False,fill_value=np.inf)
        self.best = [dm[np.argmax(likelihood)], dh[np.argmax(likelihood)]]
        self.frange = [self.m[0]/self.h[-1],self.m[-1]/self.h[0]]
    def profile(self,ratio):
        if not self.frange[0] < ratio < self.frange[1]: return None
        lo=max(self.h[0],self.m[0]/ratio); hi=min(self.h[-1],self.m[-1]/ratio)
        # A bilinear log likelihood is quadratic on each segment of a ray.
        x=np.unique(np.clip(np.r_[lo,hi,self.h,self.m/ratio],lo,hi))
        def value(h):
            return self.grid(np.c_[np.clip(ratio*h,self.m[0],self.m[-1]),h])
        v=value(x); mid=(x[:-1]+x[1:])/2; vm=value(mid)
        c0=v[:-1]; a=2*(v[1:]+c0-2*vm); b=v[1:]-c0-a
        position=np.divide(-b,2*a,out=np.zeros_like(a),where=a>0)
        t=np.clip(position,0,1); points=np.r_[x,x[:-1]+t*np.diff(x)]
        vals=value(points); best=int(np.argmin(vals))
        return float(vals[best]),float(points[best])

def zmax(e,u): return float((1+e*u)/(1-e)-1) if e<1 else float('inf')

def ap_cycle(z,e,u):
    emitted=((1+e*u)/(1+z)-1)/e
    if abs(emitted)>=1:return None
    dl=closed(np.array([z]),np.array([z]),e,u)
    if dl is None:return None
    return float(dl[0]*np.sqrt((1-emitted**2)/(1-u*u)))

def ap_flat(z,m):
    return float(np.sqrt(1+m*((1+z)**3-1))*quad(lambda x:1/np.sqrt(1+m*((1+x)**3-1)),0,z)[0])

def main():
    z,zh,y,C,_=read_sample();sn=Fit(z,zh,y,C);sky=AcousticLikelihood()
    fits=json.loads((ROOT/'results/chiral-distances.json').read_text())['model_fits']
    def row(model,pars):
        e,u=(pars if model=='cycle' else (None,None))
        ratio=ap_cycle(sky.z,e,u) if model=='cycle' else ap_flat(sky.z,pars[0])
        lik=sky.profile(ratio) if ratio is not None else None
        # Gaussian diagnostic using the published combined alpha-auto/cross marginal errors.
        # It is never used for the fit or combined with the original auto table.
        floor=abs(37.5-ratio*8.99)/(1.1+abs(ratio)*.19) if ratio is not None else None
        ceiling=zmax(e,u) if model=='cycle' else None
        return dict(parameters=[float(x) for x in pars],sn_chi2=sn.profile(model,pars)[0],
                    max_cosmological_z=ceiling if ceiling is not None and np.isfinite(ceiling) else None,
                    galaxy_reachable=(ceiling>=Z_LIMIT-1e-8) if ceiling is not None else True,
                    F_AP=ratio,within_published_grid=(lik is not None),
                    auto_minus2logL=lik[0] if lik else None,profiled_DH_over_rd=lik[1] if lik else None,
                    published_combined_ratio_diagnostic_marginal_sd_floor=floor)
    fixed={model:row(model,entry['full']['parameters']) for model,entry in fits.items()}
    def pars(p):
        s,u=p; minimum=max(2/3,Z_LIMIT/(1+Z_LIMIT+u))
        return [minimum+(1-minimum)*s,u]
    def key(p,with_bao):
        e,u=pars(p)
        chi=sn.profile('cycle',[e,u])[0]
        if not with_bao or chi>=1e9:return chi
        r=ap_cycle(sky.z,e,u)
        if r is None:return 1e10+chi
        like=sky.profile(r)
        if like is None:
            distance=max(sky.frange[0]-r,r-sky.frange[1],0)
            return 1e8+1e4*distance+chi
        return chi+like[0]
    cases={}
    for flag,name in [(False,'SN_and_galaxy'),(True,'joint')]:
        fun=lambda p:key(p,flag);bounds=[(0.,1.),(-.99999,.99999)]
        opt=differential_evolution(fun,bounds,seed=7004,popsize=12,maxiter=130,tol=5e-10,polish=True)
        grid=sorted([(fun([s,u]),[s,u]) for s in np.linspace(0,1,12) for u in np.linspace(-.98,.98,55)],key=lambda k:k[0])
        records=[(opt.fun,opt.x)]
        for _,start in grid[:5]:
            ans=minimize(fun,start,method='Nelder-Mead',bounds=bounds,options={'xatol':3e-10,'fatol':1e-8,'maxiter':400})
            records.append((ans.fun,ans.x))
        value,p=min(records,key=lambda item:item[0])
        target=row('cycle',pars(p));target['best_objective']=float(value)
        target['differential_evolution_gap']=float(opt.fun-value)
        target['independent_multistart_gap']=float(min(v for v,_ in records[1:])-value)
        target['e_limit_unattained']=bool(p[0]>1-1e-7)
        cases[name]=target
    def flat_score(m):
        r=sky.profile(ap_flat(sky.z,m))
        return sn.profile('flat',[m])[0]+(r[0] if r is not None else 1e8)
    optimum=minimize_scalar(flat_score,bounds=(.05,.7),method='bounded',options={'xatol':2e-10})
    base=row('flat',[optimum.x]);base['best_objective']=optimum.fun
    both=cases['joint']; delta=None
    if both['within_published_grid']:
        delta=both['best_objective']-base['best_objective']
    # Profile the first-image geometry independently of the supernova data.
    def distance_ratio(p):
        f=ap_cycle(sky.z,*pars(p))
        return f if f is not None else 0.
    bounds=[(0.,1.),(-.999999,.999999)]
    geom=differential_evolution(lambda p:-distance_ratio(p),bounds,seed=507,popsize=20,
                                maxiter=140,tol=2e-10,polish=True)
    starts=sorted([(-distance_ratio([s,u]),[s,u]) for s in np.linspace(0,1,11)
                   for u in np.linspace(-.99,.9999,85)],key=lambda t:t[0])[:5]
    alt=[minimize(lambda p:-distance_ratio(p),start,method='Nelder-Mead',bounds=bounds,
                  options={'xatol':1e-10,'fatol':1e-12}) for _,start in starts]
    fmax=max(-geom.fun,max(-rr.fun for rr in alt))
    assert abs(fmax+geom.fun)<1e-5 and fmax**2<=8*sky.z+1e-9
    # Maximize AP on the supernova chi2 contour, including both the eccentricity boundaries.
    threshold=25+fixed['cycle']['sn_chi2']
    constraint={'type':'ineq','fun':lambda p:threshold-sn.profile('cycle',pars(p))[0]}
    starts=[[s,u] for s in (0,.25,.5,.75,1) for u in (-.64,-.58,-.5,-.43,-.35)]
    feasible=[]
    for begin in starts:
        opt=minimize(lambda p:-distance_ratio(p),begin,method='SLSQP',bounds=bounds,constraints=[constraint],
                     options={'ftol':2e-10,'maxiter':100})
        if opt.success and constraint['fun'](opt.x)>-2e-6:feasible.append(opt)
    assert len(feasible)>=3
    contour=max(feasible,key=lambda q:-q.fun)
    extrema=dict(absolute_analytic_F_ceiling=float(np.sqrt(8*sky.z)),numerical_F_supremum_with_galaxy=float(fmax),
                 global_geometry_parameters=pars(geom.x),max_F_with_sn_delta25=float(-contour.fun),
                 sn_chi2_on_contour=sn.profile('cycle',pars(contour.x))[0],sn_contour_parameters=pars(contour.x),
                 converged_starts=len(feasible))
    # Independent dense ruler scan bounds the exact bilinear solution from above.
    check=[]
    for target in [base,both,fixed['flat']]:
        if not target['within_published_grid']:continue
        f=target['F_AP'];hh=np.linspace(max(sky.h[0],sky.m[0]/f),min(sky.h[-1],sky.m[-1]/f),20001)
        vv=sky.grid(np.c_[np.clip(f*hh,sky.m[0],sky.m[-1]),hh])
        check.append(float(np.min(vv)-target['auto_minus2logL']))
    assert max(map(abs,check))<.002 and all(t['differential_evolution_gap']<.01 for t in cases.values())
    print(json.dumps(dict(galaxy_z=GALAXY_Z,galaxy_sigma=GALAXY_SIGMA,threshold=Z_LIMIT,
           release_grid_peak_DM_DH=sky.best,release_F_support=sky.frange,geometric_extrema=extrema,frozen=fixed,
           refitted_cycle=cases,refitted_flat=base,delta_joint_profile=delta,
           independent_profile_scan_gaps=check,finite_grid_extrapolated=False),indent=2,allow_nan=False))
if __name__=='__main__':main()
