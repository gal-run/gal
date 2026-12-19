#!/usr/bin/env python3
"""Replay the proposed QCD vacuum term and explicitly scoped control models."""

import argparse
import json
import math
import sys
from pathlib import Path

import mpmath as mp
import scipy
from scipy.integrate import quad


COLOUR_STATES = 3**2 - 1
RADIAL_NORMALIZATION = -COLOUR_STATES / (4 * math.pi**2)
ZERO_MASS_SLOPE = -COLOUR_STATES / (8 * math.pi)
QCD_SCALE_EV = 200e6
REDUCED_PLANCK_MASS_EV = 2.435e27


def radial_difference(h, gap, cutoff=None):
    """Integrate the subtracted kernel using k/max(H, gap) as the variable."""
    scale = max(h, gap)
    mass_ratio = gap / scale
    curvature_ratio = h / scale

    def integrand(momentum):
        k2 = momentum**2
        return (k2 / (k2 + mass_ratio**2)) / (
            k2 + mass_ratio**2 + curvature_ratio**2
        )

    bound = math.inf if cutoff is None else cutoff / scale
    # Splitting at one keeps the small-momentum contribution resolved at large cutoffs.
    pivot = min(1.0, bound)
    # Map the tail to a finite interval with u=1/(k+1).
    bulk = quad(integrand, 0, pivot, epsabs=1e-12, epsrel=1e-12)[0]
    if bound > pivot:
        lower = 0.0 if cutoff is None else 1.0 / (1.0 + bound)

        def reciprocal_integrand(inverse):
            k2 = (1.0 - inverse)**2
            m2 = (mass_ratio * inverse)**2
            return (k2 / (k2 + m2)) / (
                k2 + m2 + (curvature_ratio * inverse)**2
            )

        bulk += quad(reciprocal_integrand, lower, 1 / (1 + pivot),
                     epsabs=1e-12, epsrel=1e-12)[0]
    return RADIAL_NORMALIZATION * (h / scale) * bulk


def shifted_slope(h, gap):
    """Exact slope for a single shifted denominator. The density is in Lambda^4."""
    return ZERO_MASS_SLOPE * h / (math.hypot(h, gap) + gap)


def uniform_mass_slope(h):
    """Exact spectral integral of the shifted result for uniform gap in [0, 1]."""
    # Substitute m=h*sinh(t) in the spectral integral before integrating.
    limit = math.asinh(1.0 / h)
    return ZERO_MASS_SLOPE * h * (limit - math.expm1(-2 * limit) / 2) / 2


def spectrum_scan():
    rows = []
    max_relative_error = 0.0
    for h in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-8):
        continuum = uniform_mass_slope(h)
        # Numerical control uses the original radial integral, nested in an
        # independent spectral quadrature. The sinh map resolves m~H.
        continuous_integral = quad(
            lambda t: h * math.cosh(t) * radial_difference(h, h * math.sinh(t)),
            0, math.asinh(1.0 / h), epsabs=1e-13, epsrel=1e-11,
        )[0]
        finite_cutoff = RADIAL_NORMALIZATION * math.atan(10 / h)
        values = {
            "unshifted": (ZERO_MASS_SLOPE, radial_difference(h, 0.0)),
            "ultraviolet_cutoff_at_ten": (finite_cutoff, radial_difference(h, 0.0, 10.0)),
            "positive_gap": (shifted_slope(h, 0.5), radial_difference(h, 0.5)),
            "gapless_continuum": (continuum, continuous_integral),
            "positive_atom_and_continuum": (
                0.25 * ZERO_MASS_SLOPE + 0.75 * continuum,
                0.25 * radial_difference(h, 0.0) + 0.75 * continuous_integral,
            ),
            "negative_atom_and_continuum": (
                -0.25 * ZERO_MASS_SLOPE + 0.75 * continuum,
                -0.25 * radial_difference(h, 0.0) + 0.75 * continuous_integral,
            ),
        }
        for exact, numerical in values.values():
            assert math.isclose(exact, numerical, rel_tol=1e-9, abs_tol=1e-15)
            max_relative_error = max(max_relative_error, abs(numerical / exact - 1))
        assert abs(values["positive_gap"][0]) <= abs(ZERO_MASS_SLOPE) * h
        rows.append({"H_over_Lambda": h, "slope": {key: val[0] for key, val in values.items()}})
    assert abs(rows[-1]["slope"]["gapless_continuum"]) < 1e-7
    return {
        "pure_gluon_coefficient": ZERO_MASS_SLOPE,
        "finite_signed_spectral_limit": "pure_gluon_coefficient times the net point mass at zero",
        "max_quadrature_relative_error": max_relative_error,
        "numerical_comparisons": len(rows) * len(values),
        "samples": rows,
    }


def expanding_root(coefficient, source):
    """Expanding root of x^2 - coefficient*x - source = 0, if real."""
    root_discriminant = math.sqrt(coefficient**2 + 4 * source)
    if coefficient < 0:
        return 2 * source / (root_discriminant - coefficient)
    return (coefficient + root_discriminant) / 2


def expansion(spectrum):
    # Reference units come from the particle scale and Newton's constant alone.
    h_unit = QCD_SCALE_EV**3 / (3 * REDUCED_PLANCK_MASS_EV**2)
    rho_unit = 3 * REDUCED_PLANCK_MASS_EV**2 * h_unit**2
    negative = spectrum["pure_gluon_coefficient"]
    assert expanding_root(negative, 0.0) == 0.0
    pivot = 0.25  # Illustrative positive coefficient fixed in advance.
    center = expanding_root(pivot, 0.0)
    step = pivot**2 * 1e-5
    response = (expanding_root(pivot, step)**2 - expanding_root(pivot, -step)**2) / (2 * step)
    assert math.isclose(response, 2.0, rel_tol=1e-9)
    sample_offsets = [
        {"added_density_over_branch_density": offset,
         "H_squared_over_unshifted": (expanding_root(pivot, offset * pivot**2) / center)**2}
        for offset in (-0.24, -0.1, 0, 0.01, 0.1, 1, 100)
    ]
    assert math.isclose(sample_offsets[5]["H_squared_over_unshifted"],
                        (3 + math.sqrt(5)) / 2, rel_tol=1e-14)
    return {
        "Lambda_eV": QCD_SCALE_EV,
        "M_reduced_eV": REDUCED_PLANCK_MASS_EV,
        "H_unit_eV": h_unit,
        "density_unit_eV4": rho_unit,
        "pure_gluon_positive_vacuum_root": False,
        "pure_gluon_H_root_eV": 0.0,
        "positive_control_coefficient": pivot,
        "positive_control_H_eV": center * h_unit,
        "response_of_H_squared_relative_to_GR": 2.0,
        "response_checked_by_finite_difference": response,
        "offset_samples": sample_offsets,
        "constant_coefficient_budget_at_H_over_branch_H": {
            str(ratio): 1 / ratio for ratio in (1, 10, 100, 1000, 10**6)
        },
    }


def energy_accounting():
    """Separate conservation for a homogeneous dust plus bH background."""
    # Units H*=1 and 3*M_red^2=1 fix b=1. Dust density today is 1 in these units.
    def hubble_at(scale):
        return expanding_root(1.0, scale**-3)

    records = []
    continuity_error = 0.0
    for a in (1e-3, 0.1, 0.5, 1, 2, 10, 100):
        h = hubble_at(a)
        matter = a**-3
        pressure = -h + matter / (2 * h - 1)
        step = 1e-5
        upper_a, lower_a = a * math.exp(step), a * math.exp(-step)
        upper_e, lower_e = hubble_at(upper_a) * upper_a**3, hubble_at(lower_a) * lower_a**3
        work_ratio = (upper_e - lower_e) / (6 * step * a**3 * (-pressure))
        assert math.isclose(work_ratio, 1.0, rel_tol=1e-9)
        w = pressure / h
        assert math.isclose(w, -h / (2 * h - 1), rel_tol=1e-12)
        continuity_error = max(continuity_error, abs(work_ratio - 1))
        records.append({
            "a": a, "H_over_H_star": h, "vacuum_w": w,
            "energy_in_unit_comoving_volume": h * a**3,
        })
    return {"separately_conserved_dust_example": records,
            "max_relative_pressure_work_residual": continuity_error}


def flux_control():
    """Check the sphere stress of an exact compact four-form sector by Poisson summation."""
    mp.mp.dps = 60
    rows = []
    for x in map(mp.mpf, ("0.2", "1", "5", "10", "40", "120")):
        # x=q^2*V/2 and R=12H^2. The two sums have reciprocal Gaussian widths.
        geometric = sum(mp.exp(-mp.pi**2 * n**2 / x) for n in range(-80, 81))
        z_geometric = mp.sqrt(mp.pi / x) * geometric
        weights = [mp.exp(-x * n**2) for n in range(-80, 81)]
        z_dual = sum(weights)
        assert abs(z_geometric / z_dual - 1) < mp.mpf("1e-57")
        rho_over_flux_energy = sum(n**2 * w for n, w in zip(range(-80, 81), weights)) / z_dual
        numerical_derivative = -mp.diff(
            lambda y: mp.log(mp.sqrt(mp.pi / y) * sum(
                mp.exp(-mp.pi**2 * n**2 / y) for n in range(-80, 81)
            )), x,
        )
        assert abs(rho_over_flux_energy - numerical_derivative) < mp.mpf("1e-57")
        # Susceptibility is dimensionless here in units q^2/(4 pi^2).
        normalized_susceptibility = 1 - 2*x*rho_over_flux_energy
        assert 0 < normalized_susceptibility < 1
        rows.append({
            "q_squared_V_over_two": float(x),
            "H_over_sqrt_q": float((4 * mp.pi**2 / (3 * x))**mp.mpf("0.25")),
            "rho_over_q_squared_on_two": float(rho_over_flux_energy),
            "theta_susceptibility_in_flat_limit_units": float(normalized_susceptibility),
        })
    assert rows[-1]["rho_over_q_squared_on_two"] < 1e-51
    return {"shape": "round four-sphere", "theta": 0, "samples": rows}


def curvature_slope_estimator(spectrum):
    """Test a slope estimator that removes constant and analytic curvature terms."""
    levels, weights = (1, 2, 4, 8), (-64, 84, -21, 1)
    response = [sum(w * k**p for w, k in zip(weights, levels)) for p in range(7)]
    assert response[0] == response[2] == response[4] == 0 and response[1] == 28
    assert response[6] == 181440
    mp.mp.dps = 75
    curve_results = []
    for h_string in ("0.1", "0.001", "0.00001", "0.0000001"):
        h = mp.mpf(h_string)
        local_density = lambda x: 1 + 3*x**2 - mp.mpf("0.4")*x**4 + mp.mpf("0.025")*x**6

        def contrast(model):
            return sum(w * model(k*h) for w, k in zip(weights, levels)) / (28*h)

        analytic_only = contrast(local_density)
        injected = contrast(lambda x: local_density(x) + spectrum["pure_gluon_coefficient"]*x)
        assert abs(analytic_only - (162*h**5)) < mp.mpf("1e-63")
        assert abs(injected - analytic_only - spectrum["pure_gluon_coefficient"]) < mp.mpf("1e-63")
        curve_results.append({
            "smallest_H_over_Lambda": float(h),
            "analytic_control": float(analytic_only),
            "nonanalytic_control": float(injected),
        })
    return {
        "levels": levels,
        "weights": weights,
        "linear_normalization": response[1],
        "independent_equal_noise_amplification": math.sqrt(sum(w*w for w in weights)) / 28,
        "samples": curve_results,
    }


def current_and_stress_control():
    """Check that a metric-dependent term is invisible to a current source."""
    mp.mp.dps = 60
    sphere_factor = 8 * mp.pi**2 / 3
    current_source = mp.mpf("0.1")
    volume = mp.mpf(10000)
    h = (sphere_factor / volume)**mp.mpf("0.25")
    energy_slopes = []
    currents = []
    for coefficient in map(mp.mpf, ("-0.3", "0", "0.3")):
        def effective_action(size, source):
            current_part = size * (mp.mpf("0.012") * source + source**2 / 2)
            geometry_part = (4 * coefficient / 3) * sphere_factor**mp.mpf("0.25") * size**mp.mpf("0.75")
            return current_part + geometry_part

        current = mp.diff(lambda source: effective_action(volume, source), current_source) / volume
        d_action_d_volume = mp.diff(lambda size: effective_action(size, 0), volume)
        assert abs(current - mp.mpf("0.112")) < mp.mpf("1e-58")
        assert abs(d_action_d_volume / h - coefficient) < mp.mpf("1e-58")
        currents.append(float(current))
        energy_slopes.append(float(d_action_d_volume / h))
    return {"current_readouts": currents, "curvature_slopes": energy_slopes,
            "scope": "Counterexample to inferring vacuum stress from a current observable."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    spectrum = spectrum_scan()
    output = {
        "scope": ("Prescribed infrared kernel, analytic local control, compact flux control "
                  "and conditional background equation. Physical full-QCD slope unresolved."),
        "spectrum": spectrum,
        "expansion": expansion(spectrum),
        "energy_accounting": energy_accounting(),
        "flux_control": flux_control(),
        "curvature_combination": curvature_slope_estimator(spectrum),
        "current_and_stress_control": current_and_stress_control(),
        "runtime": {"python": sys.version.split()[0],
                    "scipy": scipy.__version__, "mpmath": mp.__version__},
        "late_time_cosmology_inputs": [],
    }
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print("Pure-gluon coefficient:", spectrum["pure_gluon_coefficient"])
    print("Independent quadrature comparisons:", spectrum["numerical_comparisons"])
    print("Response to constant vacuum offset / GR:",
          output["expansion"]["response_checked_by_finite_difference"])
    print("Pressure-work check:", output["energy_accounting"]["max_relative_pressure_work_residual"])
    print("First prediction saved without late-time cosmology inputs.")


if __name__ == "__main__":
    main()
