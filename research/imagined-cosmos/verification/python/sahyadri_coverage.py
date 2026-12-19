"""Determine what a redshift-limited phase ensemble can calibrate without extrapolation."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from velocity_volume import phase_nodes


def calculate(design, nz):
    native = np.array(design["z"])
    native_k = np.array(design["k"])
    psi0 = np.array(design["normalized_spectral_shapes"])
    k, dk = phase_nodes(0.03, 0.10, 40, "k")
    np.testing.assert_allclose(k, native_k)
    wk = dk / dk.sum()
    restricted = np.array([(k / 0.10) ** 2, (k / 0.10) ** 4]).T
    # Smooth interpolation of the coefficient of each original gravity-template band.
    spline = CubicSpline(native, psi0, axis=1)
    check = {}
    for name, lo, hi in [
        ("small_phase_boxes", 0.2, 1.4),
        ("only_above_1_4", 0.05, 1.4),
        ("base_particle_epochs", 0.1, 2.25),
    ]:
        nodes = sorted(
            set(
                [
                    0.05,
                    lo,
                    hi,
                    2.25,
                    min(2.25, hi + 0.15),
                    max(0.05, lo - 0.15),
                    *native,
                ]
            )
        )
        pairs = [phase_nodes(a, b, nz, "z") for a, b in zip(nodes, nodes[1:]) if b > a]
        z = np.concatenate([x for x, w in pairs])
        wz = np.concatenate([w for x, w in pairs])
        wz /= wz.sum()
        psi = spline(z)
        norm = np.sqrt(np.sum(psi**2 * wk[:, None] * wz))
        assert abs(norm - 1) < 1e-6, norm
        psi /= norm
        probability = wk[:, None] * wz
        low = z < lo
        high = z > hi
        outside = low | high
        norm2 = psi**2 * probability
        energy = float(norm2[:, outside].sum())
        # An adversarial but smooth displacement of log b that vanishes on the
        # entire measured redshift interval and vanishes as k^2 at large scales.
        distance = np.maximum(np.maximum(lo - z, z - hi), 0)
        taper = (1 - np.cos(np.pi * np.clip(distance / 0.15, 0, 1))) / 2
        coeff = np.linalg.solve(
            restricted.T @ (wk[:, None] * restricted),
            restricted.T @ (wk[:, None] * psi),
        )
        visible = restricted @ coeff
        field = visible * taper
        coupling = float((field * psi * probability).sum())
        amp = design["required_external_sigma"] / coupling
        field *= amp
        hid = float(np.sum(field * psi * probability))
        np.testing.assert_allclose(hid, design["required_external_sigma"], atol=5e-14)
        assert np.max(abs(field[:, ~outside])) == 0
        check[name] = dict(
            assumed_continuous_coverage=[lo, hi],
            low_z_squared_weight=float(norm2[:, low].sum()),
            high_z_squared_weight=float(norm2[:, high].sum()),
            covered_squared_weight=1 - energy,
            minimum_unrestricted_full_domain_rms=design["required_external_sigma"]
            / np.sqrt(energy),
            zero_at_k0_smooth_witness_rms=float(
                np.sqrt(np.sum(field**2 * probability))
            ),
            zero_at_k0_smooth_witness_maximum=float(np.max(np.abs(field))),
            witness_shift=hid,
            width_z=0.15,
            witness_multiplier=amp,
            mode_attenuation_spline="Cubic interpolation of archived psi versus z; project onto k² and k⁴ using the original k² dk weights, taper over 0.15 in z beyond the calibrated interval.",
        )
        # A simpler separable witness has an analytic maximum, attained at k=0.10
        # when the smooth step reaches unity. No quartic freedom is needed.
        if name == "only_above_1_4":
            simple = taper[None, :] * (k[:, None] / 0.10) ** 2
            coupling = float(np.sum(simple * psi * probability))
            alpha = design["required_external_sigma"] / coupling
            displacement = alpha * simple
            direct = float(np.einsum("k,z,kz,kz", wk, wz, psi, displacement))
            np.testing.assert_allclose(
                direct, design["required_external_sigma"], atol=2e-14
            )
            continuum_alpha = alpha
            native_taper = (
                1 - np.cos(np.pi * np.clip((native - 1.4) / 0.15, 0, 1))
            ) / 2
            archived_coupling = np.dot(
                np.asarray(design["target_weights"])[0], native_taper
            )
            alpha = design["required_external_sigma"] / archived_coupling
            frozen = float(
                np.dot(np.asarray(design["target_weights"])[0], alpha * native_taper)
            )
            np.testing.assert_allclose(
                frozen, design["required_external_sigma"], atol=5e-16
            )
            continuum_check = direct * alpha / continuum_alpha
            assert abs(continuum_check / frozen - 1) < 0.001
            displacement = alpha * simple
            check[name]["separable_quadratic"] = dict(
                alpha=alpha,
                analytic_max_abs_log_response=abs(alpha),
                actual_fractional_velocity_at_peak=float(np.expm1(alpha)),
                witness_shift=frozen,
                refined_continuum_shift=continuum_check,
                continuum_normalized_alpha=continuum_alpha,
                full_domain_rms=float(np.sqrt(np.sum(displacement**2 * probability))),
                turn_on_redshift=1.4,
                saturation_redshift=1.55,
                k_pivot_h_mpc=0.10,
                formula="delta ln b = alpha (k/0.10)^2 [1-cos(pi clip((z-1.4)/0.15,0,1))]/2",
            )
    return check


def run(root):
    res = root / "verification/results"
    design = json.loads((res / "common-joint.json").read_text())["design"]
    fine = calculate(design, 48)
    coarse = calculate(design, 24)
    errors = []
    for k, entry in fine.items():
        for key in [
            "covered_squared_weight",
            "zero_at_k0_smooth_witness_rms",
            "minimum_unrestricted_full_domain_rms",
        ]:
            errors.append(abs(entry[key] - coarse[k][key]))
    assert max(errors) < 2e-6
    result = dict(
        designs=fine,
        quadrature_max_absolute_change=max(errors),
        source="https://abacussummit.readthedocs.io/en/latest/simulations.html",
        interpretation="Survey-forecast weight support, not measured cosmic information or an observed bias. Perfect continuous calibration on each listed interval is a best case for the discrete particle outputs. The example field is an allowed smooth quadratic-plus-quartic relative tracer response.",
    )
    (res / "sahyadri-coverage.json").write_text(json.dumps(result, indent=2) + "\n")
    print("COVERAGE", json.dumps(fine))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    run(p.parse_args().root)
