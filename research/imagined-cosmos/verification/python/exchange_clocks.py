"""A stellar birth clock and an orbit-drift forecast for a universal M proportional to a^k."""
from math import asinh, sinh, sqrt, log
from pathlib import Path
import json
import sys
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

MPC_M=3.085677581491367e22
YR_S=365.25*86400
CLOCKS=[(67.4,.315),(70.,.3),(73.,.3)]

def hubble_gyr(h0):
    return MPC_M/(h0*1e3)/(1e9*YR_S)

def cosmic_age(a,h0,om):
    return hubble_gyr(h0)*2/(3*sqrt(1-om))*asinh(sqrt((1-om)/om)*a**1.5)

def birth_a(age,h0,om):
    hub=hubble_gyr(h0)
    t=cosmic_age(1,h0,om)-age
    if t<=0:raise ValueError('Age exceeds the adopted expansion age.')
    a=(sqrt(om/(1-om))*sinh(1.5*sqrt(1-om)*t/hub))**(2/3)
    def lb(x):
        return hub*quad(lambda u: 1/(u*sqrt(om/u**3+1-om)),x,1,epsabs=2e-13)[0]
    other=brentq(lambda x: lb(x)-age,1e-9,1)
    assert abs(other-a)<2e-11
    return a

def max_age(mass,floor,k,h0,om):
    amin=(floor/mass)**(1/k)
    flat=cosmic_age(1,h0,om)-cosmic_age(amin,h0,om)
    # Friedmann H^2 >= H0^2 Omega_m a^-3 for an independently known conserved component.
    ceiling=2*hubble_gyr(h0)*(1-amin**1.5)/(3*sqrt(om))
    assert flat<ceiling and abs(birth_a(flat,h0,om)-amin)<1e-12
    return dict(min_scale_factor=amin,flat_LCDM_age_limit_Gyr=flat,
                conserved_matter_age_ceiling_Gyr=ceiling)

def analyze(data):
    rows=[]
    for name, obj in data['gaia'].items():
        m=obj['mass'];is3=name=='Gaia BH3'
        ages=[10,11,12,13] if is3 else [obj['companion_age_gyr']]
        limits=[dict(h0=h0,omega_m=om,mass=m+s*obj['mass_sigma'],mass_sigma_offset=s,
                     floor=floor,**max_age(m+s*obj['mass_sigma'],floor,3,h0,om))
                for h0,om in CLOCKS for s in (-3,0,3) for floor in (1.,2.,2.2,3.)]
        out=[]
        for age in ages:
            a=birth_a(age,*CLOCKS[0])
            out.append(dict(assumed_coeval_age_Gyr=age,formation_z=1/a-1,
                            inferred_birth_mass=m*a**3,k_max_for_floor_2p2=log(m/2.2)/log(1/a)))
        row=dict(name=name,observed_mass=m,reference_ages=out,limits=limits)
        if not is3:
            # Distribution-free survival bracket at the central measured mass. Do not invent joint samples.
            b=obj['central_age_intervals_gyr'];m0=obj['companion_age_gyr']
            quantiles=sorted([(0.,0.),(.5,m0),(1.,cosmic_age(1,*CLOCKS[0]))]+
                             [(p,z) for (lo,hi),tail in zip(b,[.1585,.0225,.0015])
                              for p,z in [(tail,lo),(1-tail,hi)]])
            t=max_age(m,2.2,3,*CLOCKS[0])['flat_LCDM_age_limit_Gyr']
            lower=max(p for p,z in quantiles if z<t);upper=min(p for p,z in quantiles if z>=t)
            row['central_mass_failure_probability_bracket']=[1-upper,1-lower]
            row['published_mass_and_age_marginalized_failure_probability']=data['gaia_mass_below_2p2_published'][name]['3']
        else:
            ceiling=max_age(m,2.2,3,*CLOCKS[0])['flat_LCDM_age_limit_Gyr']
            row['minimum_delay_after_13_Gyr_population_Gyr']=13-ceiling
            # The positivity-only ceiling depends on physical omega_m = Omega_m*h^2.
            # This inverts it without selecting a particular dark-energy history.
            row['maximum_physical_conserved_omega_m_at_age_13']=[
                dict(mass_sigma_offset=j,
                     omega_m=(2*hubble_gyr(100.)*(1-sqrt(2.2/(m+j*obj['mass_sigma'])))/(3*13))**2)
                for j in (0,3)]
            row['conservative_age_precision_at_mass_plus_3sigma_Gyr']=(
                13-max_age(m+3*obj['mass_sigma'],2.2,3,*CLOCKS[0])['conserved_matter_age_ceiling_Gyr'])/3
            # Ideal known ephemeris, adiabatic fixed eccentricity, no companion mass transfer.
            frac=m/(m+obj['companion_mass']);h=1/(hubble_gyr(CLOCKS[0][0])*1e9)
            rates={'fixed_specific_angular_momentum':-2*frac*3*h,
                   'fixed_total_orbital_angular_momentum':(frac-3)*3*h}
            row['timing_forecast']={k:dict(Pdot_over_P_per_year=v,
                         ephemeris_offset_seconds_10yr=.5*abs(v)*100*YR_S,
                         ephemeris_offset_seconds_20yr=.5*abs(v)*400*YR_S) for k,v in rates.items()}
            row['conditional_age_precision_3sigma_Gyr']=(13-max_age(m+3*obj['mass_sigma'],2.2,3,*CLOCKS[0])['flat_LCDM_age_limit_Gyr'])/3
        rows.append(row)
    return dict(clock='Flat dust plus Lambda benchmarks; other terms assumed negligible. The separate ceiling requires conserved known matter and nonnegative remaining densities in flat GR.',
        independent_inverse='Closed-form sinh solution checked by quadrature and root finding.',
        caveat='The age of the present stellar companion or its old cluster need not date the last mass-setting event. Delay, late capture from an unrelated population or a different minimum mass alter the test. Published posterior fractions are conditional on stellar priors; no independent probabilities are multiplied.',systems=rows)

if __name__=='__main__':
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_text())),indent=2))
