"""Check the reversible-move estimator on explicitly enumerable marked strips with local weights."""
from itertools import product
from math import exp, isclose
import json

def strips(length):
    return [bits for bits in product((0, 1), repeat=length) if any(bits)]

def ratio(size, mass):
    t = exp(-mass)
    left, right = strips(size - 1), strips(size)
    def weight(bits):
        return t ** sum(bits)
    zl, zr = (sum(map(weight, space)) for space in (left, right))
    up = sum(weight(bits[:j] + (b,) + bits[j:]) for bits in left
             for j in range(size) for b in (0, 1)) / zl
    down = sum(weight(bits) for bits in right for j in range(size)
               if any(bits[:j] + bits[j + 1:])) / zr
    expected = ((1 + t) ** size - 1) / ((1 + t) ** (size - 1) - 1)
    assert isclose(up / down, expected, rel_tol=1e-12)
    assert isclose(up / down, zr / zl, rel_tol=1e-12)
    return dict(size=size, mass=mass, weighted_up=up, mean_down=down,
                ratio=up/down, partition_ratio=zr/zl, analytic_ratio=expected)

def run():
    rows = [ratio(size, mass) for size in range(2, 10) for mass in (0., .4, 1.2)]
    return dict(rows=rows, max_fractional_error=max(abs(r["ratio"]/r["analytic_ratio"]-1) for r in rows),
                scope="Rooted binary strip counting measure. The local mark weights are a toy model. Four-dimensional matter and curvature are unmeasured here.")
if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
