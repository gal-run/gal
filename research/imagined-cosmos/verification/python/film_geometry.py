"""Machined parts of the tabletop growth comparator. World coordinates are in set units."""

from math import cos, pi, sin
import numpy as np


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


class Mesh:
    def __init__(self):
        self.rows = []

    def triangle(self, points, normals, material, uvs=((0, 0), (0, 0), (0, 0))):
        for point, normal, uv in zip(points, normals, uvs):
            self.rows.append((*point, *normal, material, *uv))

    def quad(self, points, normals, material, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        for indices in ((0, 1, 2), (0, 2, 3)):
            self.triangle(
                [points[i] for i in indices],
                [normals[i] for i in indices],
                material,
                [uvs[i] for i in indices],
            )

    def face(self, points, material):
        n = unit(
            np.cross(
                np.subtract(points[1], points[0]), np.subtract(points[2], points[0])
            )
        )
        self.quad(points, (n, n, n, n), material)

    def box(self, low, high, material):
        x, y, z = low
        X, Y, Z = high
        self.face([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], material)
        self.face([(x, Y, z), (X, Y, z), (X, y, z), (x, y, z)], material)
        self.face([(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], material)
        self.face([(X, Y, z), (x, Y, z), (x, Y, Z), (X, Y, Z)], material)
        self.face([(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], material)
        self.face([(x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z)], material)

    def pipe(self, points, radius, material, sides=12, closed=False):
        pts = np.array(points, dtype=float)
        rings = []
        for i, pt in enumerate(pts):
            prev = pts[(i - 1) % len(pts)] if i or closed else pt
            nxt = pts[(i + 1) % len(pts)] if closed or i + 1 < len(pts) else pt
            tang = unit(nxt - prev)
            if i == 0:
                axis = [0, 0, 1] if abs(tang[2]) < 0.85 else [0, 1, 0]
                across = unit(np.cross(tang, axis))
            else:
                across = unit(across - tang * np.dot(across, tang))
            up = np.cross(tang, across)
            normals = [
                across * cos(2 * pi * j / sides) + up * sin(2 * pi * j / sides)
                for j in range(sides)
            ]
            rings.append((pt + radius * np.array(normals), normals))
        for i in range(len(rings) if closed else len(rings) - 1):
            a, an = rings[i]
            b, bn = rings[(i + 1) % len(rings)]
            for j in range(sides):
                k = (j + 1) % sides
                self.quad(
                    [a[j], a[k], b[k], b[j]], [an[j], an[k], bn[k], bn[j]], material
                )
        if not closed:
            for end, near in ((0, 1), (-1, -2)):
                n = unit(pts[end] - pts[near])
                ring = rings[end][0]
                for j in range(sides):
                    self.triangle(
                        [pts[end], ring[j], ring[(j + 1) % sides]], [n, n, n], material
                    )

    def ring_x(self, x, y, z, radius, wire, material):
        circle = [
            (x, y + radius * cos(a), z + radius * sin(a))
            for a in np.arange(64) * 2 * pi / 64
        ]
        self.pipe(circle, wire, material, sides=12, closed=True)

    def turned(self, x, y, profile, material, sides=28):
        for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
            for i in range(sides):
                a, b = 2 * pi * i / sides, 2 * pi * (i + 1) / sides

                def vrt(theta, z, r):
                    return (x + r * cos(theta), y + r * sin(theta), z)

                normals = [
                    unit(((z1 - z0) * cos(t), (z1 - z0) * sin(t), r0 - r1))
                    for t in (a, b, b, a)
                ]
                self.quad(
                    [vrt(a, z0, r0), vrt(b, z0, r0), vrt(b, z1, r1), vrt(a, z1, r1)],
                    normals,
                    material,
                )

    def vertex_bytes(self):
        return np.asarray(self.rows, dtype="f4").tobytes()


# The two axes use a single affine map in all six stations and in the endpoint close-up.
def world_x(z):
    return -3.5 + (z - 0.35) * 7.0 / 1.65


def world_y(growth):
    return 12.0 * (growth - 0.94)


def path_point(redshift, targets, series):
    value = np.interp(redshift, targets, series)
    return np.array([world_x(redshift), world_y(value), 0.86])


def build_stage(targets, curves):
    m = Mesh()
    # Walnut table, stepped bronze case, dark enamel bed, printed instrument face.
    m.box((-160, -160, -1.1), (160, 160, -0.29), 1)
    for x in (-4.02, 4.02):
        for y in (-2.9, 1.9):
            m.turned(
                x, y, [(-0.29, 0.23), (-0.25, 0.26), (-0.12, 0.22), (-0.08, 0.14)], 4
            )
    m.box((-4.65, -3.47, -0.13), (4.65, 2.45, -0.01), 3)
    m.box((-4.72, -3.53, -0.015), (4.72, 2.51, 0.035), 2)
    m.box((-4.69, -3.50, 0.035), (4.69, 2.48, 0.19), 3)
    m.box((-4.60, -3.41, 0.19), (4.60, 2.39, 0.23), 2)
    m.box((-4.55, -3.36, 0.23), (4.55, 2.34, 0.26), 3)
    m.face(
        [
            (-4.50, -3.32, 0.265),
            (4.50, -3.32, 0.265),
            (4.50, 2.30, 0.265),
            (-4.50, 2.30, 0.265),
        ],
        8,
    )
    # Large capture eye. Both programmed growth paths pass through its centre.
    start = path_point(targets[0], targets, curves[0])
    x, y, h = start
    for xx in (x - 0.065, x + 0.065):
        m.ring_x(xx, y, h, 0.425, 0.033, 2)
    m.ring_x(x, y, h, 0.425, 0.058, 2)
    m.turned(x, y, [(0.265, 0.25), (0.30, 0.25), (0.34, 0.11), (0.43, 0.09)], 2)
    for side in (-1, 1):
        m.pipe([(x, y + side * 0.16, 0.31), (x, y + side * 0.24, 0.50)], 0.035, 2)
    # The two finishes share the same rail radius. Paired collars mark the actual six solves.
    for series, material in zip(curves, (5, 6)):
        nodes = [path_point(z, targets, series) for z in targets]
        m.pipe(nodes, 0.043, material, 16)
        for i, (xx, yy, zz) in enumerate(nodes):
            if i == 0:
                continue
            m.turned(
                xx,
                yy,
                [
                    (0.265, 0.085),
                    (0.31, 0.085),
                    (0.325, 0.032),
                    (0.77, 0.026),
                    (0.80, 0.064),
                    (0.84, 0.056),
                ],
                4,
                16,
            )
            m.pipe([(xx - 0.043, yy, zz), (xx + 0.043, yy, zz)], 0.063, material, 20)
    for xx in (-4.34, 4.34):
        for yy in (-3.14, 2.13):
            m.turned(
                xx,
                yy,
                [
                    (0.263, 0.128),
                    (0.268, 0.135),
                    (0.29, 0.125),
                    (0.303, 0.085),
                    (0.304, 0),
                ],
                2,
            )
            m.box((xx - 0.076, yy - 0.013, 0.304), (xx + 0.076, yy + 0.013, 0.308), 3)
    # Slotted ruler at the right of the assay. A pair of travelling jaws closes here.
    xx = world_x(targets[-1])
    m.box((xx + 0.68, -3.03, 0.318), (xx + 0.80, -1.70, 0.403), 4)
    for j in range(32):
        yy = -3.01 + j * 0.041
        m.box(
            (xx + 0.695, yy, 0.405),
            (xx + 0.70 + (0.078 if j % 5 == 0 else 0.041), yy + 0.007, 0.410),
            2,
        )
    # Fine side ribs, the cast edge and ruled case create reference scale in the macros.
    for k in range(22):
        yy = -3.13 + k * 0.244
        m.box((-4.708, yy, 0.055), (-4.687, yy + 0.017, 0.15), 2)

    # Objects behind the stage give the macro lens a room to fall out of focus in.
    # A folded field book keeps the photo contact print and its hand-ruled margin together.
    def leaf(cx, cy, z, w, h, angle, material):
        axes = np.array([[cos(angle), -sin(angle)], [sin(angle), cos(angle)]])
        corners = [
            axes @ np.array(v) + [cx, cy]
            for v in (
                (-w / 2, -h / 2),
                (w / 2, -h / 2),
                (w / 2, h / 2),
                (-w / 2, h / 2),
            )
        ]
        m.face([(*xy, z) for xy in corners], material)

    for i in range(5):
        leaf(2.9, 4.76, -0.276 + i * 0.012, 5.1, 2.97, -0.14 + 0.006 * i, 9)
    leaf(2.92, 4.73, -0.208, 5.03, 2.90, -0.12, 10)
    leaf(-3.65, 4.10, -0.27, 2.83, 2.02, 0.17, 9)
    leaf(-3.65, 4.13, -0.26, 2.50, 1.74, 0.17, 11)
    # Graphite pencil with ferrule, lacquer barrel, exposed cedar and carbon point.
    a = np.array([-6.4, -1.19, -0.18])
    b = np.array([-5.22, 2.05, -0.18])
    d = unit(b - a)
    for p0, p1, r, mat in (
        (a, a + 0.22 * d, 0.094, 2),
        (a + 0.22 * d, b, 0.085, 3),
        (b, b + 0.19 * d, 0.058, 1),
        (b + 0.19 * d, b + 0.27 * d, 0.021, 4),
    ):
        m.pipe([p0, p1], r, mat, 8)
    # Concentric machined rings and a knurled drum on the spindle behind the capture eye.
    for cx, cy, rad in [(-6.68, 3.28, 0.78), (-6.10, 3.64, 0.56)]:
        m.turned(
            cx,
            cy,
            [
                (-0.285, rad),
                (-0.24, rad),
                (-0.21, rad * 0.94),
                (-0.205, rad * 0.61),
                (-0.24, rad * 0.60),
            ],
            2,
            64,
        )
    for i in range(46):
        theta = 2 * pi * i / 46
        x = -6.68 + 0.785 * cos(theta)
        y = 3.28 + 0.785 * sin(theta)
        m.pipe([(x, y, -0.28), (x, y, -0.235)], 0.013, 4, 6)
    return m


def jaw(index):
    m = Mesh()
    sign = 1 if index == 0 else -1
    # The tip's inner edge touches the corresponding coloured tube at closure.
    m.box((0.34, -0.055, 0.45), (0.85, 0.055, 0.59), 4)
    m.box((0.62, -0.094, 0.39), (0.82, 0.094, 0.66), 2)
    m.turned(0.72, 0, [(0.65, 0.079), (0.67, 0.086), (0.72, 0.070), (0.726, 0)], 4, 24)
    m.face(
        [
            (0.02, 0, 0.86),
            (0.31, -0.046 * sign, 0.61),
            (0.35, -0.046 * sign, 0.61),
            (0.13, 0.018 * sign, 0.86),
        ],
        2,
    )
    m.pipe([(0.035, 0, 0.86), (0.19, 0, 0.79), (0.35, 0, 0.55)], 0.032, 2, 12)
    return m
