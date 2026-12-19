// Optimizer — finds the ν that minimises χ²(model prediction, data)
// Pure algorithm: (params, gradient) → new_params

import {
  analyticBestNu,
  analyticBestNu2,
  chi2Curvature,
  chi2Gradient,
  computePredictions,
} from "./theory";
import { computeResiduals } from "./likelihood";
import { FIDUCIAL, type ObservationalConstraints } from "./data";

export type CVC20Step = {
  iteration: number;
  nu1: number;      // fixed ν₁ from CVC-1.0
  nu2: number;      // optimizing ν₂
  w0: number;
  wa: number;
  chi2_desi: number;
  mahalanobis_desi: number;
  gradient: number;
  step_size: number;
};

export type OptimizerStep = {
  iteration: number;
  nu: number;
  nu_prev: number;
  delta_nu: number;
  w0: number;
  wa: number;
  chi2_desi: number;
  mahalanobis_desi: number;
  gradient: number;
  step_size: number;
};

// One damped Newton step toward best-fit ν. The reconstructed Gaussian is
// quadratic in the first-order CPL teaching map, so normalising by its curvature
// makes the step scale-independent and prevents the old raw-gradient divergence.
export function gradientStep(
  nu: number,
  obs: ObservationalConstraints,
  damping: number = 0.65
): { nu_next: number; gradient: number; step_size: number } {
  const gradient = chi2Gradient(
    nu,
    obs.w0,
    obs.wa,
    obs.w0_err,
    obs.wa_err,
    obs.rho,
  );
  const curvature = chi2Curvature(obs.w0_err, obs.wa_err, obs.rho);
  const step_size = -damping * gradient / curvature;
  const nu_next = nu + step_size;
  return { nu_next, gradient, step_size };
}

// Full iterative optimization trace — returns every step for visualization
export function optimizationTrace(
  obs: ObservationalConstraints,
  nu_start: number = 0,
  maxIter: number = 40
): OptimizerStep[] {
  const steps: OptimizerStep[] = [];

  // Analytic solution (to know where we're heading)
  const nu_star = analyticBestNu(
    obs.w0,
    obs.wa,
    obs.w0_err,
    obs.wa_err,
    obs.rho
  );

  let nu = nu_start;

  for (let i = 0; i < maxIter; i++) {
    const pred = computePredictions({ nu });
    const resid = computeResiduals(pred, obs);
    const { nu_next, gradient, step_size } = gradientStep(nu, obs);

    steps.push({
      iteration: i,
      nu,
      nu_prev: i === 0 ? nu : steps[i - 1].nu,
      delta_nu: step_size,
      w0: pred.w0,
      wa: pred.wa,
      chi2_desi: resid.chi2_desi,
      mahalanobis_desi: resid.mahalanobis_desi,
      gradient,
      step_size,
    });

    nu = nu_next;

    // Early stop if converged to analytic solution
    if (Math.abs(nu - nu_star) < 1e-6) {
      const finalPred = computePredictions({ nu });
      const finalResid = computeResiduals(finalPred, obs);
      steps.push({
        iteration: i + 1,
        nu,
        nu_prev: steps[i].nu,
        delta_nu: 0,
        w0: finalPred.w0,
        wa: finalPred.wa,
        chi2_desi: finalResid.chi2_desi,
        mahalanobis_desi: finalResid.mahalanobis_desi,
        gradient: chi2Gradient(nu, obs.w0, obs.wa, obs.w0_err, obs.wa_err, obs.rho),
        step_size: 0,
      });
      break;
    }
  }

  return steps;
}

// Conditional Delta-chi2=1 width from the curvature at the minimum
// d²χ²/dν² = (2/(1-ρ²)) * (a² - 2ρab + b²)  where a=α/σ_w0, b=+3α/σ_wa
// Δχ² = 1 gives σ_ν = sqrt(2 / (d²χ²/dν²)).
export function nuUncertainty(obs: ObservationalConstraints): number {
  const d2chi2 = chi2Curvature(obs.w0_err, obs.wa_err, obs.rho, FIDUCIAL.alpha);
  return Math.sqrt(2 / d2chi2);
}

// Best-fit ν with its chi2 value and conditional Delta-chi2=1 width
export function bestFit(obs: ObservationalConstraints): {
  nu: number;
  nu_err: number;
  w0: number;
  wa: number;
  chi2_desi: number;
  mahalanobis_desi: number;
} {
  const nu = analyticBestNu(obs.w0, obs.wa, obs.w0_err, obs.wa_err, obs.rho);
  const nu_err = nuUncertainty(obs);
  const pred = computePredictions({ nu });
  const resid = computeResiduals(pred, obs);
  return {
    nu,
    nu_err,
    w0: pred.w0,
    wa: pred.wa,
    chi2_desi: resid.chi2_desi,
    mahalanobis_desi: resid.mahalanobis_desi,
  };
}

// CVC-2.0: fix ν₁ from CVC-1.0, iterate ν₂ to minimize remaining χ²
export function optimizationTraceCVC2(
  obs: ObservationalConstraints,
  nu1: number,
  maxIter: number = 20
): CVC20Step[] {
  const steps: CVC20Step[] = [];
  const nu2_star = analyticBestNu2(nu1, obs.w0, obs.wa, obs.w0_err, obs.wa_err, obs.rho);

  let nu2 = 0;
  const alpha = FIDUCIAL.alpha;
  const a = 2 * alpha / obs.w0_err;
  const b = 6 * (1 + FIDUCIAL.omega_m0) * alpha / obs.wa_err;
  const curvature = (2 / (1 - obs.rho * obs.rho)) *
    (a * a - 2 * obs.rho * a * b + b * b);
  const damping = 0.65;

  for (let i = 0; i < maxIter; i++) {
    const pred = computePredictions({ nu: nu1, nu2 });
    const resid = computeResiduals(pred, obs);

    const gradient = curvature * (nu2 - nu2_star);
    const step_size = -damping * gradient / curvature;

    steps.push({
      iteration: i,
      nu1,
      nu2,
      w0: pred.w0,
      wa: pred.wa,
      chi2_desi: resid.chi2_desi,
      mahalanobis_desi: resid.mahalanobis_desi,
      gradient,
      step_size,
    });

    nu2 += step_size;
    if (Math.abs(nu2 - nu2_star) < 1e-6) {
      const finalPred = computePredictions({ nu: nu1, nu2 });
      const finalResid = computeResiduals(finalPred, obs);
      steps.push({
        iteration: i + 1,
        nu1,
        nu2,
        w0: finalPred.w0,
        wa: finalPred.wa,
        chi2_desi: finalResid.chi2_desi,
        mahalanobis_desi: finalResid.mahalanobis_desi,
        gradient: curvature * (nu2 - nu2_star),
        step_size: 0,
      });
      break;
    }
  }

  return steps;
}

// CVC-2.0 best-fit (ν₁ fixed, ν₂ analytic)
export function bestFitCVC2(
  obs: ObservationalConstraints
): { nu1: number; nu2: number; w0: number; wa: number; chi2_desi: number; mahalanobis_desi: number } {
  const nu1 = analyticBestNu(obs.w0, obs.wa, obs.w0_err, obs.wa_err, obs.rho);
  const nu2 = analyticBestNu2(nu1, obs.w0, obs.wa, obs.w0_err, obs.wa_err, obs.rho);
  const pred = computePredictions({ nu: nu1, nu2 });
  const resid = computeResiduals(pred, obs);
  return {
    nu1,
    nu2,
    w0: pred.w0,
    wa: pred.wa,
    chi2_desi: resid.chi2_desi,
    mahalanobis_desi: resid.mahalanobis_desi,
  };
}
