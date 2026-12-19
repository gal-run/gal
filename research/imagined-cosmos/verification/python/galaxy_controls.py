"""Adverse refits with a compact GR mass, a denser scalar grid, shared distance scale and independent likelihood integration."""
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.integrate import quad
from scipy.special import roots_legendre
from scipy.stats import qmc
import galaxy_score as fitting
from galaxy_profiles import clock,MU,C,H,V,RGRID,store
from galaxy_score import load,Survey,library,stats
MPC_KM=3.0856775814913673e19
GM_SUN=1.3271244e11  # km^3/s^2
def compact():
    tab=load('gr')['tabulation'];b=np.array(tab['b'])[::-1]
    rate=PchipInterpolator(b,(np.array(tab['bdot'])/np.array(tab['b']))[::-1],extrapolate=False)
    rows=[]
    for mass in np.geomspace(1e11,1.3e13,66):
        for core in [.22,.36,.55,.82,1.15,1.55]:
            grav=GM_SUN*mass/MPC_KM/(C*H)**2
            bb=(1+2*grav/MU/(RGRID**2+core**2)**1.5)**(-1/3)
            if bb.min()<b[0]:continue
            v=C*H*RGRID*rate(bb)
            assert np.isfinite(v).all() and np.min(np.diff(RGRID/bb))>0
            rows.append(dict(family='GR',shape='compact',excess_mass_Msun=mass,core_Mpc=core,v=v.tolist()))
    return rows
def physical_mesh():
    # Additional physics-driven stress grid samples small tilts near the admissible sheet.
    # The first grid and its registered catalogue scores remain archived.
    pars=qmc.Sobol(5,scramble=True,seed=61927).random_base2(8)
    rows=[]
    for i,(l,a,e,v,ed) in enumerate(pars):
        r=clock(.8+2.55*l,65+105*a,.45*(e-.5),10*(v-.5),.72+.98*ed,n=104)
        r['index']=226+i
        rows.append(r)
    store('stress-grid',dict(radius=RGRID.tolist(),rows=rows))
    return rows
def main():
    base=library();stress=physical_mesh()
    atlas=base+compact()+[z for z in stress if z['status']=='regular']
    original=fitting.data;orig=original();fold=[np.array([i]) for i in range(len(orig))]
    out=[]
    for scale,order,n in [(1.,33,14),(.97,25,7),(1.03,25,7)]:
        fitting.data=lambda:[{**v,'D_MW_Mpc':v['D_MW_Mpc']*scale,'sigma_D_Mpc':v['sigma_D_Mpc']*scale} for v in orig]
        s=Survey(atlas,.55,'dipole','flat',order)
        full=s.compare([np.array([],int)],22);loo=s.compare(fold,n)
        out.append(dict(shared_tracer_scale=scale,order=order,shortlist=n,full=full,loo=loo,summary=stats(loo)))
        print('STRESS',scale,stats(loo),[v[0]['model'] for v in full.values()],flush=True)
    fitting.data=original
    # Independent adaptive integration in Gaussian distance, with no shared Gauss-Hermite nodes.
    basecheck=load('score')['variants'][0]['full'];checks=[]
    for family in ('GR','clock'):
        out0=basecheck[family][0];row=next(r for r in base if all(r.get(k)==v for k,v in out0['model'].items()))
        sg=out0['sigma'];dire=fitting.direction(10.6847,41.269);apex=np.array(out0['nuis']);pts=[]
        for obs,point in zip(orig,out0['point']):
            direction=fitting.direction(obs['RA_deg'],obs['Dec_deg']);angle=float(direction@dire);s=.77*.55
            D=obs['D_MW_Mpc'];de=obs['sigma_D_Mpc'];vv=obs['VLG_km_s'];err=np.hypot(sg,obs['sigma_v_km_s'])
            def integrand(z):
                d=D+z*de;R=np.sqrt(d*d+s*s-2*d*s*angle)
                residual=vv-(d-s*angle)/R*np.interp(R,RGRID,row['v'])-direction@apex
                return np.exp(-.5*(z*z+(residual/err)**2))/(2*np.pi*err)
            # Resolve every tabulated radial interpolation knot along this sight line.
            lower=max(-9.,-D/de);upper=9.;p=[]
            for R in RGRID:
                disc=R*R-s*s*(1-angle*angle)
                if disc>=0:
                    for d in (s*angle-np.sqrt(disc),s*angle+np.sqrt(disc)):
                        zz=(d-D)/de
                        if lower<zz<upper:p.append(zz)
            integral=quad(integrand,lower,upper,points=sorted(set(p)),epsabs=2e-13,limit=500)[0]
            pts.append(float(np.log(integral)-point))
        checks.append(dict(family=family,per_tracer_log_error=pts,max_absolute=max(abs(x) for x in pts),total=sum(pts)))
    print('QUADRATURE',[(r['family'],r['max_absolute'],r['total']) for r in checks])
    store('controls',dict(stress_count=len(stress),regular=sum(q['status']=='regular' for q in stress),compact_count=len(compact()),variants=out,independent_likelihood=checks))
if __name__=='__main__':main()
