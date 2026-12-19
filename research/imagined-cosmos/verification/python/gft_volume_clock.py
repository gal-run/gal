"""Volume spectrum and conditional proper-time replay for the compact GFT truncation."""

import json
from functools import lru_cache
from itertools import permutations, product

import numpy as np
from sympy import I, Matrix, Rational, eye, kronecker_product, simplify, sqrt

from gft_clock_feedback import (
    ClockSystem,
    InitialData,
    integrate_in_clock,
    integrate_in_radius,
    spectrum_from_projection,
)
from gft_six_point_clock import admissible_channels, invariant


@lru_cache
def spin_operators(twice_spin):
    spin = Rational(twice_spin, 2)
    magnetic = [spin - index for index in range(twice_spin + 1)]
    raising = Matrix.zeros(twice_spin + 1)
    for index, m in enumerate(magnetic[1:], 1):
        raising[index - 1, index] = sqrt(spin * (spin + 1) - m * (m + 1))
    lowering = raising.T
    return ((raising + lowering) / 2, (raising - lowering) / (2 * I), Matrix.diag(*magnetic))


def projection(twice_spins):
    """Compare the triple product with the commutator of two pair Casimirs."""
    spins = [spin_operators(label) for label in twice_spins]
    magnetic = [range(label, -label - 1, -2) for label in twice_spins]
    channels = admissible_channels(twice_spins)
    invariants = Matrix([[invariant(twice_spins, row, channel) for channel in channels]
                         for row in product(*magnetic)])
    assert (invariants.H * invariants).applyfunc(simplify) == eye(len(channels))
    dimensions = [label + 1 for label in twice_spins]

    def embedded(factors):
        return kronecker_product(*(factors.get(leg, eye(size)) for leg, size in enumerate(dimensions)))

    def pair_casimir(left, right):
        operator = sum((embedded({left: spins[left][axis], right: spins[right][axis]})
                        for axis in range(3)), Matrix.zeros(invariants.rows))
        offset = sum(Rational(twice_spins[leg] * (twice_spins[leg] + 2), 4) for leg in (left, right))
        return (invariants.H * (2 * operator) * invariants).applyfunc(simplify) + offset * eye(len(channels))

    def triple(legs):
        operator = Matrix.zeros(invariants.rows)
        for axes in permutations(range(3)):
            sign = 1 if (axes[1] - axes[0]) % 3 == 1 else -1
            operator += sign * embedded({leg: spins[leg][axis] for leg, axis in zip(legs, axes)})
        return (invariants.H * operator * invariants).applyfunc(simplify)

    q = triple((0, 1, 2))
    pair_01, pair_12 = pair_casimir(0, 1), pair_casimir(1, 2)
    assert q == (I / 4 * (pair_01 * pair_12 - pair_12 * pair_01)).applyfunc(simplify)
    assert q == q.H
    assert triple((0, 1, 3)) == -q
    assert triple((0, 2, 3)) == q
    assert triple((1, 2, 3)) == -q
    return q


def volume_spectrum():
    q = projection((1, 1, 1, 1))
    assert q**2 == Rational(3, 16) * eye(2)
    q_eigenvalues = q.eigenvals()
    assert q_eigenvalues == {-sqrt(3) / 4: 1, sqrt(3) / 4: 1}
    mixed = []
    for slot in range(4):
        spins = tuple(3 if leg == slot else 1 for leg in range(4))
        sector = projection(spins)
        assert sector == Matrix.zeros(1)
        mixed.append({"twice_spins": spins, "volume_eigenvalue": "0"})
    return {
        "convention": "intrinsic volume |J1 dot (J2 cross J3)|^(1/2), with common prefactor suppressed",
        "all_half_oriented_eigenvalues": [str(value) for value in sorted(q_eigenvalues)],
        "all_half_volume_eigenvalue": str(sqrt(sqrt(3) / 4)),
        "all_half_volume_multiplicity": 2,
        "mixed_sectors": mixed,
        "normalized_retained_volume_weights": [1, 1, 0, 0, 0, 0],
    }


def relabelled_diagnostics(system, state):
    z, velocity, modes, velocities = system.unpack(state)
    # The half-spin spectator is the first block in the exact projected spectrum.
    # The four mixed-spin excitations have zero intrinsic volume in this convention.
    coordinate, momentum = modes[0], velocities[0]
    acceleration = -system.stiffness(z)[0] @ coordinate
    frequency = system.gaps[0]
    coordinate_square = np.sum(coordinate**2)
    momentum_square = np.sum(momentum**2)
    velocity_contraction = np.sum(coordinate * momentum)

    base_volume = abs(z)**2
    base_rate = 2 * (z.conjugate() * velocity).real
    spectator_coordinate = coordinate_square / 2
    spectator_number = (frequency * coordinate_square + momentum_square / frequency) / 2 - 1
    assert spectator_number >= -1e-8
    dictionaries = {
        "condensate": (0, 0),
        "coordinate_variance": (spectator_coordinate, velocity_contraction),
        "fixed_reference_oscillator_number": (
            spectator_number,
            frequency * velocity_contraction + np.sum(momentum * acceleration) / frequency,
        ),
    }
    output = {}
    for name, (extra_volume, extra_rate) in dictionaries.items():
        volume = base_volume + extra_volume
        hubble = (base_rate + extra_rate) / (3 * volume**2)
        output[name] = {"hubble": float(hubble), "spectator_to_condensate_volume": float(extra_volume / base_volume)}
    return output


def replay():
    spectrum = spectrum_from_projection()
    assert spectrum[0] == (1, 1 / 4, 1)
    preparations = (
        InitialData(1e-4, 0.0, 0.0, 1.0),
        InitialData(1e-4, .08, .03, 1.15),
        InitialData(3e-4, -.06, .06, .85),
    )
    cases = []
    for initial in preparations:
        system = ClockSystem(initial, spectrum)
        state = system.initial_state()
        scales = (.5, .95, 1.05, 2, 4, 16, 64)
        radii = [system.first_crossing_radius * scale for scale in scales]
        primary = [relabelled_diagnostics(system, snapshot)
                   for snapshot in integrate_in_clock(system, state, radii, True)]
        reference = [relabelled_diagnostics(system, snapshot)
                     for snapshot in integrate_in_radius(system, state, radii)]
        accuracy = max(abs(value["hubble"] / other[name]["hubble"] - 1)
                       for sample, other in zip(primary, reference) for name, value in sample.items())
        assert accuracy < 2e-7
        cases.append({
            "coupling": initial.coupling,
            "phase": initial.phase,
            "squeeze": initial.squeeze,
            "hubble_replay_max_relative_error": accuracy,
            "samples": [{"radius_over_first_instability": scale, "dictionaries": sample}
                        for scale, sample in zip(scales, primary)],
        })
    return cases


if __name__ == "__main__":
    print(json.dumps({"volume_operator": volume_spectrum(), "cases": replay()}, indent=2, sort_keys=True))
