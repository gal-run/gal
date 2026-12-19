"""Fixed-occupation phases, null matter flux and nested cosmological actions.

Run through verification/MATTER-BOUNDARY-REPLAY.md. Natural units in the
mode examples are independent of the dimensionless cosmological units.
"""

from dataclasses import replace
from math import cos, pi, sin, sinh, sqrt
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import roots_legendre

from causal_past import History, for_vacuum, symmetric_derivative


def integrate(function, lower, upper):
    return quad(function, lower, upper, epsabs=1e-13, epsrel=2e-12, limit=200)[0]


def canonical_ratio(links):
    """Fourier-project a finite coherent-state determinant at occupation one."""
    count = len(links)
    phase_grid = np.exp(2j * pi * np.arange(8) / 8)
    matrix = np.eye(count, dtype=complex)
    for index in range(count - 1):
        matrix[index + 1, index] = -links[index]
    twisted_traces = []
    for fugacity in phase_grid:
        matrix[0, -1] = fugacity * links[-1]
        twisted_traces.append(np.linalg.det(matrix))
    vacuum = np.mean(twisted_traces)
    occupied = np.mean(np.conjugate(phase_grid) * twisted_traces)
    return occupied / vacuum


def occupation_tests(data):
    mass = data["particle_mass_in_test_units"]
    end = data["mode_coordinate_interval"]

    def amplitude(epsilon, rephase=None):
        edges = np.linspace(0, end, 25)
        cumulative = edges + epsilon * edges**3 / (3 * end**2)
        links = np.exp(-1j * mass * np.diff(cumulative))
        if rephase is not None:
            links *= np.exp(1j * np.diff(rephase(edges, cumulative)))
        return canonical_ratio(links)

    rows = []
    for epsilon in data["mode_lapse_amplitudes"]:
        tau = end * (1 + epsilon / 3)
        exact = np.exp(-1j * mass * tau)
        numerical = solve_ivp(
            lambda t, v: -1j * mass * (1 + epsilon * (t/end)**2) * v,
            (0, end), np.array([1.0+0j]), method="DOP853",
            rtol=3e-13, atol=2e-14,
        )
        if not numerical.success:
            raise RuntimeError(numerical.message)
        projected = amplitude(epsilon)
        # This change of variables makes every propagation link equal to one.
        # Transforming the final number-state overlap restores the original phase.
        raw_rephased = amplitude(epsilon, lambda _, proper: mass * proper)
        restored = raw_rephased * np.exp(-1j * mass * tau)
        h = 3e-5
        finite_phase_slope = np.angle(amplitude(epsilon+h) / amplitude(epsilon-h)) / (2*h)
        row = {
            "lapse_amplitude": epsilon, "proper_time": tau,
            "unwrapped_worldline_phase": -mass*tau,
            "projection_error": abs(projected-exact),
            "evolution_error": abs(numerical.y[0,-1]-projected),
            "restored_endpoint_error": abs(restored-projected),
            "omitted_endpoint_amplitude_error": abs(raw_rephased-projected),
            "phase_response_to_lapse_deformation": float(finite_phase_slope),
            "analytic_phase_response": -mass*end/3,
        }
        assert max(row[k] for k in ("projection_error","evolution_error","restored_endpoint_error")) < data["criteria"]["amplitude_absolute_error"]
        assert abs(finite_phase_slope + mass*end/3) < 1e-8
        assert row["omitted_endpoint_amplitude_error"] > 0.5
        rows.append(row)
    # One common change of the endpoint reference cancels in an arm-to-arm phase.
    eps1, eps2 = data["mode_lapse_amplitudes"][::2]
    phase_difference = np.angle(amplitude(eps2)/amplitude(eps1))
    assert abs(phase_difference + mass*end*(eps2-eps1)/3) < 1e-10
    return {"histories":rows, "relative_arm_phase_rad":float(phase_difference)}


def radial_area(radius, curvature):
    if curvature == 0:
        return radius**2
    root = sqrt(abs(curvature))
    radial = sin(root*radius) if curvature > 0 else sinh(root*radius)
    return (radial/root)**2


def radial_volume(radius, curvature):
    """Comoving volume divided by 4 pi, with a regular small-radius limit."""
    x = curvature * radius**2
    if abs(x) < 0.001:
        return radius**3 / 3 * (1 - x/5 + 2*x**2/105 - x**3/945)
    root = sqrt(abs(curvature))
    wave = sin(2*radius*root) if curvature > 0 else sinh(2*radius*root)
    return (radius/2-wave/(4*root))/curvature


def clock_tangent(history, end):
    """Independently integrate a, da/dL at fixed u, and the particle clock."""
    def rhs(_, state):
        a, b, _ = state
        f = history.friedmann(a)
        sqrt_f = sqrt(f)
        f_a = history.matter - 2*history.curvature*a + 4*history.vacuum*a**3
        return sqrt_f, (f_a*b + a**4)/(2*sqrt_f), a

    solution = solve_ivp(rhs, (0, end), (0, 0, 0), method="DOP853",
                         rtol=3e-13, atol=2e-16, dense_output=True)
    if not solution.success:
        raise RuntimeError(solution.message)
    return solution.sol, rhs


def fixed_flux_checks(history, data):
    m = data["particle_mass_in_test_units"]
    number = data["comoving_number_density"]
    end = integrate(lambda a: 1/sqrt(history.friedmann(a)), 0, 1)
    start = end * data["null_flux_initial_fraction"]
    k = history.curvature

    def terms(test, phi0):
        clock, _ = clock_tangent(test, end)
        origin = clock(start)[2]
        def phase(u):
            return phi0 + m*(clock(u)[2]-origin)
        volume = -m * number * integrate(lambda u: radial_volume(end-u,k)*clock(u)[0], start,end)
        worldlines = -m * number * integrate(
            lambda r: radial_area(r,k)*(clock(end-r)[2]-origin), 0,end-start)
        exit_flux = number * integrate(lambda u: radial_area(end-u,k)*phase(u), start,end)
        initial_flux = -number * radial_volume(end-start,k)*phi0
        return volume, worldlines, -(exit_flux+initial_flux), -exit_flux

    output = []
    clock, _ = clock_tangent(history, end)
    analytic = -m * number * integrate(lambda u: radial_volume(end-u,k)*clock(u)[1], start,end)
    for phi0 in data["phase_origins"]:
        vol, world, boundary, wrong = terms(history, phi0)
        derivative = symmetric_derivative(lambda v: terms(replace(history,vacuum=v), phi0)[2],
                                          history.vacuum, 4e-4)
        aerr = max(abs(vol-world),abs(vol-boundary))/abs(vol)
        derr = abs(derivative-analytic)/abs(analytic)
        assert aerr < data["criteria"]["action_relative_error"]
        assert derr < data["criteria"]["action_derivative_relative_error"]
        assert abs(wrong-vol) > 0.01*abs(vol)
        output.append({
            "initial_potential":phi0, "volume_action_per_4pi":vol,
            "worldline_action_per_4pi":world, "flux_action_per_4pi":boundary,
            "without_entry_cap_per_4pi":wrong, "action_relative_error":aerr,
            "vacuum_derivative_volume_tangent":analytic,
            "vacuum_derivative_boundary_finite_difference":derivative,
            "derivative_relative_error":derr,
        })
    return {"curvature":k, "vacuum":history.vacuum, "start":start,"end":end,"tests":output}


def scale_factor_moments(history, maximum_a, order=144):
    """Evaluate the original undifferentiated-in-endpoint integrals in a."""
    def rhs(a, _):
        f = history.friedmann(a)
        return 1/np.sqrt(f), a**4/f**1.5
    sol = solve_ivp(rhs, (0,maximum_a), (0,0), method="DOP853",
                    rtol=2e-13,atol=2e-16,dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    end = sol.y[0,-1]
    x,w = roots_legendre(order)
    a = maximum_a*(x+1)/2
    u,j = sol.sol(a)
    depth = end-u
    # G du = j da/2 and F du = a j da/2.
    weights = w*maximum_a*j/4
    g_integral = float(np.dot(weights,depth**3))
    geometry = float(2*history.curvature*np.dot(weights*a,depth**2*(2*depth/3+u)))
    return float(end),g_integral,geometry


def nested_cones(history, data):
    k = history.curvature
    rows = []
    for a_obs in data["cone_scale_factors"]:
        end, g_int, geometry = scale_factor_moments(history,a_obs)
        clock, rhs = clock_tangent(history,end)
        def local_values(u):
            state = clock(u)
            a,b,_ = state
            ap,bp,_ = rhs(u,state)
            f = a*b
            fp = ap*b+a*bp
            return b,2*k*(f+u*fp/3)
        denom = integrate(lambda u: (end-u)**3*local_values(u)[0],0,end)
        rebuilt = integrate(lambda u: (end-u)**3*local_values(u)[1],0,end)
        norm = abs(geometry) if k else g_int
        err = abs(geometry-rebuilt)/norm
        assert err < data["criteria"]["nested_reconstruction_relative_error"]
        assert abs(denom/g_int-1) < 1e-7
        b,source_b = local_values(end)
        rows.append({
            "scale_factor":a_obs,"redshift_label":1/a_obs-1, "end_conformal_time":end,
            "required_constant_source":geometry/g_int, "local_source_response":source_b/b,
            "original_geometry_integral":geometry,"reconstructed_geometry_integral":rebuilt,
            "reconstruction_relative_error":err,"denominator_crosscheck_relative_error":abs(denom/g_int-1),
            "curvature_times_squared_depth":k*end**2,
        })
    today = rows[-1]["required_constant_source"]
    half = next(row for row in rows if row["scale_factor"]==0.5)["required_constant_source"]
    contrast = abs(half/today-1) if k else None
    return {"curvature":k, "vacuum":history.vacuum, "epochs":rows,
            "fractional_source_change_half_to_today_relative_to_today":contrast,
            "passes_constant_source_half_and_today":contrast <= data["criteria"]["common_history_source_fraction_change"] if k else None}


def cosmological_map(data):
    rows = []
    unit_l = data["benchmarks"][0]["vacuum"]
    for zeta in data["baryon_coefficients"]:
        source = zeta*data["baryons"]+data["dark_matter_action_coefficient"]*(data["matter"]-data["baryons"])
        h = for_vacuum(data["matter"],data["radiation"],source,unit_l)
        depth,den,geom = scale_factor_moments(h,1)
        assert abs(geom/den-source)<1e-10
        rows.append({"baryon_coefficient":zeta, "curvature":h.curvature,
                     "Omega_k":-h.curvature/h.friedmann(1),
                     "K_times_depth_squared":h.curvature*depth**2,"vacuum_fixed":unit_l})
    return rows


def neutron_observation(obs):
    from scipy.constants import hbar, neutron_mass
    value = obs["vertical_intercept"]
    sigma = obs["vertical_fit_uncertainty"]
    pred = obs["vertical_expected"]
    err = obs["vertical_calibration_uncertainty"]
    # Eq. (6), evaluated with the separate grating example (Fig. 2) at a
    # nominally horizontal beam. One nm^3 of wavelength supplies 1e-9 m
    # for lambda and 1e-6 m for the calibrated separation.
    from_grating = (obs["separation_m"]*obs["example_echo_um_per_nm2"]*1e-15
                    *neutron_mass**2*obs["gravity_m_s2"]/(2*pi*hbar**2))
    ratio = value/pred
    a, b = sigma/pred, value*err/pred**2
    return {
        "measured_vertical":value,"predicted_vertical_final_calibration":pred,
        "predicted_from_separate_Fig2_grating_example":from_grating,
        "Fig2_grating_only_std":from_grating*obs["example_echo_error"]/obs["example_echo_um_per_nm2"],
        "measured_to_predicted_ratio":ratio,"ratio_std_zero_covariance":float(np.hypot(a,b)),
        "ratio_std_extremes_over_unknown_correlation":[abs(a-b),a+b],
        "difference":value-pred,"difference_std_zero_covariance":float(np.hypot(sigma,err)),
        "horizontal_null_fit_over_quoted_error":obs["horizontal_intercept"]/obs["horizontal_fit_uncertainty"],
        "inclination_slope_fraction":obs["inclination_slope_fraction_of_theory"],
        "overall_accuracy_as_reported":obs["overall_relative_accuracy_reported"],
        "scope":"Local neutron phase and a conditional comparison using separate calibration and fit uncertainties. Both cosmological boundary prescriptions can share this laboratory limit."
    }


def main(inputs,observations,output):
    data=json.loads(inputs.read_text())
    histories=[History(data["matter"],data["radiation"],row["curvature"],row["vacuum"])
               for row in data["benchmarks"]]
    result={"fixed_number_fermion":occupation_tests(data),
            "null_boundary": [fixed_flux_checks(h,data) for h in histories],
            "nested_cones":[nested_cones(h,data) for h in histories],
            "one_epoch_conditional_inversion":cosmological_map(data),
            "laboratory_phase":neutron_observation(json.loads(observations.read_text()))}
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
