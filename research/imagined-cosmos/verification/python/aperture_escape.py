"""Sharp projected-mass budget for an exterior halo with bounded escape potential.

Radii are kpc, masses solar masses, speeds km/s. The design is conditional.
"""
import argparse
import json
from math import exp, expm1, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import gammainc

G=4.30091727003628e-6


def shell_fraction(R,r):
    if r<=R:
        return 1.
    x=(R/r)**2
    return x/(1+sqrt(1-x))


def run():
    data=json.loads((Path(__file__).resolve().parents[1]/"inputs/aperture-e325.json").read_text())
    R=data["ring_kpc"]
    rng=np.random.default_rng(8251)
    checks=[]
    for r0 in (2.,3.,10.,30.,100.):
        q=r0*shell_fraction(R,r0)
        for _ in range(24):
            radii=r0*np.exp(rng.uniform(0,7,45))
            masses=np.exp(rng.uniform(0,14,45))
            projection=sum(m*shell_fraction(R,r) for m,r in zip(masses,radii))
            potential=sum(masses/radii)
            assert projection<=q*potential
            checks.append(projection/(q*potential))
        # A shell arbitrarily close on the exterior attains the supremum.
        assert (r0*(1+1e-14)*shell_fraction(R,r0*(1+1e-14)))/q>1-2e-7
    # Two independent integrations: shell caps in spherical coordinates
    # and density columns in cylindrical coordinates, including the tails.
    gaussian=[]
    for a in (1.,5.,25.,100.,1000.):
        for r0 in (3.,10.,30.,100.):
            density=lambda r:exp(-.5*(r/a)**2)/((2*pi)**1.5*a**3)
            # Dimensionless co-ordinate prevents the wide Gaussian sampling
            # problem of direct infinite-interval integration in kpc.
            exterior=quad(lambda t:4*pi*(a*t)**2*density(a*t)*a*shell_fraction(R,a*t),
                          r0/a,max(16.,r0/a+10),epsabs=1e-17,epsrel=1e-10)[0]
            cyl=quad(lambda b:4*pi*b*quad(lambda h:density(np.hypot(b,a*h))*a,
                     sqrt(r0*r0-b*b)/a,max(16.,r0/a+10),epsabs=1e-17)[0],
                     0,R,epsabs=1e-17,epsrel=2e-10)[0]
            flux=sqrt(2/pi)/a*exp(-.5*(r0/a)**2)
            cap=(r0*shell_fraction(R,r0))*flux
            assert abs(exterior-cyl)<max(2e-13*max(-expm1(-R**2/(2*a*a)),1e-10),1e-17)
            assert exterior<=cap*(1+2e-8)+1e-18
            gaussian.append(dict(halo_width_kpc=a,outer_radius_kpc=r0,cap_fraction=cap,
                                 measured_fraction=exterior,independent_column=cyl))
    # Conservative escape upper limit uses total potential without subtracting
    # any interior mass. Retaining a lower bound on M(<r0) tightens the result.
    lens,dlens=data["lens_mass_solar"],data["lens_mass_sigma_solar"]
    inner,dinner=1.50e11,.12e11
    z=1.6448536269514722
    sigma_direct=np.hypot(4*dlens/3,dinner)
    margin=4*lens/3-inner-z*sigma_direct
    rows=[]
    for r0 in (3.,5.,10.,20.,30.,50.,100.):
        q=r0*shell_fraction(R,r0)
        vmax=sqrt(2*G*margin/q)
        rows.append(dict(tracer_radius_kpc=r0,max_total_escape_upper_km_s=vmax,
                         outer_mass_cap_at_800_km_s=q*800**2/(2*G),
                         design_gap_after_stat_solar=margin))
    # Example with a deterministic escape bound conditional on calibration.
    # Also report a simultaneous 95% design using separate one-sided 97.5% limits.
    inner97=4*lens/3-inner-1.95996398454*sigma_direct
    r0=10.
    q=r0*shell_fraction(R,r0)
    v97=sqrt(2*G*inner97/q)
    # Place the reference probe directly on the ring. Interior mass enters
    # identically on both sides of the potential budget. This does not require
    # knowing the inner profile; a compact internal mass saturates the bound.
    lens_low=lens-1.95996398454*dlens
    ring_v=sqrt(8*G*lens/(3*R))
    ring_lower=sqrt(8*G*lens_low/(3*R))
    ring_result=dict(central_ring_velocity_threshold_km_s=ring_v,
        threshold_using_97p5_lower_ring_mass_km_s=ring_lower,
        independent_97p5_escape_sigma_if_800=(ring_lower-800)/1.95996398454,
        equivalent_gravitational_doppler_velocity_km_s=ring_lower**2/(2*299792.458),
        equivalent_fractional_clock_shift=ring_lower**2/(2*299792.458**2))
    theta=data["ring_arcsec"]*pi/(180*3600)
    ratio=data["smith_lucey_distance_ratio"]
    angular_v=sqrt(2*299792.458**2*theta*ratio/3)
    D=R/theta
    mass_from_angle=299792.458**2*D*theta**2*ratio/(4*G)
    assert abs(angular_v-sqrt(8*G*mass_from_angle/(3*R)))<1e-10
    ring_result.update(circular_lens_angular_threshold_km_s=angular_v,
                       corresponding_circular_lens_mass_solar=mass_from_angle,
                       ratio_Ds_to_Dls=ratio,theta_E_arcsec=data["ring_arcsec"])
    shells=[]
    for radius in (3.,5.,10.,20.,50.):
        mass=.3*lens/shell_fraction(R,radius)
        shells.append(dict(radius_kpc=radius,total_mass_for_point3_lens=mass,
                          zero_force_interior=True,added_escape_speed_squared=2*G*mass/radius))
    for radius in (.3,1.,2.,3.,10.,40.,1000.):
        cap=R/max(R,radius)
        assert shell_fraction(R,radius)<=cap+1e-15
    return dict(ring_only_certificate=ring_result,hidden_shells=shells,ensemble_size=len(checks),largest_random_ratio=max(checks),gaussian_tests=gaussian,
                lens_mass_solar=lens,lens_sigma_solar=dlens,assumed_inner_aperture_mass=inner,
                assumed_inner_sigma=dinner,assumed_independent_inner_and_ring=True,radius_kpc=R,
                direct_mass_gap_sigma_solar=sigma_direct,one_sided_deterministic_vcap_design=rows,
                simultaneous_95_design=dict(radius_kpc=r0,escape_97p5_upper_limit_km_s=v97,
                    escape_error_if_center_800_km_s=(v97-800)/1.95996398454,assumed_center_km_s=800.,
                    conservative_exterior_allowance_solar=inner97),
                observed_group_los_dispersion_km_s=288,observed_group_error_km_s=26,
                group_source="10.1093/mnras/stt1141",
                caveats="The aperture mass attributed to r <= r0 is a prospective measurement. The group dispersion is measured but is not an upper bound on escape speed. Potential reference, environment, geometry and covariance must be controlled.")


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    a.output.write_text(json.dumps(run(),indent=2)+"\n")
