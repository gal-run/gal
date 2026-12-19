"""Independent pressureless mass-shell controls and cross-discretization tests at actual fitted points."""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from galaxy_profiles import clock, RGRID, C,H,MU,store
from galaxy_score import load,library,Survey,stats
def gr_age():
    ref=load('gr');tab=ref['tabulation'];out=[]
    for k,b,bd in zip(tab['K'],tab['b'],tab['bdot']):
        def age_up(bb,turn=False):
            # At a turnaround x=1 is an integrable square-root singularity. x=1-u^2 removes it.
            def fun(u):
                B=bb*(1-u*u)
                if turn:
                    den=(bb-B)*(MU/(B*bb)-B-bb)
                else:den=B*B+MU/B-k
                return 2*bb*u/np.sqrt(den)
            return quad(fun,0,1,epsabs=4e-10,epsrel=4e-10)[0]
        if bd>0:age=age_up(b)
        else:
            rc=(MU/2)**(1/3);bt=brentq(lambda z:z*z+MU/z-k,1e-10,rc,xtol=4e-15)
            age=2*age_up(bt,True)-age_up(b)
        out.append(dict(K=k,phase_error=age-ref['age'],energy_error=bd*bd-(b*b+MU/b-k)))
    return out
def main():
    models=library();sc=load('score')
    picks={v['full']['clock'][0]['model']['index'] for v in sc['variants']}
    picks.update(z['model']['index'] for v in sc['variants'] for z in v['loo']['clock']+v['sky_blocks']['clock'])
    # Every action profile selected anywhere in the primary fits gets an independent integrator and a finer grid.
    checked=[]
    for z in models:
        if z['family']!='clock' or z['index'] not in picks:continue
        group=[]
        for n,scheme in [(192,'constrained'),(256,'free'),(384,'constrained')]:
            out=clock(z['radius'],z['curvature'],z['entropy'],z['initial_km_s'],z['edge'],n,scheme,dt=.006)
            out['index']=z['index']
            if out['status']=='regular':
                rr=(RGRID>=.6)&(RGRID<=3.5);out['max_velocity_change']=float(np.max(abs(np.array(out['v'])[rr]-np.array(z['v'])[rr])))
            group.append(out)
        checked.append(dict(index=z['index'],runs=group));print('CHECK',z['index'],[(a['status'],a.get('max_velocity_change')) for a in group],flush=True)
    gr=gr_age();print('GR-phase',max(abs(z['phase_error']) for z in gr),max(abs(z['energy_error']) for z in gr))
    store('adverse',dict(clock=checked,GR_age=gr))
if __name__=='__main__':main()
