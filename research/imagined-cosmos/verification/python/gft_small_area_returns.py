"""Numerical controls for exact latitude flow and the paired-root area bound."""

from itertools import product
import math

import mpmath as mp


def axial_coordinate(m, radial_gap, transverse):
    numerator = radial_gap - transverse**2
    return numerator / (m + mp.sqrt(m**2 + numerator))


def check_exact_flow():
    mp.mp.dps = 88
    num = mp.mpf
    max_radius_error = num(0)
    max_defect_error = num(0)
    max_defect_budget = num(0)
    min_phase_gap = mp.inf
    count = 0
    for index, z, scale, width, ratio in product(
        (1, 29, 2048),
        (num(0), -1 / mp.sqrt(3), 1 / mp.sqrt(3), num(".84")),
        (num(".012"), num(".064")),
        (num(0), num(".000014")),
        (num("-.61"), num(".43"), 1 - num("1e-19"), num("1e-19")),
    ):
        root = 2 * mp.pi * index
        r = root + num(".13") * width
        m = r * mp.sqrt(1 - z**2)
        y, w = scale, ratio * scale
        rb, rd = root + num(".78") * width, root - num(".57") * width
        qb, qd = rb**2 - r**2, rd**2 - r**2
        kth = 2**24
        base_rho = 8 * kth * max(width, 1 / mp.sqrt(kth)) / r
        coupling = (3 * kth + 1) * mp.sqrt(kth) / num("-.83")

        def scale_factor(displacement):
            return mp.cosh(displacement) + z * mp.sinh(displacement)

        def latitude(displacement):
            return (z * mp.cosh(displacement) + mp.sinh(displacement)) / scale_factor(displacement)

        def planar(displacement):
            local_m = m / scale_factor(displacement)
            return local_m, axial_coordinate(local_m, qb, y), axial_coordinate(local_m, qd, w)

        def area(displacement):
            _, x, u = planar(displacement)
            return x*w - y*u

        def defect(displacement):
            local_m, x, u = planar(displacement)
            factor = latitude(displacement)
            return -factor * (x*x*w/(local_m+x) - y*u*u/(local_m+u))

        _, bx, dx = planar(0)
        shell = mp.sqrt(bx**2 + y**2) + mp.sqrt(dx**2 + w**2)
        B = width + shell**2 / r
        budget = shell**2 * abs(area(0)) / r**2 + width * shell * B / r
        assert budget > 0
        for displacement in (num("-.081"), num(".043")):
            moved_m, x, u = planar(displacement)
            normal = r * latitude(displacement)
            err = max(
                abs((moved_m+x)**2+y*y+normal**2-rb**2),
                abs((moved_m+u)**2+w*w+normal**2-rd**2),
            )/r**2
            assert err < num("1e-81")
            max_radius_error = max(max_radius_error, err)

        identity = abs(mp.diff(area,0)-z*area(0)-defect(0))
        assert identity / (1 + abs(area(0))) < num("1e-81")
        max_defect_error = max(max_defect_error, identity)
        for order in (0, 1, 2):
            bound_ratio = abs(mp.diff(defect,0,order))/budget
            assert bound_ratio < 50
            max_defect_budget = max(max_defect_budget, bound_ratio)

        rho = max(base_rho, mp.sqrt(4 * abs(coupling * area(0)) / r))

        def phase(displacement):
            spatial = rho * scale_factor(displacement)
            return -spatial * r * latitude(displacement) + coupling * area(displacement) / spatial

        gap = -mp.diff(phase,0) / (rho*r)
        assert gap > num(".98")
        min_phase_gap = min(min_phase_gap, gap)
        count += 1
    assert count == 192
    print(f"EXACT_SMALL_AREA_FLOW_OK cases={count} min_gap={float(min_phase_gap):.9g}")
    print(f"radius_error={float(max_radius_error):.7g} defect_identity_error={float(max_defect_error):.7g} "
          f"max_defect_budget_ratio={float(max_defect_budget):.9g}")


def check_annular_sublevel():
    count = 0
    samples = 3600
    worst_fraction = 0.0
    worst_identity = 0.0
    for index, ratio, relative_detuning, bound_size in product(
        (1, 512),
        (.57, 1, 7, 64),
        (0, .005, .019),
        (.005, .025, .12),
    ):
        r = 2 * math.pi * index
        shell = .051
        m = ratio * shell
        width = relative_detuning * shell**2 / r
        mb = math.sqrt(m*m + 1.2 * r * width)
        md = math.sqrt(m*m - .7 * r * width)
        first = 2 * math.asin(.81 * shell / (2*m))
        first_chord = mb*math.cos(first)-m, mb*math.sin(first)
        limit = min(math.pi, 2 * math.asin(min(1.0, 1.08 * shell / (2*m))))
        area_cap = bound_size * shell**3 / m
        accepted = 0
        for i in range(samples):
            second = -limit + (2*i+1)*limit/samples
            second_chord = md*math.cos(second)-m, md*math.sin(second)
            area = first_chord[0]*second_chord[1] - first_chord[1]*second_chord[0]
            accepted += abs(area) <= area_cap
            ref1 = m*math.cos(first)-m, m*math.sin(first)
            ref2 = m*math.cos(second)-m, m*math.sin(second)
            reference = ref1[0]*ref2[1] - ref1[1]*ref2[0]
            sine_form = 4*m*m*math.sin(first/2)*math.sin(second/2)*math.sin((second-first)/2)
            identity = abs(reference - sine_form)/shell**2
            assert identity < 3e-12
            worst_identity = max(worst_identity, identity)
        upper_fraction = min(1, bound_size+relative_detuning)
        observed_fraction = accepted/samples
        assert observed_fraction <= 14 * upper_fraction + 4/samples
        worst_fraction = max(worst_fraction, observed_fraction/upper_fraction)
        count += 1
    assert count == 72
    print(f"ANNULAR_SMALL_AREA_OK cases={count} samples_per_case={samples} "
          f"max_area_fraction_ratio={worst_fraction:.9g} sine_identity_error={worst_identity:.7g}")


if __name__ == "__main__":
    check_exact_flow()
    check_annular_sublevel()
