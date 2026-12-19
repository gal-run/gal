// Likelihood Engine — statistical comparison of model predictions with data
// Pure functions, no state, no side effects

import { LINEARIZED_NU_MAX_ABS, type ModelPredictions } from "./theory";
import type { ObservationalConstraints } from "./data";

export type Residuals = {
  // Individual pulls (in units of sigma)
  pull_w0: number;
  pull_wa: number;
  pull_H0: number;       // vs Planck
  pull_H0_shoes: number; // vs SH0ES
  // Correlated chi-squared in w0-wa plane
  chi2_desi: number;
  // Total chi-squared (w0, wa, H0_planck)
  chi2_total: number;
  // sqrt(chi2) Mahalanobis radius; not a universal Gaussian "sigma".
  mahalanobis_desi: number;
  // First-order H² consistency residual
  cvc_residual: number;
};

export type ConvergenceStatus =
  | "running"
  | "converged"
  | "falsified"
  | "needs_revision"
  | "out_of_domain";

export function computeResiduals(
  pred: ModelPredictions,
  obs: ObservationalConstraints
): Residuals {
  const pull_w0 = (pred.w0 - obs.w0) / obs.w0_err;
  const pull_wa = (pred.wa - obs.wa) / obs.wa_err;

  // Correlated 2D chi-squared in w0-wa space
  const rho = obs.rho;
  const chi2_desi =
    (1 / (1 - rho * rho)) *
    (pull_w0 * pull_w0 -
      2 * rho * pull_w0 * pull_wa +
      pull_wa * pull_wa);

  // H0 predictions
  const H0_cvc = obs.H0_planck + pred.deltaH0;
  const pull_H0 = (H0_cvc - obs.H0_planck) / 0.5;
  const pull_H0_shoes = (H0_cvc - obs.H0_shoes) / obs.H0_shoes_err;

  const chi2_total = chi2_desi + pull_H0 * pull_H0;

  const mahalanobis_desi = Math.sqrt(chi2_desi);

  return {
    pull_w0,
    pull_wa,
    pull_H0,
    pull_H0_shoes,
    chi2_desi,
    chi2_total,
    mahalanobis_desi,
    cvc_residual: pred.cvcResidual,
  };
}

// Convergence thresholds
// Pedagogical thresholds in the stated compressed likelihood. They are not
// universal N-sigma contours; interpretation depends on the compared models
// and their difference in degrees of freedom.
const CONVERGED_CHI2 = 4.0;
const FALSIFIED_CHI2 = 25.0;
const NU_MIN = -LINEARIZED_NU_MAX_ABS;
const NU_MAX = LINEARIZED_NU_MAX_ABS;

export function convergenceStatus(
  residuals: Residuals,
  nu: number,
  bestNu: number
): ConvergenceStatus {
  if (nu < NU_MIN || nu > NU_MAX) return "out_of_domain";
  if (residuals.chi2_desi <= CONVERGED_CHI2) return "converged";

  // At the analytic best-fit, check if minimum chi2 is still too large
  const atMinimum = Math.abs(nu - bestNu) < 0.01;
  if (atMinimum && residuals.chi2_desi > FALSIFIED_CHI2) return "falsified";
  if (atMinimum && residuals.chi2_desi > CONVERGED_CHI2) return "needs_revision";

  return "running";
}

export function statusLabel(status: ConvergenceStatus): string {
  switch (status) {
    case "running":       return "ITERATING";
    case "converged":     return "WITHIN THRESHOLD";
    case "falsified":     return "STRONGLY DISFAVOURED";
    case "needs_revision": return "NEEDS REVISION";
    case "out_of_domain": return "OUTSIDE LINEARISED DOMAIN";
  }
}

export function statusColor(status: ConvergenceStatus): string {
  switch (status) {
    case "running":        return "text-violet-400";
    case "converged":      return "text-emerald-400";
    case "falsified":      return "text-red-400";
    case "needs_revision": return "text-amber-400";
    case "out_of_domain":  return "text-amber-400";
  }
}
