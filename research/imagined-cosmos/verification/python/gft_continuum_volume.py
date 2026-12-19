"""Check ultraviolet volume moments in continuous and compact GFT spectral sectors."""

import argparse
from itertools import permutations
import json
from math import exp, hypot, log, sinh, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh_tridiagonal


def continuous_shell(radius, width=1):
    """E, V and V² of a normalized packet in the reduced rho² d rho measure."""
    lower, upper = radius, radius + width
    norm = ((upper-lower)*(upper**2+upper*lower+lower**2))/3
    def moment(power):
        value = quad(lambda rho: rho*rho*hypot(1,rho)**power, lower, upper, epsrel=2e-13)[0]
        return value/norm
    return np.array([moment(1), moment(1.5), moment(3)])


def rare_shells():
    low = continuous_shell(1)
    fixed_energy = low[0] + 0.75
    records = []
    for radius in (8, 32, 128, 512, 2048, 8192, 32768):
        high = continuous_shell(radius)
        probability = (fixed_energy-low[0])/(high[0]-low[0])
        e, mean, second = low + probability*(high-low)
        variance = second-mean**2
        calculated_limit = e**1.5*sqrt(second)/mean
        assert 0 < probability < 1
        assert abs(e-fixed_energy) < 1e-13
        assert mean <= calculated_limit
        records.append({
            "peak_label_lower_endpoint": radius,
            "high_shell_probability": probability,
            "energy": e, "volume": mean, "relative_std_volume": sqrt(variance)/mean,
            "holder_volume_bound": calculated_limit,
        })
    volume_slope = log(records[-1]["volume"]/records[-2]["volume"])/log(4)
    fluctuation_slope = log(records[-1]["relative_std_volume"]/records[-2]["relative_std_volume"])/log(4)
    assert abs(volume_slope-.5) < .035
    assert abs(fluctuation_slope-.5) < .035
    return {"packets": records, "last_log_slope_volume": volume_slope,
            "last_log_slope_relative_dispersion": fluctuation_slope}


def continuous_tails():
    """A cutoff replay of a normalized tail whose mean energy exists but volume does not."""
    tail_exponent = 9/4
    records = []
    for cutoff in (64, 4096, 262144, 16777216):
        log_end = log(cutoff)
        norm = -np.expm1((1-tail_exponent)*log_end)/(tail_exponent-1)
        def moment(power):
            def integrand(s):
                return exp((power+1-tail_exponent)*s) * (1+exp(-2*s))**(power/2)
            return quad(integrand, 0, log_end, epsrel=2e-12)[0]/norm
        energy, mean, square = (moment(power) for power in (1, 1.5, 3))
        relative = sqrt(square-mean**2)/mean
        assert mean <= energy**1.5 * sqrt(square)/mean
        records.append({"cutoff": cutoff, "energy": energy, "volume": mean, "relative_std_volume": relative})
    limiting_energy = (tail_exponent-1)*quad(
        lambda s: exp((2-tail_exponent)*s)*sqrt(1+exp(-2*s)), 0, np.inf, epsrel=2e-12
    )[0]
    assert limiting_energy < 5.5 and records[-1]["energy"] < limiting_energy
    slope = log(records[-1]["volume"]/records[-2]["volume"])/log(64)
    assert abs(slope-.25) < .025
    return {"tail_exponent_in_drho": tail_exponent, "cutoff_records": records,
            "limiting_energy": limiting_energy, "last_log_slope_volume": slope}


def holder_controls():
    occupation_energy = np.array([1, 3, 7, 21, 144], dtype=float)
    occupation_volume = occupation_energy**1.5
    rng = np.random.default_rng(20261126)
    ratio = []
    for _ in range(100):
        counts = rng.integers(0, 5, (32, 5))
        probability = rng.dirichlet(np.ones(32))
        energy = counts @ occupation_energy
        volume = counts @ occupation_volume
        assert np.all(energy+1e-12 >= volume**(2/3))
        mean_energy = probability @ energy
        mean_volume = probability @ volume
        mean_square = probability @ volume**2
        assert mean_volume <= mean_energy**1.5*sqrt(mean_square)/mean_volume
        ratio.append(mean_volume**2/(mean_energy**1.5*sqrt(mean_square)))
    for probability in (1.0, 0.1, 0.001, 1e-6):
        energy = probability*8
        volume = probability*8**1.5
        second = probability*8**3
        assert abs(volume**2/(energy**1.5*sqrt(second))-1) < 1e-13
    return {"random_joint_occupation_states":len(ratio), "max_bound_ratio":max(ratio),
            "exact_bernoulli_equalities":4}


def intertwiner_links(twice_spin):
    """The exact equal-spin triple-product matrix after removing the off-diagonal phase."""
    k = np.arange(1, twice_spin+1, dtype=float)
    length = twice_spin+1
    return k*k*(length*length-k*k)/(8*np.sqrt(k*k-.25))


def magnetic_replay(twice_spin):
    """Compute the triple product on singlets directly in the magnetic basis."""
    j = twice_spin/2
    m = np.arange(-j, j+1)
    positive = np.diag(np.sqrt(j*(j+1)-m[:-1]*(m[:-1]+1)),-1)
    generators = [(positive+positive.T)/2, (positive-positive.T)/(2*1j), np.diag(m)]
    size = len(m)
    identity = np.eye(size)

    def tensor(factors):
        result = np.array([[1]])
        for factor in factors:
            result = np.kron(result, factor)
        return result

    total = [
        sum(tensor([generator if index==leg else identity for index in range(4)]) for leg in range(4))
        for generator in generators
    ]
    square = sum(generator@generator for generator in total)
    eigenvalues, eigenvectors = np.linalg.eigh(square)
    singlets = eigenvectors[:, abs(eigenvalues)<1e-9]
    assert singlets.shape[1] == twice_spin+1
    triple = 0
    for order in permutations(range(3)):
        inversions = sum(order[a]>order[b] for a in range(3) for b in range(a+1,3))
        triple += (-1)**inversions * tensor([*(generators[i] for i in order), identity])
    reduced = np.linalg.eigvalsh(singlets.conj().T @ triple @ singlets)
    recoupled = eigh_tridiagonal(np.zeros(twice_spin+1), intertwiner_links(twice_spin), eigvals_only=True)
    error = float(np.max(abs(reduced-recoupled)))
    assert error < 1e-12
    return error


def discrete_volume():
    exact_limit = 1/sqrt(6*sqrt(3))
    rows = []
    for twice_spin in (1, 2, 4, 8, 32, 128, 512, 2048, 8192):
        length = twice_spin+1
        dimensions = (twice_spin, twice_spin)
        highest = eigh_tridiagonal(np.zeros(length), intertwiner_links(twice_spin),
                                   eigvals_only=True, select="i", select_range=dimensions)[0]
        volume = sqrt(highest)
        assert volume <= length**1.5/3
        rows.append({"twice_spin":twice_spin, "energy":length,
                     "max_volume":volume, "max_volume_per_energy":volume/length,
                     "scaled_volume":volume/length**1.5})
    assert abs(rows[-1]["scaled_volume"]/exact_limit-1) < 2e-4
    return {"spectra":rows, "scaled_volume_limit":exact_limit,
            "magnetic_basis_errors":{str(j):magnetic_replay(j) for j in (1,2,3)}}


def rods_and_squeezing(spectra):
    """Controls for the sign in the compact one-clock, three-rod kernel."""
    near_critical = []
    for row in spectra[-5:]:
        length = row["energy"]
        rod_momentum = length
        frequency = sqrt(length**2 + 1 - rod_momentum**2)
        near_critical.append({
            "twice_spin":row["twice_spin"], "rod_momentum":rod_momentum,
            "energy":frequency, "number_state_volume":row["max_volume"], "number_state_relative_dispersion":0,
        })
    cutoffs = (16,32,64,128,256)
    squeezing = []
    for time in (.025, .075, .15):
        totals = []
        for cutoff in cutoffs:
            # One rod axis and one spin sector already furnish a divergence.
            momenta = np.arange(4, cutoff+1)
            rates = np.sqrt(momenta**2-10)
            coefficients = np.sinh(rates*time)
            totals.append(float(coefficients@coefficients))
        assert all(before<after for before,after in zip(totals,totals[1:]))
        squeezing.append({"clock":time,"sum_beta_squared_lower_bound":totals})
    rate, time = 2.0, .17
    for nu in (.3,2,7):
        from_q = (np.cosh(rate*time)+1j*rate/nu*sinh(rate*time))/2
        from_p = (-np.cosh(rate*time)+1j*nu/rate*sinh(rate*time))/2
        assert abs(from_q+from_p-.5j*(rate/nu+nu/rate)*sinh(rate*time)) < 1e-14
        assert abs(from_q+from_p)+1e-14 >= sinh(rate*time)
    return {"near_critical_rod_packets":near_critical,"one_axis_rod_cutoffs":cutoffs,
            "unstable_rod_squeezing":squeezing}


def stabilized_rods():
    """Compare a fixed spatial stabilizer with a tuned spin-dependent soft band."""
    controls = []
    fixed_length = 0.3
    gap = 0.7
    for radius in (4, 16, 64, 256, 1024, 4096):
        mass = hypot(1,radius)
        volume = mass**1.5
        fixed_floor = mass**2-1/(4*fixed_length**2)
        tuned_length = 1/(2*sqrt(mass**2-gap**2))
        minimum_k2 = 1/(2*tuned_length**2)
        direct_floor = mass**2-minimum_k2+tuned_length**2*minimum_k2**2
        assert abs(direct_floor-gap**2) < 1e-8
        assert fixed_floor > 0 and sqrt(fixed_floor) >= .9*mass
        upward = 1.01*tuned_length
        downward = 0.99*tuned_length
        higher_floor = mass**2 - 1/(4*upward**2)
        lower_floor = mass**2 - 1/(4*downward**2)
        assert higher_floor > gap**2
        if radius >= 16:
            assert lower_floor < 0
        controls.append({
            "radius":radius, "volume":volume, "fixed_length":fixed_length,
            "fixed_minimum_frequency":sqrt(fixed_floor),
            "tuned_length":tuned_length, "tuned_minimum_frequency":gap,
            "tuned_minimum_rod_momentum":sqrt(minimum_k2),
            "one_percent_up_minimum_frequency_squared":higher_floor,
            "one_percent_down_minimum_frequency_squared":lower_floor,
        })
    return controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compact = discrete_volume()
    records = {
        "normalization":"homogeneous stable oscillator omega(rho)=sqrt(1+rho²); volume weight omega^(3/2)",
        "continuous_rare_shells":rare_shells(),
        "continuous_power_tail":continuous_tails(),
        "joint_volume_energy_moments":holder_controls(),
        "compact_quantum_tetrahedron":compact,
        "rod_sign_control":rods_and_squeezing(compact["spectra"]),
        "stabilizing_fourth_spatial_derivative":stabilized_rods(),
    }
    text = json.dumps(records, indent=2, sort_keys=True)
    args.output.write_text(text+"\n")
    print(text)


if __name__ == "__main__":
    main()
