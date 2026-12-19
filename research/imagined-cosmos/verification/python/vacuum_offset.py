"""Audit the vacuum-offset susceptibility of three existing acceleration mechanisms."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from gravity_bench import shape
from same_note_growth import RADIATIVE, background

OMEGA_M = .31
AMPLITUDE = 8.097636059953089e-6


def gr_control():
    """Hold all non-vacuum quantities fixed in reduced Planck units."""
    density, pressure = .31, -.64
    base = -(density + 3*pressure)/6
    values = []
    for shift in (-1, -.2, .2, 1, 10):
        result = -(density + shift + 3*(pressure - shift))/6
        np.testing.assert_allclose(result - base, shift / 3, atol=2e-15)
        values.append([shift, float(result-base)])
    return dict(vacuum_perturbations_and_acceleration_change=values,
                d_acceleration_d_vacuum=1/3, absolute_scale_independent=False)


def stable_metric_controls():
    """Physical R in fixed units, coupling one and fixed action parameters."""
    # The cubic has a nonconstant trace derivative and a finite stable branch.
    original, correction2, correction3 = 4., .02, .00011
    trace = lambda r: r - original - correction3*r**3
    spin = lambda r: 1 + 2*correction2*r + 3*correction3*r**2
    fr = lambda r: 2*correction2 + 6*correction3*r
    intervals = np.array([0., .10, .3, 1., 2.])
    roots = [brentq(lambda r: trace(r)-4*x, 0, 18, xtol=1e-13) for x in intervals]
    rows = []
    for rho, r in zip(intervals, roots):
        slope = spin(r) - r*fr(r)
        step = 1e-5
        with_shift = lambda d: brentq(lambda rr: trace(rr)-4*(rho+d), 0, 18)
        numerical = (with_shift(step)-with_shift(-step)) / (2*step)
        np.testing.assert_allclose(numerical,4/slope,rtol=1e-8)
        rows.append(dict(vacuum=rho, curvature=float(r), F=spin(r), F_R=fr(r),
                         trace_slope=slope, tested_local_derivative=float(numerical),
                         relative_spin_two_gain=spin(r)/slope))
    finite = []
    for lo, hi, r1, r2 in zip(intervals[:-1],intervals[1:],roots[:-1],roots[1:]):
        bound = 4*(hi-lo)/spin(r2)
        assert r2-r1 >= bound
        curvature_ratio = r2/r1
        source_in_initial_gr_units = 4*(hi-lo)/(r1*spin(r1))
        alpha = spin(r2)/spin(r1)
        envelope = alpha*(curvature_ratio-alpha)
        anchored = (curvature_ratio-1 if curvature_ratio <= 2 else curvature_ratio**2/4)
        assert source_in_initial_gr_units <= envelope + 1e-12 <= anchored + 2e-12
        finite.append(dict(vacuum_interval=[lo,hi], delta_R=r2-r1, lower_bound=bound,
                           curvature_ratio=curvature_ratio, spin_two_calibration_ratio=alpha,
                           vacuum_change_in_initial_gr_units=source_in_initial_gr_units,
                           endpoint_envelope=envelope, optimized_envelope=anchored))
    return dict(positive_curvature=True, action="R - 2 + 0.02 R² + 0.00011 R³",
                trials=rows, adjacent_finite_shifts=finite)


def designer_future():
    """Continue the fixed designer response in its prescribed flat history."""
    initial_u, initial_v = (x.item() for x in shape(np.array([OMEGA_M]))(0.))
    if abs(initial_u - 1.) > 1e-13 or not initial_v > 0:
        raise ArithmeticError("Archived derivative root is not the positive regular mode")
    cross_upper = 1 + (1/AMPLITUDE - initial_u)/initial_v
    max_a = cross_upper * 1.015

    def in_log(x, state):
        a = np.exp(x)
        u, v = state
        h = background(a, OMEGA_M, 0)[1]
        return v, (1-h)*v - 2*h*u

    def in_a(a, state):
        u, u_a = state
        h = background(a, OMEGA_M, 0)[1]
        return u_a, -h*u_a/a - 2*h*u/a**2

    first = solve_ivp(in_log, [0, np.log(max_a)], [initial_u, initial_v], method="DOP853",
                      rtol=3e-12, atol=1e-12, dense_output=True)
    second = solve_ivp(in_a, [1, max_a], [initial_u, initial_v], method="Radau",
                       rtol=3e-12, atol=1e-12, dense_output=True)
    if not first.success or not second.success:
        raise ArithmeticError((first.message, second.message))

    def state_a(a):
        u, u_a = second.sol(a)
        return u, a*u_a

    today_dark = 1 - OMEGA_M*(1 + RADIATIVE)
    de_sitter_r = 12 * today_dark

    def quantities(a, state):
        u, v = state(a)
        f = 1 - AMPLITUDE*u
        f_r = AMPLITUDE*a**3*v/(9*OMEGA_M)
        curv = de_sitter_r + 3*OMEGA_M/a**3
        b = f-curv*f_r
        return f, f_r, b, b/(3*f_r)

    state_log = lambda a: first.sol(np.log(a))
    roots = []
    for index, name in ((2, "trace_slope"), (0, "tensor_coefficient")):
        root_value = brentq(lambda a: quantities(a, state_log)[index], 1, max_a, xtol=1e-11)
        independent = brentq(lambda a: quantities(a, state_a)[index], 1, max_a, xtol=1e-11)
        np.testing.assert_allclose(root_value, independent, rtol=1e-9)
        roots.append(dict(coefficient=name, a=float(root_value), independent_a=float(independent),
                          curvature_above_endpoint=3*OMEGA_M/root_value**3,
                          expansion_efolds=float(np.log(root_value))))
    nodes = np.geomspace(1, max_a, 401)
    f, f_r, b, mass = quantities(nodes, state_log)
    lower = initial_u + initial_v*(nodes-1)
    assert np.all(state_log(nodes)[0] >= lower - 2e-12)
    assert roots[0]["a"] < roots[1]["a"] < cross_upper
    return dict(dimensionless_gravity_action_fixed=True, archived_amplitude=AMPLITUDE,
                omega_m=OMEGA_M, initial_u=initial_u, initial_u_x=initial_v,
                geometric_de_sitter_R_over_H0_squared=de_sitter_r,
                future_crossings=roots, analytic_latest_tensor_sign_loss_a=cross_upper,
                curves=dict(a=nodes.tolist(), F=f.tolist(), F_R=f_r.tolist(),
                            trace_slope=b.tolist(), scalaron_mass_over_H0_squared=mass.tolist()),
                absolute_scale_independent=False)


def braiding():
    """Reuse the logged branch relation from SolutionBraiding.lean in log velocity."""
    h = 1.
    a = .75*3*h*h
    offsets = np.array([-10., -1., 0., 1., 10.])
    log_v = -(offsets-3*h*h)/(2*a)
    k = -2*a*log_v
    friedmann = offsets-k
    np.testing.assert_allclose(friedmann,3*h*h,atol=5e-15)
    fixed_vacuum = 1.
    choices = []
    for candidate in [.5,1.,2.]:
        alpha=.75*3*candidate**2
        v = -(fixed_vacuum-3*candidate**2)/(2*alpha)
        assert 0 < alpha < 3*candidate**2
        choices.append(dict(action_h=candidate, action_alpha=alpha, log_velocity=v,
                            output_h_squared=(fixed_vacuum+2*alpha*v)/3))
    return dict(fixed_action_test=dict(h=h, alpha=a, vacuum_values=offsets.tolist(), log_velocity=log_v.tolist(),
                                     H_squared=(friedmann/3).tolist()),
                at_one_bare_vacuum_between_actions=choices, selects_h=False,
                scope="Classical homogeneous equilibrium. Loop stability and a microphysical prediction of h remain open.",
                source="verification/lean/SolutionBraiding.lean and SolutionBraidingScale.lean")


def run(root):
    verified = json.loads((root/"verification/results/gravity-bench.json").read_text())
    assert verified["caps"]["0.0001"]["roots"][0] == AMPLITUDE
    return dict(gr_and_smooth_octic=gr_control(), locally_stable_metric_control=stable_metric_controls(),
                archived_designer=designer_future(), logarithmic_braiding=braiding(),
                verdict="Each rung still requires an externally specified absolute scale.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    report=run(args.root)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("VACUUM",json.dumps(dict(designer=report["archived_designer"]["future_crossings"],
                                  braiding=report["logarithmic_braiding"]["fixed_action_test"],
                                  control=report["locally_stable_metric_control"]["trials"][-1],
                                  bar=report["archived_designer"]["analytic_latest_tensor_sign_loss_a"])))
