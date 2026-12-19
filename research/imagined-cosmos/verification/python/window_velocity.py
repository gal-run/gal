"""Fit a common particle and halo velocity field with a wavelength and boundary switch."""
import numpy as np
from scipy.fft import irfftn, next_fast_len, rfftn
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse.linalg import LinearOperator

from joint_halo_fit import JointFit, mean_square, transfer
from joint_halo_operator import Fourier, Sample, mode_multiplier, restricted
from staggered_operator import Modes
from staggered_spline import DEGREE, gather_at, scatter_at


RIDGE = 2e-4
CUTOFF = {"narrow": .182, "wide": .24}
BOUNDARY = ("periodic", "affine")
AXES = (1, 2, 0)


def affine_basis(centroids, box):
    x, y, z = (np.asarray(centroids)/box - .5).T
    columns = np.zeros((len(x), 3, 6))
    columns[:, 0, 0] = x
    columns[:, 1, 1] = y
    columns[:, 2, 2] = z
    scale = 1 / np.sqrt(2.)
    columns[:, 0, 3] = y*scale
    columns[:, 1, 3] = x*scale
    columns[:, 0, 4] = z*scale
    columns[:, 2, 4] = x*scale
    columns[:, 1, 5] = z*scale
    columns[:, 2, 5] = y*scale
    return columns


class RealTransform(Fourier):
    """The same spline-deconvolved Fourier operator with real FFTs."""

    def __init__(self, modes):
        self.modes = modes
        minimum = max(16, int(np.ceil(modes.L*modes.k.max()/1.39)))
        self.n = next_fast_len(minimum, real=True)
        n = self.n
        index = modes.index
        assert n > 2*np.abs(index).max()
        assert np.all(index[:, 0] >= 0)
        self.pos = tuple((index % n).T)
        self.plane = index[:, 0] == 0
        self.neg_plane = tuple((-index[self.plane] % n).T)
        envelope = np.prod(np.sinc(index/n)**(DEGREE+1), axis=1)
        self.direction = modes.unit / envelope[:, None]

    def field(self, coefficients):
        n = self.n
        a, b = coefficients[3:].reshape(2, -1)
        amp = .5*(a - 1j*b)
        grid = np.empty((n, n, n, 3))
        freq = np.zeros((n//2 + 1, n, n), complex)
        for j in range(3):
            vals = amp*self.direction[:, j]
            freq[self.pos] = vals
            freq[self.neg_plane] = vals[self.plane].conj()
            grid[..., j] = irfftn(freq, s=(n,)*3, axes=AXES)*n**3
        return grid

    def transpose(self, grid):
        value = np.zeros(len(self.modes.k), complex)
        for j in range(3):
            fft = rfftn(grid[..., j], axes=AXES)
            value += fft[self.pos]*self.direction[:, j]
        return np.r_[np.zeros(3), value.real, -value.imag]


class Aperture(Sample):
    def take(self, mask):
        if np.all(mask):
            return self
        result = self.__class__.__new__(self.__class__)
        result.base = self.base
        result.centroid = self.centroid[mask]
        result.cells = self.cells[mask]
        result.count = len(result.centroid)
        lengths = np.diff(self.pointer)
        entries = np.repeat(mask, lengths)
        result.pointer = np.r_[0, np.cumsum(lengths[mask])]
        result.index = self.index[entries]
        result.weights = self.weights[entries]
        return result

    def project(self, grid):
        return gather_at(grid.reshape(-1, 3), self.weights, self.index, self.pointer)

    def push(self, values):
        return scatter_at(np.ascontiguousarray(values), self.weights,
                          self.index, self.pointer, self.base.n)


class VelocityBasis:
    """Reuse stencils across the same cutoff in every data and boundary case."""

    def __init__(self, box, p, h, cutoff):
        self.box = box
        self.modes = Modes(box, 0., cutoff)
        self.transform = RealTransform(self.modes)
        selected = (self.modes.k >= .03) & (self.modes.k <= .10)
        index = np.flatnonzero(selected)
        self.response_columns = np.r_[0:3, 3 + index, 3 + len(selected) + index]
        self.band = RealTransform(restricted(self.modes, selected))
        self.particle = Aperture(p, self.transform)
        self.halo = Aperture(h, self.transform)
        self.halo_response = Aperture(h, self.band)
        self.response_polynomial = mode_multiplier(self.band.modes)

    def views(self, p, h, held):
        return (self.particle.take(p), self.halo.take(h), self.halo_response.take(h),
                self.halo.take(held), self.halo_response.take(held))


class WindowFit(JointFit):
    """Keep the preceding solve, profile, and numerical admission rules."""

    def __init__(self, basis, views, boundary, project, maxiter=560, max_outer=24, leverage_ratio=8., mix_steps=False):
        self.L = basis.box
        self.modes = basis.modes
        self.project = project
        self.n = basis.modes.coefficients
        self.affine = boundary == "affine"
        self.latent = self.n + 6*int(self.affine)
        self.ridge = RIDGE
        self.maxiter = maxiter
        self.max_outer = max_outer
        self.particle, self.halo, self.halo_response, self.held, self.held_response = views
        self.transform = basis.transform
        self.response_columns = basis.response_columns
        self.polynomial = basis.response_polynomial
        self.scale = np.ones(self.latent)
        self.stop_on_failure = True
        if mix_steps:
            self.mix = self.mixed_step
            self.recent_steps = []
        self.scale[:3] = 1 / np.sqrt(2.)
        wt = self.halo_weight(np.ones(self.halo.count, bool))
        heavy = np.flatnonzero(wt >= leverage_ratio*np.median(wt))
        self.heavy = heavy[np.argsort(wt[heavy],kind="stable")[-32:]]
        self.heavy_basis = self.modes.matrix(self.halo.centroid[self.heavy]) if len(self.heavy) else None
        self.features_p = affine_basis(self.particle.centroid, self.L) if self.affine else None
        self.features_h = affine_basis(self.halo.centroid, self.L) if self.affine else None
        self.features_held = affine_basis(self.held.centroid, self.L) if self.affine else None
        if self.affine:
            pnorm = np.sum(self.features_p**2, axis=(0, 1)) / self.particle.count
            hnorm = np.einsum("s,sic,sic->c", wt, self.features_h, self.features_h)
            self.scale[self.n:] = 1 / np.sqrt(pnorm + hnorm + RIDGE)

    def factor(self, beta):
        return beta @ self.polynomial

    def obs(self, field, factor):
        periodic = field[:self.n]
        common = self.transform.field(periodic)
        p = self.particle.project(common) + periodic[:3]
        h = self.halo.project(common) + periodic[:3]
        if np.any(factor):
            h += self.halo_response.forward(periodic[self.response_columns]*factor)
        if self.affine:
            p += self.features_p @ field[self.n:]
            h += self.features_h @ field[self.n:]
        return p, h

    def adj(self, p, h, factor):
        grid = self.particle.push(p)
        grid += self.halo.push(h)
        result = self.transform.transpose(grid)
        result[:3] = p.sum(axis=0) + h.sum(axis=0)
        if np.any(factor):
            result[self.response_columns] += factor*self.halo_response.transpose(h)
        if self.affine:
            tide = np.einsum("sij,si->j", self.features_p, p)
            tide += np.einsum("sij,si->j", self.features_h, h)
            return np.r_[result, tide]
        return result

    def jacobian(self, field):
        band = field[self.response_columns]
        return np.stack([self.halo_response.forward(band*r) for r in self.polynomial], axis=-1)

    def mixed_step(self, previous_beta, chosen, yp, yh, wp, wh):
        f, beta, _, cost, step = chosen
        self.recent_steps.append((f, beta, beta-previous_beta))
        del self.recent_steps[:-4]
        if len(self.recent_steps)<2:
            return chosen, False
        residuals=np.stack([x[-1] for x in self.recent_steps])
        gram=residuals@residuals.T
        if not np.any(gram):
            return chosen, False
        gram[np.diag_indices_from(gram)] += 1e-9*float(np.max(gram))
        alpha=np.linalg.solve(gram,np.ones(len(gram)))
        alpha/=alpha.sum()
        if np.sum(np.abs(alpha))>10:
            return chosen, False
        trial_beta=sum(a*x[1] for a,x in zip(alpha,self.recent_steps))
        signed=transfer(trial_beta,self.project)[0]
        if signed is None:
            return chosen, False
        trial_field=sum(a*x[0] for a,x in zip(alpha,self.recent_steps))
        p,h=self.obs(trial_field,self.factor(trial_beta))
        loss=mean_square(yp-p,wp)+mean_square(yh-h,wh)+self.ridge*(trial_field@trial_field)
        if loss>=cost:
            return chosen, False
        return (trial_field,trial_beta,signed,loss,step), True

    def leverage_preconditioner(self, factor, weight, tangent, scale):
        # Invert I + U.T U by Woodbury. The large-weight rows are an approximation
        # to the normal matrix. The actual loss and normal product remain unchanged.
        product = self.heavy_basis.copy()
        product[:,self.response_columns] *= 1+factor
        if self.affine:
            product = np.column_stack((product,self.features_h[self.heavy].reshape(-1,6)))
        if tangent is not None:
            product = np.column_stack((product,tangent[self.heavy].reshape(-1,3)))
        product *= np.repeat(np.sqrt(weight[self.heavy]),3)[:,None]*scale
        gram = product @ product.T
        gram[np.diag_indices_from(gram)] += 1
        decomposition = cho_factor(gram,check_finite=False)
        def apply(v):
            return v-product.T @ cho_solve(decomposition,product@v,check_finite=False)
        return LinearOperator((len(scale),len(scale)),matvec=apply,dtype=float)

    def solve(self, factor, wp, wh, yp, yh, anchor=None, J=None, guess=None):
        rotation = None
        if J is not None:
            # This changes coordinates in the three-dimensional tangent solve only.
            raw = np.einsum("s,sij,sik->jk", wh, J, J)
            ev, vec = np.linalg.eigh(raw)
            rotation = (vec / np.sqrt(np.maximum(ev, max(ev[-1]*1e-11, 1e-12)))) @ vec.T
            J = J @ rotation
        precondition = None
        if self.heavy_basis is not None:
            def precondition(scale):
                return self.leverage_preconditioner(factor,wh,J,scale)
        result, receipt = super().solve(factor, wp, wh, yp, yh, anchor=anchor, J=J,
                                        guess=guess, precondition=precondition)
        if rotation is not None:
            result[self.latent:] = rotation @ result[self.latent:]
        receipt["low_rank_halo_rows"] = len(self.heavy)
        return result, receipt

    def heldout(self, field, beta):
        periodic = field[:self.n]
        value = self.held.forward(periodic)
        value += self.held_response.forward(periodic[self.response_columns]*self.factor(beta))
        if self.affine:
            value += self.features_held @ field[self.n:]
        return value
