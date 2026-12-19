"""Full-spherical noise bound for a matched nearby-clock and lensing comparison."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path

import camb
import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre, spherical_jn

from gravity_bench import C_OVER_100, response, shape

OMEGA_M = .31
H = .69
DESIGNER = 8.097636059953089e-6
SHELLS = ((.07,.13), (.02,.22), (.02,.30))
K_LIMITS = (.03,.10)


def gaussian_nodes(lower, upper, count):
    x, w = roots_legendre(count)
    return (upper+lower)/2 + (upper-lower)*x/2, w*(upper-lower)/2


def cmb_cosmology():
    params = camb.CAMBparams()
    baryon_physical = .0223
    mnu = .06
    params.set_cosmology(H0 = H*100, ombh2=baryon_physical,
                        omch2=OMEGA_M*H**2-baryon_physical-mnu/93.14, mnu=mnu)
    params.InitPower.set_params(As=2.1e-9, ns=.965)
    background = camb.get_background(params)
    last = float(background.get_derived_params()["zstar"])
    power = camb.get_matter_power_interpolator(params, nonlinear=False, hubble_units=True,
                                               k_hunit=True, kmax=.30, zmax=.4)
    return background, power, last


def background_response(bg, power, last_distance, regular, z, k):
    chi = H*bg.comoving_radial_distance(z)
    jac = H*299792.458 / bg.hubble_parameter(z)
    a = 1/(1+z)
    s, ds = regular(np.log(a))
    mu, sigma, _, _ = response(a[:,None], OMEGA_M, DESIGNER, k[None,:], s.T, ds.T)
    dm = np.sqrt(power.P(z,k) / power.P(0,k))
    geometry = jac * (1+z) * (1/chi - 1/last_distance)
    return chi, geometry[:,None]*dm, sigma/mu-1


def check_integrals(z0,z1,bg,power,chi_star,regular,z,wz):
    """Check selected transfer entries with a scalar adaptive quadrature."""
    errors = []
    for ell,k in ((9,.035),(19,.065),(28,.095),(42,.085),(58,.095)):
        kval = np.array([k])
        distance, weight, ratio_diff = background_response(bg,power,chi_star,regular,z,kval)
        integral = float(wz @ (weight[:,0]*ratio_diff[:,0]*spherical_jn(ell,distance*k)))
        linear_today=float(power.P(0,k))
        def integrand(redshift):
            distance = H*bg.comoving_radial_distance(redshift)
            jac = H*299792.458/bg.hubble_parameter(redshift)
            a=1/(1+redshift)
            s,ds=regular(np.log(a))
            mu,w,_,_=response(a,OMEGA_M,DESIGNER,k,s.item(),ds.item())
            grow=np.sqrt(float(power.P(redshift,k))/linear_today)
            return jac*(1+redshift)*(1/distance-1/chi_star) * grow * (w/mu-1)*spherical_jn(ell,k*distance)
        adaptive, tolerance = quad(integrand,z0,z1,epsabs=5e-12,epsrel=1e-9)
        diff = abs(adaptive-integral)
        assert diff < 1e-9, (z0,z1,ell,k,diff)
        errors.append(dict(ell=ell,k=k,adaptive=float(adaptive),gauss=integral,
                           difference=diff,adaptive_error_estimate=tolerance))
    return errors


def compare(noise_raw, catalogue, high, source_plane=None):
    nk,nz,max_ell = (360,192,160) if high else (180,96,128)
    k,wk = gaussian_nodes(*K_LIMITS,nk)
    ell = np.arange(8,max_ell+1)
    np.testing.assert_array_equal(noise_raw[:,0].astype(int),np.arange(noise_raw.shape[0]))
    assert noise_raw.shape[1] == 3 and np.all(noise_raw[ell,1:] > 0)
    low_noise = np.min(noise_raw[ell,1:],axis=1)
    high_noise = np.max(noise_raw[ell,1:],axis=1)
    bg,power,z_last = cmb_cosmology()
    source_z = z_last if source_plane is None else source_plane
    chi_star = float(H*bg.comoving_radial_distance(source_z))
    regular = shape(np.array([OMEGA_M]))
    p0 = power.P(0,k)
    noise_info = dict(multipoles=ell.tolist(), low_column_envelope=low_noise.tolist(),
                      high_column_envelope=high_noise.tolist())
    footprint = catalogue["releases"]["PR3"]
    output = []
    for z0,z1 in SHELLS:
        z,wz = gaussian_nodes(z0,z1,nz)
        chi,radial,slip = background_response(bg,power,chi_star,regular,z,k)
        zlens = wz[:,None]*radial
        fixed_clock = zlens*slip
        common, difference = [], []
        for angle in ell:
            jl = spherical_jn(angle,chi[:,None]*k)
            prefactor = 1.5*OMEGA_M*(angle*(angle+1))/(C_OVER_100*k)**2
            common.append(prefactor*np.sum(zlens*jl,axis=0))
            difference.append(prefactor*np.sum(fixed_clock*jl,axis=0))
        norm = (2/np.pi)*wk*k*k*p0
        common_cl = (np.array(common)**2) @ norm
        contrast_cl = (np.array(difference)**2) @ norm
        nmodes = 2*ell+1
        chi_sq = nmodes*contrast_cl/low_noise
        z_full = np.sqrt(chi_sq.sum())
        noise_high_Z = float(np.sqrt(np.sum(nmodes*contrast_cl/high_noise)))
        z_foot = float(z_full * np.sqrt(footprint["weighted_overlap"]))
        depth = (ell >= 9) & (ell <= 28)
        amp_sigma = float(1 / np.sqrt(np.sum(nmodes*common_cl/low_noise)))
        output.append(dict(
            z_range=[z0,z1], common_cl=common_cl.tolist(), squared_model_difference_cl=contrast_cl.tolist(),
            expected_delta_chi2_contributions=chi_sq.tolist(), expected_Z_full_sky=float(z_full),
            expected_Z_shared_fsky_approx=z_foot, high_noise_column_Z_full_sky=noise_high_Z,
            factor_less_noise_power_for_Z3_full_sky=float(9/z_full**2),
            factor_less_noise_power_for_Z3_shared_fsky_approx=float(9/z_foot**2),
            optimistic_Z_if_half_noise_full_sky=float(np.sqrt(2)*z_full),
            signal_fraction_from_9_to_28=float(chi_sq[depth].sum()/chi_sq.sum()),
            fraction_in_upper_tail_ell_over_100=float(chi_sq[ell>100].sum()/chi_sq.sum()),
            fractional_amplitude_error_full_sky=amp_sigma,
            direct_kernel_checks=check_integrals(z0,z1,bg,power,chi_star,regular,z,wz),
        ))
    return dict(limber_used=False, grid=dict(k=nk,z=nz,ell=[8,max_ell]), k_h_per_mpc=list(K_LIMITS),
                theory=dict(omega_m=OMEGA_M,h=H,omega_b_physical=.0223,mnu_ev=.06,
                            primordial_scalar_amplitude=2.1e-9,ns=.965,designer_amplitude=DESIGNER,
                            source_plane_redshift=source_z,source_distance_mpc_over_h=chi_star,
                            camb=camb.__version__),
                instrumental_noise=noise_info, pr3_shared_weighted_fsky=footprint["weighted_overlap"],
                distinction_threshold_sigma=3, windows=output,
                scope=("Linear spherical forecast in a fixed cosmology. Hypothetically exact time potential, foreground "
                       "and calibration. Diagonal isotropic PR3 convergence reconstruction variance. Shared-area result "
                       "is a separate mode-count approximation. No claim of joint observational evidence or measured PR4 noise."))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("noise",type=Path)
    p.add_argument("catalogue",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--fine",action="store_true")
    args=p.parse_args()
    data=json.loads(args.catalogue.read_text())
    r=compare(np.loadtxt(args.noise), data, args.fine)
    with args.noise.open("rb") as stream:
        r["instrumental_noise_sha256"] = file_digest(stream,"sha256").hexdigest()
    args.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print("LOW_SKY",json.dumps([{k:x[k] for k in ("z_range","expected_Z_full_sky",
                                                "expected_Z_shared_fsky_approx",
                                                "optimistic_Z_if_half_noise_full_sky",
                                                "fractional_amplitude_error_full_sky",
                                                "factor_less_noise_power_for_Z3_full_sky",
                                                "signal_fraction_from_9_to_28")} for x in r["windows"]]))
