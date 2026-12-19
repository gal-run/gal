"""How much present mass is supported by the measured history of star formation?"""
import json
import sys
from pathlib import Path
from math import sqrt, log10, pi
import numpy as np
from scipy.integrate import quad
from numpy.polynomial.legendre import leggauss

MPC_M=3.085677581491367e22
MSUN_KG=1.98847e30
G=6.67430e-11
YR_S=365.25*86400
HUBBLE=70e3/MPC_M
RHO_CRIT=3*HUBBLE**2/(8*pi*G)*MPC_M**3/MSUN_KG
OMEGA_M=.3
RHO_REF=.7*RHO_CRIT
RHO_BAR=.049*RHO_CRIT

def IMF_fraction(threshold):
    def integral(a,b,s):return (b**(2-s)-a**(2-s))/(2-s)
    denominator=integral(.08,.5,1.3)+.5*integral(.5,100,2.3)
    return .5*integral(threshold,100,2.3)/denominator

def bins(data):
    result=[]
    for i,row in enumerate(data['driver']):
        lo,hi=row['z']
        if i==0:hi=.07
        if i==1:lo=.07
        err=sqrt(sum(row[n]**2 for n in ('poisson','cosmic_variance','agn')))
        result.append(('Driver',lo,hi,lambda z,l=row['log_sfr'],e=err:(l,e,e)))
    hst=data['hst']
    # Interpolate the published dust-corrected log rate. z=10.4 simply anchors the endpoint of the HST segment.
    def rate_hst(z):
        zs=[q['z'] for q in hst]
        def interp(k):return np.interp(z,zs,[q[k] for q in hst])
        return interp('log_sfr')-log10(data['photometry']['salpeter_to_chabrier']),interp('dex_low'),interp('dex_high')
    hedges=[5,5.9,6.8,7.9,8.5]
    result.extend(('HST',lo,hi,rate_hst) for lo,hi in zip(hedges,hedges[1:]))
    edges=[8.5,9.5,10.5,11.5,13.5,15.5]
    conv=log10(data['photometry']['jwst_KUV']/data['photometry']['salpeter_to_chabrier'])
    for lo,hi,row in zip(edges,edges[1:],data['jwst']):
        result.append(('JWST',lo,hi,lambda z,a=row:(a['log_uv']+conv,a['dex_low'],a['dex_high'])))
    for a,b in zip(result,result[1:]):assert a[2]==b[1]
    return result

def history(data,k,offset=0):
    nodes,weights=leggauss(32)
    result={'Driver':0.,'HST':0.,'JWST':0.}
    independent=0.
    for src,lo,hi,fn in bins(data):
        def f(z):
            val,lower,upper=fn(z)
            val+=min(0,offset)*lower+max(0,offset)*upper
            return 10**val*(1+z)**(k-1)/(HUBBLE*YR_S*sqrt(OMEGA_M*(1+z)**3+1-OMEGA_M))
        result[src]+=quad(f,lo,hi,epsabs=0,epsrel=2e-12)[0]
        # Independent integration in a, weighted time kernel (1+z)^(k-1) dz = -a^(-k-1) da.
        a0,a1=1/(1+hi),1/(1+lo)
        def fa(a):
            val,lower,upper=fn(1/a-1)
            val+=min(0,offset)*lower+max(0,offset)*upper
            return (10**val)*a**(-k-1)/(HUBBLE*YR_S*sqrt(OMEGA_M/a**3+1-OMEGA_M))
        independent+=(a1-a0)/2*sum(w*fa((a0+a1+(a1-a0)*n)/2) for n,w in zip(nodes,weights))
    total=sum(result.values())
    assert abs(independent/total-1)<1e-10
    return dict(by_source=result,total=total,independent_relative_error=abs(independent/total-1))

def remapping():
    # Fixed observed sources and flux per solid angle/redshift. Separate from refitting a flux-limited LF.
    rows=[]
    for z in (.5,3,9):
        alt=lambda zz:sqrt(.24*(1+zz)**3+.76*(1+zz)**.45)*74
        fid=lambda zz:sqrt(.30*(1+zz)**3+.70)*70
        df=quad(lambda zz:1/fid(zz),0,z)[0];da=quad(lambda zz:1/alt(zz),0,z)[0]
        luminosity_ratio=(da/df)**2
        inverse_volume_ratio=(df/da)**2*alt(z)/fid(z)
        transformed=luminosity_ratio*inverse_volume_ratio
        check=transformed*fid(z)/alt(z)
        assert abs(check-1)<1e-12
        rows.append(dict(z=z,luminosity_ratio=luminosity_ratio,
                         inferred_rate_ratio=transformed,weighted_mass_ratio=check))
    return rows

def analyze(data):
    kernels={str(k):history(data,k) for k in (0,1,2,3)}
    central=kernels['3']['total']
    fstar=IMF_fraction(20)
    assert 0<fstar<IMF_fraction(8)<1
    choices=[]
    for f in (1.,IMF_fraction(8),fstar,.03):
        pred=f*central
        choices.append(dict(remnant_fraction=f,present_mass_density=pred,
                      fraction_of_reference=pred/RHO_REF,
                      uniform_multiplier_to_reference=RHO_REF/pred,
                      missing_initial_seed_Msun_per_comoving_Mpc3={
                          str(z):(RHO_REF-pred)/(1+z)**3 for z in (10,15,20,25)},
                      missing_initial_seed_fraction_of_baryons={
                          str(z):(RHO_REF-pred)/((1+z)**3*RHO_BAR) for z in (10,15,20,25)}))
    return dict(mass_units='solar mass per comoving Mpc cubed',fiducial_H0=70,
                conventional_reference_density=RHO_REF,critical_density=RHO_CRIT,
                measured_window=[.02,15.5],power_weighted_star_formation=kernels,
                k3_all_bins_shifted=[history(data,3,i)['total'] for i in (-1,1)],
                choices=choices,source_remapping=remapping(),
                estimated_local_SMBH_density=1e6,
                SMBH_inventory_fraction_of_reference=1e6/RHO_REF,
                independence='Empirical rate bins, assumed instantaneous remnant production and universal k. f is an assumption; Kroupa proxy assumes maximal retention of all initial mass above 8 or 20 solar masses. The source catalogs use Chabrier-equivalent normalizations; no measured remnant yield or time-resolved accretion history supplied.',
                uncertainties='All-bin shifts are sensitivity ranges, not a joint confidence interval. UV measurements truncate at M_UV=-17 and do not bound unseen dusty/faint populations. IMF, delay, accretion, later sources and earlier seeds may change the ledger. SMBH inventory is only its own population.',
                comparison='RHO_REF is an independently specified comparison benchmark, not a seed-density input.')

if __name__=='__main__':
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_text())),indent=2))
