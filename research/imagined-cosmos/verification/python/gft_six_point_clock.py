"""Exact compact spin projection and causal clock response of a neutral sextic."""
import json
from functools import lru_cache
from itertools import product
from math import cos, exp, pi, sin, sqrt

from scipy.integrate import quad
from sympy import Matrix, Rational, series, simplify, sqrt as symbolic_sqrt, symbols
from sympy.physics.wigner import clebsch_gordan

from gft_sextic_matching import EDGES, LEGS, projected_quadratic, spin_half_vertex


@lru_cache
def invariant(spins, magnetic, channel):
    """Normalized four-valent invariant, with doubled spin and magnetic labels."""
    if sum(magnetic):
        return 0
    m = Rational(magnetic[0] + magnetic[1], 2)
    if abs(m) > channel:
        return 0
    j = tuple(Rational(value, 2) for value in spins)
    projections = tuple(Rational(value, 2) for value in magnetic)
    first = clebsch_gordan(j[0], j[1], channel, projections[0], projections[1], m)
    second = clebsch_gordan(j[2], j[3], channel, projections[2], projections[3], -m)
    return (-1)**(channel-m) * first * second / symbolic_sqrt(2*channel+1)


def admissible_channels(spins):
    """Intermediate pair spins compatible with the singlet projection."""
    left, right, third, fourth = spins
    common = set(range(abs(left-right),left+right+1,2))
    common.intersection_update(range(abs(third-fourth),third+fourth+1,2))
    return tuple(Rational(value, 2) for value in sorted(common))


def vertex_for_one_internal_face(edge_index):
    """The BF contraction when the shared face has spin 3/2."""
    spins = tuple(3 if index == edge_index else 1 for index in range(len(EDGES)))
    inner = frozenset(EDGES[edge_index])
    local_spins = tuple(tuple(spins[edge] for edge in legs) for legs in LEGS)
    total = 0
    for indices in product(*(range(spin+1) for spin in spins)):
        magnetic = tuple(spin-2*index for spin,index in zip(spins,indices))
        factors = []
        for node, legs in enumerate(LEGS):
            values = tuple(magnetic[e] if EDGES[e][0]==node else -magnetic[e] for e in legs)
            value = invariant(local_spins[node],values,int(node in inner))
            if value == 0:
                break
            factors.append(value)
        else:
            term = (-1)**sum(indices)
            for value in factors:
                term *= value
            total += term
    return simplify(total)


def compact_projection():
    for slot in range(4):
        for spin in range(15):
            labels = tuple(spin if index==slot else 1 for index in range(4))
            expected = (0,1) if spin==1 else (1,) if spin==3 else ()
            assert admissible_channels(labels)==expected

    pure_half = spin_half_vertex()
    full_half = projected_quadratic(pure_half)
    assert full_half == Matrix.diag(Rational(-5,4),Rational(1,4))
    assert all(pure_half[tuple(int(node==inner) for node in range(5))]==0 for inner in range(5))
    # Keep the growing singlet condensate external. The half-spin triplet is a spectator.
    half = Matrix([[full_half[1,1]]])
    three_half = Matrix.zeros(4,4)
    entries=[]
    for index,(left,right) in enumerate(EDGES):
        a,b = LEGS[left].index(index), LEGS[right].index(index)
        value = vertex_for_one_internal_face(index)
        three_half[a,b] += value
        entries.append(value)
    three_half = (three_half+three_half.T)/2
    return half,three_half,entries



def frequency_integrand(p, mass, frequency):
    """Product of the two unit-normalized spectator propagators."""
    left = (p + frequency/2)**2 + mass**2
    right = (p - frequency/2)**2 + mass**2
    return 1 / (left * right)


def frequency_replay(blocks):
    """Check two regulators against the analytic zero-cutoff-removal limit."""
    cases = 0
    largest_final_error = {"sharp": 0.0, "gaussian": 0.0}
    for mass, _, _ in blocks:
        for frequency in (0, .3, 1, 2, 4):
            expected = 1 / (mass * (frequency**2 + 4*mass**2))
            uncut = quad(frequency_integrand, 0, float("inf"),
                         args=(mass,frequency),epsabs=1e-13)[0]/pi
            assert abs(uncut/expected - 1) < 2e-12
            sharp_previous = gaussian_previous = 0
            for limit in (4, 8, 16, 32, 64, 128, 256):
                sharp = quad(frequency_integrand,0,limit,
                             args=(mass,frequency),epsabs=1e-13)[0]/pi
                gaussian = quad(
                    lambda p: frequency_integrand(p,mass,frequency)
                    * exp(-(p*p+frequency*frequency/4)/limit**2),
                    0,float("inf"),epsabs=1e-13,
                )[0]/pi
                assert sharp_previous < sharp < expected
                assert gaussian_previous < gaussian < expected
                sharp_previous,gaussian_previous = sharp,gaussian
                cases += 2
            largest_final_error["sharp"] = max(largest_final_error["sharp"],1-sharp/expected)
            largest_final_error["gaussian"] = max(largest_final_error["gaussian"],1-gaussian/expected)
    assert largest_final_error["sharp"] < 1e-6
    assert largest_final_error["gaussian"] < 2e-4
    return cases,largest_final_error


def oscillator_replay(blocks):
    """Check the static coefficient and the first zero of the spectator Hessian."""
    amplitude, mass, eigenvalue = symbols("amplitude mass eigenvalue", positive=True)
    shift = (symbolic_sqrt(mass**2 + 2*amplitude*eigenvalue)
             + symbolic_sqrt(mass**2 - 2*amplitude*eigenvalue))/2 - mass
    quadratic_coefficient = series(shift,amplitude,0,3).removeO().coeff(amplitude,2)
    assert simplify(quadratic_coefficient + eigenvalue**2/(2*mass**3)) == 0

    thresholds = []
    curvatures = []
    for gap, matrix, norm in blocks:
        spectrum = matrix.eigenvals()
        assert sum(value**2 * count for value,count in spectrum.items()) == norm
        threshold = gap**2 / (2*max(abs(value) for value in spectrum))
        thresholds.append(threshold)
        for scale, positive in ((Rational(99,100),True),(Rational(101,100),False)):
            weakest = min(gap**2 - 2*abs(value)*threshold*scale for value in spectrum)
            assert (weakest > 0) == positive
        static = norm / (2*gap**3)
        curvatures.append(static)
        eta = 1/100
        exact = sum(count*(sqrt(gap**2+2*eta*abs(value))
                           +sqrt(gap**2-2*eta*abs(value))-2*gap)/2
                    for value,count in spectrum.items())
        assert abs(exact/(-float(static)*eta**2)-1) < 2e-5
    return thresholds, sum(curvatures)


def causal_replay(blocks, static):
    """Compare the causal response with the large-amplitude local test history."""
    time = .5
    spectral = [(2*gap,float(norm)/gap**2) for gap,_,norm in blocks]
    bound = 2*sqrt(time)*sum(frequency*weight for frequency,weight in spectral)

    # Check the retarded transform at positive damping, away from the real poles.
    for external in (0, .3, 1.8, 2.3, 3.8):
        damping = .5
        for frequency,weight in spectral:
            real = quad(lambda t: weight*sin(frequency*t)*exp(-damping*t)
                        * cos(external*t),0,120,epsabs=1e-11)[0]
            imaginary = quad(lambda t: weight*sin(frequency*t)*exp(-damping*t)
                             * sin(external*t),0,120,epsabs=1e-11)[0]
            predicted = weight*frequency/(frequency**2-(external+1j*damping)**2)
            assert abs(complex(real,imaginary)-predicted) < 1e-10

    samples = []
    for remaining in (.1,.01,.001,.0001,.00001):
        # x = sqrt(remaining + lag) removes the integrable endpoint layer.
        actual = quad(
            lambda x: 2*sum(weight*sin(frequency*(x*x-remaining))
                            for frequency,weight in spectral)/x**2,
            sqrt(remaining),sqrt(time),epsabs=2e-11,
        )[0]
        assert 0 < actual < bound
        local = float(static)*remaining**(-1.5)
        samples.append({"remaining_clock":remaining,"causal":actual,"local":local,
                        "causal_over_local":actual/local})
    assert all(b["causal_over_local"] < a["causal_over_local"] for a,b in zip(samples,samples[1:]))
    assert samples[-1]["causal_over_local"] < 1e-6
    return samples,bound


def main():
    half,mixed,entries = compact_projection()
    expected_mixed = Matrix([[2,-1,0,0],[-1,2,0,0],[0,0,-2,-1],[0,0,-1,-2]])/16
    assert mixed==expected_mixed
    assert all(abs(value) == Rational(1,8) for value in entries)
    blocks=[]
    for gap,matrix in ((1,half),(2,mixed)):
        norm = sum(value**2 for value in matrix)
        blocks.append((gap,matrix,norm))
    cases,errors = frequency_replay(blocks)
    thresholds,static = oscillator_replay(blocks)
    assert static==Rational(37,1024) and thresholds==[2,Rational(32,3)]
    samples,bound = causal_replay(blocks,static)
    result={
        "admissible_internal_twice_spins":[1,3],
        "spin_three_half_slot_amplitudes":[str(value) for value in entries],
        "spectators":[{"matrix":[[str(value) for value in row] for row in matrix.tolist()],
                       "gap":gap,"frobenius_norm_squared":str(norm),
                       "quadratic_stability_threshold_eta":str(threshold)}
                      for (gap,matrix,norm),threshold in zip(blocks,thresholds)],
        "clock_regulator_cases":cases,
        "largest_relative_error_at_cutoff_256":errors,
        "static_c6_over_abs_g_squared":str(static),
        "causal_response_absolute_bound":bound,
        "causal_clock_samples":samples,
    }
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
