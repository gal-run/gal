#!/usr/bin/env python3
"""Profile a positive octic stabilization against the public DESI DR2 BAO covariance."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import brentq, least_squares

from gft_bao_density_profile import C, MASS, R_DRAG, DistanceProfile


PROFILE_LEVEL = 2.705543454095404


class StabilizedProfile(DistanceProfile):
    def __init__(self, data, omega_m, rd, order):
        super().__init__(data, omega_m, rd, order)
        self.density_scale = (100 * rd / C)**2
        sample_z = self.nodes[:-1, None] + np.diff(self.nodes)[:, None] * self.right_fraction
        self.density_basis_nodes = self.basis(self.nodes)
        self.density_basis_samples = self.basis(sample_z)

    def basis(self, redshift):
        return self.density_scale * np.stack((np.ones_like(redshift),
                                              1 - (1 + redshift)**-3), axis=-1)

    def predict(self, parameters):
        radial_rate = self.matter_nodes + self.density_basis_nodes @ parameters
        radial = radial_rate**-0.5
        radial_derivative = (-0.5 * radial_rate**-1.5)[:, None] * self.density_basis_nodes
        transverse_rate = self.matter_sample + self.density_basis_samples @ parameters
        integration = self.sample_weights * transverse_rate**-0.5
        transverse = np.r_[0, np.cumsum(np.sum(integration, axis=1))]
        increments = np.sum((-0.5 * self.sample_weights * transverse_rate**-1.5)[..., None]
                            * self.density_basis_samples, axis=1)
        transverse_derivative = np.vstack((np.zeros((1, 2)), np.cumsum(increments, axis=0)))
        values = []
        jacobian = []
        for kind, i in zip(self.kinds, self.tracers):
            if kind == 'DH_over_rs':
                values.append(radial[i])
                jacobian.append(radial_derivative[i])
            elif kind == 'DM_over_rs':
                values.append(transverse[i])
                jacobian.append(transverse_derivative[i])
            elif kind == 'DV_over_rs':
                isotropic = (self.nodes[i] * radial[i] * transverse[i]**2)**(1/3)
                values.append(isotropic)
                jacobian.append(isotropic * (radial_derivative[i] / radial[i]
                                              + 2 * transverse_derivative[i] / transverse[i]) / 3)
            else:
                raise ValueError(f'Unsupported distance observable {kind}')
        return np.array(values), np.array(jacobian)

    def fit(self, observed, fixed_fraction=None):
        transform = np.eye(2)
        initial = [0.3, 0.03]
        if fixed_fraction is not None:
            transform = np.array([[1-fixed_fraction], [fixed_fraction]])
            initial = [0.3]

        def residual(parameters):
            return solve_triangular(self.root_cov, self.predict(transform @ parameters)[0] - observed,
                                    lower=True)

        def jacobian(parameters):
            return solve_triangular(self.root_cov, self.predict(transform @ parameters)[1] @ transform,
                                    lower=True)

        result = least_squares(residual, initial, jac=jacobian, bounds=(0, np.inf),
                               ftol=3e-12, xtol=3e-12, gtol=3e-10, max_nfev=120)
        assert result.success, result.message
        return float(result.fun @ result.fun), transform @ result.x

    def observed_summary(self):
        constant, constant_parameters = self.fit(self.values, 0)
        stabilized, parameters = self.fit(self.values)
        fraction = parameters[1] / sum(parameters)
        assert stabilized <= constant + 1e-7
        assert fraction < 1

        def band(r):
            return self.fit(self.values, r)[0] - stabilized - PROFILE_LEVEL

        upper = 1.0
        if band(upper) > 0:
            upper = brentq(band, fraction, upper, xtol=5e-11)
        return {'constant_chi2': constant, 'stabilized_chi2': stabilized,
                'delta_chi2_from_constant': max(0.0, constant-stabilized),
                'stabilizer_fraction_today': float(fraction),
                'fraction_upper_at_delta_chi2_2_706': float(upper),
                'best_effective_one_plus_w_today': float(parameters[1]/parameters[0]),
                'best_present_physical_dark_density': float(parameters[0]),
                'constant_physical_dark_density': float(constant_parameters[0])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bao', type=Path)
    parser.add_argument('output', type=Path)
    arguments = parser.parse_args()
    data = json.loads(arguments.bao.read_text())
    central = StabilizedProfile(data, MASS, R_DRAG, 16)
    assert len(central.values) == 13
    point = np.array([0.28, 0.06])
    step = 1e-5
    finite = np.column_stack([(central.predict(point + h)[0] - central.predict(point - h)[0]) / (2*step)
                              for h in step*np.eye(2)])
    jacobian_error = float(np.max(abs(finite - central.predict(point)[1])))
    assert jacobian_error < 2e-7
    summary = central.observed_summary()
    refined = StabilizedProfile(data, MASS, R_DRAG, 32).observed_summary()
    quadrature_error = max(abs(summary[key] - refined[key]) for key in summary)
    assert quadrature_error < 1e-7
    endpoints = []
    for offset in (-3, 3):
        model = StabilizedProfile(data, MASS + offset*0.0011, R_DRAG + offset*0.26, 16)
        endpoints.append({'joint_endpoint_sigma': offset, **model.observed_summary()})
    truth = central.predict(np.array([summary['constant_physical_dark_density'], 0.0]))[0]
    simulated = truth + np.random.default_rng(20261126).normal(size=(1024, len(truth))) @ central.root_cov.T
    exceedances = 0
    observed_gain = summary['delta_chi2_from_constant']
    for observation in simulated:
        constrained, _ = central.fit(observation, 0)
        extension, _ = central.fit(observation)
        if max(0.0, constrained-extension) + 1e-10 >= observed_gain:
            exceedances += 1
    result = {'central': summary, 'joint_calibration_endpoints': endpoints,
              'gaussian_constant_reference_draws': len(simulated),
              'conditional_constant_tail_fraction': (1+exceedances)/(1+len(simulated)),
              'calibrated_density_dimension': len(truth), 'quadrature_refinement_error': quadrature_error,
              'finite_difference_jacobian_error': jacobian_error,
              'profile_level_above_best_fit': PROFILE_LEVEL}
    arguments.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
