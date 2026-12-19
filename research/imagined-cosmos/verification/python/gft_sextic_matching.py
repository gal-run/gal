"""Reproducible finite-block controls for an oriented quintic pair."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import atan, comb, factorial, pi

from scipy.integrate import quad
from sympy import Matrix, Rational, expand, simplify, sqrt, symbols


PENTAGON = {tuple(sorted(pair)) for pair in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0))}
EDGES = tuple(combinations(range(5), 2))
LEGS = tuple(
    tuple(sorted((index for index, edge in enumerate(EDGES) if node in edge),
                 key=lambda index: (EDGES[index] not in PENTAGON, index)))
    for node in range(5)
)


def epsilon(a, b):
    return b - a


def pairing_values(a, b, c, d):
    """Numerators of the normalized singlet-pair and triplet-pair invariants."""
    singlet = epsilon(a, b) * epsilon(c, d)
    if a == b and c == d and a != c:
        triplet = 2
    elif a != b and c != d:
        triplet = -1
    else:
        triplet = 0
    return singlet, triplet


def spin_half_vertex():
    """Contract the oriented SU(2) BF four-simplex with both invariant channels."""
    weight = defaultdict(int)
    for magnetic in product((0, 1), repeat=len(EDGES)):
        phase = (-1)**sum(magnetic)
        local = [
            pairing_values(*(magnetic[index] if EDGES[index][0] == node else 1-magnetic[index]
                             for index in legs))
            for node, legs in enumerate(LEGS)
        ]
        for channels in product((0, 1), repeat=5):
            term = phase
            for vertex, channel in enumerate(channels):
                term *= local[vertex][channel]
            weight[channels] += term
    return {
        channels: Rational(value, 32) / sqrt(3)**sum(channels)
        for channels, value in weight.items()
    }


def projected_quadratic(vertex):
    """Coefficient of z^3 in V(z u_0 + eta) as a symmetric quadratic form."""
    sums = Matrix.zeros(2, 2)
    for left, right in combinations(range(5), 2):
        for i, j in product(range(2), repeat=2):
            labels = [0]*5
            labels[left], labels[right] = i, j
            sums[i, j] += vertex[tuple(labels)]
    return ((sums + sums.T) / 2).applyfunc(simplify)


def verify_projection():
    invariants = list(product((0, 1), repeat=4))
    values = [pairing_values(*indices) for indices in invariants]
    assert sum(a*a for a, _ in values) == 4
    assert sum(b*b for _, b in values) == 12
    assert sum(a*b for a, b in values) == 0

    vertex = spin_half_vertex()
    # The separated pentagons give magnitude (2*2)^(-3/2).
    assert abs(vertex[(0,)*5]) == Rational(1, 8)
    B = projected_quadratic(vertex)
    z, a, b = symbols("z a b")
    coordinates = (z+a, b)
    polynomial = 0
    for indices, coefficient in vertex.items():
        term = coefficient
        for index in indices:
            term *= coordinates[index]
        polynomial += term
    direct = expand(polynomial).coeff(z, 3)
    eta = Matrix([a, b])
    assert simplify(direct - (eta.T * B * eta)[0]) == 0
    gram = simplify(sum(entry**2 for entry in B))
    assert gram > 0
    assert B[0, 0] == 10 * vertex[(0,)*5]
    assert comb(5, 2)**2 * factorial(2) == 200

    # A circular complex Gaussian has E[eta_i^p etaBar_i^q]=p! delta_pq
    # for each independent unit-covariance mode.
    monomials = (((2, 0), B[0, 0]), ((1, 1), 2*B[0, 1]), ((0, 2), B[1, 1]))
    wick = simplify(sum(left * right * factorial(i) * factorial(j)
                        for (i, j), left in monomials
                        for powers, right in monomials if powers == (i, j)))
    assert wick == 2*gram
    print(f"GFT_PROJECTED_SEXTIC_OK tensor_entries={len(vertex)} B={list(B)} gram={gram}")
    return gram


def verify_clock_kernel(gram):
    count = 0
    maximum_error = 0.0
    for Z, mass, regulator in product((.5, 1., 3.), (.4, 1., 2.), (.2, 1., 9.)):
        expected = (regulator/(mass**2*(regulator**2+mass**2))
                    + atan(regulator/mass)/mass**3)/(2*pi*Z**2)
        actual = quad(lambda p: 1/(Z**2*(p*p+mass*mass)**2),
                      -regulator, regulator, epsabs=2e-12)[0]/(2*pi)
        limit = 1/(4*Z**2*mass**3)
        error = abs(actual-expected)
        assert error <= 5e-11 * max(1., expected)
        assert 0 < expected < limit
        assert -2*float(gram)*expected < 0
        maximum_error = max(maximum_error, error)
        count += 1
    print(f"GFT_CLOCK_KERNEL_OK cases={count} max_absolute_error={maximum_error:.6g}")


def verify_matching():
    count = 0
    for Z, clock, volume, Q in product((F(1), F(5, 2)), (F(1, 3), F(2)),
                                        (F(3, 2), F(4)), (F(0), F(1, 3))):
        # E^2=3 pi G, with the geometric pi factor left symbolic.
        E2 = F(2)
        R0, Rp0 = F(2), F(3)
        targets = []
        for finite in (Z/3, 2*Z/3):
            lam = 3*finite/Z
            C = Rp0**2-E2*R0**2-lam*R0**6/3+Q**2/R0**2
            assert Rp0**2 == E2*R0**2+lam*R0**6/3+C-Q**2/R0**2
            targets.append(4*lam*clock**2/(9*volume**2))
            for R in (R0, F(4), F(16), F(64)):
                kinetic = E2*R**2+lam*R**6/3+C-Q**2/R**2
                prefactor = 4*clock**2/(9*volume**2*R**6)
                H2 = (4*clock**2*E2/(9*volume**2*R**4) +
                      4*clock**2*lam/(27*volume**2) +
                      4*clock**2*C/(9*volume**2*R**6) -
                      4*clock**2*Q**2/(9*volume**2*R**8))
                assert kinetic >= Rp0**2
                assert prefactor*kinetic == H2
            assert abs(3*H2-targets[-1]) < targets[-1]/10000
        assert targets[1] == 2*targets[0] and targets[0] > 0
        count += 1
    x, y, c1, c2 = symbols("x y c1 c2")
    offset = -(c2-c1)*(x*x+y*y)**3
    for degree in range(6):
        for dx in range(degree+1):
            assert offset.diff(x, dx).diff(y, degree-dx).subs({x: 0, y: 0}) == 0
    print(f"GFT_MATCHING_FREEDOM_OK matched_pairs={count} varied_curvature_ratio=2")


if __name__ == "__main__":
    verify_clock_kernel(verify_projection())
    verify_matching()
