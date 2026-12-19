"""Profile a general-relativistic curvature amplitude, radius, and distance zero point at fixed redshift."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
from core_initial import read,write,witness
from core_sphere import Core
from core_lightcone import ray
def main():
    output=[];rows=read('core-lightcone.json')['rows']
    for e,label in [(2e-8,'cold'),(.002,'bridge')]:
        for n,step in [(256,.0015),(512,.00075)]:
            truth=next(q for q in rows if q['width']==e and q['amp']==1 and not q['flat'] and q['n']==n)
            q=witness(e);hs=q['reference_Hstar_per_Mpc'];L=read('collapse-environment.json')['models'][label][1]['scalar']['chiH']
            z=np.array(truth['observed_z'][:7]);D=np.array(truth['DA_Mpc'][:7])*hs
            def residual(par):
                g=Core(n,L*np.exp(par[1]),e,q['mu'],q['curvature_over_Hstar2']*np.exp(par[0]))
                zr,gr=ray(g,step,'gr');assert z.max()<zr.max()
                d=PchipInterpolator(zr,gr)(z);raw=5*np.log(D/d)/np.log(10)
                return raw-raw.mean(),raw.mean()
            start,offset=residual([0,0])
            def jac(par):
                delta=3e-4
                steps=np.eye(2)*delta
                return np.column_stack([(residual(par+dx)[0]-residual(par-dx)[0])*(500/delta) for dx in steps])
            options=dict(bounds=(np.log([.5,.85]),np.log([1.5,1.2])),jac=jac,ftol=2e-10,xtol=2e-10,gtol=1e-9,max_nfev=30)
            attempts=[least_squares(lambda par:residual(par)[0]*1000,seed,**options) for seed in ([0.,0.],[.006,.01])]
            opt=min(attempts,key=lambda q:q.cost)
            out,cal=residual(opt.x)
            row=dict(model=label,n=n,observed_z=z.tolist(),K_ratio=float(np.exp(opt.x[0])),radius_ratio=float(np.exp(opt.x[1])),modulus_offset=float(cal),
                unprofiled_moduli=(start+offset).tolist(),profiled_moduli=out.tolist(),conditional_sigma_mag=float(np.linalg.norm(out)/3),max_abs_mag=float(max(abs(out))),evaluations=opt.nfev)
            output.append(row);print('PROFILE',label,n,row['K_ratio'],row['radius_ratio'],row['conditional_sigma_mag'],row['max_abs_mag'],flush=True)
    write('optics',dict(rows=output,equal_independent_errors=True))
if __name__=='__main__':main()
