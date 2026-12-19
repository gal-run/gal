"""Resolve the sign and size of the electromagnetic Wilson mass without exponentiating m_e L."""
import math
import numpy as np
from scipy.integrate import quad
from scipy.special import kve
from holonomy_circle import Circle, DATA, save

LN10 = math.log(10)


def scaled_integral(x):
    # Change variables x(cosh u-1)=t^2/2 in the defining integral for K_2.
    def kernel(t):
        a = t*t/(2*x)
        return math.exp(-t*t/2)*(1+4*a+2*a*a)/math.sqrt(1+a/2)
    return quad(kernel, 0, 15, epsabs=1e-14, epsrel=2e-14)[0]


def result(label):
    c = Circle(label)
    L = c.Lf
    e = DATA["electron_MeV"]*1e6
    mu = DATA["muon_MeV"]*1e6
    pion = DATA["pion_charged_MeV"]*1e6
    x = L*e
    scaled = scaled_integral(x)
    check = math.sqrt(x)*kve(2, x)
    assert abs(scaled-check) < 4e-14
    # Irrational exponents are stored in log form; e^-x never enters a floating-point register.
    logK = -x + math.log(scaled) - .5*math.log(x)
    log_curvature = (math.log(4*x*x/(2*math.pi**2*L**4))+logK)/LN10
    # For any n>=1, K2(ny)/K2(x) <= exp[-(ny-x)]. For the angular derivative use
    # |sin(n theta)| <= n sin(theta) on 0<theta<pi. The denominators exceed 1/2.
    error = {"electron_windings_n_ge_2": (math.log(2)-x)/LN10,
             "all_muon_windings": (math.log(2*(mu/e)**2)-(mu-e)*L)/LN10,
             "all_charged_pion_windings": (math.log((pion/e)**2)-(pion-e)*L)/LN10}
    joint_bound = max(error.values())+math.log10(len(error))
    assert joint_bound < -10000
    rho = -c.false * L**2
    ratio = log_curvature + math.log10(4*np.pi/DATA["alpha_inverse"]) + 2*math.log10(L*DATA["reduced_planck_eV"]) - math.log10(abs(rho))
    assert ratio < -10000
    return dict(L_inverse_eV=L, circumference_um=DATA["hbarc_eV_um"]*L, electron_mL=x,
                log10_leading_abs_angular_curvature_eV4=log_curvature, scaled_K2_quadrature=scaled, scaled_K2_library=check,
                uniform_log10_relative_error_upper=joint_bound, sources_of_uniform_bound=error,
                log10_leading_abs_m2ell2=ratio, bf_bound_m2ell2=-1,
                minimum_angle_mod_2pi_pi_units=1, maximum_angle_mod_2pi_pi_units=0,
                log10_upper_bound_fractional_radial_force_at_parent=(math.log(4*x*x/(2*math.pi**2))+logK+math.log(2*(x+6)/L**6/c.false))/LN10,
                BF_conclusion="positive at pi; negative but above the AdS3 bound at zero, at the parent point to exponentially small radial corrections")


def main():
    cases = {key: result(key) for key in ("one_eV", "one_keV", "electron_yukawa")}
    save("wilson", dict(cases=cases, assumptions="Periodic intrinsic spin structure, charge-conjugation-symmetric leading loop for electrons, muons and pions. Other charged particles and higher-loop corrections are outside this coefficient. The Planck mass enters the canonical normalization."))
    print("Wilson angle, log10 |m^2 ell^2|, uniform log10 relative error bound",
          [(k, v["log10_leading_abs_m2ell2"], v["uniform_log10_relative_error_upper"]) for k, v in cases.items()])


if __name__ == "__main__":
    main()
