"""Numerical controls for latitude transport through paired SU(2) sinc returns."""

from itertools import product

import mpmath as mp


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def length(vector):
    return mp.sqrt(dot(vector, vector))


def group(vector):
    x, y, z = vector
    half_radius = length(vector) / 2
    cosine = mp.cos(half_radius)
    factor = mp.j * mp.sinc(half_radius) / 2
    return mp.matrix([
        [cosine + factor * z, factor * (x - mp.j * y)],
        [factor * (x + mp.j * y), cosine - factor * z],
    ])


def diagonal(rotation, axis):
    vector = mp.matrix([
        mp.im(rotation[0, 1]), mp.re(rotation[0, 1]), mp.im(rotation[0, 0]),
    ])
    return mp.re(rotation[0, 0]) + mp.j * dot(axis, vector)


def coherent_log(v, b, d, axis, a, k):
    inverse = group(-v - b)
    return 2 * a * mp.log(diagonal(inverse * group(v), axis)) + \
        2 * k * mp.log(diagonal(inverse * group(v + d), axis))


def planar_area(b, d):
    return b[0] * d[1] - b[1] * d[0]


def fixture(root, z, scale, width):
    radius = root + mp.mpf(".21") * width
    m = radius * mp.sqrt(1 - z * z)
    normal = radius * z
    v = mp.matrix([m, 0, normal])

    def translated(y, offset):
        shifted_radius = root + offset * width
        transverse = mp.sqrt(shifted_radius**2 - normal**2 - y**2)
        return mp.matrix([transverse - m, y, 0])

    b = translated(scale, mp.mpf(".72"))
    d = translated(-mp.mpf(".67") * scale, -mp.mpf(".88"))
    return v, b, d


def transport(v, b, d, rho, displacement):
    radius = length(v)
    z = v[2] / radius + displacement
    m = radius * mp.sqrt(1 - z * z)
    ratio = v[0] / m
    return (
        mp.matrix([m, 0, radius * z]),
        mp.matrix([ratio * b[0], b[1], 0]),
        mp.matrix([ratio * d[0], d[1], 0]),
        ratio * rho,
    )


def run_controls():
    mp.mp.dps = 78
    values = mp.mpf
    threshold = values("1e-62")
    axis = mp.matrix([values(".23"), values("-.71"), values(".48")])
    axis /= length(axis)
    worst_identity = values(0)
    worst_chirp = values(0)
    largest_coherent = values(0)
    largest_longitudinal = values(0)
    smallest_gap = mp.inf
    count = 0
    for j, z, scale, width, k in product(
        (1, 32, 4096),
        (values(0), -1 / mp.sqrt(3), 1 / mp.sqrt(3), values(".86")),
        (values(".013"), values(".061")),
        (values(0), values(".00021")),
        (2**14, 2**22),
    ):
        root = 2 * mp.pi * j
        v, b, d = fixture(root, z, scale, width)
        radius = length(v)
        shell = length(b) + length(d)
        rho = values("31.2") + 3 * k * width / radius
        coherent_scale = width + shell**4 / radius**3
        shifted = transport(v, b, d, rho, values("-.094"))
        moved_v, moved_b, moved_d, moved_rho = shifted
        factor = moved_rho / rho
        for before, after, axial in (
            (v + b, moved_v + moved_b, b[0]),
            (v + d, moved_v + moved_d, d[0]),
            (3 * v + b + d, 3 * moved_v + moved_b + moved_d, b[0] + d[0]),
        ):
            delta = dot(after, after) - dot(before, before)
            identity = abs(delta - (factor**2 - 1) * axial**2) / radius**2
            assert identity < threshold
            worst_identity = max(worst_identity, identity)
        area_ratio = planar_area(b, d) / rho
        chirp = abs(planar_area(moved_b, moved_d) / moved_rho - area_ratio) / (1 + abs(area_ratio))
        assert chirp < threshold
        worst_chirp = max(worst_chirp, chirp)
        largest_longitudinal = max(largest_longitudinal,
                                   max(abs(b[0]), abs(d[0])) / (width + shell**2 / radius))

        def phase(s):
            p, _, _, spatial = transport(v, b, d, rho, s)
            return -spatial * p[2]

        normalized = -mp.diff(phase, 0) / (rho * radius)
        assert abs(normalized - 1 / (1 - z*z)) < threshold
        smallest_gap = min(smallest_gap, normalized)

        def coherent(s):
            p, q, r, _ = transport(v, b, d, rho, s)
            return coherent_log(p, q, r, axis, 2*k, k)

        for order in (1, 2):
            readback = abs(mp.diff(coherent, 0, order)) / (k * coherent_scale)
            largest_coherent = max(largest_coherent, readback)
            assert readback < 30
        count += 1
    assert count == 96
    assert largest_longitudinal < 4
    print(f"LATITUDE_RETURNS_OK cases={count} gap_floor={float(smallest_gap):.10g}")
    print(f"detuning_identity_error={float(worst_identity):.7g} chirp_error={float(worst_chirp):.7g}")
    print(f"coherent_derivative_bound={float(largest_coherent):.9g} "
          f"longitudinal_bound={float(largest_longitudinal):.9g}")


if __name__ == "__main__":
    run_controls()
