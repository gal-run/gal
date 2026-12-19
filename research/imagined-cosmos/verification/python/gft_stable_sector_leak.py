"""Test closure of the stable rod modes under the local a b^4 interaction."""

import argparse
import json
from math import cos, cosh, log, sinh, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq


AMPLITUDE = 0.6
COUPLING = 0.25


def fourth_harmonic_seed(rod_index, clock):
    rate = sqrt(15*rod_index**2-1)
    integral = quad(lambda s: sinh(rate*(clock-s))/rate*cos(s)**4, 0, clock, epsabs=1e-13)[0]
    return COUPLING*AMPLITUDE**4/16*integral


def linear_response():
    rows = []
    for k in (4, 8, 16, 32, 64, 128, 256):
        rate = sqrt(15*k*k-1)
        clock = 0.04
        harmonic = fourth_harmonic_seed(k, clock)
        lower = COUPLING*AMPLITUDE**4*cos(clock)**4/(16*rate*rate)*(cosh(rate*clock)-1)
        upper = COUPLING*AMPLITUDE**4/(16*rate*rate)*(cosh(rate*clock)-1)
        assert lower <= harmonic <= upper
        onset = brentq(lambda instant: fourth_harmonic_seed(k, instant)-0.1*AMPLITUDE, 0, min(0.8, 80/rate))
        rows.append({"initial_rod_momentum":k, "stable_seed_frequency":1, "leak_rod_momentum":4*k,
                     "inverted_rate":rate, "clock":clock, "first_order_forced_amplitude":harmonic,
                     "first_order_clock_for_one_tenth_of_seed":onset})
    assert all(a["first_order_clock_for_one_tenth_of_seed"] > b["first_order_clock_for_one_tenth_of_seed"]
               for a,b in zip(rows,rows[1:]))
    last = rows[-1]
    scaled_rate = (log(last["first_order_forced_amplitude"])+2*log(last["initial_rod_momentum"]))/last["initial_rod_momentum"]
    assert abs(scaled_rate/(sqrt(15)*last["clock"])-1) < .3
    return rows


def nonlinear_sample(rod_index, harmonic_cutoff, clock, relative_tolerance):
    size = 2*harmonic_cutoff+1
    linear_force = (np.arange(-harmonic_cutoff, harmonic_cutoff+1)*rod_index)**2 - (rod_index**2+1)
    initial = np.zeros((4, size))
    initial[1, harmonic_cutoff-1] = AMPLITUDE/2
    initial[1, harmonic_cutoff+1] = AMPLITUDE/2

    def interactions(a, b):
        b2 = np.convolve(b,b)
        b3 = np.convolve(b,b2)
        b4 = np.convolve(b,b3)
        four_center = 4*harmonic_cutoff
        range_four = slice(four_center-harmonic_cutoff, four_center+harmonic_cutoff+1)
        return b4[range_four], 4*np.convolve(a,b3)[range_four]

    def rhs(_, values):
        a, b, pa, pb = values.reshape(4,size)
        db4, ab3 = interactions(a,b)
        return np.concatenate((pa, pb, linear_force*a+COUPLING*db4, linear_force*b+COUPLING*ab3))

    original_curvature = rhs(0, initial.ravel()).reshape(4,size)
    if harmonic_cutoff>=4:
        assert abs(original_curvature[2,harmonic_cutoff+4] - COUPLING*AMPLITUDE**4/16) < 1e-14
        assert original_curvature[2,harmonic_cutoff+4] > 0

    def energy(states):
        a,b,pa,pb = states
        b4, _ = interactions(a,b)
        return 0.5*(pa@pa+pb@pb-linear_force@(a*a+b*b))-COUPLING*(a@b4)

    initial_energy = energy(initial)
    assert abs(initial_energy - AMPLITUDE**2/4) < 1e-15
    grid = np.linspace(0, clock, 21)
    solution = solve_ivp(rhs,(0,clock),initial.ravel(),t_eval=grid,method="DOP853",
                         max_step=clock/20,rtol=relative_tolerance,atol=relative_tolerance*1e-3)
    assert solution.success
    sample = solution.y[:,-1].reshape(4,size)
    energy_error = max(abs(energy(row.reshape(4,size))-initial_energy) for row in solution.y.T)
    return {
        "at_clock":clock,"initial_rod_momentum":rod_index,"max_rod_harmonic":harmonic_cutoff,
        "fourth_harmonic_amplitude":sample[0,harmonic_cutoff+4] if harmonic_cutoff>=4 else 0.0,
        "initial_energy":initial_energy,"max_energy_drift":energy_error,
        "final_seed_cosine_half_amplitude":sample[1,harmonic_cutoff+1],
    }


def nonlinear_controls():
    reports = []
    for k in (5, 16, 32):
        clock = .11 if k == 5 else .045
        restricted = nonlinear_sample(k,1,clock,1e-11)
        coarse = nonlinear_sample(k,8,clock,1e-10)
        fine = nonlinear_sample(k,12,clock,2e-12)
        estimate = fourth_harmonic_seed(k,clock)
        assert restricted["fourth_harmonic_amplitude"] == 0
        cutoff_difference = abs(coarse["fourth_harmonic_amplitude"] - fine["fourth_harmonic_amplitude"])
        assert cutoff_difference < 1e-7*estimate
        assert abs(fine["fourth_harmonic_amplitude"]/estimate-1) < 1e-6
        assert max(item["max_energy_drift"] for item in (restricted,coarse,fine)) < 1e-10
        reports.append({"projected_stable":restricted,"full_coarse":coarse,"full_fine":fine,
                        "linear_response":estimate,"fourth_harmonic_cutoff_difference":cutoff_difference})
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    result = {
        "initial_cosine_amplitude":AMPLITUDE,"coupling":COUPLING,
        "free_kinetic":"one rod on the periodic torus; mass squared 1 + seed rod momentum squared",
        "forced_harmonic_linear_response":linear_response(),
        "nonlinear_galerkin_controls":nonlinear_controls(),
    }
    content=json.dumps(result,indent=2,sort_keys=True)
    args.output.write_text(content+"\n")
    print(content)


if __name__ == "__main__":
    main()
