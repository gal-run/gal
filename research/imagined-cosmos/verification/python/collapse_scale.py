"""Absolute-scale degeneracy, model-dependent global curvature comparison, and a positive quartic dispersion."""
import json
import numpy as np
from scipy.optimize import minimize_scalar,brentq
from collapse_harmonics import background
from collapse_background import V,write

def main():
    ref=json.loads((V/'results/collapse-return.json').read_text());rows={}
    for key,x in ref['witnesses'].items():
        e=x['eps'];mu=x['mu'];a=x['a_touch_unit'];K=x['curvature_over_Hstar2'];hs=x['reference_Hstar_per_Mpc']
        p,m,h,t,v,_,_,_,_,cs=background(a,e,mu,K);b=-cs;H=h*hs
        hc=background(1,e,mu,K)[2];omega=-K/hc**2
        control=[]
        for ratio in (1.,2/b,100.,10000.):
            def w2(y):return -b*y*y+y**4/ratio**2
            mfrac=minimize_scalar(w2,bounds=(0,ratio*np.sqrt(b)),method='bounded')
            actual=np.sqrt(-mfrac.fun);exact=ratio*b/2
            assert abs(actual/exact-1)<1e-9;control.append(dict(M_over_H=ratio,fastest_p_over_H=mfrac.x,max_growth_over_H=actual))
        # Bound on a global parameter within the Planck collaboration's curved-Lambda-CDM fit, no rival likelihood fit.
        rows[key]=dict(OmegaK_at_a1=omega,reference_OmegaK=.0007,reference_sigma=.0019,
                       difference_in_reference_sigmas=abs(omega-.0007)/.0019,
                       max_M_over_H_for_one_H_rate=2/b,M_over_H_to_stabilize_k084=.084/(a*H*np.sqrt(b)),cs2=cs,quartic_checks=control)
        print('SCALE',key,rows[key],flush=True)
    # All trials have the same positive physical vacuum and dustlike coefficient. Grazing trades Hstar for curvature.
    Vphys=3.;D=1.3;e=.002;g=[]
    for H in (.4,.75,1.,1.25):
        L=Vphys-(1-2*e)*H**2;a=(D/(2*L))**(1/3);K=3*L*a*a
        assert abs(K**3/(27*D**2*L/4)-1)<2e-15
        g.append(dict(Hstar=H,physical_vacuum_over_3M2=Vphys,physical_dustlike=D,absolute_curvature=K,grazing_a=a))
    write('scale',dict(regulated=rows,grazing_trade=g,reference='Planck 2018 VI Eq. 47b, TT TE EE + lowE+lensing+pre-DESI BAO; curved Lambda CDM diagnostic',doi='10.1051/0004-6361/201833910'))
if __name__=='__main__':main()
