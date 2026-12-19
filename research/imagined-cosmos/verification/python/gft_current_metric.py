"""Check proper-time acceleration in the homogeneous stress-current reconstruction."""

import argparse
import json
from math import exp, log, pi, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp


ENERGY = 2.0
STRENGTH = 1.3


def scale_factor(potential):
    return (ENERGY * (ENERGY - 2 * potential))**0.25


def hubble(potential, force):
    pressure = ENERGY - 2*potential
    clock_speed = sqrt(2*(ENERGY-potential))
    lapse = scale_factor(potential)**3/ENERGY
    return force*clock_speed/(2*pressure*lapse)


def replay(degree, representation):
    """Integrate clock, proper and conformal times in log distance along the orbit."""
    if representation == "polynomial":
        direction = 1
    else:
        direction = -1

    def state(log_position):
        distance = exp(direction * log_position)
        potential = -STRENGTH*exp(degree * log_position)
        # The coordinate grows toward infinity or toward the finite pole, respectively.
        derivative = -degree*potential / distance
        return distance, potential, derivative

    def rhs(log_position, _):
        distance, potential, _ = state(log_position)
        expansion = scale_factor(potential)
        clock = distance/sqrt(2*(ENERGY-potential))
        return [clock, clock*expansion**3/ENERGY, clock*expansion**2/ENERGY]

    endpoint = 24 if representation == "polynomial" or degree >= 4 else 16
    times = solve_ivp(
        rhs, (0, endpoint), (0, 0, 0), method="DOP853",
        rtol=1e-11, atol=1e-12, max_step=0.3,
    )
    assert times.success
    distance, potential, force = state(times.t[-1])
    physical_h = hubble(potential, force)
    expected_eta_speed = ENERGY*sqrt(2*(ENERGY-potential))/scale_factor(potential)**2
    assert abs(expected_eta_speed/sqrt(ENERGY) - 1) < 1e-12
    result = {"degree_or_pole_order": degree, "hubble": physical_h, "endpoint": endpoint}

    # An independent scalar quadrature replays the proper-time integral.
    proper_time = times.y[1, -1]
    quadrature = quad(lambda point: rhs(point, ())[1], 0, endpoint, epsabs=1e-11, epsrel=2e-11)[0]
    error = abs(proper_time/quadrature-1)
    assert error < 5e-10
    result["two_time_integrators_relative_error"] = error
    result["computed_proper_time"] = proper_time
    result["conformal_field_speed_over_sqrt_energy"] = expected_eta_speed/sqrt(ENERGY)

    if representation == "polynomial":
        prediction = degree/(degree+4)
        measurement = proper_time*physical_h
        result["asymptotic"] = "decelerating power law"
    elif degree == 4:
        prediction = (ENERGY/(2*STRENGTH))**0.25
        measurement = physical_h
        result["asymptotic"] = "constant Hubble rate"
    elif degree > 4:
        prediction = degree/(degree-4)
        measurement = proper_time*physical_h
        result["asymptotic"] = "accelerating power law"
    else:
        prediction = degree/(4-degree)
        result["asymptotic"] = "finite proper time singularity"
        def tail(separation):
            mixed = ENERGY*separation**degree
            return (
                (mixed+2*STRENGTH)**0.75
                / (ENERGY**0.25*sqrt(2*(mixed+STRENGTH)))
                * separation**(-degree/4)
            )

        remaining = quad(tail, 0, distance, epsabs=1e-11, epsrel=2e-11)[0]
        result["remaining_proper_time_to_pole"] = remaining
        measurement = remaining*physical_h
    assert abs(measurement/prediction-1) < 3e-5
    result.update({"predicted_exponent_or_hubble": prediction,
                   "measured_exponent_or_hubble": measurement})
    return result


def gaussian_resolvent_control():
    """Find the pole strength associated with a simple matrix instability."""
    stiffness = np.diag((1.0, 2.0))
    perturbation = np.array([[0.0, -4.0], [-4.0, -15.0]])
    scale = np.diag((1.0, 1/sqrt(2)))
    threshold = -np.linalg.eigvalsh(scale @ perturbation @ scale)[0]
    distances = (1e-5, 1e-7)
    roots = []
    for distance in distances:
        kernel = stiffness + (1-distance)**3 * perturbation/threshold
        lowest = np.linalg.eigvalsh(kernel)[0]
        assert lowest > 0
        roots.append(lowest)
    exponent = log(roots[1]/roots[0])/log(distances[1]/distances[0])
    assert abs(exponent - 1) < 2e-5
    return {"sample_distances": distances, "lowest_eigenvalues": roots,
            "small_eigenvalue_power": exponent, "inverse_maximum_pole_order": 1}


def transient_acceleration(degree):
    """Check the end of acceleration in the complete outgoing monomial benchmark."""
    def deceleration(eta):
        return 4/degree + 1/(1+eta) - 2*(degree-1)/(degree*eta)

    limit = (degree - 6 + sqrt((degree - 6)**2 + 32*(degree - 1))) / 8
    assert abs(deceleration(limit)) < 1e-13
    for mult in (0.6, 1, 1.8):
        eta = mult*limit
        coordinate = (eta*ENERGY/STRENGTH)**(1/degree)
        current = -STRENGTH*coordinate**degree
        rate = lambda q: hubble(-STRENGTH*q**degree, STRENGTH*degree*q**(degree-1))
        step = 1e-5*coordinate
        derivative = (rate(coordinate+step)-rate(coordinate-step))/(2*step)
        speed = ENERGY*sqrt(2*(ENERGY-current))/scale_factor(current)**3
        observed = -1 - derivative*speed/rate(coordinate)**2
        assert abs(observed-deceleration(eta)) < 2e-8
    return {"degree": degree, "end_eta": limit, "maximum_log_growth": log(1+2*limit)/4,
            "maximum_redshift_since_eta_zero": (1+2*limit)**0.25 - 1}


def localized_quantum_energy():
    """Rayleigh quotient of a packet approaching the inverse-quartic pole."""
    moment = quad(lambda x: 2*sin(pi*(x-1))**2 / x**4, 1, 2, epsabs=1e-13)[0]
    coefficient = STRENGTH*moment
    widths = (0.2, 0.1, 0.05, 0.025)
    energies = [pi*pi/(2*width**2) - coefficient/width**4 for width in widths]
    assert all(left > right for left, right in zip(energies, energies[1:]))
    assert energies[-1] < -1e5
    return {"widths": widths, "energies": energies, "potential_moment": moment}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record = {
        "energy_and_clock_current": ENERGY,
        "potential_strength": STRENGTH,
        "regular_polynomial": [replay(degree, "polynomial") for degree in (3, 5, 6, 8)],
        "finite_field_pole": [replay(order, "pole") for order in (2, 4, 6, 8)],
        "gaussian_resolvent": gaussian_resolvent_control(),
        "localized_inverse_quartic_energy": localized_quantum_energy(),
        "transient_acceleration": [transient_acceleration(degree) for degree in (5, 6)],
    }
    output = json.dumps(record, indent=2, sort_keys=True)
    args.output.write_text(output + "\n")
    print(output)


if __name__ == "__main__":
    main()
