// Fit report — one row of the "nu* / chi2_min / delta-chi2 / verdict" table for any compressed
// (w0, wa) Gaussian, DESI DR1 and DR2 alike. Pure functions, no state, no dependencies.
//
// Every number is a statement about the compressed Gaussian in data.ts under the first-order CPL map of
// the H^2 running-vacuum line. It is not a DESI likelihood result and not a standalone N-sigma.

import { computePredictions } from "./theory";
import {
  computeResiduals,
  convergenceStatus,
  statusLabel,
  type ConvergenceStatus,
} from "./likelihood";
import { bestFit } from "./optimizer";
import type { ObservationalConstraints } from "./data";

export type FitReport = {
  /** Best-fit running coefficient of the H^2 line (analytic minimum of the compressed chi2). */
  nu: number;
  /** Conditional delta-chi2 = 1 width of nu at the minimum. */
  nu_err: number;
  /** CPL parameters of the H^2 line at nu*. */
  w0: number;
  wa: number;
  /** chi2 at nu*: how far the best point on the H^2 line is from the Gaussian centre. */
  chi2_min: number;
  /** chi2 of the LambdaCDM point (nu = 0, i.e. (w0, wa) = (-1, 0)) in the same Gaussian. */
  chi2_lcdm: number;
  /** chi2_lcdm - chi2_min: the gain from letting nu run, one parameter. */
  delta_chi2_vs_lcdm: number;
  /** sqrt(chi2_min), a Mahalanobis radius. */
  mahalanobis_min: number;
  /** Teaching-threshold status (within 4, needs revision up to 25, strongly disfavoured above). */
  status: ConvergenceStatus;
  verdict: string;
};

export function fitReport(obs: ObservationalConstraints): FitReport {
  const best = bestFit(obs);
  const atBest = computeResiduals(computePredictions({ nu: best.nu }), obs);
  const lcdm = computeResiduals(computePredictions({ nu: 0 }), obs);
  const status = convergenceStatus(atBest, best.nu, best.nu);
  return {
    nu: best.nu,
    nu_err: best.nu_err,
    w0: best.w0,
    wa: best.wa,
    chi2_min: best.chi2_desi,
    chi2_lcdm: lcdm.chi2_desi,
    delta_chi2_vs_lcdm: lcdm.chi2_desi - best.chi2_desi,
    mahalanobis_min: best.mahalanobis_desi,
    status,
    verdict: statusLabel(status),
  };
}
