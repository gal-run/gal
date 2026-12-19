#!/usr/bin/env python3
"""Compare a finite octic phase with public BAO and three separate SN likelihoods."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import solve_triangular
from scipy.optimize import brentq, least_squares

from gft_bao_density_profile import MASS, R_DRAG, RADIATION
from gft_stabilized_bao import PROFILE_LEVEL, StabilizedProfile


SAMPLES = ('pantheonplus', 'desy5', 'desdovekie', 'union3')


class MagnitudePrediction:
    def __init__(self, redshift, omega_m, order):
        points, weights = leggauss(order)
        abscissa = redshift[:, None] * (points + 1) / 2
        expansion = 1 + abscissa
        self.base = omega_m * expansion**3 + RADIATION * expansion**4
        self.basis = np.stack((np.ones_like(expansion), 1 - expansion**-3), axis=-1)
        # A common prefactor cancels after marginalizing the magnitude offset.
        self.weights = redshift[:, None] * weights / 2

    def prediction(self, parameters):
        rate = self.base + self.basis @ parameters
        distance = np.sum(self.weights * rate**-0.5, axis=1)
        gradient = np.sum((-0.5 * self.weights * rate**-1.5)[..., None] * self.basis, axis=1)
        logarithm_gradient = (5 / np.log(10)) * gradient / distance[:, None]
        return 5 * np.log10(distance), logarithm_gradient


class CompressedSupernova:
    def __init__(self, data, omega_m, order):
        self.distance = MagnitudePrediction(np.asarray(data['knotsZ']), omega_m, order)
        matrix = np.asarray(data['M'])
        rhs = np.asarray(data['b'])
        values, vectors = np.linalg.eigh(matrix)
        significant = values > values.max() * 1e-11
        assert values.min() > -values.max() * 1e-11
        assert np.linalg.norm(vectors[:, ~significant].T @ rhs) < 2e-7
        scale = np.sqrt(values[significant])
        basis = vectors[:, significant].T
        self.whitening = scale[:, None] * basis
        self.observed = (basis @ rhs) / scale
        self.constant = data['c'] - float(self.observed @ self.observed)
        assert np.max(abs(self.whitening @ np.ones(len(rhs)))) < 1e-8
        test_mu = self.distance.prediction(np.array([0.3, 0.08]))[0]
        test_residual = self.whitening @ test_mu - self.observed
        direct = data['c'] - 2 * rhs @ test_mu + test_mu @ matrix @ test_mu
        assert abs(float(test_residual @ test_residual + self.constant) - direct) < 2e-7

    def predict(self, parameters):
        prediction, jacobian = self.distance.prediction(parameters)
        return self.whitening @ prediction, self.whitening @ jacobian


class FullSupernova:
    def __init__(self, name, directory, omega_m, order):
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
        from exact_rvm_reference import load_sn_full

        redshift, heliocentric, magnitude, cov = load_sn_full(name, str(directory))
        self.distance = MagnitudePrediction(redshift, omega_m, order)
        self.inverse = isinstance(cov, tuple)
        self.factor = np.linalg.cholesky(cov[1] if self.inverse else cov)
        common = self.weight(np.ones_like(redshift))
        self.offset = common / np.linalg.norm(common)
        self.observed = self.whiten(magnitude - 5*np.log10(1+heliocentric))
        self.constant = 0.0

    def weight(self, values):
        if self.inverse:
            return self.factor.T @ values
        return solve_triangular(self.factor, values, lower=True)

    def whiten(self, values):
        white = self.weight(values)
        if white.ndim == 1:
            return white - self.offset * (self.offset @ white)
        return white - self.offset[:, None] * (self.offset @ white)

    def predict(self, parameters):
        prediction, jacobian = self.distance.prediction(parameters)
        return self.whiten(prediction), self.whiten(jacobian)


class JointDistances:
    def __init__(self, bao, supernova):
        self.bao = bao
        self.supernova = supernova
        self.observed = np.r_[solve_triangular(bao.root_cov, bao.values, lower=True), supernova.observed]

    def predict(self, parameters):
        bao_value, bao_gradient = self.bao.predict(parameters)
        sn_value, sn_gradient = self.supernova.predict(parameters)
        values = np.r_[solve_triangular(self.bao.root_cov, bao_value, lower=True), sn_value]
        gradient = np.vstack((solve_triangular(self.bao.root_cov, bao_gradient, lower=True), sn_gradient))
        return values, gradient

    def fit(self, observed, fixed_fraction=None, side='positive'):
        transform = np.eye(2)
        if side == 'negative':
            transform = np.array([[1.0, 1.0], [0.0, -1.0]])
        if fixed_fraction is not None:
            transform = np.array([[1-fixed_fraction], [fixed_fraction]])
        initial = [0.3, 0.03] if transform.shape[1] == 2 else [0.3]
        result = least_squares(lambda p: self.predict(transform @ p)[0] - observed,
                               initial, jac=lambda p: self.predict(transform @ p)[1] @ transform,
                               bounds=(0, np.inf), ftol=1e-12, xtol=1e-12, gtol=5e-9, max_nfev=160)
        assert result.success, result.message
        return float(result.fun @ result.fun), transform @ result.x

    def summary(self):
        base, null_parameters = self.fit(self.observed, 0)
        positive, parameters = self.fit(self.observed)
        negative, _ = self.fit(self.observed, side='negative')
        assert max(positive, negative) < base + 2e-7
        fraction = parameters[1] / sum(parameters)
        assert fraction < 1

        def interval(r):
            return self.fit(self.observed, r)[0] - positive - PROFILE_LEVEL

        upper = brentq(interval, fraction, 1.0, xtol=1e-9) if interval(1.0) > 0 else 1.0
        data = {'constant_chi2': base+self.supernova.constant,
                'octic_chi2': positive+self.supernova.constant,
                'octic_gain': max(0.0, base-positive),
                'opposite_sign_gain': max(0.0, base-negative),
                'octic_fraction_today': float(fraction),
                'upper_octic_fraction_at_delta_chi2_2_706': float(upper)}
        return data, null_parameters


def summary(bao, data, directory, sample, draws):
    supernova = CompressedSupernova(data, MASS, 16)
    joint = JointDistances(bao, supernova)
    result, null_parameters = joint.summary()
    measured_gain = result['octic_gain']
    truth, jacobian = joint.predict(null_parameters)
    null_direction = jacobian[:, 0]
    slope = jacobian[:, 1] - null_direction * (
        null_direction @ jacobian[:, 1]) / (null_direction @ null_direction)
    slope /= np.linalg.norm(slope)
    tilt = np.sqrt(measured_gain)
    standard = np.random.default_rng(20261126).normal(size=(draws, len(truth)))
    displacement = standard + tilt * slope
    weight = np.exp(-tilt * (standard @ slope) - tilt**2 / 2)
    tail = np.zeros(draws)
    exceedances = 0
    for index, row in enumerate(truth + displacement):
        base, _ = joint.fit(row, 0)
        alternative, _ = joint.fit(row)
        if base - alternative + 1e-9 >= measured_gain:
            tail[index] = weight[index]
            exceedances += 1
    p = float(np.mean(tail))
    error = float(np.std(tail, ddof=1) / np.sqrt(draws))
    present_w_shift = result['octic_fraction_today'] / (1 - result['octic_fraction_today'])
    result.update({'conditional_constant_tail_fraction': p, 'importance_sampling_standard_error': error,
                   'tilted_null_exceedances': exceedances, 'draws': draws,
                   'equation_of_state_today': -1 + present_w_shift,
                   'local_cpl_slope': -3 * present_w_shift * (1 + present_w_shift),
                   'sn_covariance_rank': len(supernova.observed), 'supernova_entries': data['n_supernovae']})
    if directory is not None:
        full = JointDistances(bao, FullSupernova(sample, directory, MASS, 32))
        checked, _ = full.summary()
        difference = {key: abs(checked[key]-result[key]) for key in checked}
        assert difference['octic_gain'] < 0.05, difference
        assert difference['octic_fraction_today'] < 0.005, difference
        result['full_covariance_check'] = checked
        result['full_covariance_absolute_differences'] = difference
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--raw-supernova', type=Path)
    parser.add_argument('--draws', type=int, default=4096)
    options = parser.parse_args()
    bao = StabilizedProfile(json.loads((options.data/'bao.json').read_text()), MASS, R_DRAG, 16)
    results = {}
    for name in SAMPLES:
        data = json.loads((options.data/f'sn-{name}.json').read_text())
        results[name] = summary(bao, data, options.raw_supernova, name, options.draws)
    options.output.write_text(json.dumps(results, indent=2, sort_keys=True) + '\n')
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
