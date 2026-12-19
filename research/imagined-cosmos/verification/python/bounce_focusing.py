"""Bound a closed FLRW curvature radius, allowable bounce temperature, and post-bounce entropy production."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]

def read_inputs():
    return json.loads((ROOT/'inputs/bounce-thermal-inputs.json').read_text())

def units(p):
    c, h, k, G = (p[n] for n in ('c_m_s','h_J_s','k_J_K','G_SI'))
    mpc = p['AU_m'] * 648000 / math.pi * 1e6
    H100 = 1e5 / mpc
    rho100 = 3 * H100**2 * c**2 / (8*math.pi*G)
    a_rad = 8*math.pi**5*k**4/(15*h**3*c**3)
    # Integrate the measured blackbody law independently of the Stefan-Boltzmann formula.
    integral = quad(lambda u: u**3*math.exp(-u)/(-math.expm1(-u)),0,100,epsabs=1e-12)[0]
    b_rad = 8*math.pi*k**4/(h**3*c**3)*integral
    assert abs(b_rad/a_rad-1)<2e-14
    return dict(rho100_J_m3=rho100,rad_J_m3_K4=a_rad,hubble100_Mpc=c/1e5,Mpc_m=mpc)

def cap(D,t,ob,p,constants):
    """Use D_A <= R_today on an expanding light path, also valid with multiple spatial windings."""
    kap=(constants['hubble100_Mpc']/D)**2
    og=constants['rad_J_m3_K4']*t**4/constants['rho100_J_m3']
    yg=math.sqrt(kap/(2*og))
    yb=kap/(1.5*ob)
    y=2*kap/(1.5*ob+math.sqrt((1.5*ob)**2+8*og*kap))
    assert abs(brentq(lambda v:1.5*ob*v+2*og*v*v-kap,0.,yg*1.01)/y-1)<1e-12
    T_eV=t*p['k_J_K']/p['eV_J']
    bbn=p['thermal_benchmark_eV']; f_fixed_y=(T_eV*yg/bbn)**2
    # Cross-check the mixed root in SI using mass-energy densities and the optical radius.
    c=p['c_m_s'];G=p['G_SI'];rad=constants['rad_J_m3_K4']*(t*y)**4
    baryons=ob*constants['rho100_J_m3']*y**3
    hdot=4*math.pi*G/c**2*(baryons+4*rad/3)
    curvature=c**2*(y/(D*constants['Mpc_m']))**2
    assert abs(hdot/curvature-1)<2e-14
    return dict(D_lower_Mpc=D,omega_k_positive_upper=kap,photon_y_max=yg,baryon_y_max=yb,
                mixed_y_max=y,photon_T_max_eV=T_eV*yg,mixed_T_max_eV=T_eV*y,
                energy_fraction_at_fixed_BBN_scale_factor_upper=f_fixed_y,
                energy_fraction_for_actual_hot_bounce_upper=f_fixed_y**2,
                entropy_growth_for_actual_hot_bounce_lower=f_fixed_y**(-1.5),
                other_null_enthalpy_over_photon_enthalpy_upper=f_fixed_y-1)

def main():
    p=read_inputs();u=units(p);t=p['temperature_K'];ob=p['baryon_omega']
    thermal_error=p['temperature_sigma_K']; ob_error=p['baryon_sigma']
    sig=math.hypot(p['maser_4258_stat'],p['maser_4258_sys'])
    rows={}
    for label,D in [('NGC4258',p['maser_4258_Mpc']),('NGC4258_three_quoted_errors',p['maser_4258_Mpc']-3*sig),
                    ('tracking_low',p['maser_alternative_range_Mpc'][0]),('tracking_high',p['maser_alternative_range_Mpc'][1]),
                    ('NGC5765b',p['maser_5765b_Mpc']),('NGC5765b_lower_reported',p['maser_5765b_Mpc']-p['maser_5765b_lower_error']),
                    ('NGC6264',p['maser_6264_Mpc']),('NGC6264_lower_reported',p['maser_6264_Mpc']-p['maser_6264_lower_error'])]:
        conservative=('lower' in label or 'three_' in label or label=='tracking_low')
        pc=dict(p)
        if conservative:pc['G_SI']-=3*p['G_sigma_SI']
        tc=t-3*thermal_error if conservative else t
        oc=ob-3*ob_error if conservative else ob
        rows[label]=cap(D,tc,oc,pc,units(pc))
    meta=json.loads((ROOT/'inputs/chiral-lya-provenance.json').read_text())
    raw=gzip.decompress((ROOT/'inputs/chiral-lya-grid.txt.gz').read_bytes())
    assert hashlib.sha256(raw).hexdigest()==meta['sha256']
    dm,dh,like=np.loadtxt(io.BytesIO(raw)).T
    mode=int(np.argmax(like)); min_dm=float(min(dm))
    rd=p['horizon_standard_Mpc']
    og=u['rad_J_m3_K4']*t**4/u['rho100_J_m3']
    galaxy=1+p['galaxy_z']-3*p['galaxy_z_sigma']
    def radius(y,g,b):return u['hubble100_Mpc']/math.sqrt(1.5*b*y+2*g*y*y)
    maxradius=radius(galaxy,og,ob)
    lowradius=radius(galaxy,u['rad_J_m3_K4']*(t-3*thermal_error)**4/u['rho100_J_m3'],ob-3*ob_error)
    acoustic=dict(galaxy_y_floor=galaxy,radius_upper_at_galaxy_Mpc=maxradius,
                  baryons_only_radius_upper_Mpc=radius(galaxy,0,ob),conservative_radius_upper_Mpc=lowradius,
                  grid_min_dm_over_rd=min_dm,grid_peak_dm_over_rd=float(dm[mode]),
                  rd_upper_at_grid_peak_Mpc=maxradius/dm[mode],rd_upper_any_grid_ray_Mpc=lowradius/min_dm,
                  standard_rd_Mpc=rd,standard_rd_three_sigma_low_Mpc=rd-3*p['horizon_standard_sigma_Mpc'],
                  all_grid_DM_min_standard_three_sigma_Mpc=min_dm*(rd-3*p['horizon_standard_sigma_Mpc']),
                  example_independent_DM_Mpc=5500,example_max_sigma_Mpc_for_three_sigma=(5500-lowradius)/3,
                  census_likelihood_extrapolated=False)
    assert acoustic['rd_upper_any_grid_ray_Mpc']<acoustic['standard_rd_three_sigma_low_Mpc']
    print(json.dumps(dict(units=u,omega_gamma=og,masers=rows,acoustic=acoustic),indent=2))
if __name__=='__main__':main()
