"""An epsilon-zero gravity control for numerical differences between both ray solvers."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from core_initial import read,write,witness
from core_sphere import Core
from core_lightcone import ray
def main():
    rows=[];measured=read('core-lightcone.json')['rows']
    for width,model in [(2e-8,'cold'),(.002,'bridge')]:
        q=witness(width);hs=q['reference_Hstar_per_Mpc'];L=read('collapse-environment.json')['models'][model][1]['scalar']['chiH']
        for n,dx in [(256,.0015),(512,.00075)]:
            ref=next(r for r in measured if r['n']==n and r['amp']==1 and not r['flat'] and r['width']==width)
            g=Core(n,L,0.,q['mu'],q['curvature_over_Hstar2'])
            # Only the metric is used for this dust-limit control; the formal scalar has no finite-width cone.
            z,D=ray(g,dx,'scalar');zg,Dg=ray(g,dx,'gr');target=np.array(ref['observed_z'])
            ctl=PchipInterpolator(z,D)(target)/PchipInterpolator(zg,Dg)(target)-1
            sub=np.array(ref['fractional'])-ctl
            o=dict(model=model,n=n,observed_z=target.tolist(),zero_width_gravity_residual=ctl.tolist(),width_minus_zero_control=sub.tolist())
            rows.append(o);print('NULL-CONTROL',model,n,float(max(abs(ctl))),float(max(abs(sub))),flush=True)
    write('null-control',dict(rows=rows))
if __name__=='__main__':main()
