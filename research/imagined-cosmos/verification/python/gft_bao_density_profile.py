"""Profile nonincreasing dark density with all 13 public DESI DR2 BAO coordinates."""

import argparse
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import solve_triangular
from scipy.optimize import minimize


C = 299792.458
MASS = 0.1430
R_DRAG = 147.09
RADIATION = 4.18e-5
RESIDUAL_UNIT = 0.001
SEED = 20261126


class DistanceProfile:
    def __init__(self, data, omega_m, rd, order):
        z = np.array(data["z"])
        self.nodes = np.unique(np.r_[0, z])
        self.values = np.array(data["value"])
        self.cov = np.array(data["cov"])
        self.root_cov = np.linalg.cholesky(self.cov)
        self.tracers = np.searchsorted(self.nodes, z)
        self.kinds = data["kind"]
        self.omega_m = omega_m
        self.drag = rd

        abscissas, weights = leggauss(order)
        self.left_fraction = (1-abscissas)/2
        self.right_fraction = (1+abscissas)/2
        segment = np.diff(self.nodes)
        sample_z = self.nodes[:-1, None] + segment[:, None]*self.right_fraction
        self.sample_weights = segment[:, None]*weights[None, :]/2
        self.matter_sample = self.density(sample_z)
        self.matter_nodes = self.density(self.nodes)
        self.monotone = np.triu(np.ones((len(self.nodes), len(self.nodes))))
        self.bounds = [(0, None)]*len(self.nodes)

    def density(self, z):
        return (100*self.drag/C)**2 * (self.omega_m*(1+z)**3 + RADIATION*(1+z)**4)

    def predict(self, residual):
        chi_squared = self.matter_nodes + RESIDUAL_UNIT*residual
        radial = chi_squared**-0.5
        radial_jacobian = np.diag(-0.5*RESIDUAL_UNIT*chi_squared**-1.5)
        sample = self.matter_sample + RESIDUAL_UNIT*(
            residual[:-1, None]*self.left_fraction + residual[1:, None]*self.right_fraction
        )
        integrated = np.r_[0, np.cumsum(np.sum(self.sample_weights*sample**-0.5, axis=1))]
        segment_gradient = -0.5*RESIDUAL_UNIT*self.sample_weights*sample**-1.5
        jacobian_increments = np.zeros((len(self.nodes), len(self.nodes)))
        index = np.arange(len(self.nodes)-1)
        jacobian_increments[index+1, index] = segment_gradient@self.left_fraction
        jacobian_increments[index+1, index+1] = segment_gradient@self.right_fraction
        transverse_jacobian = np.cumsum(jacobian_increments, axis=0)

        prediction = []
        jacobian = []
        for kind, i in zip(self.kinds, self.tracers):
            if kind == "DM_over_rs":
                prediction.append(integrated[i])
                jacobian.append(transverse_jacobian[i])
            elif kind == "DH_over_rs":
                prediction.append(radial[i])
                jacobian.append(radial_jacobian[i])
            elif kind == "DV_over_rs":
                mixed = (self.nodes[i]*integrated[i]**2*radial[i])**(1/3)
                prediction.append(mixed)
                jacobian.append(mixed*(2*transverse_jacobian[i]/integrated[i]+radial_jacobian[i]/radial[i])/3)
            else:
                raise ValueError(f"Unsupported distance observable {kind}")
        return np.asarray(prediction), np.asarray(jacobian)

    def fit(self, observations, mode, start=None):
        size = len(self.nodes)

        def expand(p):
            if mode == "constant":
                return np.repeat(p, size)
            if mode == "monotone":
                return self.monotone @ p
            return p

        def objective(p):
            prediction, jacobian = self.predict(expand(p))
            residual = solve_triangular(self.root_cov, prediction-observations, lower=True)
            jacobian = solve_triangular(self.root_cov, jacobian, lower=True)
            derivative = 2*residual @ jacobian
            if mode == "constant":
                derivative = np.array([sum(derivative)])
            elif mode == "monotone":
                derivative = derivative @ self.monotone
            return residual@residual, derivative

        if mode == "constant":
            initial = [0.8]
            bounds = [(0,None)]
        elif mode == "monotone":
            initial = np.r_[-np.diff(start),start[-1]]
            bounds = self.bounds
        else:
            initial = start
            bounds = self.bounds
        result = minimize(objective, initial, method="L-BFGS-B", jac=True, bounds=bounds,
                          options={"ftol":1e-12, "gtol":2e-8, "maxiter":600, "maxls":60})
        parameters = expand(result.x)
        if mode == "monotone":
            assert np.max(np.diff(parameters)) < 2e-7
        assert np.isfinite(result.fun) and result.success, (mode, result.message)
        return float(result.fun), parameters

    def all_profiles(self, observations):
        constant_stat, constant = self.fit(observations, "constant")
        restricted_stat, restricted = self.fit(observations, "monotone", constant)
        free_stat, free = self.fit(observations, "free", restricted)
        assert free_stat <= restricted_stat+1e-7 <= constant_stat+2e-7
        return {"constant_chi2":constant_stat, "monotone_chi2":restricted_stat, "free_chi2":free_stat,
                "gap":restricted_stat-free_stat,
                "constant_density":constant.tolist(), "monotone_density":restricted.tolist(),
                "free_density":free.tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bao",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    data = json.loads(args.bao.read_text())
    central = DistanceProfile(data, MASS, R_DRAG, 16)
    assert len(central.values)==13
    rng = np.random.default_rng(SEED)
    probe = np.linspace(.8, .3, len(central.nodes))
    finite_differences = np.column_stack([
        (central.predict(probe+delta)[0] - central.predict(probe-delta)[0])/(2e-5)
        for delta in 1e-5*np.eye(len(probe))
    ])
    assert np.max(abs(central.predict(probe)[1]-finite_differences)) < 2e-8
    record = central.all_profiles(central.values)
    refined = DistanceProfile(data, MASS, R_DRAG, 32).all_profiles(central.values)
    assert abs(record["gap"]-refined["gap"]) < 1e-7
    calibrations = []
    for offset in (-3,3):
        model = DistanceProfile(data, MASS + offset*.0011, R_DRAG + offset*.26, 16)
        calibrations.append({"joint_endpoint_sigma":offset, **model.all_profiles(central.values)})
    draws = 512
    truth = central.predict(np.asarray(record["constant_density"]))[0]
    simulation = truth + rng.normal(size=(draws,len(truth))) @ central.root_cov.T
    gaps = np.array([central.all_profiles(row)["gap"] for row in simulation])
    fraction = float((1+np.count_nonzero(gaps >= record["gap"]))/(draws+1))
    result = {"central":record,"calibration_endpoints":calibrations,
              "number_of_calibration_draws":draws,
              "constant_density_reference_tail_probability":fraction,
              "high_order_quadrature_gap_error":abs(record["gap"]-refined["gap"]),
              "knots_redshift":central.nodes.tolist(),"residual_unit":RESIDUAL_UNIT}
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
