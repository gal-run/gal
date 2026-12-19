"""Forward response and exact velocity correction for a matched Weyl/clock test."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.integrate import cumulative_trapezoid, trapezoid
from scipy.interpolate import PchipInterpolator
from scipy.special import spherical_jn

from gravity_bench import C_OVER_100, response, shape

OMEGA_M = 0.31
AMPLITUDE = 8.097636059953089e-6
EDGES = (48, 59, 71, 87, 106, 129, 157, 191, 233, 283, 345, 420)
UPPER_ELL = {"LOWZ": 233, "CMASS": 420}
CUTS = (0.03, 0.10)
SEPARATIONS = (32, 50, 80, 110, 140, 160)


def read(path):
    return json.loads(path.read_text())


def taper(x, low, high, width):
    """Cosine rolloff and its derivative with respect to x."""
    rise = np.clip((x - low) / width, 0, 1)
    fall = np.clip((high - x) / width, 0, 1)
    left = np.sin(0.5 * np.pi * rise) ** 2
    right = np.sin(0.5 * np.pi * fall) ** 2
    factor = 0.5 * np.pi / width
    slope = factor * (np.sin(np.pi * rise) * right - left * np.sin(np.pi * fall))
    # Floating-point sin(pi) is nonzero. Strict interior makes endpoint zeros exact.
    return left * right, np.where((x > low) & (x < high), slope, 0.0)


def projection(catalogue, sample, points):
    """Count-derived reference and matched weights in dz dk, at fixed k."""
    edges = np.asarray(catalogue["edges"])
    centres = 0.5 * (edges[1:] + edges[:-1])
    density = np.array(catalogue["weighted_counts"]) / np.diff(edges)
    dn = PchipInterpolator(np.r_[edges[0], centres, edges[-1]],
                           np.r_[density[0], density, density[-1]])
    fine = np.linspace(0, 1, 12001)
    background = np.sqrt(OMEGA_M * (1 + fine) ** 3 + 1 - OMEGA_M)
    distance = PchipInterpolator(fine, C_OVER_100 * cumulative_trapezoid(1 / background, fine, initial=0))
    z = np.linspace(edges[0], edges[-1], points[0])
    k = np.linspace(*CUTS, points[1])
    distance_z = distance(z)
    distance_slope = distance.derivative()(z)
    hubble = np.sqrt(OMEGA_M * (1 + z) ** 3 + 1 - OMEGA_M)
    hubble_slope = 1.5 * OMEGA_M * (1 + z) ** 2 / hubble
    counts = dn(z)
    radial = hubble * (counts / distance_z) ** 2
    radial_slope = (hubble_slope / hubble + 2 * dn.derivative()(z) / counts
                    - 2 * distance_slope / distance_z) * radial
    # Full-range dipole design with a 0.015 redshift edge at each end.
    z_weight, z_slope = taper(z, z[0], z[-1], 0.015)
    k_weight, _ = taper(k, *CUTS, 0.005)
    angular, angular_slope = taper(k * distance_z[:, None] - 0.5, EDGES[0], UPPER_ELL[sample], 1.0)
    angular_slope *= k * distance_slope[:, None]
    rz = radial * z_weight
    rz_slope = radial_slope * z_weight + radial * z_slope
    weight = rz[:, None] * angular * k_weight
    wz = (rz_slope[:, None] * angular + rz[:, None] * angular_slope) * k_weight
    n = integrate(weight, z, k)
    weight /= n
    derivative = weight + (1 + z[:, None]) * wz / n
    np.testing.assert_allclose(weight[[0, -1]], 0.0, atol=0.0)

    bands = []
    for a, b in zip(EDGES[:-1], EDGES[1:]):
        if b > UPPER_ELL[sample]:
            break
        implied = (0.5 + np.arange(a, b)) / distance(centres)[:, None]
        midpoint_radial = (dn(centres) / distance(centres)) ** 2
        midpoint_radial *= np.diff(edges) * np.sqrt(OMEGA_M * (1 + centres) ** 3 + 1 - OMEGA_M)
        physical = (implied >= CUTS[0]) & (implied <= CUTS[-1])
        support = float(midpoint_radial @ np.mean(physical, axis=1) / midpoint_radial.sum())
        bands.append(dict(ell=[a, b], linear_fraction=support, passes_95_percent=support >= .95))
    return z, k, weight, derivative, radial / trapezoid(radial, z), bands, distance_z, hubble


def integrate(x, z, k):
    return trapezoid(trapezoid(x, k, axis=-1), z, axis=-1)


def potentials(z, k, profile):
    a = 1 / (1 + z)
    s, ds = profile(np.log(a))
    return response(a[:, None], OMEGA_M, AMPLITUDE, k, s.T, ds.T)[:2]


def forecasts(r, psi_fraction):
    separation = abs(np.log(r))
    rows = []
    for lens in (0.05, 0.10):
        # Linearized log covariance with arbitrary admissible cross-correlation.
        noise = np.array([abs(psi_fraction - lens), np.hypot(psi_fraction, lens), psi_fraction + lens])
        rows.append(dict(weyl_fractional_error=lens, temporal_fractional_error=psi_fraction,
                         log_ratio_error_best_independent_worst=noise.tolist(),
                         separation_sigma_best_independent_worst=(separation / noise).tolist()))
    return dict(log_separation=float(separation), log_ratio_error_for_three_sigma=float(separation / 3),
                bias_allocation=float(separation / 9), reference_benchmarks=rows)


def window_summary(z, k, w, k_derivative, mu, sigma, bands, psi_error):
    moment = lambda integrand: float(integrate(w * integrand, z, k))
    raw_ratio = moment(sigma) / moment(mu)
    matched_ratio = 1 / moment(mu / sigma)
    positive = integrate(np.clip(k_derivative, 0, None), z, k)
    negative = integrate(np.clip(-k_derivative, 0, None), z, k)
    error = forecasts(matched_ratio, psi_error)
    return dict(
        z_min=float(z[0]), z_max=float(z[-1]), z_effective=moment(z[:, None]),
        k_effective=moment(k), weyl=moment(sigma), time_potential=moment(mu),
        raw_ratio=raw_ratio, same_weyl_ratio=matched_ratio, bands=bands,
        positive_even_weight=float(positive), negative_even_weight=float(negative),
        even_sigma_each_if_only_independent_lobe_noise=float(
            error["log_ratio_error_for_three_sigma"] / np.hypot(positive, negative)
        ),
        **error,
    )


def angular_nuisance(z, distance, hubble):
    """Leading common-velocity cross-dipole terms in the normalization of Eq. 16.

    The evolving magnification/evolution coefficients and biases here are
    controlled perturbations. No catalogue estimates of these coefficients are inferred.
    """
    ratio = 1 / (distance * hubble / (1 + z) / C_OVER_100)
    bright, faint = 2.2, 1.8
    bias_difference = bright - faint
    s_b, s_f = 0.32 + 0.05 * z, 0.27 - 0.03 * z
    e_b, e_f = 0.12 + 0.20 * z, -0.10 + 0.15 * z
    base_doppler = 2 * ratio - 1
    # Velocity-only part with tracer-dependent selection from Eq. 11.
    cb = 5 * (ratio - 1) * s_b + e_b
    cf = 5 * (ratio - 1) * s_f + e_f
    first_order = (faint * cb - bright * cf) / bias_difference
    second_order = .6 * (cb - cf) / bias_difference
    return base_doppler[:, None], first_order[:, None], second_order[:, None]


def recover_time_potential(z, k, w, derivative, mu, normalized_cosmology):
    """Compare direct recovery with a smooth rival that leaves Q and coarse even data equal."""
    radial, dist, hubble = normalized_cosmology
    u = (z - z[0]) / (z[-1] - z[0])
    kz = (k - k[0]) / (k[-1] - k[0])
    t, dt = taper(z, z[0], z[-1], .025)
    gc = (0.61 - .31 * z[:, None] + .11 * z[:, None] ** 2) * (1 + .21 * kz)
    gc_z = (-.31 + .22 * z[:, None]) * (1 + .21 * kz)
    odd = mu + (1 + z[:, None]) * gc_z

    doppler, first, second = angular_nuisance(z, dist, hubble)
    contributions = np.stack(np.broadcast_arrays(doppler * gc, first * gc, second * gc**2))
    raw_odd = odd + np.sum(contributions, axis=0)
    reconstructed = integrate(w * (raw_odd - np.sum(contributions, axis=0)) + derivative * gc, z, k)
    # Independent derivative evaluated from the tabulated kernel values.
    numerical_derivative = np.gradient((1 + z[:, None]) * w, z, axis=0, edge_order=2)
    independent = integrate(w * odd + numerical_derivative * gc, z, k)
    exact = integrate(w * mu, z, k)
    widths = np.array([z[0], *[x for x in (.43, .51, .61) if z[0] < x < z[-1]], z[-1]])
    native = [radial]
    native += [(z >= lo) * ((z < hi) | (hi == z[-1])) / (hi - lo) for lo, hi in zip(widths[:-1], widths[1:])]
    native = [np.broadcast_to(v[:, None] / (k[-1] - k[0]), w.shape) for v in native]
    # Smooth Galerkin construction. The null direction therefore represents an
    # actual perturbation of a differentiable velocity history.
    centres = np.linspace(.02, .98, 23)
    bump = np.exp(-((u[None, :] - centres[:, None]) / .09) ** 2)
    bump_z = bump * (-2 * (u[None, :] - centres[:, None]) / (.09**2 * (z[-1] - z[0])))
    features_z = bump_z * t + bump * dt
    features = bump * t
    ks = np.array([np.ones_like(kz), kz, np.sin(2 * np.pi * kz)])
    basis = (features[:, None, :, None] * ks[None, :, None, :]).reshape(-1, *w.shape)
    slope = (features_z[:, None, :, None] * ks[None, :, None, :]).reshape(-1, *w.shape)
    measure = lambda weight: integrate(weight * basis, z, k)
    even = np.stack([measure(v) for v in native])
    signed = measure(derivative)
    positive = measure(np.clip(derivative, 0, None))
    negative = measure(np.clip(-derivative, 0, None))
    coeff = signed - np.linalg.lstsq(even.T, signed, rcond=None)[0] @ even
    relative_leakage = np.linalg.norm(coeff) / np.linalg.norm(signed)
    coeff /= np.linalg.norm(coeff)
    velocity_delta = np.einsum("i,ijk->jk", coeff, basis)
    time_delta = -(1 + z[:, None]) * np.einsum("i,ijk->jk", coeff, slope)
    clock_shift = integrate(w * time_delta, z, k)
    scale = 0.05 / clock_shift
    velocity_delta *= scale
    time_delta *= scale
    delta_slope = scale * np.einsum("i,ijk->jk", coeff, slope)
    same_q = time_delta + (1 + z[:, None]) * delta_slope
    linear = doppler + first
    raw_time_delta = time_delta - linear * velocity_delta
    raw_time_delta -= second * (2 * gc * velocity_delta + velocity_delta**2)
    g2 = gc + velocity_delta
    another_raw_odd = mu + raw_time_delta + (1 + z[:, None]) * (gc_z + delta_slope)
    another_raw_odd += linear * g2 + second * g2**2
    linear_derivative = derivative - w * linear
    calibrated = integrate(w * (raw_odd - second * gc**2) + linear_derivative * gc, z, k)

    # The trapezoid product rule is exact on each interval. This generates
    # signed node weights for the same discretization as the odd derivative.
    h = (1 + z[:, None]) * w
    delta_h = np.diff(h, axis=0)
    node_weights = np.zeros_like(h)
    node_weights[:-1] += .5 * delta_h
    node_weights[1:] += .5 * delta_h
    discrete_motion = trapezoid(
        np.sum(.5 * (h[1:] + h[:-1]) * np.diff(gc, axis=0), axis=0), k
    )
    discrete_correction = trapezoid(np.sum(node_weights * gc, axis=0), k)
    restored = np.stack([*even, positive, negative])
    residual = signed - np.linalg.lstsq(restored.T, signed, rcond=None)[0] @ restored
    design = dict(
        truth=float(exact),
        recovered=float(reconstructed),
        finite_difference_recovery=float(independent),
        analytic_error=float(abs(exact - reconstructed)),
        finite_difference_error=float(abs(exact - independent)),
        projected_selection_terms=integrate(w * contributions, z, k).tolist(),
        coarse_rank=int(np.linalg.matrix_rank(even)),
        coarse_plus_clock_rank=int(np.linalg.matrix_rank(np.vstack((even, signed)))),
        added_lobes_rank=int(np.linalg.matrix_rank(restored)),
        signed_relative_residual_before=float(relative_leakage),
        signed_relative_residual_after=float(np.linalg.norm(residual) / np.linalg.norm(signed)),
        null_clock_shift=float(integrate(w * time_delta, z, k)),
        null_odd_max=float(np.max(np.abs(same_q))),
        null_raw_odd_max=float(np.max(np.abs(another_raw_odd - raw_odd))),
        null_raw_clock_shift=float(integrate(w * raw_time_delta, z, k)),
        combined_linear_recovery_error=float(abs(exact - calibrated)),
        combined_linear_lobes=[
            float(integrate(np.clip(linear_derivative, 0, None), z, k)),
            float(integrate(np.clip(-linear_derivative, 0, None), z, k)),
        ],
        discrete_adjoint_error=float(abs(discrete_motion + discrete_correction)),
        null_even_max=float(max(abs(integrate(v * velocity_delta, z, k)) for v in native)),
        null_independent_correction=float(integrate(derivative * velocity_delta, z, k)),
        max_fractional_velocity_deformation=float(np.max(np.abs(velocity_delta / gc))),
    )
    return design


def linear_power(k):
    import camb

    cosmo = camb.CAMBparams()
    h = 0.69
    baryons = 0.0223
    neutrinos = 0.06
    cosmo.set_cosmology(H0=100 * h, ombh2=baryons,
                        omch2=OMEGA_M * h**2 - baryons - neutrinos / 93.14, mnu=neutrinos)
    cosmo.InitPower.set_params(As=2.1e-9, ns=.965)
    power = camb.get_matter_power_interpolator(cosmo, nonlinear=False, hubble_units=True,
                                               k_hunit=True, zmax=10.0, kmax=0.65)
    return power.P(10.0, k), camb.__version__


def dipole_support(points):
    k = np.linspace(.001, .3, points)
    power, version = linear_power(k)
    above = k > CUTS[1]
    below = k < CUTS[0]
    bands = (below, ~(below | above), above)
    results = []
    for separation in SEPARATIONS:
        signed = k * power * spherical_jn(1, k * separation)
        norm = trapezoid(np.abs(signed), k)
        results.append(dict(separation_mpc_over_h=separation,
                            below_inside_above=np.array(
                                [trapezoid(np.abs(signed) * band, k) / norm for band in bands]
                            ).tolist(),
                            signed_to_absolute=float(trapezoid(signed, k) / norm)))
    return dict(camb_version=version, rows=results,
                fiducial=dict(omega_m=OMEGA_M, h=.69, omega_b=.0223, mnu_ev=.06, ns=.965, z=10, As=2.1e-9),
                integration_k_h_per_mpc=[0.001, .3])


def two_sided_clocks():
    """Controlled lab. Lapses and velocities are chosen examples."""
    lapse_source, lapse_receiver = .9999, 1.0
    v_parallel, v_transverse = .012, .004
    clocks = []
    for transverse in (0.0, v_transverse):
        gamma = (1 - v_parallel**2 - transverse**2) ** (-.5)
        dilation = lapse_receiver / lapse_source
        bilateral = dilation * gamma * np.array([1 + v_parallel, 1 - v_parallel])
        clocks.append(dict(parallel_in_c=v_parallel, transverse_in_c=transverse,
                           redshift_factors=bilateral.tolist(),
                           geometric_mean=float(np.sqrt(np.prod(bilateral))),
                           proper_clock_factor=dilation))
    return clocks


def calculate(root, high_resolution=False):
    results = root / "verification/results"
    catalog = read(results / "gravity-catalog.json")
    params = read(results / "gravity-bench.json")
    if AMPLITUDE != params["caps"]["0.0001"]["roots"][0]:
        raise ValueError("Fixed designer amplitude changed")
    method = read(results / "gravity-lensing.json")
    profile = shape(np.array([OMEGA_M]))
    mu, sigma = potentials(np.array([.1]), np.array([.1]), profile)
    point = dict(z=.1, k=.1, A=float(mu[0, 0]), W=float(sigma[0, 0]),
                 R=float(sigma[0, 0] / mu[0, 0]))
    point.update(forecasts(point["R"], .27))
    resolution = (1501, 101) if high_resolution else (751, 61)
    samples = {}
    for name in UPPER_ELL:
        z, k, w, derivative, radial, bands, dist, hubble = projection(catalog["samples"][name], name, resolution)
        published = method["samples"][name]["bands"]
        np.testing.assert_allclose([b["linear_fraction"] for b in bands],
                                   [b["weight_inside_linear_k_band"] for b in published], atol=2e-7, rtol=0)
        mu, sigma = potentials(z, k, profile)
        time_reference = .27 if name == "LOWZ" else .32
        samples[name] = window_summary(z, k, w, derivative, mu, sigma, bands, time_reference)
        samples[name]["velocity_test"] = recover_time_potential(z, k, w, derivative, mu, (radial, dist, hubble))
    return dict(
        model=dict(omega_m=OMEGA_M, designer_amplitude=AMPLITUDE, point=point,
                   fixed_note="Conditional metric potentials at the same matter normalization"),
        radial_input=dict(source=catalog["source"], files=catalog["files"], catalogue_weight=catalog["weight"],
                          redshift_edge_taper=.015, k_edge_taper=.005, ell_edge_taper=1, grid=list(resolution)),
        samples=samples,
        dipole_support=dipole_support(5201 if high_resolution else 2601),
        two_sided_clocks=two_sided_clocks(),
        observation=dict(verdict="insufficient_observable", release="No coordinate-matched direct time-potential likelihood",
                         allowed_shared_covariance="Unknown for the requested clock and Weyl amplitudes",
                         scale="The absolute acceleration scale remains an input."),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--high-resolution", action="store_true")
    args = parser.parse_args()
    output = calculate(args.root, args.high_resolution)
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    print("TIME_POTENTIAL", json.dumps({n: {k: x[k] for k in
                                           ("z_effective", "same_weyl_ratio", "log_ratio_error_for_three_sigma")}
                                      | {"velocity_test": x["velocity_test"]}
                                      for n, x in output["samples"].items()}))


if __name__ == "__main__":
    main()
