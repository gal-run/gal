"""Evolve the interacting two-mode BC Schrödinger benchmark in scalar-clock time."""

import argparse
import json
from math import sqrt
from pathlib import Path

import numpy as np
from scipy.fft import fft2, fftfreq, ifft2
from scipy.integrate import cumulative_trapezoid


HBAR = 0.04
COUPLING_G, COUPLING_H = 1.0, 1.0
TAPER_WIDTH = 0.32
HALF_BOX = 3.2
CENTER = (0.25, 0.31)
MOMENTUM = (0.35, 0.83)
WIDTH = 0.09
MATCHING_RADII = (1.18, 1.53)
DURATION = 1.35
SAMPLE_COUNT = 91


def taper(radius, match):
    """Match the bare polynomial inside the stated radius and confine beyond it."""
    x = np.clip((radius - match) / TAPER_WIDTH, 0, 1)
    return 1 - x**3 * (10 + x * (-15 + 6*x))


def min_stiffness(a, b):
    """Least eigenvalue of the untapered potential Hessian at the packet center."""
    off_diagonal = -4*COUPLING_G*b**3
    bottom = 2 - 12*COUPLING_G*a*b*b - 20*COUPLING_H*b**3
    return (1 + bottom - sqrt((1-bottom)**2 + 4*off_diagonal**2)) / 2


def evolve(size, substeps, match, initial_momentum=MOMENTUM, box=HALF_BOX):
    dx = 2*box/size
    grid = (np.arange(size) - size//2)*dx
    a = grid[:, None]
    b = grid[None, :]
    radius = np.hypot(a, b)
    p = 2*np.pi*HBAR*fftfreq(size, dx)
    kinetic = (p[:, None]**2 + p[None, :]**2)/2
    interaction = COUPLING_G*a*b**4 + COUPLING_H*b**5
    potential = (a*a + 2*b*b)/2 - taper(radius, match)*interaction
    difference = (taper(radius, MATCHING_RADII[0]) - taper(radius, MATCHING_RADII[-1]))*interaction

    centered_a, centered_b = a-CENTER[0], b-CENTER[1]
    pa, pb = initial_momentum
    psi = np.exp(-(centered_a**2 + centered_b**2)/(4*WIDTH**2)
                 + 1j*(pa*centered_a + pb*centered_b)/HBAR)
    psi /= np.linalg.norm(psi)
    sample_clock = np.linspace(0, DURATION, SAMPLE_COUNT)
    step = sample_clock[1]/substeps
    kick = np.exp((-0.5j*step/HBAR)*potential)
    drift = np.exp((-1j*step/HBAR)*kinetic)
    position_edge = (abs(a) > 0.88*box) | (abs(b) > 0.88*box)
    momentum_edge = (abs(p[:, None]) > 0.80*np.max(abs(p))) | (abs(p[None, :]) > 0.80*np.max(abs(p)))

    records = []
    for sample in sample_clock:
        density = abs(psi)**2
        transform = fft2(psi, norm="ortho")
        momentum_density = abs(transform)**2
        a_mean, b_mean = np.sum(density*a), np.sum(density*b)
        volume = np.sum(density*a*a)
        volume_derivative = 2*np.real(np.vdot(a*psi, ifft2(p[:, None]*transform, norm="ortho")))
        displacement = b - b_mean
        variance = np.sum(density*displacement**2)
        kinetic_energy = np.sum(momentum_density*kinetic)
        records.append({
            "clock": sample,
            "mean_a": a_mean,
            "mean_b": b_mean,
            "volume": volume,
            "hubble": volume_derivative/(3*volume**2),
            "least_bare_hessian_eigenvalue": min_stiffness(a_mean, b_mean),
            "timelike_excess_kurtosis": np.sum(density*displacement**4)/variance**2 - 3,
            "norm": np.sum(density),
            "energy": kinetic_energy + np.sum(density*potential),
            "probability_near_position_edge": np.sum(density[position_edge]),
            "probability_near_momentum_edge": np.sum(momentum_density[momentum_edge]),
            "potential_difference_norm_divided_by_hbar": sqrt(np.sum(density*difference**2))/HBAR,
        })
        if sample == sample_clock[-1]:
            break
        for _ in range(substeps):
            psi = kick*ifft2(drift*fft2(kick*psi, norm="ortho"), norm="ortho")

    volumes = [row["volume"] for row in records]
    times = cumulative_trapezoid(volumes, sample_clock, initial=0)
    difference_bound = cumulative_trapezoid(
        [row["potential_difference_norm_divided_by_hbar"] for row in records], sample_clock, initial=0,
    )
    for row, proper_time, duhamel_estimate in zip(records, times, difference_bound):
        row["proper_time"] = proper_time
        row["duhamel_integral_estimate"] = duhamel_estimate
    return records


def supremum_delta(left, right, field, start=0, stop=None):
    return max(abs(a[field]-b[field]) for a, b in zip(left[start:stop], right[start:stop]))


def proper_time_volume_gap(left, right):
    end = min(left[-1]["proper_time"], right[-1]["proper_time"])
    common = np.linspace(0, end, 361)
    volumes = [
        np.interp(common, [row["proper_time"] for row in rows], [row["volume"] for row in rows])
        for rows in (left, right)
    ]
    return end, np.max(abs(volumes[0]-volumes[1]))


def measure(runs, specifications):
    fine = [runs[match][-1] for match in MATCHING_RADII]
    early = next(index for index, row in enumerate(fine[0]) if row["least_bare_hessian_eigenvalue"] < 0)
    assert early > 0
    assert all(rows[early]["least_bare_hessian_eigenvalue"] < 0 for rows in fine)
    past = next(index for index, row in enumerate(fine[0])
                if row["clock"] >= fine[0][early]["clock"] + 0.045 and abs(row["timelike_excess_kurtosis"]) > 0.15)
    bound = max(rows[past]["duhamel_integral_estimate"] for rows in fine)
    numerical_errors = {}
    for match, sequence in runs.items():
        last = sequence[-1]
        numerical_errors[str(match)] = {
            "norm_drift": max(abs(item["norm"]-1) for item in last),
            "energy_drift": max(abs(item["energy"]-last[0]["energy"]) for item in last),
            "edge_position_probability": max(item["probability_near_position_edge"] for item in last),
            "edge_momentum_probability": max(item["probability_near_momentum_edge"] for item in last),
            "coarse_fine_volume_gap": supremum_delta(sequence[0], last, "volume"),
            "preceding_fine_volume_gap": supremum_delta(sequence[-2], last, "volume"),
        }
    left, right = fine
    end_time, proper_gap = proper_time_volume_gap(left, right)
    for run in numerical_errors.values():
        assert run["norm_drift"] < 5e-11
        assert run["energy_drift"] < 5e-5
        assert run["edge_position_probability"] < 1e-10
        assert run["edge_momentum_probability"] < 1e-8
        assert run["preceding_fine_volume_gap"] < 1e-5
    assert proper_gap > 1000 * max(run["preceding_fine_volume_gap"] for run in numerical_errors.values())
    assert abs(left[past]["volume"] - right[past]["volume"]) < 1e-5 and bound < 0.04
    return {
        "shared_outer_matching_radii": MATCHING_RADII,
        "solver_levels_size_and_substeps_per_sample": specifications,
        "controls": numerical_errors,
        "first_negative_hessian_clock": left[early]["clock"],
        "post_instability_non_gaussian_clock": left[past]["clock"],
        "post_instability_excess_kurtosis": [rows[past]["timelike_excess_kurtosis"] for rows in fine],
        "post_instability_volume_difference": abs(left[past]["volume"] - right[past]["volume"]),
        "post_instability_duhamel_integral_estimate": bound,
        "maximum_matched_clock_volume_difference": supremum_delta(left, right, "volume"),
        "maximum_matched_proper_time_volume_difference": proper_gap,
        "end_of_common_proper_time": end_time,
        "maximum_volume": [max(row["volume"] for row in rows) for rows in fine],
    }



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    specs = ((256, 8), (384, 16), (512, 24))
    runs = {
        match: [evolve(size, substeps, match) for size, substeps in specs]
        for match in MATCHING_RADII
    }
    summary = measure(runs, specs)
    largest_match = MATCHING_RADII[-1]
    box_replay = evolve(576, 24, largest_match, box=3.6)
    box_gap = supremum_delta(runs[largest_match][-1], box_replay, "volume")
    assert box_gap < 1e-5
    summary["larger_box_volume_difference_same_spacing"] = box_gap

    second_momentum = (0.40, 0.75)
    second = [evolve(384, 16, match, second_momentum) for match in MATCHING_RADII]
    _, second_gap = proper_time_volume_gap(*second)
    assert all(rows[0]["least_bare_hessian_eigenvalue"] > 0 for rows in second)
    assert all(min(row["least_bare_hessian_eigenvalue"] for row in rows) < 0 for rows in second)
    assert second_gap > 0.01
    summary["second_momentum_preparation"] = {
        "initial_momentum": second_momentum,
        "maximum_matched_proper_time_volume_difference": second_gap,
    }
    result = {"summary": summary, "trajectory": {str(k): v[-1] for k, v in runs.items()}}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
