"""Independent 75-digit background, normalization and freely falling clock checks."""
from pathlib import Path
import json
import mpmath as mp
V=Path(__file__).resolve().parents[1]
def main():
    mp.mp.dps=75
    j0,W,s,T,r,m=map(mp.mpf,('.4286','.2','.3','1','.000122','.30002'))
    # Rearranged energy constraint of K(v)-G(v) Box(phi), with h=H/Hstar.
    def E(a,j0,W,T,m):
        j=j0/a**3;return 1+j/(j+W)*(m/a**3+r/a**4+T-1+s*j+W)
    def h_from_action(a,j0,W,T,m):
        j=j0/a**3
        def energy(h):
            t=(h-1)/j;v=4*(s/2-W*t*t/2);K=-W+2*W*t
            return h*h-(m/a**3+r/a**4+T+v*j/2-K)
        return mp.findroot(energy,mp.sqrt(E(a,j0,W,T,m)))
    def tidal(a,j0,W,T,m):
        return E(a,j0,W,T,m)+a*mp.diff(lambda x:E(x,j0,W,T,m),a)/2
    control=[];relabel=[];unsplit=[];curv=[]
    for a in map(mp.mpf,('.01','.1','.35','1','1.5','2','5','40')):
        j=j0/a**3;h=h_from_action(a,j0,W,T,m);true=mp.diff(lambda x:tidal(a,j0,W,x,m),T)
        pred=j*(j-W/2)/(j+W)**2
        control.append(max(abs(h*h-E(a,j0,W,T,m)),abs(true-pred)))
        comp=mp.diff(lambda x:E(a,j0+x,W,T,m-s*x),0)
        ref=W*(E(a,j0,W,T,m)-1)/(j0*(j+W));unsplit.append(abs(comp-ref))
        for k in (mp.mpf('.85'),mp.mpf('1.25')):
            relabel.append(abs(E(a,j0*k,W*k,T+(1-k)*W,m+s*(1-k)*j0)-h*h)/h**2)
        curv.append({'a':float(a),'d_E_dT':float(j/(j+W)),'d_tidal_dT':float(true)})
    def clock(unit):
        # Field redefinition phi_tilde = u*phi; J_tilde = J/u, J_tilde dphi_tilde=J dphi.
        v,J=mp.mpf('.43'),mp.mpf('.28')
        return abs((unit*v)*(J/unit)-v*J)
    crossing=(2*j0/W)**(mp.mpf(1)/3)
    # Set H0 and a(today)=1. Both examples can have infinite flat spatial slices.
    H0=mp.mpf(1);dust_time=mp.mpf(2)/3;distance=mp.mpf(3)/2
    td=dust_time*(1+distance/(3*dust_time))**3
    dust_err=abs(mp.quad(lambda t:(t/dust_time)**(-mp.mpf(2)/3),[dust_time,td])-distance)
    hubble=mp.quad(lambda t:mp.exp(-H0*t),[0,mp.inf])
    assert max(control+unsplit+relabel+[dust_err,abs(hubble-1)])<mp.mpf('1e-60')
    res=dict(precision=mp.mp.dps,control_max=mp.nstr(max(control),9),compensated_error=mp.nstr(max(unsplit),9),
        relabel_error=mp.nstr(max(relabel),9),field_normalization_error=mp.nstr(max(clock(mp.mpf(x)) for x in ('.41','3.15')),9),
        parameters={k:float(v) for k,v in dict(j0=j0,W=W,T=T,m=m,r=r,s=s).items()},tidal_response=curv,
        crossing_scale_factor=float(crossing),crossing_redshift=float(1/crossing-1),
        horizon_example={'recession_over_c':1.5,'dust_arrival_over_emission':float(td/dust_time),'de_sitter_max_distance_H0_over_c':float(hubble)},
        scale_selection='Hstar=-K_v/(3 B_v) on the flat current branch. The action and shift symmetry leave its dimensionful ratio free. Baryon abundance is independent in this action.')
    (V/'results/primordial-micro.json').write_text(json.dumps(res,sort_keys=True,allow_nan=False)+'\n')
    print('MICRO',json.dumps(res))
if __name__=='__main__':main()
