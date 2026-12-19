"""Recover tensor optical propagation from unequal-volume strain covariances.

Run with the project SciPy environment. Every dynamical output is synthetic.
"""
from pathlib import Path
import json

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

INPUT = Path(__file__).resolve().parents[1] / "inputs" / "tensor-inverse.json"
cfg = json.loads(INPUT.read_text())
xc = cfg["central_volume"]
ks = cfg["frequencies"]
steps = cfg["spacings"]
source = np.array(cfg["controls"]["source_covariance"])
gains = np.array(cfg["controls"]["gains"])


def matched(e2, e3):
    return 1 - 5 * e2 / 3 - 4 * e3, 0.1 - 5 * e2 / 2 - 4.5 * e3


def rate_over_displacement(x, e2, e3):
    c, d = matched(e2, e3)
    def geom(n):
        return sum(x**j for j in range(n))
    return (1 + 1/x + c*geom(3) - d*geom(4) - e2*geom(5) - e3*geom(6)) / x**3


def rate(x, e2, e3):
    return (x - 1) * rate_over_displacement(x, e2, e3)


def volume_solver(k, e2, e3, mimic=False):
    # The independent variable sqrt(x-1) removes the regular turning point.
    def rhs(y, state):
        x = 1 + y*y
        a = x**(1/3)
        f = rate_over_displacement(x, e2, e3)
        lapse = 2/(3*x*np.sqrt(f))
        ratio = f/rate_over_displacement(x, 0, 0) if mimic else 1
        kinetic, speed2 = 1/np.sqrt(ratio), ratio
        generator = np.array([[0, 1/(kinetic*x)], [-kinetic*speed2*k*k*a, 0]])
        return (lapse*generator @ state.reshape(2, 2)).ravel()
    sol = solve_ivp(rhs, (0, 1.005), np.eye(2).ravel(), method="DOP853",
                    atol=2e-14, rtol=2e-13, max_step=0.04, dense_output=True)
    assert sol.success
    return lambda x: sol.sol(np.sqrt(x-1)).reshape(2, 2)


def microscopic_solver(k, e2, e3):
    # Evolve the original radial force, a canonical tensor u=a h, and u'_eta.
    c, d = matched(e2, e3)
    omega = np.sqrt(1.5)
    g, h = 27*c/(4*omega**2), 9*d/omega**2
    l10, l12 = 90*e2/(8*omega**2), 108*e3/(8*omega**2)
    def rhs(chi, state):
        r, dr = state[:2]
        u = state[2:].reshape(2, 2)
        ddr = omega**2/r**3 + 1.5*r + g*r**5 - h*r**7 - l10*r**9 - l12*r**11
        a = r**(2/3)
        hubble = 2*omega*dr/(3*r**3)
        dhdt = 2*omega**2*(r*ddr-3*dr**2)/(3*r**6)
        potential = a*a*(2*hubble*hubble+dhdt)
        d_eta = r**(4/3)/omega
        tensor = d_eta * np.array([[0, 1], [potential-k*k, 0]]) @ u
        return np.r_[dr, ddr, tensor.ravel()]
    def reach(chi, state):
        return state[0]**2 - 2.01
    reach.terminal = True
    reach.direction = 1
    sol = solve_ivp(rhs, (0, 2), np.r_[1, 0, np.eye(2).ravel()], events=reach,
                    method="DOP853", atol=1e-14, rtol=1e-13, max_step=0.012,
                    dense_output=True)
    assert sol.success and len(sol.t_events[0]) == 1
    def evaluate(x):
        chi = brentq(lambda t: sol.sol(t)[0]**2-x, 0, sol.t[-1], xtol=5e-15)
        state = sol.sol(chi)
        r, dr = state[:2]
        a = r**(2/3)
        adot_eta = a*a*2*omega*dr/(3*r**3)
        return np.array([[1/a, 0], [-adot_eta, a]]) @ state[2:].reshape(2, 2)
    return evaluate


def cross_from_areas(areas):
    return np.sqrt(areas[0]*areas[1]/(areas[2]*areas[3]))


PAIRS = ((0, 1), (2, 3), (0, 2), (1, 3))


def cross(rows):
    # Absolute sign from covariance data; dense ordered screens select the local branch.
    return cross_from_areas([np.linalg.det(rows[[i,j]])**2 for i, j in PAIRS])


def cross_from_measured_covariance(rows, noise_std=0):
    response = gains[:, None]*rows
    cov = response @ source @ response.T
    cov += np.diag(np.diag(cov) * noise_std**2)
    return cross_from_areas([np.linalg.det(cov[np.ix_([i,j], [i,j])]) for i, j in PAIRS])


def evaluate(case):
    e2, e3 = case["e2"], case["e3"]
    vol = [volume_solver(k,e2,e3) for k in ks]
    micro = [microscopic_solver(k,e2,e3) for k in ks]
    effect = []
    worst = {"radial_agreement":0., "wronskian_error":0., "source_gain_error":0.}
    for h in steps:
        x = xc + np.array([-1.5,-0.5,0.5,1.5])*h
        cr, direct, noisy = [], [], []
        for solver, second in zip(vol, micro):
            matrices = np.array([solver(xi) for xi in x])
            rivals = np.array([second(xi) for xi in x])
            worst["radial_agreement"] = max(worst["radial_agreement"], np.max(abs(matrices-rivals)))
            worst["wronskian_error"] = max(worst["wronskian_error"], np.max(abs(np.linalg.det(matrices)-1)))
            rows = matrices[:,0,:]
            cr.append(cross(rows))
            direct.append(cross_from_measured_covariance(rivals[:,0,:]))
            noisy.append(cross_from_measured_covariance(rows,cfg["controls"]["noise_fraction"]))
        worst["source_gain_error"] = max(worst["source_gain_error"], np.max(abs(np.array(cr)-direct)))
        def reconstruct(v):
            return (ks[1]**2-ks[0]**2)*h*h/(36*xc**(8/3)*(v[1]-v[0]))
        effect.append(dict(h=h, frequency_contrast=cr[1]-cr[0], recovered=reconstruct(cr),
                           recovered_via_covariances=reconstruct(direct), uncorrected_noise=reconstruct(noisy)))
    truth = rate(xc,e2,e3)
    extrap = (4*effect[-1]["recovered"]-effect[-2]["recovered"])/3
    assert worst["radial_agreement"]<1e-8 and worst["wronskian_error"]<1e-8
    assert worst["source_gain_error"]<1e-8 and abs(extrap-truth)<1e-4
    assert all(abs(b["recovered"]-truth)<abs(a["recovered"]-truth) for a,b in zip(effect,effect[1:]))
    return dict(label=case["label"], central_squared_rate=truth, doubled_volume_rate=rate(2,e2,e3),
                richardson=extrap, screens=effect, checks=worst)


def controls():
    result = []
    for k in ks:
        initial = volume_solver(k,0,0)
        different = volume_solver(k,.04,0)
        compensated = volume_solver(k,.04,0,mimic=True)
        target = initial(2) @ source @ initial(2).T
        inv = np.linalg.inv(different(2))
        rival_source = inv @ target @ inv.T
        err = np.max(abs(different(2) @ rival_source @ different(2).T - target))
        assert np.linalg.eigvalsh(rival_source)[0]>0 and abs(np.linalg.det(source)-np.linalg.det(rival_source))<1e-10
        xs = np.linspace(1,2,101)
        equality = max(np.max(abs(initial(x)-compensated(x))) for x in xs)
        plain = max(np.max(abs(initial(x)-different(x))) for x in xs)
        assert err < 1e-12 and equality < 1e-10 and plain>1e-3
        result.append(dict(k=k, adjusted_state_error=err, compensated_gravity_error=equality,
                           unadjusted_gravity_difference=plain, source=rival_source.tolist()))
    return result


def main():
    rows = [evaluate(c) for c in cfg["backgrounds"]]
    assert abs(rows[0]["doubled_volume_rate"]-rows[-1]["doubled_volume_rate"])<1e-13
    assert abs(rows[0]["central_squared_rate"]-rows[-1]["central_squared_rate"])>1e-5
    delta = abs(rows[2]["screens"][1]["frequency_contrast"]-rows[0]["screens"][1]["frequency_contrast"])
    print(json.dumps(dict(backgrounds=rows,controls=controls(),
        precision=dict(h=steps[1],absolute_contrast_shift=delta,
        total_contrast_standard_error_for_three_sigma=delta/3,
        per_cross_ratio_standard_error_if_independent_and_prediction_exact=delta/(3*np.sqrt(2))),
        observational_status="Synthetic multi-epoch transfer; no matching measured strain covariances or physical bounce units supplied."),
        indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
