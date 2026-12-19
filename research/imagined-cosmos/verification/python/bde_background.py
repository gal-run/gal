"""Reproduce the conditional Bound Dark Energy homogeneous background."""
import json
import math
import platform
from dataclasses import asdict, dataclass

import numpy
import scipy
from scipy.integrate import solve_ivp

REDUCED_PLANCK_EV = 2.435e27
H100_EV = 100_000 / 3.085677581491367e22 * 6.582119569e-16
RHO100 = 3 * (REDUCED_PLANCK_EV * H100_EV) ** 2
AC_LAMBDA_EV = 1.0939e-4
SLOPE = 2 / 3
OMEGA_M = 0.02237 + 0.1200
OMEGA_R = 4.18e-5
STANDARD_NEFF = 3.046


@dataclass(frozen=True)
class Background:
    lambda_ev: float
    a_c: float
    rho_quarter_mev: float
    w0: float
    omega_phi0: float
    h0_km_s_mpc: float
    deceleration0: float


def transmutation(scale_gev, inverse_coupling):
    """Six-flavor one-loop scale with b0 = 3."""
    return scale_gev * 1e9 * math.exp(-2 * math.pi * inverse_coupling / 3)


def forecast(lambda_ev, switch=1e-4, method="DOP853", rtol=2e-10, omega_m=OMEGA_M):
    """Evolve using log field at the transition and log scale factor thereafter."""
    a_c = AC_LAMBDA_EV / lambda_ev
    field_scale = lambda_ev / REDUCED_PLANCK_EV
    rho_unit = RHO100 / lambda_ev**4

    def fluids(log_a):
        return (
            rho_unit * omega_m * math.exp(-3 * log_a),
            rho_unit * OMEGA_R * math.exp(-4 * log_a),
        )

    def early(log_field, state):
        log_a, log_momentum = state
        momentum = math.exp(log_momentum)
        potential = math.exp(-SLOPE * log_field)
        total = momentum**2 / 2 + potential + sum(fluids(log_a))
        log_a_prime = field_scale * math.exp(log_field) * math.sqrt(total / 3) / momentum
        return log_a_prime, -3 * log_a_prime + SLOPE * potential / momentum**2

    def late(log_a, state):
        field, log_momentum = state
        momentum = math.exp(log_momentum)
        potential = (field_scale / field) ** SLOPE
        total = momentum**2 / 2 + potential + sum(fluids(log_a))
        inverse_hubble = math.sqrt(3 / total)
        return (
            momentum * inverse_hubble,
            -3 + SLOPE * potential * inverse_hubble / (field * momentum),
        )

    early_run = solve_ivp(
        early, (0, math.log(switch / field_scale)), (math.log(a_c), math.log(2)),
        method=method, rtol=rtol, atol=rtol / 100,
    )
    if not early_run.success:
        raise RuntimeError(early_run.message)
    log_a, log_momentum = early_run.y[:, -1]
    late_run = solve_ivp(
        late, (log_a, 0), (switch, log_momentum),
        method=method, rtol=rtol, atol=rtol / 100,
    )
    if not late_run.success:
        raise RuntimeError(late_run.message)
    field, log_momentum = late_run.y[:, -1]
    kinetic = math.exp(2 * log_momentum) / 2
    potential = (field_scale / field) ** SLOPE
    matter, radiation = fluids(0)
    scalar = kinetic + potential
    total = scalar + matter + radiation
    pressure = kinetic - potential
    return Background(
        lambda_ev, a_c, 1e3 * lambda_ev * scalar**0.25, pressure / scalar,
        scalar / total, 100 * math.sqrt(total / rho_unit),
        (matter + 2 * radiation + scalar + 3 * pressure) / (2 * total),
    )


def main():
    center = transmutation(1.05e16, 25.83)
    scales = (23.0, center, 50.0)
    nominal = [forecast(scale) for scale in scales]
    maximum_relative_difference = 0.0
    for reference in nominal:
        check = forecast(reference.lambda_ev, switch=5e-4, method="Radau", rtol=2e-11)
        for key, actual in asdict(check).items():
            expected = getattr(reference, key)
            disagreement = abs(actual - expected) / abs(expected)
            maximum_relative_difference = max(maximum_relative_difference, disagreement)
            if disagreement > 2e-7:
                raise RuntimeError(f"Integration disagreement at {reference.lambda_ev} eV for {key}")
        if not -1 < reference.w0 < 1:
            raise RuntimeError("Canonical scalar equation of state outside physical range")
    low = forecast(center * math.exp(-1e-3))
    high = forecast(center * math.exp(1e-3))
    one_neutrino_over_photon = (7 / 8) * (4 / 11) ** (4 / 3)
    dark_over_standard_radiation = 3 * AC_LAMBDA_EV**4 / (RHO100 * OMEGA_R)
    output = {
        "python": platform.python_version(),
        "numpy": numpy.__version__,
        "scipy": scipy.__version__,
        "pretransition_dark_to_standard_radiation": dark_over_standard_radiation,
        "pretransition_delta_neff": dark_over_standard_radiation
        * (STANDARD_NEFF + 1 / one_neutrino_over_photon),
        "rho100_ev4": RHO100,
        "omega_m": OMEGA_M,
        "omega_r": OMEGA_R,
        "theory_runs": [asdict(result) for result in nominal],
        "central_matter_sensitivity": [
            asdict(forecast(center, omega_m=omega_m)) for omega_m in (0.13, 0.16)
        ],
        "max_solver_relative_difference": maximum_relative_difference,
        "d_log_rho0_d_log_lambda": 4 * math.log(high.rho_quarter_mev / low.rho_quarter_mev) / 0.002,
        "d_log_lambda_d_inverse_coupling": -2 * math.pi / 3,
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
