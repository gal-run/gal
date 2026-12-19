"""Count the six-point contractions of the two-vertex Barrett–Crane action."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations
import json
from math import comb, factorial, prod
from pathlib import Path

from sympy import Matrix, Poly, Rational, diff, expand, log, series, symbols

# Labels denote the causal type of the tetrahedron, not its outward normal.
VERTICES = {"41": "+----", "32": "-----"}


def two_vertex_contractions():
    """Enumerate two cross-contractions with sector-diagonal propagation."""
    coefficients = Counter()
    for left_name, right_name in combinations_with_replacement(VERTICES, 2):
        count_pair(left_name, right_name, coefficients)
    return coefficients


def count_pair(left_name, right_name, coefficients):
    left, right = VERTICES[left_name], VERTICES[right_name]
    for selected_left in combinations(range(5), 2):
        for selected_right in permutations(range(5), 2):
            lines = "".join(sorted(left[index] for index in selected_left))
            if any(left[i] != right[j] for i, j in zip(selected_left, selected_right)):
                continue
            external_plus = left.count("+") + right.count("+") - 2 * lines.count("+")
            symmetry = Fraction(1, 2) if left_name == right_name else Fraction(1)
            coefficients[left_name, right_name, lines, external_plus] += symmetry


def hessian_control(coefficients):
    a, b, g, h, c_plus, c_minus = symbols("a b g h c_plus c_minus")
    potential = g * a * b**4 + h * b**5
    hessian = Matrix(2, 2, lambda i, j: diff(potential, (a, b)[i], (a, b)[j]))
    covariance = Matrix.diag(c_plus, c_minus)
    trace = expand(((covariance * hessian)**2).trace() / 4)
    coupling = {"41": g, "32": h}
    propagator = {"+": c_plus, "-": c_minus}
    wick = sum(
        Rational(weight.numerator, weight.denominator)
        * coupling[left] * coupling[right] * prod(propagator[label] for label in lines)
        * a**n_plus * b**(6 - n_plus)
        for (left, right, lines, n_plus), weight in coefficients.items()
    )
    assert expand(trace - wick) == 0
    assert hessian.subs(b, 0) == Matrix.zeros(2)
    assert expand(diff(potential, b)).subs(b, 0) == 0
    return str(trace)


def distribute(total, caps):
    if not caps:
        if total == 0:
            yield ()
        return
    tail_capacity = sum(caps[1:])
    for count in range(max(0, total - tail_capacity), min(total, caps[0]) + 1):
        for tail in distribute(total - count, caps[1:]):
            yield (count, *tail)


def graph_counts(vertices):
    """Enumerate labelled-vertex multigraphs and their distinct half-edge pairings."""
    histogram = Counter()

    def visit(degrees, factor, edges, loops):
        if not degrees:
            adjacency = [set() for _ in range(vertices)]
            for left, right in edges:
                adjacency[left].add(right)
                adjacency[right].add(left)
            reached = {0}
            frontier = [0]
            while frontier:
                next_vertices = adjacency[frontier.pop()] - reached
                reached.update(next_vertices)
                frontier.extend(next_vertices)
            pairings, remainder = divmod(factorial(4)**vertices, factor)
            assert remainder == 0
            histogram["all_adjacencies"] += 1
            histogram["all_pairings"] += pairings
            if len(reached) == vertices:
                histogram["connected_adjacencies"] += 1
                histogram["connected_pairings"] += pairings
                if loops == 0:
                    histogram["connected_pairings_without_self_loops"] += pairings
            return

        current = vertices - len(degrees)
        for self_edges in range(degrees[0] // 2 + 1):
            for multiplicities in distribute(degrees[0] - 2 * self_edges, degrees[1:]):
                links = tuple((current, current + j) for j, m in enumerate(multiplicities, 1) if m)
                remaining = tuple(cap - m for cap, m in zip(degrees[1:], multiplicities))
                divisors = 2**self_edges * factorial(self_edges) * prod(map(factorial, multiplicities))
                visit(remaining, factor * divisors, edges + links, loops + self_edges)

    visit((4,) * vertices, 1, (), 0)
    return dict(histogram)


def first_pure_spacelike_term():
    """Independently compare connected Gaussian cumulants and graph counts."""
    moments = [prod(range(1, 4 * n, 2)) for n in range(7)]
    cumulants = [0]
    records = []
    for n in range(1, 7):
        cumulant = moments[n] - sum(comb(n - 1, k - 1) * cumulants[k] * moments[n-k] for k in range(1, n))
        cumulants.append(cumulant)
        counts = graph_counts(n)
        assert counts["all_pairings"] == moments[n]
        assert counts["connected_pairings"] == cumulant
        records.append({"vertices": n, "loop_order": n + 1, **counts})
    t = symbols("t")
    generating = sum(moments[n] * t**n / factorial(n) for n in range(7))
    log_series = Poly(series(log(generating), t, 0, 7).removeO(), t)
    for n in range(1, 7):
        assert log_series.nth(n) * factorial(n) == cumulants[n]
    weight = Fraction(cumulants[6], factorial(6))
    return {"counts": records, "sixth_cumulant": cumulants[6],
            "sextic_action_coefficient_over_minus_g6_variance12": str(weight)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    coefficients = two_vertex_contractions()
    assert coefficients == {
        ("41", "41", "--", 2): 36,
        ("41", "41", "+-", 0): 8,
        ("41", "32", "--", 1): 120,
        ("32", "32", "--", 0): 100,
    }
    result = {
        "source": "Dekhil, Jercher and Pithis, arXiv:2407.02325, equations (16) and (76)",
        "bare_vertex_sector_labels": VERTICES,
        "one_loop_sextic_channels": [
            {"vertex_types": [left, right], "line_types": lines,
             "spacelike_external_legs": n_plus, "projected_weight": str(weight)}
            for (left, right, lines, n_plus), weight in sorted(coefficients.items())
        ],
        "negative_of_one_loop_coefficient_in_one_mode_hessian_control": hessian_control(coefficients),
        "lowest_allowed_pure_spacelike_six_point_order": {"vertex_count": 6, "loops": 7},
        "unit_scalar_mode_gaussian_wick_control": first_pure_spacelike_term(),
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
