"""Coupled condensate and evolving Gaussian spectator modes in the compact BF block."""
import json
from collections import Counter
from dataclasses import asdict, dataclass
from math import log

import numpy as np
from scipy.integrate import solve_ivp

from gft_six_point_clock import compact_projection


@dataclass(frozen=True)
class InitialData:
    coupling: float
    phase: float
    phase_rate: float
    squeeze: float
    radius: float = 8.0


class ClockSystem:
    """Hamiltonian mean-field evolution with exact quadratic spectator response."""

    def __init__(self, initial, spectrum):
        self.initial = initial
        self.gaps = np.array([gap for gap, _, _ in spectrum])
        self.eigenvalues = np.array([coefficient for _, coefficient, _ in spectrum])
        self.multiplicities = np.array([count for _, _, count in spectrum])
        self.count = len(spectrum)
        self.first_crossing_radius = min(
            (gap**2 / (2 * initial.coupling * coefficient)) ** (1 / 3)
            for gap, coefficient, _ in spectrum
        )
        self.symplectic = np.block([[np.zeros((2, 2)), np.eye(2)],
                                    [-np.eye(2), np.zeros((2, 2))]])

    def stiffness(self, condensate):
        cubic = condensate**3
        mixing = np.array([[cubic.real, -cubic.imag], [-cubic.imag, -cubic.real]])
        return (self.gaps[:, None, None]**2 * np.eye(2)
                + 2 * self.initial.coupling * self.eigenvalues[:, None, None] * mixing)

    def initial_state(self):
        initial = self.initial
        condensate = initial.radius * complex(np.exp(1j * initial.phase))
        velocity = condensate * (1 + 1j * initial.phase_rate)
        omega_squared, axes = np.linalg.eigh(self.stiffness(condensate))
        assert np.all(omega_squared > 0)
        omega = np.sqrt(omega_squared)
        modes = np.zeros((self.count, 2, 4))
        velocities = np.zeros_like(modes)
        modes[:, :, :2] = axes * (initial.squeeze / np.sqrt(2 * omega))[:, None, :]
        velocities[:, :, 2:] = axes * (np.sqrt(omega / 2) / initial.squeeze)[:, None, :]
        return np.concatenate((
            [condensate.real, condensate.imag, velocity.real, velocity.imag, 0.0],
            modes.ravel(), velocities.ravel(),
        ))

    def unpack(self, state):
        z = complex(state[0], state[1])
        v = complex(state[2], state[3])
        modes, velocities = state[5:].reshape(2, self.count, 2, 4)
        return z, v, modes, velocities

    def force(self, z, covariance):
        g = self.initial.coupling
        difference = covariance[:, 0, 0] - covariance[:, 1, 1] - 2j * covariance[:, 0, 1]
        bare = z + 5 * g / 8 * z.conjugate()**4
        feedback = -1.5 * g * z.conjugate()**2 * np.dot(
            self.multiplicities * self.eigenvalues, difference)
        return bare, feedback

    def derivative(self, state, with_feedback):
        z, velocity, modes, velocities = self.unpack(state)
        covariance = modes @ modes.transpose(0, 2, 1)
        bare, feedback = self.force(z, covariance)
        acceleration = bare + feedback if with_feedback else bare
        return np.concatenate((
            [velocity.real, velocity.imag, acceleration.real, acceleration.imag, abs(z)**2],
            velocities.ravel(), (-self.stiffness(z) @ modes).ravel(),
        ))

    def energy(self, state):
        z, velocity, modes, velocities = self.unpack(state)
        covariance = modes @ modes.transpose(0, 2, 1)
        potential = np.einsum("sij,sji->s", self.stiffness(z), covariance)
        kinetic = np.sum(velocities**2, axis=(1, 2))
        g = self.initial.coupling
        terms = np.concatenate((
            [abs(velocity)**2, -abs(z)**2, -g / 4 * (z**5).real],
            self.multiplicities * potential / 2,
            self.multiplicities * kinetic / 2,
        ))
        return float(np.sum(terms)), float(np.sum(abs(terms)))

    def diagnostics(self, state):
        z, velocity, modes, velocities = self.unpack(state)
        covariance = modes @ modes.transpose(0, 2, 1)
        bare, feedback = self.force(z, covariance)
        radius = abs(z)
        radial_velocity = (z.conjugate() * velocity).real / radius
        radial_acceleration = (
            abs(velocity)**2 + (z.conjugate() * (bare + feedback)).real - radial_velocity**2
        ) / radius
        hubble = 2 * radial_velocity / (3 * radius**3)
        deceleration = 3.5 - 1.5 * radius * radial_acceleration / radial_velocity**2
        symplectic = modes @ self.symplectic @ velocities.transpose(0, 2, 1)
        fluctuation = self.multiplicities @ np.trace(covariance, axis1=1, axis2=2) / 2
        return {
            "radius": radius,
            "proper_time": float(state[4]),
            "hubble": hubble,
            "deceleration": deceleration,
            "spectator_variance_to_radius_squared": float(fluctuation / radius**2),
            "feedback_to_bare_force": float(abs(feedback) / abs(bare)),
            "minimum_squared_frequency": float(np.min(np.linalg.eigvalsh(self.stiffness(z)))),
            "symplectic_error": float(np.max(np.abs(symplectic - np.eye(2) / 2))),
        }


def spectrum_from_projection():
    half, mixed, _ = compact_projection()
    spectrum = []
    for gap, matrix in ((1, half), (2, mixed)):
        weights = Counter()
        for eigenvalue, count in matrix.eigenvals().items():
            weights[abs(eigenvalue)] += count
        spectrum.extend((gap, float(weight), count) for weight, count in sorted(weights.items()))
    assert sum(count for _, _, count in spectrum) == 5
    return spectrum


def integrate_in_clock(system, initial_state, radii, feedback):
    def event(radius):
        def crossing(_, vector):
            return abs(complex(vector[0], vector[1])) - radius
        crossing.direction = 1
        crossing.terminal = radius == radii[-1]
        return crossing

    result = solve_ivp(lambda _, state: system.derivative(state, feedback),
                       (0, 20), initial_state, events=[event(radius) for radius in radii],
                       method="DOP853", rtol=3e-11, atol=1e-13)
    assert result.success and result.status == 1, result.message
    assert all(len(events) == 1 for events in result.y_events)
    return [events[0] for events in result.y_events]


def integrate_in_radius(system, initial_state, radii):
    def derivative(_, state):
        z, velocity, _, _ = system.unpack(state)
        radial_log_rate = (z.conjugate() * velocity).real / abs(z)**2
        assert radial_log_rate > 0
        return system.derivative(state, True) / radial_log_rate

    result = solve_ivp(derivative, (log(system.initial.radius), log(radii[-1])),
                       initial_state, t_eval=np.log(radii), method="RK45",
                       rtol=8e-11, atol=1e-13)
    assert result.success, result.message
    return list(result.y.T)


def check_force(system, state):
    z, _, modes, _ = system.unpack(state)
    covariance = modes @ modes.transpose(0, 2, 1)
    g = system.initial.coupling

    def potential(value):
        harmonic = np.einsum("sij,sji->s", system.stiffness(value), covariance)
        return -abs(value)**2 - g * (value**5).real / 4 + system.multiplicities @ harmonic / 2

    step = 1e-4
    x_force = (potential(z-step) - potential(z+step)) / (4 * step)
    y_force = (potential(z-1j*step) - potential(z+1j*step)) / (4 * step)
    assert abs(sum(system.force(z, covariance)) - complex(x_force, y_force)) < 1e-7


def run_case(initial_data, spectrum):
    system = ClockSystem(initial_data, spectrum)
    initial = system.initial_state()
    check_force(system, initial)
    radii = [factor * system.first_crossing_radius for factor in (.5, .95, 1.05, 2, 4, 16, 64)]
    states = integrate_in_clock(system, initial, radii, True)
    replay = integrate_in_radius(system, initial, radii)
    diagnostics = [system.diagnostics(state) for state in states]
    companion = [system.diagnostics(state) for state in replay]
    convergence = max(abs(actual["hubble"] / reference["hubble"] - 1)
                      for actual, reference in zip(diagnostics, companion))
    assert convergence < 2e-7
    initial_energy, _ = system.energy(initial)
    energy_error = max(abs(energy-initial_energy)/max(1, budget)
                       for energy, budget in map(system.energy, states + replay))
    assert energy_error < 2e-8
    commutator_error = max(row["symplectic_error"] for row in diagnostics + companion)
    assert commutator_error < 2e-6
    assert diagnostics[1]["minimum_squared_frequency"] > 0 > diagnostics[2]["minimum_squared_frequency"]
    reference = system.diagnostics(integrate_in_clock(system, initial, radii, False)[-1])
    feedback_effect = diagnostics[-1]["hubble"] / reference["hubble"] - 1
    assert abs(feedback_effect) > 1e-6
    slope = log(diagnostics[-1]["hubble"] / diagnostics[-2]["hubble"]) / log(4)
    for fraction, row in zip((.5, .95, 1.05, 2, 4, 16, 64), diagnostics):
        row["radius_over_first_instability"] = fraction
    return {
        "initial": asdict(initial_data),
        "first_instability_radius": system.first_crossing_radius,
        "sampled_evolution": diagnostics,
        "maximum_hubble_replay_relative_error": convergence,
        "maximum_relative_energy_residual": energy_error,
        "maximum_symplectic_error": commutator_error,
        "final_hubble_fractional_effect_of_feedback": feedback_effect,
        "late_log_hubble_vs_log_radius_slope": slope,
    }


def main():
    spectrum = spectrum_from_projection()
    inputs = (
        InitialData(1e-4, 0.0, 0.0, 1.0),
        InitialData(1e-4, .08, .03, 1.15),
        InitialData(3e-4, -.06, .06, .85),
    )
    print(json.dumps({"spectator_spectrum": spectrum,
                      "cases": [run_case(data, spectrum) for data in inputs]},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
