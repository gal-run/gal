// CVC running-vacuum model — pure functions, zero side effects, zero React coupling
// Input: ν (running vacuum coefficient) + cosmological parameters
// Output: predictions for all observables

import { FIDUCIAL } from "./data";
import { NonFiniteSampleError, QuadratureExhaustionError, adaptiveSimpson } from "./numerics";

// Project-level guardrail for the first-order CPL teaching map. At |nu|=0.1,
// its shifts differ from the exact conserved-matter H2 Taylor result by at most
// 10% in w0 and about 6% in wa. This is not a confidence interval or a bound on nu.
export const LINEARIZED_NU_MAX_ABS = 0.1;

export type ModelVersion = "CVC-1.0" | "CVC-2.0";

/**
 * Background variant of the H^2 running vacuum:
 * - "conserved": matter dilutes standardly, rho_m ~ (1+z)^3 (CVC-1.0 above).
 *   Exactly LCDM-shaped with Om' = Om/(1-nu) (see bao.ts).
 * - "exchange": vacuum-matter exchange in the Basilakos-Polarski-Sola (2012)
 *   interacting running-vacuum form: rho_m ~ (1+z)^{3(1-nu)} with the same
 *   rho_L(H) running law. Self-consistent via the Bianchi identity:
 *   E^2 = [Om(1+z)^{3(1-nu)} + OL - nu]/(1-nu) solves
 *   E^2 = Om(1+z)^{3(1-nu)} + OL + nu(E^2 - 1). The exponent change alters
 *   the expansion *shape*, so background distances can test nu directly.
 * Both reduce to LCDM at nu = 0.
 */
export type BackgroundVariant = "conserved" | "exchange";

/** Typed domain error for the exchange background (fail-closed).
 * Extends RangeError; lets profile scans count out-of-domain exchange
 * cells distinctly from unrelated RangeErrors. */
export class ExchangeBackgroundError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "ExchangeBackgroundError";
    Object.setPrototypeOf(this, ExchangeBackgroundError.prototype);
  }
}

/**
 * E^2(z) for the exchange variant (see BackgroundVariant). Fails closed:
 * nu >= 1 flips the Friedmann constraint and E^2 <= 0 is unphysical; both
 * throw instead of being clamped into plausible-but-wrong distances.
 * (For z >= 0 and 1 - nu > 0, E^2 > 0 always: the numerator equals
 * (1 - nu) + Om[(1+z)^{3(1-nu)} - 1] >= 1 - nu under flatness. The
 * E^2 <= 0 guard therefore covers future (z < 0) and non-flat callers,
 * where it IS reachable; z <= -1 is rejected outright.)
 */
export function exchangeE2(
  z: number,
  nu: number,
  omega_m0: number,
  omega_lambda0: number,
): number {
  if (!Number.isFinite(nu) || !(1 - nu > 0)) {
    throw new ExchangeBackgroundError(`exchangeE2 requires finite nu with 1 - nu > 0 (got nu=${nu})`);
  }
  if (!Number.isFinite(z) || !(z > -1)) {
    throw new ExchangeBackgroundError(`exchangeE2 requires finite z > -1 (got z=${z})`);
  }
  // Finiteness FIRST, unconditionally: the flatness arithmetic below
  // must never run on non-finite densities (a combined
  // isFinite&&flatness condition would silently skip it for exactly
  // the inputs that most need rejecting).
  if (!Number.isFinite(omega_m0) || !Number.isFinite(omega_lambda0)) {
    throw new ExchangeBackgroundError(
      `exchangeE2 requires finite omega_m0/omega_lambda0 (got ${omega_m0}, ${omega_lambda0})`,
    );
  }
  // Densities must be positive: with flatness below, a negative
  // omega_m0 (paired with omega_lambda0 > 1) can still give E^2 > 0
  // at the sampled z and return a finite number for an unphysical
  // background — reject it at the door like every other entry point.
  if (!(omega_m0 > 0) || !(omega_lambda0 >= 0)) {
    throw new ExchangeBackgroundError(
      `exchangeE2 requires omega_m0 > 0 and omega_lambda0 >= 0 (got ${omega_m0}, ${omega_lambda0})`,
    );
  }
  if (Math.abs(omega_m0 + omega_lambda0 - 1) > 1e-9) {
    throw new ExchangeBackgroundError(
      `exchangeE2 assumes flatness (omega_m0 + omega_lambda0 = 1; got ${omega_m0} + ${omega_lambda0}) — non-flat exchange backgrounds are unsupported`,
    );
  }
  const numerator = omega_m0 * Math.pow(1 + z, 3 * (1 - nu)) + omega_lambda0 - nu;
  const e2 = numerator / (1 - nu);
  if (!(e2 > 0) || !Number.isFinite(e2)) {
    throw new ExchangeBackgroundError(
      `exchangeE2: E^2 <= 0 or non-finite at z=${z} (E^2=${e2}; nu=${nu}, omega_m0=${omega_m0}, omega_lambda0=${omega_lambda0})`,
    );
  }
  return e2;
}

/** E(z) for the exchange variant (see BackgroundVariant). */
export function exchangeEz(
  z: number,
  nu: number,
  omega_m0: number,
  omega_lambda0: number,
): number {
  return Math.sqrt(exchangeE2(z, nu, omega_m0, omega_lambda0));
}

export type ModelParams = {
  nu: number;                 // ν₁ — H² running coefficient (one free parameter in CVC-1.0)
  nu2?: number;               // ν₂ — H⁴ correction coefficient (CVC-2.0 only, default 0)
  version?: ModelVersion;    // defaults to CVC-1.0
  omega_m0?: number;          // defaults to FIDUCIAL
  omega_lambda0?: number;
  H0?: number;
};

export type ModelPredictions = {
  nu: number;
  nu2: number;
  version: ModelVersion;
  w0: number;                 // CPL equation of state today
  wa: number;                 // CPL time evolution
  // Modified Hubble rate E(z) = H(z)/H0
  Ez: (z: number) => number;
  // Comoving distance (Mpc, for H0 = 67.4)
  comovingDistance: (z: number) => number;
  // Running vacuum density (relative to critical density today)
  omegaLambdaEff: (z: number) => number;
  // H0 shift is not computed by this compressed background-only model.
  deltaH0: number;
  // First-order H² consistency residual: wa - 3(1+w0), zero in the linearised map
  cvcResidual: number;
};

// Preserve the public type names used by earlier callers.
export type TheoryVersion = ModelVersion;
export type TheoryParams = ModelParams;
export type TheoryPredictions = ModelPredictions;

// CPL value and pointwise marginal uncertainty under a correlated Gaussian in
// (w0, wa). The propagation is exact for the linear CPL combination at fixed z.
export function cplValueAtRedshift(z: number, w0: number, wa: number): number {
  const q = z / (1 + z);
  return w0 + q * wa;
}

export function cplMarginalSigma(
  z: number,
  w0_err: number,
  wa_err: number,
  rho: number,
): number {
  const q = z / (1 + z);
  const variance =
    w0_err * w0_err +
    q * q * wa_err * wa_err +
    2 * q * rho * w0_err * wa_err;
  return Math.sqrt(Math.max(variance, 0));
}

/** The ONE nu<1 predicate for the CVC-1.0 closed form (which
 * divides by 1 - nu): throws a named RangeError. Used by
 * computePredictions, comovingDistance and growth.ts so the
 * three surfaces cannot diverge. */
export function assertNuBelowOne(nu: number, where: string): void {
  if (!Number.isFinite(nu) || !(nu < 1)) {
    throw new RangeError(`${where}: requires nu < 1 (finite; 1 - nu divides E^2), got nu=${nu}`);
  }
}

export function computePredictions(params: ModelParams): ModelPredictions {
  const {
    nu,
    nu2 = 0,
    version = nu2 !== 0 ? "CVC-2.0" : "CVC-1.0",
    omega_m0 = FIDUCIAL.omega_m0,
    omega_lambda0 = FIDUCIAL.omega_lambda0,
  } = params;

  // Validate ONCE, before any observable is derived: previously only
  // comovingDistance checked its inputs, so e.g. H0 = 0 or a NaN
  // density produced plausible w0/wa/Ez values while only the
  // distance path failed. Every returned function below may assume
  // finite parameters and H0 > 0; domain checks that depend on z
  // (E^2 sign, nu < 1 for the background) stay with their functions.
  const H0 = params.H0 ?? FIDUCIAL.H0;
  if (
    !Number.isFinite(nu) || !Number.isFinite(nu2) || !Number.isFinite(omega_m0) ||
    !Number.isFinite(omega_lambda0) || !Number.isFinite(H0) || !(H0 > 0) ||
    !(omega_m0 >= 0) || !(omega_lambda0 >= 0)
  ) {
    throw new RangeError(
      `computePredictions: nu, nu2, omega_m0, omega_lambda0 must be finite with omega_m0 >= 0, omega_lambda0 >= 0, and H0 finite > 0 (got nu=${nu}, nu2=${nu2}, omega_m0=${omega_m0}, omega_lambda0=${omega_lambda0}, H0=${H0})`,
    );
  }
  // omega_lambda0 = 0 (matter-only/EdS) is ACCEPTED: Ez and the
  // distances are perfectly defined there. Only the CPL teaching
  // map needs alpha = omega_m0/omega_lambda0; with no dark-energy
  // density the map itself is undefined, so w0/wa below are NaN
  // for OL = 0 — documented undefined, never a silent Infinity.
  if (omega_lambda0 > 0 && !Number.isFinite(omega_m0 / omega_lambda0)) {
    throw new RangeError(
      `computePredictions: alpha = omega_m0/omega_lambda0 must be finite (got ${omega_m0 / omega_lambda0})`,
    );
  }
  // For the CVC-1.0 background path nu >= 1 is rejected HERE,
  // once (shared predicate), so Ez/eSquared can never produce
  // finite-but-meaningless values from a negative denominator
  // (nu=2, z=0 would give E^2=1). The nu2 teaching control
  // never evaluates the background (Ez throws for it
  // separately), so it is exempt at construction; its
  // comovingDistance still enforces nu < 1 when called.
  if (nu2 === 0) assertNuBelowOne(nu, "computePredictions");

  const alpha = omega_lambda0 > 0 ? omega_m0 / omega_lambda0 : Number.NaN; // ≈ 0.4599 at FIDUCIAL; NaN = CPL undefined (OL=0)

  // CVC-1.0 linearised CPL parameters (conserved-matter H² effective background):
  // w₀ = -1 + να, wₐ = +3να, to first order in ν.
  // wₐ is POSITIVE for ν>0: the effective DE density ρ_DE = E² − Ω_m(1+z)³ carries a
  // +ν·Ω_m(1+z)³ term, so w_eff rises with z (quintessence-like). Verified by
  // differentiating w_eff(z) numerically from Ez (eval/eval.mjs). [Was −3να — a sign
  // error that spuriously placed the model in DESI's preferred wₐ<0 quadrant.]
  // CVC-2.0 H⁴ correction: ρ_Λ += ν₂·M_P²·(H⁴-H₀⁴)/H₀². Under flatness, the
  // leading CPL shifts are Δw₀ = 2ν₂α + O(ν₂²) and
  // Δwₐ = 6(1+Ω_m0)ν₂α + O(ν₂²). The latter coefficient follows from
  // 6·Ω_m0·(Ω_Λ0+2Ω_m0)/Ω_Λ0 = 6(1+Ω_m0)α = 7.89α at Ω_m0=0.315,
  // not 8α (which is only the Ω_m0→1/3 limit). The independent numerical derivation is
  // in eval/eval.mjs (Test 5); the production-path coefficient is locked by regression tests.
  const w0 = -1 + (nu + 2 * nu2) * alpha;
  const wa = (3 * nu + 6 * (1 + omega_m0) * nu2) * alpha;

  // Modified Friedmann for CVC-1.0: E²(z) = [Ω_m0(1+z)³ + Ω_Λ0 - ν] / (1-ν).
  // CVC-2.0 is deliberately limited to the CPL-only teaching control above. A
  // stable, physically justified H⁴ background is deferred to the dedicated H⁴ work.
  // ONE eSquared helper feeds both Ez and the comovingDistance domain
  // guard, so the two can never drift apart.
  const eSquared = (z: number): number =>
    (omega_m0 * Math.pow(1 + z, 3) + omega_lambda0 - nu) / (1 - nu);
  // Ez contract: FAILS CLOSED. E^2(z) < 0 is an unphysical
  // background (imaginary H) and throws RangeError naming the
  // point; E^2 = 0 returns 0 (a genuine turnaround). Previously
  // Ez silently clamped negative E^2 to 0, so consumers other
  // than comovingDistance (which prechecks endpoints and owns
  // the sentinel mapping) could read H = 0 in unphysical corners
  // without any signal. Callers probing unphysical corners must
  // go through comovingDistance's sentinel or catch this throw.
  const Ez = (z: number): number => {
    if (nu2 !== 0) {
      throw new Error(
        "CVC-2.0 background evolution is not implemented; nu2 is a CPL-only teaching control.",
      );
    }
    const e2 = eSquared(z);
    if (!(e2 >= 0)) {
      throw new RangeError(`Ez: E^2(${z}) = ${e2} < 0; no real expanding background (nu=${nu}, omega_m0=${omega_m0}, omega_lambda0=${omega_lambda0})`);
    }
    return Math.sqrt(e2);
  };

  // Comoving distance: χ(z) = c/H0 × ∫₀ᶻ dz'/E(z'). Adaptive Simpson at
  // fp64 tolerance replaces the former fixed N=200 midpoint rule, whose
  // truncation error reached ~7e-6 relative at z=5 (values shift by that
  // much vs the old implementation; regression values are pinned in tests/).
  // Measured cost at z=1.5: ~26 us/call adaptive vs ~7.7 us/call midpoint
  // (3.4x, absolute cost negligible on every likelihood path measured).
  //
  // Soft-fail domain contract: where E^2 <= 0 on
  // [0, z] the integrand 1/Ez is infinite and the distance is physically
  // undefined (no expanding background). Return the SIGNED Infinity
  // sentinel there (+Infinity for z > 0, -Infinity on the signed
  // negative-z branch) instead of letting adaptiveSimpson throw, so
  // optimizer/likelihood probes into unphysical parameter corners get
  // the same sentinel the pre-adaptive code produced (chi2 paths map
  // the positive branch to +Infinity chi2).
  // E^2(z) is monotonic in z (numerator monotonic, denominator
  // constant), so checking both endpoints bounds the whole interval.
  const comovingDistance = (z: number): number => {
    // Parameter finiteness/H0 were validated once in
    // computePredictions; only z itself is per-call input here.
    // A non-finite z is a parameter error, never the Infinity
    // sentinel (reserved for finite-but-non-expanding backgrounds).
    if (!Number.isFinite(z)) {
      throw new RangeError(`comovingDistance: z must be finite (got z=${z})`);
    }
    // The closed form divides by (1 - nu): nu >= 1 is a parameter
    // error, never the sentinel (at nu=1, E^2 is 0/0 or x/0
    // depending on densities — both previously leaked as
    // Infinity/0 instead of naming the bad input).
    assertNuBelowOne(nu, "comovingDistance");
    // chi(0) = 0 UNCONDITIONALLY (after the parameter validation
    // above): the integral over an empty interval is 0 whatever
    // the background does elsewhere, so the non-expanding
    // sentinel — a statement about the integrand on (0, z] — does
    // not apply at z = 0. Pinned by a test on an unphysical
    // background so this ordering cannot drift.
    if (z === 0) return 0;
    // 1+z <= 0 is at/inside the big bang (non-positive scale factor):
    // no signed-distance meaning exists there. z in (-1, 0) returns
    // the signed (negative) integral, matching adaptiveSimpson's
    // documented b < a behaviour.
    if (z <= -1) {
      throw new RangeError(`comovingDistance: requires z > -1 (got z=${z})`);
    }
    // SIGNED sentinel: on the negative-z branch the signed
    // distance is negative, so its non-expanding sentinel is too.
    if (!(eSquared(0) > 0) || !(eSquared(z) > 0)) return z < 0 ? -Infinity : Infinity;
    const c_over_H0 = 299792.458 / H0; // Mpc
    // adaptiveSimpson's tol is ABSOLUTE: scale it by an analytic
    // integral-magnitude bound so a tiny-but-positive E^2
    // background — whose chi is finite but ~10^3 — is computed
    // at 1e-12 RELATIVE accuracy instead of failing to certify
    // 1e-12 absolute. E^2 is monotonic in z, so 1/E attains its
    // max at an endpoint and |chi| <= |z| * max(1/E(0), 1/E(z)):
    // two evaluations replace the former 129-point trapezoid
    // paid on EVERY call (likelihood/optimizer loops included).
    const invE = (zp: number): number => 1 / Ez(zp);
    const rough = Math.abs(z) * Math.max(invE(0), invE(z)) * Math.sign(z);
    // Endpoints already passed E^2 > 0 and E^2 is monotonic, so a
    // non-finite rough sum here is OVERFLOW of a finite-but-huge
    // integrand (E^2 positive but near-subnormal across the
    // interval), not a non-expanding background. That is a
    // numerical-capacity failure and throws, exactly like
    // quadrature exhaustion below — it must not flatten into the
    // sentinel reserved for E^2 <= 0.
    if (!Number.isFinite(rough)) {
      throw new QuadratureExhaustionError(
        `comovingDistance: magnitude estimate overflowed on [0, ${z}] with E^2 > 0 at both endpoints (integrand finite but unrepresentably large; nu=${nu}, omega_m0=${omega_m0}, omega_lambda0=${omega_lambda0})`,
      );
    }
    const tol = 1e-12 * Math.max(1, Math.abs(rough));
    try {
      return c_over_H0 * adaptiveSimpson(invE, 0, z, tol);
    } catch (err) {
      // ONLY the non-expanding case maps to the sentinel: a
      // non-finite sample means Ez hit 0 inside the interval
      // (E^2 <= 0 somewhere the endpoint check's monotonicity
      // assumption covers). Quadrature EXHAUSTION on a valid
      // background is a numerical-capacity bug signal and
      // PROPAGATES — flattening it to Infinity would silently
      // corrupt likelihoods.
      if (err instanceof QuadratureExhaustionError) throw err;
      // Only the dedicated non-finite-sample subclass maps to the
      // sentinel. Every other RangeError (bad tolerance, a
      // non-finite accumulated result from overflow, …) is a
      // genuine numeric failure and PROPAGATES.
      if (err instanceof NonFiniteSampleError) return z < 0 ? -Infinity : Infinity;
      throw err;
    }
  };

  // Effective dark energy density fraction
  const omegaLambdaEff = (z: number): number => {
    const E2 = Ez(z) ** 2;
    if (E2 === 0) {
      throw new RangeError(`omegaLambdaEff: E^2(${z}) = 0; density fractions are undefined at a turnaround (nu=${nu})`);
    }
    const rhoLambda_over_rho_crit = omega_lambda0 + nu * (E2 - 1);
    return rhoLambda_over_rho_crit / E2;
  };

  // No H0 prediction: deriving one requires a full early-universe perturbation,
  // recombination, and sound-horizon calculation (CLASS/CAMB-level), which this
  // compressed background solver deliberately does not implement.
  const deltaH0 = 0;

  // Linearised CVC residual: 0 for CVC-1.0 (wₐ = +3(1+w₀) + O(ν²)),
  // non-zero offset for CVC-2.0 (H⁴ moves off the line)
  const cvcResidual = wa - 3 * (1 + w0);

  return {
    nu,
    nu2,
    version,
    w0,
    wa,
    Ez,
    comovingDistance,
    omegaLambdaEff,
    deltaH0,
    cvcResidual,
  };
}

// Analytical best-fit ν given observational w0, wa constraints
// Minimises χ²(ν) over the correlated (w0, wa) plane
export function analyticBestNu(
  w0_obs: number,
  wa_obs: number,
  w0_err: number,
  wa_err: number,
  rho: number,
  alpha: number = FIDUCIAL.alpha
): number {
  // First-order model mapping: w0 = -1 + ν α + O(ν²), wa = +3ν α + O(ν²)
  // Define: a = α/σ_w0,  b = +3α/σ_wa  (∂w0/∂ν / σ and ∂wa/∂ν / σ)
  // c0 = (-1 - w0_obs)/σ_w0,  ca = (-wa_obs)/σ_wa  (residuals at ν=0)
  const a = alpha / w0_err;
  const b = 3 * alpha / wa_err;
  const c0 = (-1 - w0_obs) / w0_err;
  const ca = -wa_obs / wa_err;

  // dχ²/dν = 0 → ν_best = numerator / denominator
  const numerator = -a * c0 + rho * (a * ca + b * c0) - b * ca;
  const denominator = a * a - 2 * rho * a * b + b * b;
  return numerator / (denominator || 1e-10);
}

// CVC-2.0: Analytic best-fit ν₂ given fixed ν₁
// Minimises χ²(ν₁, ν₂) with ν₁ fixed at CVC-1.0 optimum
// First-order teaching map: w₀(ν₁,ν₂) = -1 + (ν₁+2ν₂)α and
// wₐ(ν₁,ν₂) = (3ν₁ + 6(1+Ω_m0)ν₂)α, omitting quadratic/cross terms.
export function analyticBestNu2(
  nu1: number,
  w0_obs: number,
  wa_obs: number,
  w0_err: number,
  wa_err: number,
  rho: number,
  alpha: number = FIDUCIAL.alpha
): number {
  const pred1 = computePredictions({ nu: nu1 });
  // Residuals at ν₂=0 (CVC-1.0 best)
  const dw0_0 = pred1.w0 - w0_obs;
  const dwa_0 = pred1.wa - wa_obs;
  // Derivatives of (w₀, wₐ) w.r.t. ν₂ (leading order): dw₀/dν₂ = 2α, dwₐ/dν₂ = 6(1+Ω_m0)α
  const dw0_dnu2 = 2 * alpha;
  const dwa_dnu2 = 6 * (1 + FIDUCIAL.omega_m0) * alpha;
  // Analytic minimization of 2D correlated χ²
  const s00 = w0_err * w0_err;
  const saa = wa_err * wa_err;
  const det = s00 * saa * (1 - rho * rho);
  const num = -(
    (saa * dw0_dnu2 - rho * Math.sqrt(s00 * saa) * dwa_dnu2) * dw0_0 +
    (s00 * dwa_dnu2 - rho * Math.sqrt(s00 * saa) * dw0_dnu2) * dwa_0
  ) / det;
  const denom = (
    saa * dw0_dnu2 * dw0_dnu2 - 2 * rho * Math.sqrt(s00 * saa) * dw0_dnu2 * dwa_dnu2 + s00 * dwa_dnu2 * dwa_dnu2
  ) / det;
  return denom !== 0 ? num / denom : 0;
}

// Gradient of χ² with respect to ν (for iterative optimization)
export function chi2Gradient(
  nu: number,
  w0_obs: number,
  wa_obs: number,
  w0_err: number,
  wa_err: number,
  rho: number,
  alpha: number = FIDUCIAL.alpha
): number {
  const predictions = computePredictions({ nu });
  const dw0_dnu = alpha;
  const dwa_dnu = 3 * alpha;
  const delta_w0 = (predictions.w0 - w0_obs) / (w0_err * w0_err);
  const delta_wa = (predictions.wa - wa_obs) / (wa_err * wa_err);
  const cross = rho / (w0_err * wa_err);
  return (2 / (1 - rho * rho)) * (
    delta_w0 * dw0_dnu
    + delta_wa * dwa_dnu
    - cross * (dw0_dnu * (predictions.wa - wa_obs) + dwa_dnu * (predictions.w0 - w0_obs))
  );
}

// Constant curvature of the linearised CVC-1.0 correlated-Gaussian χ².
export function chi2Curvature(
  w0_err: number,
  wa_err: number,
  rho: number,
  alpha: number = FIDUCIAL.alpha
): number {
  const a = alpha / w0_err;
  const b = 3 * alpha / wa_err;
  return (2 / (1 - rho * rho)) * (a * a - 2 * rho * a * b + b * b);
}
