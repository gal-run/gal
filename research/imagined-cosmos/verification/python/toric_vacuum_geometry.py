"""Four-dimensional star fan -> triple intersections on its anticanonical hypersurface.

Input rays and pulling heights follow the paper's deposited order, including the origin.
Use toric divisor linear equivalence to reduce repeated indices. No vacuum energies or
volumes enter the construction. The Calabi–Yau intersection numbers must be integral.
"""
from collections import defaultdict
from itertools import combinations, combinations_with_replacement, permutations

import numpy as np
from scipy.spatial import ConvexHull


def hypersurface_triples(points, heights):
    n = len(heights)
    rays = np.asarray(points[:n], dtype=float)
    lifts = np.asarray(heights, dtype=float)
    hull = ConvexHull(np.column_stack((rays, (lifts-lifts.min())/np.ptp(lifts))))
    simplices = hull.simplices[hull.equations[:, -2] < -1e-9]
    if not (all(0 in simplex for simplex in simplices) and set(simplices.flat) == set(range(n))):
        raise ValueError("Triangulation must use every ray and be star at the origin.")
    quartics = {}
    neighbors = defaultdict(set)
    for simplex in simplices:
        four = tuple(sorted(int(i) for i in simplex if i))
        determinant = round(abs(np.linalg.det(rays[list(four)])))
        if not determinant:
            raise ValueError("Degenerate fan cone.")
        quartics[four] = 1/determinant
        for width in (1, 2, 3):
            for face in combinations(four, width):
                neighbors[face].update(set(four)-set(face))

    for width in (3, 2, 1):
        for face, adjacent in neighbors.items():
            if len(face) != width:
                continue
            face_matrix = rays[list(face)].T
            for triple in combinations_with_replacement(face, 3):
                if len(set(triple)) != width:
                    continue
                rhs = np.zeros(4)
                for other in adjacent:
                    four = tuple(sorted((*triple, other)))
                    rhs -= rays[other]*quartics.get(four, 0)
                coeff, *_ = np.linalg.lstsq(face_matrix, rhs, rcond=None)
                if np.max(np.abs(face_matrix @ coeff-rhs)) > 2e-7:
                    raise ValueError("Inconsistent ambient divisor relations.")
                for ray, value in zip(face, coeff):
                    key = tuple(sorted((*triple, ray)))
                    if abs(quartics.get(key, value)-value) > 2e-7:
                        raise ValueError("Quartic mismatch in two reductions.")
                    quartics[key] = value
    result = defaultdict(float)
    for four, value in quartics.items():
        for removed in set(four):
            three = list(four)
            three.remove(removed)
            result[tuple(three)] += value
    rounded = {key: round(v) for key, v in result.items() if abs(v) > 1e-7}
    if any(abs(v-rounded.get(k, 0)) > 2e-6 for k,v in result.items()):
        raise ValueError("Nonintegral hypersurface triple.")
    return rounded, len(simplices)


class Geometry:
    """Classical intersections and the queries required by the deposited EFT routines."""
    def __init__(self, row, phase):
        self._h = int(row['h11'])
        self._h21 = int(row['h21'])
        heights = row['heights '+phase]
        rays = np.asarray(row['points'])[:len(heights)]
        basis = np.asarray(row['divisor basis'], dtype=int)
        other = np.array(sorted(set(range(1,len(rays)))-set(basis)))
        if len(other) != 4 or abs(round(np.linalg.det(rays[other]))) != 1:
            raise ValueError("Unimodular complement required for this dataset.")
        charges = np.zeros((self._h,len(rays)-1))
        charges[:,basis-1] = np.eye(self._h)
        charges[:,other-1] = np.rint(-rays[basis] @ np.linalg.inv(rays[other]))
        if np.any(charges @ rays[1:]):
            raise ValueError("GLSM charges fail lattice relations.")
        self.charges = charges
        self.triples, self.simplices = hypersurface_triples(rays, heights)
        index = {int(ray): i for i,ray in enumerate(basis)}
        data = []
        self.chern = np.zeros(len(rays))
        for triple, value in self.triples.items():
            for ray in set(triple):
                rest = list(triple)
                rest.remove(ray)
                if rest[0] != rest[1]:
                    self.chern[ray] += value
            if all(ray in index for ray in triple):
                for perm in sorted(set(permutations(triple))):
                    data.append((*[index[ray] for ray in perm],value))
        coords = np.array(data)
        self._ij = coords[:,0]*self._h + coords[:,1]
        self._k = coords[:,2]
        self._v = coords[:,3]

    def polytope(self):
        return self

    def h11(self):
        return self._h

    def h21(self):
        return self._h21

    def glsm_charge_matrix(self, include_origin=False):
        if include_origin:
            raise ValueError("Origin divisor is omitted.")
        return self.charges

    def intersection_numbers(self):
        return self.triples

    def second_chern_class(self):
        return self.chern

    def compute_AA(self, t):
        return np.bincount(self._ij, self._v*np.asarray(t)[self._k],
                           minlength=self._h**2).reshape(self._h,self._h)

    def compute_cy_volume(self, t):
        return t @ self.compute_AA(t) @ t / 6

    def compute_divisor_volumes(self, t):
        return self.charges.T @ (self.compute_AA(t) @ t / 2)
