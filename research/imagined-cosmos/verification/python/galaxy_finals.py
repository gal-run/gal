"""Validate extended-grid winners, retarded-time scale and convergence with angular-resolution changes."""
import numpy as np
from galaxy_profiles import RGRID,clock,store,C,H
from galaxy_score import load,library
from galaxy_controls import compact
def main():
    stress=load('stress-grid')['rows'];base=library()
    f=load('controls');winners={z['model']['index'] for o in f['variants'] for z in o['loo']['clock']+o['full']['clock']}
    rows=[];lookup={z['index']:z for z in base+stress if z['family']=='clock'}
    for i in sorted(winners):
        old=lookup[i];group=[]
        for n,scheme in [(208,'constrained'),(284,'free'),(400,'constrained')]:
            z=clock(old['radius'],old['curvature'],old['entropy'],old['initial_km_s'],old['edge'],n,scheme,dt=.006)
            if z['status']=='regular':
                region=(RGRID>=.6)&(RGRID<=3.5)
                z['max_velocity_change']=float(max(abs(np.array(z['v'])[region]-np.array(old['v'])[region])))
            group.append(z)
        print('STRESS-REPLAY',i,[(z['status'],z.get('max_velocity_change')) for z in group])
        rows.append(dict(index=i,runs=group))
    # Illustrative weak-field size, not a full off-centre light cone.
    off=[]
    for r in [.6,.96,2.,3.5]:
        potential=1.3271244e11*5e12/(r*3.0856775814913673e19*C)
        cosmic=(C*H*r)**2/C
        off.append(dict(R_Mpc=r,GM_over_cR_km_s=potential,homogeneous_light_travel_correction_scale_km_s=cosmic))
    store('finals',dict(clock=rows,weak_field=off,point_mass_example_Msun=5e12))
if __name__=='__main__':main()
