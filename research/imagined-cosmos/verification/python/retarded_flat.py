"""Compare two matched vacua at the same physical trace-cancellation frequency."""
import argparse
import json
from pathlib import Path

import mpmath as mp

from retarded_balls import suggested

C = mp.mpf('-3.5')

def two_spectral_forms(z):
    """Compute -J(z)/z by independent Feynman-parameter and phase-space integrals."""
    unit = 16*mp.pi**2
    def f(x):
        a = x*(1-x)
        return mp.log1p(z*a)/z if z else a
    parameter = mp.quad(f,[0,mp.mpf('.5'),1])/unit
    phase_space = mp.quad(lambda v: v*v/(2*(1+z*(1-v*v)/4)),[0,1])/unit
    return parameter, phase_space

def flat_wick(z):
    # Positive series for the massive two-particle moments, alternating in z;
    # compute (F(z)-F(0))/z without a subtraction of two nearly equal numbers.
    if not z:
        return mp.mpf(0)
    a0 = 1/(96*mp.pi**2)
    f, slope, term = a0, mp.mpf(0), a0
    for n in range(1,105):
        previous = term
        term *= -z*n/(2*(2*n+3))
        f += term
        slope += -previous*n/(2*(2*n+3))
        if abs(term) < abs(a0)*mp.mpf('1e-80'):
            break
    return z*(C*f+slope)/3

def run():
    v = Path(__file__).resolve().parents[1]
    old = json.loads((v/'results/massive-pole.json').read_text())['late_scale_comparison']
    with mp.workdps(165):
        checks = []
        for val in ('0','1e-60','.01','.2','0.2857142857142857','1','16','10000'):
            z=mp.mpf(val); p,s=two_spectral_forms(z)
            assert abs(p-s)<mp.mpf('1e-120')
            if 0 < z <= mp.mpf('.3'):
                k=((1+C*z)*s-1/(96*mp.pi**2))/3
                assert abs(flat_wick(z)-k)<mp.mpf('1e-77')
            # Contract the published spin-zero stress polarization before integrating.
            # Eq. (31b) of Anderson et al., in the author's electronic edition.
            A=1/(96*mp.pi**2);B=1/(960*mp.pi**2)
            def projected(v):
                q=(1-v*v)/4
                return v*v*(q-C)**2/((1+z*q)*32*mp.pi**2)
            dispersion=z*(C*A-B)/3+z*z*mp.quad(projected,[0,mp.mpf('.5'),1])/3
            trace=(1+C*z)*((1+C*z)*p-A)/3
            assert abs(trace-dispersion)<mp.mpf('1e-120')*max(1,abs(trace))
            checks.append(dict(z=val,from_feynman=mp.nstr(p,23),from_phase_space=mp.nstr(s,23),
                               difference=mp.nstr(abs(p-s),8),spin_zero_trace=mp.nstr(trace,22),
                               spin_zero_from_published_dispersion=mp.nstr(dispersion,22),
                               spin_zero_difference=mp.nstr(abs(trace-dispersion),8)))
    with mp.workdps(380):
        m=mp.mpf(old['required_mass_eV'])/mp.mpf(old['M_reduced_eV']);e=m*m
        d=mp.mpf(suggested(m,mp.mpf(0)));t=12+d;k=e/t
        a=mp.mpf(1469)/(1440*mp.pi**2);anomaly=k*a
        zstar=-1/C;Lstar=t*zstar;crit=1/Lstar
        cases=[('zero',mp.mpf(0)),('below',mp.mpf('.9')),('flat equality',mp.mpf(1)),
               ('inside overlap',1+anomaly/2),('curved equality',1+anomaly),
               ('above overlap',1+2*anomaly),('zeta one',1/crit),
               ('zeta ten',10/crit),('zeta 1e120',mp.mpf('1e120')/crit),
               ('zeta 1e245',mp.mpf('1e245')/crit)]
        rows=[]
        for label,eta in cases:
            zeta=eta*crit
            mstar=1-eta;dstar=anomaly+mstar
            # Use the exact symbolic identities on the two endpoint-equality rows.
            if label=='curved equality': dstar=mp.mpf(0);mstar=-anomaly
            D=lambda z: 1-zeta*t*z-e*(1+C*z)*flat_wick(z)
            assert abs(D(zstar)-mstar) < mp.mpf('1e-110')*max(1,abs(mstar))
            ds_positive=dstar>0;flat_negative=mstar<0
            assert ds_positive or flat_negative
            row=dict(case=label,zeta=mp.nstr(zeta,18),flat_at_vertex=mp.nstr(mstar,12),de_sitter_at_vertex=mp.nstr(dstar,12),
                     de_sitter_open_sign_bracket=ds_positive,flat_open_sign_bracket=flat_negative)
            if flat_negative:
                # y = zeta*t*z. The massive kernel correction can be far below binary64 precision.
                lo=mp.mpf(0);hi=min(mp.mpf(2),eta)
                for _ in range(150):
                    mid=(hi+lo)/2
                    if D(mid/(zeta*t))>0:lo=mid
                    else:hi=mid
                assert D(lo/(zeta*t))>0 and D(hi/(zeta*t))<=0
                ratio=mp.sqrt((hi+lo)/(2*zeta))
                row.update(flat_growth_Omega_over_H=mp.nstr(ratio,22),
                           flat_doubling_time_in_reference_Hubble_units=mp.nstr(mp.log(2)/ratio,22))
            rows.append(row)
        return dict(convention='Same V=0, mass, Newton coefficient, xi=-1 and local beta3 in matched flat and invariant near-critical de Sitter vacua.',
                    flat_Jprime_0=mp.nstr(-1/(96*mp.pi**2),22),phase_space_threshold_in_mass_units=4,
                    same_physical_Omega_or_laplacian_squared_over_m_squared=mp.nstr(zstar,22),
                    de_sitter_minus_flat_at_vertex=mp.nstr(anomaly,22),zeta_flat_critical=mp.nstr(crit,22),
                    spectral_controls=checks,coefficient_tests=rows,
                    limitation='At least one exact background is unstable; the disjunction alone does not prove that every positive coefficient destabilizes de Sitter. An arbitrarily slow flat mode need not be measurable.')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('path',nargs='?');args=parser.parse_args()
    body=json.dumps(run(),indent=2)+'\n'
    if args.path:Path(args.path).write_text(body)
    else:print(body,end='')
