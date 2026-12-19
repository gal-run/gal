#!/usr/bin/env python3
"""Profile finite stabilization and CPL with the public joint acoustic-scale covariance."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import solve_triangular
from scipy.optimize import least_squares

from gft_bao_density_profile import MASS
from gft_stabilized_supernova import CompressedSupernova, SAMPLES

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from exact_rvm_reference import (C_KMS, OMEGA_GAMMA_H2, OMEGA_NU_REL_MASSIVE_H2,
                                 OMEGA_NU_REL_ML_H2, Params, early_sector, nu_ratio,
                                 omega_sum_today, z_drag_fit, z_star_fit)


class Expansion:
    def __init__(self, order):
        self.nodes, self.weights = leggauss(order)

    def base_density(self, a, matter):
        radiation = OMEGA_GAMMA_H2 + OMEGA_NU_REL_ML_H2 + OMEGA_NU_REL_MASSIVE_H2 * nu_ratio(a)
        return matter / a**3 + radiation / a**4

    def dark_density(self, a, parameters, model):
        if model == 'cpl':
            dark, w0, wa = parameters[2:]
            return dark * np.exp(-3*(1+w0+wa)*np.log(a) - 3*wa*(1-a))
        dark, slope = parameters[2:]
        return dark + slope*(1-a**3)

    def rate(self, a, parameters, model):
        return self.base_density(a, parameters[1]) + self.dark_density(a, parameters, model)

    def distance(self, redshift, parameters, model):
        z = np.atleast_1d(redshift)
        breakpoint = np.minimum(z, 2.5)
        low_z = breakpoint[:, None] * (self.nodes+1)/2
        low = breakpoint/2 * ((self.rate(1/(1+low_z), parameters, model)**-0.5) @ self.weights)
        log_min = np.log1p(breakpoint)
        length = np.log1p(z)-log_min
        high_u = log_min[:, None] + length[:, None]*(self.nodes+1)/2
        high_a = np.exp(-high_u)
        high = length/2 * (((self.rate(high_a, parameters, model)**-0.5)/high_a) @ self.weights)
        return C_KMS/100 * (low+high)

    def early(self, parameters, model, star_shift=0):
        baryons, matter = parameters[:2]
        star = z_star_fit(baryons, matter)+star_shift
        drag = z_drag_fit(baryons, matter-baryons)
        at = 1/(1+np.array([star, drag]))
        a = at[:, None]*(self.nodes+1)/2
        sound_speed = C_KMS/np.sqrt(3*(1+0.75*baryons*a/OMEGA_GAMMA_H2))
        sound = at/2 * ((sound_speed/(100*np.sqrt(a**4*self.rate(a, parameters, model)))) @ self.weights)
        theta = sound[0]/self.distance(star, parameters, model)[0]
        return theta, sound[1], star


class AcousticProfile:
    def __init__(self, bao, acoustic, sn, order, star_shift=0):
        self.cosmos = Expansion(order)
        self.z = np.asarray(bao['z'])
        self.bao_values = np.asarray(bao['value'])
        self.kinds = np.asarray(bao['kind'])
        self.root_bao = np.linalg.cholesky(bao['cov'])
        self.root_cmb = np.linalg.cholesky(acoustic['cov'])
        self.cmb_values = np.asarray(acoustic['mean'])
        self.sn = None if sn is None else CompressedSupernova(sn, MASS, order)
        self.sn_z = None if sn is None else np.asarray(sn['knotsZ'])
        self.star_shift = star_shift

    def residual(self, parameters, model):
        theta, drag, _ = self.cosmos.early(parameters, model, self.star_shift)
        transverse = self.cosmos.distance(self.z, parameters, model)
        radial = C_KMS/(100*np.sqrt(self.cosmos.rate(1/(1+self.z), parameters, model)))
        isotropic = (self.z*radial*transverse**2)**(1/3)
        bao = np.select((self.kinds == 'DH_over_rs', self.kinds == 'DM_over_rs'), (radial, transverse), isotropic)/drag
        cmb = np.r_[theta, parameters[:2]]
        values = [solve_triangular(self.root_bao, bao-self.bao_values, lower=True),
                  solve_triangular(self.root_cmb, cmb-self.cmb_values, lower=True)]
        if self.sn is not None:
            modulus = 5*np.log10(self.cosmos.distance(self.sn_z, parameters, model))
            values.append(self.sn.whitening @ modulus - self.sn.observed)
        return values

    def fit(self, mode):
        lower, upper = [0.01, 0.08, 0], [0.04, 0.24, 1]
        start, scale = [0.0222, 0.142, 0.31], [0.00015, 0.0012, 0.03]
        model = 'octic'
        if mode == 'octic':
            lower, upper = lower+[0], upper+[1]
            start, scale = start+[0.05], scale+[0.03]
        if mode == 'cpl':
            model = 'cpl'
            lower, upper = lower+[-2.5, -5], upper+[0, 3]
            start, scale = start+[-0.85, -0.4], scale+[0.1, 0.3]

        def convert(x):
            return np.r_[x, 0.] if mode == 'constant' else x

        def objective(x):
            return np.concatenate(self.residual(convert(x), model))

        result = least_squares(objective, start, bounds=(lower, upper), x_scale=scale, jac='3-point',
                               ftol=1e-12, xtol=1e-12, gtol=1e-8, max_nfev=150)
        assert result.success, (mode, result.message)
        p = convert(result.x)
        theta, drag, z_star = self.cosmos.early(p, model, self.star_shift)
        fraction_early = self.cosmos.dark_density(1/(1+z_star), p, model)/self.cosmos.rate(1/(1+z_star), p, model)
        assert float(fraction_early) < 1e-4
        parts = {name: float(value @ value) for name, value in zip(('BAO', 'CMB', 'SN'), self.residual(p, model))}
        if self.sn is not None:
            parts['SN'] += self.sn.constant
        report = {'chi2': sum(parts.values()), 'chi2_parts': parts, 'H0': float(100*np.sqrt(self.cosmos.rate(1, p, model))),
                  'omega_b': p[0], 'omega_bc': p[1], 'theta_star': theta, 'drag_horizon': drag,
                  'physical_dark_density_today': p[2], 'early_dark_fraction_at_last_scattering': float(fraction_early)}
        if mode == 'cpl':
            report.update({'w0': p[3], 'wa': p[4]})
        else:
            fraction = p[3] / sum(p[2:])
            shift = fraction/(1-fraction)
            report.update({'octic_fraction_today': float(fraction), 'w0': float(-1+shift),
                           'local_cpl_slope': float(-3*shift*(1+shift))})
        return report

    def all(self):
        fits = {model: self.fit(model) for model in ('constant', 'octic', 'cpl')}
        assert fits['octic']['chi2'] <= fits['constant']['chi2'] + 1e-7
        assert fits['cpl']['chi2'] <= fits['constant']['chi2'] + 1e-7
        return {**fits, 'octic_gain': fits['constant']['chi2']-fits['octic']['chi2'],
                'cpl_gain': fits['constant']['chi2']-fits['cpl']['chi2']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    options = parser.parse_args()
    bao = json.loads((options.data/'bao.json').read_text())
    acoustic = json.loads((options.data/'cmb-prior.json').read_text())
    expansion = Expansion(48)
    reference = Params()
    p = [reference.omega_b, reference.omega_b+reference.omega_c,
         reference.h**2-omega_sum_today(reference), 0.0]
    modern_theta, modern_drag, _ = expansion.early(p, 'octic')
    control = early_sector(reference)
    assert abs(modern_theta/control['theta_star']-1) < 2e-10
    assert abs(modern_drag/control['r_drag']-1) < 2e-12
    results = {}
    for name in ('bao-only', *SAMPLES):
        sn = None if name == 'bao-only' else json.loads((options.data/f'sn-{name}.json').read_text())
        main_fits = AcousticProfile(bao, acoustic, sn, 48).all()
        refined = AcousticProfile(bao, acoustic, sn, 72).all()
        error = max(abs(main_fits[key]-refined[key]) for key in ('octic_gain', 'cpl_gain'))
        assert error < 5e-6
        variations = [AcousticProfile(bao, acoustic, sn, 48, offset).all() for offset in (-0.1, 0.1)]
        results[name] = {**main_fits, 'quadrature_gain_error': error,
                         'recombination_redshift_shift_variations': [
                             {'z_star_shift': shift, 'octic_gain': fits['octic_gain'], 'cpl_gain': fits['cpl_gain']}
                             for shift, fits in zip((-0.1, 0.1), variations)]}
    output = {'fits': results, 'lcdm_implementation_check': {'theta_ratio': modern_theta/control['theta_star'],
                                                            'drag_ratio': modern_drag/control['r_drag']}}
    options.output.write_text(json.dumps(output, indent=2, sort_keys=True)+'\n')
    print(json.dumps({name: {'octic': fit['octic_gain'], 'cpl': fit['cpl_gain'],
                            'w0': fit['octic']['w0'], 'slope':fit['octic']['local_cpl_slope']}
                      for name, fit in results.items()}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
