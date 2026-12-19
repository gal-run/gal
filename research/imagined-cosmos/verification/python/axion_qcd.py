"""Independently evaluate the cyclic QCD potential and isolate its unconstrained high harmonic."""
from pathlib import Path
import json, math
import mpmath as mp

ROOT=Path(__file__).resolve().parents[1]
def inputs():return json.loads((ROOT/'inputs/axion-calibration.json').read_text())

def coefficient(n,z,chi):
    A=chi*(1+z)/z
    return -(2 if n else 1)*A*z**n*mp.binomial(mp.mpf('.5'),n)*mp.hyp2f1(-mp.mpf('.5'),n-mp.mpf('.5'),n+1,z*z)

def moments(n,z,chi):
    # Only odd multiples contribute to the difference between 0 and pi/n.
    amps=[n*coefficient(k*n,z,chi) for k in range(1,10)]
    width=abs(2*sum(amps[::2]))
    curvature=-sum(a*(k*n)**2 for k,a in enumerate(amps,1))
    return width,curvature,amps

def raw(n,z,chi,theta,curvature=False):
    A=chi*(1+z)/z
    def one(t):
        s=mp.sqrt(1+2*z*mp.cos(t)+z*z)
        if curvature:return A*z*mp.cos(t)/s+A*z*z*mp.sin(t)**2/s**3
        return -A*s
    return mp.fsum(one(theta+2*mp.pi*k/n) for k in range(n))

def main():
    mp.mp.dps=145
    p=inputs(); z=mp.mpf(str(p['quark_ratio']));chi=(mp.mpf(str(p['susceptibility_fourth_root_MeV']))*10**6)**4
    obs=mp.mpf(str(p['observed_density_eV4']))
    sweep=[]
    for n in range(5,171):
        # First crossing is inspected below with nine harmonics and a 145-digit raw quadrature.
        width=abs(2*n*coefficient(n,z,chi))
        sweep.append(dict(N=n,first_harmonic_peak_to_trough_over_observed=float(width/obs)))
    near=lambda zs,par: min(range(5+((par-5)%2),171,2),key=lambda n:abs(mp.log(abs(2*n*coefficient(n,zs,chi))/obs)))
    matched=[near(z,par) for par in (0,1)]
    checks=[]
    for n in sorted(set([5,6,50,170,*matched,*(x-2 for x in matched),*(x+2 for x in matched)])):
        wid,cur,amps=moments(n,z,chi)
        absolute0=raw(n,z,chi,mp.mpf(0)); opposite=raw(n,z,chi,mp.pi/n)
        rawc=raw(n,z,chi,mp.mpf(0),True)
        errors=(abs(abs(opposite-absolute0)/wid-1),abs(rawc/cur-1))
        assert max(errors)<mp.mpf('1e-12')
        # Extremum classification across a cell, independent of the Fourier expansion.
        for k in range(1,5):
            val=raw(n,z,chi,mp.pi*k/(5*n))
            assert min(opposite,absolute0)<val<max(opposite,absolute0)
        decay=z**n
        ratio_cap=(2-mp.sqrt(1-z*z))/mp.sqrt(1-z*z)
        derivative_tail=ratio_cap*decay*(4-3*decay+decay**2)/(1-decay)**3
        assert derivative_tail<1
        checks.append(dict(all_higher_derivatives_bound_over_first=float(derivative_tail),N=n,peak_to_trough_eV4=float(wid),width_over_observed=float(wid/obs),
                           curvature_at_zero_eV4=float(cur),zero_type='minimum' if cur>0 else 'maximum',
                           angular_mean_eV4=float(n*coefficient(0,z,chi)),
                           harmonic2_over_1=float(abs(amps[1]/amps[0])),
                           direct_relative_errors=[float(e) for e in errors]))
    errlo=math.hypot(p['quark_ratio_stat'],p['quark_ratio_sys_minus'])
    errhi=math.hypot(p['quark_ratio_stat'],p['quark_ratio_sys_plus'])
    variation=[]
    for zs in (z-errlo,z,z+errhi):
        variation.append(dict(z=float(zs),nearest_even=near(zs,0),nearest_odd=near(zs,1),
                              fixed_even_width_ratio=float(abs(2*matched[0]*coefficient(matched[0],zs,chi))/obs)))
    n=matched[0];lam=obs/(5*n)
    # A smooth single-sector addition invisible to v(0), v''(0) and v''''(0).
    delta=lambda t:lam*(1-mp.cos(t))**3*mp.cos(n*t)
    derivatives=[mp.diff(delta,0,k) for k in (0,2,4)]
    assert max(map(abs,derivatives))<obs*mp.mpf('1e-100')
    err=0
    for t in (mp.mpf(0),mp.pi/n,mp.pi/(3*n),mp.pi/(7*n)):
        s=mp.fsum(delta(t+2*mp.pi*j/n) for j in range(n))
        err=max(err,abs(s-mp.mpf('2.5')*n*lam*mp.cos(n*t))/obs)
    assert err<mp.mpf('1e-120')
    one_width=2*chi*(1+z)
    out=dict(shape='leading two-flavour chiral shape normalized at theta=0; higher chiral terms at harmonics N are unmeasured',
             quark_ratio=float(z),chi_eV4=float(chi),observed_density_eV4=float(obs),
             nearest_even_N=matched[0],nearest_odd_N=matched[1],checks=checks,shape_sensitivity=variation,
             one_sector_fractional_mismatch_equal_cosmic_width=float(obs/one_width),
             high_mode=dict(N=n,lambda_eV4=float(lam),lambda_over_chi=float(lam/chi),
                 single_cosine_coefficient_for_full_width_eV4=float(obs/(2*n)),
                 projection_max_error_in_observed_units=float(err)),
             sweep=sweep)
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    main()
