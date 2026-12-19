"""Projected baryon and clock phases in two light-cone stationarity equations.

Each history is normalized at a=1. Its conformal endpoint stays fixed when
varying L locally. Trials for a different background receive their own endpoint.
"""
from dataclasses import replace
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

from causal_past import History, conformal_depth, moments, symmetric_derivative
from matter_boundary_audit import radial, f


def kernels(time, depth, curvature, prescription):
    r = depth - time
    s, c, volume, _ = radial(r, curvature)
    if prescription == "leading":
        return r**3 / 3, curvature * (2 * r**3 / 3 + time * r**2)
    if prescription == "direct":
        return volume, curvature * (2 * volume + s**2 * f(curvature, 2*time-depth) / 2)
    raise ValueError(prescription)


def density_required(history, prescription):
    # At fixed time da/dL = sqrt(F) I(a)/2, I = integral_0^a x^4 F(x)^(-3/2) dx.
    def rhs(a, _):
        inv = history.friedmann(a) ** -0.5
        return inv, a**4 * inv**3
    sol = solve_ivp(rhs, (0, 1), (0, 0), method="DOP853", rtol=2e-13,
                    atol=3e-15, dense_output=True, max_step=.06)
    assert sol.success
    nodes, weights = roots_legendre(120)
    a = (nodes + 1) / 2
    time, integral = sol.sol(a)
    depth = sol.y[0, -1]
    v, w = kernels(time, depth, history.curvature, prescription)
    return float((2 * weights @ (a * integral * w)) / (3 * weights @ (integral * v)))


def independent_action(history, source, depth, prescription):
    """Conformal-time EH bulk, physical pressure, flux and normalized null density."""
    def rhs(time, y):
        a, speed, _ = y
        k, lam = history.curvature, history.vacuum
        acc = history.matter/2 - k*a + 2*lam*a**3
        r = depth-time
        if prescription == "direct":
            s, c, v, _ = radial(r, k)
            bulk = 3*a*acc + 3*k*a*a - 3*lam*a**4 + history.radiation - 3*source*a
            face = a*a*(2*s*c + s*s*k*f(k, 2*time-depth)/2) - 3*a*speed*s*s
            action = bulk*v + face
        else:
            action = k*a*a*(2*r**3/3 + time*r*r) - source*a*r**3
        return speed, acc, action
    sol = solve_ivp(rhs, (0, depth), (0, np.sqrt(history.radiation), 0),
                    method="DOP853", rtol=1.2e-13, atol=2e-15, max_step=depth/60)
    assert sol.success
    return float(sol.y[2, -1])


def action_inverse(history, prescription, baryons):
    depth = conformal_depth(history)
    def derivative(zeta):
        def value(lam):
            return independent_action(replace(history, vacuum=lam), zeta*baryons, depth, prescription)
        return symmetric_derivative(value, history.vacuum, .0007)
    zero, unit = derivative(0), derivative(1)
    return zero/(zero-unit), unit


def clock_flux(history):
    """Count endpoint readings on radial shells independently of spacetime charge integral."""
    depth = conformal_depth(history)
    k = history.curvature
    def rhs(u, y):
        return np.sqrt(history.friedmann(y[0])), y[0]
    sol = solve_ivp(rhs,(0,depth),(0,0),method="DOP853",rtol=1.2e-13,atol=1e-15,
                    dense_output=True,max_step=depth/45)
    assert sol.success
    def integrate(g, upper):
        return quad(g,0,upper,epsabs=1e-12,epsrel=1e-12)[0]
    rows=[]
    for cut in (0, .23*depth):
        for quadratic in (0,.17):
            def clock(t):
                return .35+t+quadratic*t*t
            tau0=sol.sol(cut)[1]
            boundary=integrate(lambda r: radial(r,k)[0]**2*(clock(sol.sol(depth-r)[1])-clock(tau0)), depth-cut)
            bulk=integrate(lambda du: radial(depth-cut-du,k)[2]*sol.sol(cut+du)[0]
                           *(1+2*quadratic*sol.sol(cut+du)[1]), depth-cut)
            assert abs(boundary/bulk-1)<3e-11
            rows.append({"lower_conformal_fraction":cut/depth,"clock_quadratic":quadratic,
                         "signed_endpoint_count":boundary,"four_volume":bulk})
    return rows


def main(inputs, destination):
    cfg=json.loads(Path(inputs).read_text())
    b, m, r, k=map(cfg.__getitem__, ("baryon","matter","radiation","curvature"))
    if cfg["cold_coefficient"] != 0:
        raise ValueError("The registered benchmark fixes the cold action coefficient to zero.")
    c=m-b
    cases={}
    for prescription in ("leading","direct"):
        rows=[]
        for lam in cfg["vacua"]:
            h=History(m,r,k,lam)
            req=density_required(h,prescription)/b
            independent, unit_gradient=action_inverse(h,prescription,b)
            assert abs(req-independent)<1.5e-7,(req,independent)
            if prescription=="leading":
                mo=moments(h)
                control=2*k*mo["denominator"]/mo["numerator"]/b
                assert abs(req-control)<2e-10
            root=brentq(lambda kv:density_required(replace(h,curvature=kv),prescription)-b,
                        0,.025,xtol=5e-15)
            rows.append({"vacuum":lam,"tide_in_Hunit_squared":lam-m/2-r,
                         "conditional_zeta_b_at_zeta_c_zero":req,
                         "constructed_clock_alpha":1-req,"unreduced_or_independent_zeta":independent,
                         "no_added_phase_action_gradient_at_fixed_K":unit_gradient,
                         "no_added_phase_required_K_at_same_L":root,
                         "no_added_phase_required_Omega_k_at_same_L":-root/(m+r+lam-root),
                         "value_zeta_c_to_compensate_zeta_b_one":(req-1)*b/c})
        gap=abs(rows[0]["conditional_zeta_b_at_zeta_c_zero"]-rows[1]["conditional_zeta_b_at_zeta_c_zero"])
        cases[prescription]={"histories":rows,"absolute_gap_zeta_b":gap,"conditional_sigma_zeta_b_3sigma":gap/3,
                             "conditional_sigma_zeta_c_if_only_uncertainty":gap*b/c/3}
    truth=History(m,r,k,cfg["vacua"][0])
    result={"units":"physical densities in (100 km/s/Mpc)^2; positive K is closed",
            "conditions":cfg,"cold_per_baryon":c/b,"finite_fixed_clock_flux":clock_flux(truth),
            "prescriptions":cases,"meaning":"conditional benchmark comparisons, no likelihood or global exclusion"}
    Path(destination).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    for key, value in cases.items():
        print(key,[(x["conditional_zeta_b_at_zeta_c_zero"], x["no_added_phase_required_K_at_same_L"]) for x in value["histories"]],
              value["conditional_sigma_zeta_b_3sigma"])


if __name__=="__main__":
    main(*sys.argv[1:])
