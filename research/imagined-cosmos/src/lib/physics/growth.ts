// Linear growth factor on the CVC-1.0 effective background — pure functions.
//
// Solves the smooth-dark-energy linear growth equation in u = ln a,
//
//   D'' + (2 + dlnH/dlna) D' - (3/2) Om(a) D = 0,   ' = d/d ln a,
//
// on the same conserved-matter H^2 running-vacuum background as theory.ts:
//   E^2(a) = [Om0 a^-3 + OL0 - nu] / (1 - nu),   Om(a) = Om0 a^-3 / E^2(a).
//
// Vacuum perturbations are neglected (smooth-DE approximation) and matter is
// the only clustering component, so this is a background-level teaching
// calculation, not a Boltzmann code: no radiation, no neutrinos, no scale
// dependence. Integration is fixed-step RK4 in ln a (numerics.ts); at
// the default 2000 steps the self-convergence against an 8000-step
// integration of the SAME kernel is <5e-11 relative (step-doubling
// delta, measured and asserted in the regression suite — not an
// error bound against an exact solution). Exactness anchors are
// the Einstein-de Sitter analytic oracle D(a) = a (nu=0) and, for
// nu != 0, the test-side finite-difference oracle in the suite.
//
// Initial conditions are the matter-era ASYMPTOTIC growing mode of
// this radiation-free matter+Lambda background (not an exact
// solution of a transfer-function-normalised cosmology), whose
// exponent is not 1 for nu != 0 in either variant: as a -> 0,
// Om(a) -> 1 - nu (not 1) and dlnH/dlna -> -m/2 with m the matter dilution
// exponent (3 conserved, 3(1-nu) exchange), so D ~ a^p with
//   p^2 + (2 - m/2) p - (3/2)(1 - nu) = 0,   p > 0 root.
// (nu = 0 gives p = 1.) Setting D'(aStart) = aStart unconditionally, as a
// naive EdS transplant would, mixes in the decaying mode and biases D1 by
// a factor (1 - p_-)/(p - p_-) — +1.3% (conserved) and +2.4% (exchange)
// at nu = +0.05 — which directly biases anchored-sigma8 ratios. The
// solver starts from that asymptotic mode D = A a^p with the
// EQUAL-CURVATURE-AMPLITUDE convention A = 1 (D(aStart) =
// aStart^p, D' = p aStart^p): cross-model D1 ratios are then
// invariant to aStart within integration/asymptotic error
// (<1e-3 relative, asserted) and hold the same dimensionless early-time
// coefficient across models. A = 1 is a modelling convention
// motivated by (not identical to) a Planck A_s anchor — there is
// no transfer function here to convert A_s into an A. The
// growing-mode form is still an early-time asymptotic, so solveGrowth
// requires aStart <= 1e-2 (deep in the matter era; at a=1e-2 the
// Lambda fraction of E^2 is ~1e-6 for fiducial densities). The bound
// is deliberately UNIFORM across variants and applies at nu = 0 too:
// even there D = a is the growing mode only under matter domination,
// and a Lambda-era start mixes the decaying mode regardless of nu.
// One domain for every caller beats variant-specific carve-outs.
//
// DEFAULTING (behaviour change, PR #2388): supplying omega_m0
// without omega_lambda0 resolves to the FLAT background
// (omega_lambda0 = 1 - omega_m0) for BOTH variants — not the
// fiducial Lambda, which is used only when NEITHER density is
// supplied. Conserved-variant callers who relied on the old
// pairing (custom omega_m0 + fiducial Lambda) must now pass
// omega_lambda0 explicitly; the equality is pinned in the suite.
//
// Parameter domain: this kernel integrates the EXACT closed-form E^2, so
// theory.ts's |nu| <= 0.1 guardrail (LINEARIZED_NU_MAX_ABS, which bounds
// only the first-order CPL teaching map) does not apply here. Callers
// must know the converse too: |nu| beyond ~0.1 is UNVALIDATED physics
// at this stack level (the closed form stays algebraically defined,
// but no result in this component is calibrated there); the domain
// check below is a numerical-safety bound, not a physics endorsement.
// The enforced domain is the physical one: finite inputs, nu < 1, omega_m0 > 0,
// omega_lambda0 >= 0, and E^2 > 0 on [aStart, 1] (the numerator
// Om a^-3 + OL - nu decreases with a, so E^2(1) > 0 implies E^2 > 0
// throughout when 1 - nu > 0).

import { FIDUCIAL } from "./data";
import { rk4StepInPlace, type OdeDerivative } from "./numerics";
import { assertNuBelowOne } from "./theory";
import type { BackgroundVariant } from "./theory";

/**
 * Domain error for growth-sector parameter validation (thrown by
 * fsigma8.ts validators before solveGrowth runs). Extends RangeError so
 * generic handling keeps working, but lets profile scans distinguish
 * genuine out-of-domain nodes from unrelated RangeErrors raised by bugs
 * or the runtime, which must propagate.
 */
export class GrowthDomainError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "GrowthDomainError";
    // tsconfig target is ES2017 (native classes, instanceof-safe); set
    // the prototype explicitly as well so downlevel transpiles of this
    // module keep `instanceof GrowthDomainError` working.
    Object.setPrototypeOf(this, GrowthDomainError.prototype);
  }
}

/**
 * Pure domain exclusion: the parameter point is outside the
 * box/twin/anchor domain this module models. ONLY this subclass
 * may be treated as a skippable grid node by profile scans; the
 * base class additionally covers numerical failures (degenerate
 * profiles, non-finite results) which indicate bugs or corrupted
 * state and must always propagate loudly.
 */
export class GrowthOutOfDomainError extends GrowthDomainError {
  constructor(message: string) {
    super(message);
    this.name = "GrowthOutOfDomainError";
    Object.setPrototypeOf(this, GrowthOutOfDomainError.prototype);
  }
}

export type GrowthParams = {
  nu: number; // H^2 running coefficient (CVC-1.0)
  omega_m0?: number; // defaults to FIDUCIAL
  // Default: FIDUCIAL for conserved; 1 - omega_m0 for exchange (the
  // exchange closure assumes flatness — exchangeE2 enforces it — so
  // supplying only omega_m0 must not pair it with a stale fiducial
  // lambda; an explicitly non-flat exchange pair throws up front).
  omega_lambda0?: number;
  aStart?: number; // initial scale factor, deep in the matter era (default 1e-3); MUST be <= 1e-2 (asymptotic growing-mode ICs assume matter domination; later starts throw — API tightening, PR #2388)
  steps?: number; // RK4 steps from aStart to a=1 (default 2000). Cost: three
  // (steps+1)-entry fp64 grids are retained per solution — at the 1e6
  // cap that is ~24 MB; callers solving in bulk should free solutions.
  // Background variant (default "conserved"). For "exchange" the matter
  // term dilutes as a^{-3(1-nu)}. The perturbation equation keeps the
  // standard smooth-DE form with the model Om(a): interaction terms in
  // the perturbed exchange (vacuum perturbations, modified friction) are
  // neglected — a documented approximation, not the full interacting
  // perturbation theory of Gomez-Valent & Sola (2015).
  variant?: BackgroundVariant;
};

/**
 * True while the exchange variant's perturbation equation uses the
 * smooth-DE approximation (interaction terms neglected — see
 * GrowthParams.variant). Single source for the in-band
 * `growthModelApproximate` flag in fsigma8.ts: when the full
 * interacting perturbation theory lands, flip it HERE.
 */
export const GROWTH_MODEL_IS_APPROXIMATE = true;

export type GrowthSolution = {
  D1: number; // D(a=1) under equal primordial amplitude (D ~ a^p, A = 1)
  f1: number; // growth rate f = dlnD/dlna at a=1
  /** D(a) for a in [aStart, 1]; throws RangeError outside. Solved
   * ONCE on a fixed ln-a grid of `steps` intervals at construction;
   * queries are cubic-Hermite interpolations on that grid (O(1)),
   * so accuracy no longer depends on a per-query step count. */
  DAt: (a: number) => number;
  /** f(a) for a in [aStart, 1]; same fixed grid as DAt. */
  fAt: (a: number) => number;
};

/**
 * Matter-era asymptotic growing-mode exponent (radiation-free
 * background): the positive root of
 * p^2 + (2 - m/2) p - (3/2)(1-nu) = 0 with m the matter scaling
 * exponent (3 conserved, 3(1-nu) exchange). This is the single
 * TypeScript implementation. eval/eval.mjs (pGrow) and the Python
 * prototype re-derive the same root independently BY DESIGN — they
 * are cross-checks of this function, not callers of it (their
 * agreement is asserted via the golden D1 values).
 */
/** Matter dilution exponent per variant (single definition:
 * the growing-mode exponent and the ODE both derive from it). */
function matterExponentFor(variant: BackgroundVariant, nu: number): number {
  return variant === "exchange" ? 3 * (1 - nu) : 3;
}

export function matterEraGrowingExponent(variant: BackgroundVariant, nu: number): number {
  // Fail closed like every other variant-taking entry point: an
  // unknown variant must not silently take the conserved branch.
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(
      `matterEraGrowingExponent: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`,
    );
  }
  if (!Number.isFinite(nu) || !(nu < 1)) {
    throw new RangeError(`matterEraGrowingExponent: requires finite nu < 1 (got nu=${nu})`);
  }
  const matterExponent = matterExponentFor(variant, nu);
  const frictionAsymptote = 2 - matterExponent / 2;
  return (-frictionAsymptote + Math.sqrt(frictionAsymptote ** 2 + 6 * (1 - nu))) / 2;
}

type ResolvedGrowthParams = {
  nu: number;
  omega_m0: number;
  omega_lambda0: number;
  aStart: number;
  steps: number;
  variant: BackgroundVariant;
};

/**
 * The ONE validation/defaulting pass for solveGrowth: resolves
 * defaults (including the flatness default below) and checks every
 * domain rule exactly once, returning the resolved parameters.
 */
function resolveGrowthParams(params: GrowthParams): ResolvedGrowthParams {
  const {
    nu,
    omega_m0 = FIDUCIAL.omega_m0,
    aStart = 1e-3,
    steps = 2000,
    variant = "conserved",
  } = params;
  // Variant and finiteness FIRST, before any defaulting or flatness
  // derivation consumes them.
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(
      `solveGrowth: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`,
    );
  }
  if (
    !Number.isFinite(nu) ||
    !Number.isFinite(omega_m0) ||
    (params.omega_lambda0 !== undefined && !Number.isFinite(params.omega_lambda0))
  ) {
    throw new RangeError(
      `solveGrowth: nu, omega_m0, omega_lambda0 must be finite (got nu=${nu}, omega_m0=${omega_m0}, omega_lambda0=${params.omega_lambda0})`,
    );
  }
  // Flatness default for BOTH variants (documented numerical
  // change, PR #2388): supplying omega_m0 without omega_lambda0
  // resolves to the FLAT background (1 - omega_m0), not the
  // fiducial Lambda. All in-repo callers pass omega_lambda0
  // explicitly (audited: fsigma8.ts passes 1 - omega_m0 at every
  // site), so no in-repo number changed; only when NEITHER density
  // is supplied does the fiducial pair apply.
  const omega_lambda0 =
    params.omega_lambda0 ??
    (params.omega_m0 !== undefined || variant === "exchange"
      ? 1 - omega_m0
      : FIDUCIAL.omega_lambda0);
  if (variant === "exchange" && Math.abs(omega_m0 + omega_lambda0 - 1) > 1e-9) {
    throw new RangeError(
      `solveGrowth: exchange variant assumes flatness (omega_m0 + omega_lambda0 = 1; got ${omega_m0} + ${omega_lambda0}); ` +
        `omit omega_lambda0 to default it to 1 - omega_m0`,
    );
  }
  if (!Number.isInteger(steps) || steps < 100 || steps > 1_000_000) {
    throw new RangeError(`solveGrowth: steps must be an integer in [100, 1000000], got ${steps}`);
  }
  if (!Number.isFinite(aStart) || !(aStart >= 1e-8 && aStart <= 1e-2)) {
    throw new RangeError(
      `solveGrowth: aStart must be in [1e-8, 1e-2] so the matter-era growing-mode IC (D = aStart^p, D' = p*aStart^p) holds, got ${aStart}`,
    );
  }
  assertNuBelowOne(nu, "solveGrowth");
  // Single density-domain check (EdS omega_m0 = 1 is legitimate).
  if (!(omega_m0 > 0 && omega_m0 <= 1) || !(omega_lambda0 >= 0)) {
    throw new RangeError(
      `solveGrowth: requires 0 < omega_m0 <= 1 and omega_lambda0 >= 0 (got omega_m0=${omega_m0}, omega_lambda0=${omega_lambda0})`,
    );
  }
  const e2AtOne = (omega_m0 + omega_lambda0 - nu) / (1 - nu);
  if (!(e2AtOne > 0)) {
    throw new RangeError(
      `solveGrowth: E^2(1) = ${e2AtOne} <= 0; no expanding background on [aStart, 1] for nu=${nu}, omega_m0=${omega_m0}, omega_lambda0=${omega_lambda0}`,
    );
  }
  return { nu, omega_m0, omega_lambda0, aStart, steps, variant };
}

export function solveGrowth(params: GrowthParams): GrowthSolution {
  const { nu, omega_m0, omega_lambda0, aStart, steps, variant } = resolveGrowthParams(params);

  const matterExponent = matterExponentFor(variant, nu);
  const growingExponent = matterEraGrowingExponent(variant, nu);
  const deriv: OdeDerivative = (u, y) => {
    const a = Math.exp(u);
    const matterTerm = omega_m0 * Math.pow(a, -matterExponent);
    // E^2 inlined on this hot path: both variants share the
    // numerator form (matterTerm + OL - nu)/(1 - nu) with the
    // variant matter exponent — algebraically exchangeE2's
    // closed form at z = 1/a - 1. All validation exchangeE2
    // performs (finiteness, flatness, positivity) already ran
    // ONCE in resolveGrowthParams; with those invariants E^2 > 0
    // on the whole [aStart, 1] interval, so no per-stage
    // re-validation (6 checks x stages x steps) is needed.
    // exchangeE2 itself remains the public boundary in theory.ts.
    const numerator = matterTerm + omega_lambda0 - nu;
    const E2 = numerator / (1 - nu);
    if (!Number.isFinite(E2) || !(E2 > 0)) {
      // Reachable only via fp64 overflow of the matter term at
      // extreme nu (validated parameters keep E^2 > 0 on the
      // whole interval mathematically); name it instead of
      // flowing Inf/NaN through the RK4 stages.
      throw new RangeError(
        `solveGrowth: E^2 overflow/non-positive at a=${a} (E^2=${E2}; nu=${nu}, omega_m0=${omega_m0}) — parameters outside the representable domain`,
      );
    }
    const omegaMOfA = matterTerm / E2;
    // dlnH/dlna = (1/2) dlnE^2/dlna = -matterExponent * matterTerm / (2 * numerator)
    const dlnHdlna = (-matterExponent * matterTerm) / (2 * numerator);
    return [y[1], -(2 + dlnHdlna) * y[1] + 1.5 * omegaMOfA * y[0]];
  };

  const uStart = Math.log(aStart);
  // ONE fixed ln-a grid for the whole solution: `steps` equal RK4
  // intervals from aStart to 1, integrated segment by segment so
  // every node state is retained. (The previous design
  // re-integrated per query with a rounded proportional step
  // count, making DAt/fAt accuracy query-dependent — near aStart a
  // query could collapse to a single RK4 step.)
  const h = -uStart / steps;
  // Float64Array grids: fixed 8 bytes/entry, no boxing — the
  // per-solution footprint is exactly 3*(steps+1)*8 bytes.
  const gridD = new Float64Array(steps + 1);
  const gridDprime = new Float64Array(steps + 1);
  // Node second derivatives cached ONCE at construction so Hermite
  // queries never re-enter `deriv` per call.
  const gridDsecond = new Float64Array(steps + 1);
  // EQUAL PRIMORDIAL AMPLITUDE normalisation: D ~ A a^p early with
  // A = 1 for every model, i.e. D(aStart) = aStart^p. (The former
  // D(aStart) = aStart set A = aStart^(1-p), which made every
  // cross-model D1 ratio depend on the arbitrary aStart — at
  // aStart=1e-3 that factor alone was 0.81 at nu=0.05 and
  // dominated the anchored-amplitude "suppression". What Planck
  // fixes via A_s is A, so A is what is held equal here.)
  const dStart = Math.pow(aStart, growingExponent);
  const y: number[] = [dStart, growingExponent * dStart];
  gridD[0] = y[0];
  gridDprime[0] = y[1];
  gridDsecond[0] = deriv(uStart, y)[1];
  const scratch = {
    k1: [0, 0], k2: [0, 0], k3: [0, 0], k4: [0, 0], tmp: [0, 0],
  };
  for (let i = 1; i <= steps; i++) {
    rk4StepInPlace(deriv, uStart + (i - 1) * h, y, h, scratch);
    gridD[i] = y[0];
    gridDprime[i] = y[1];
    gridDsecond[i] = deriv(uStart + i * h, y)[1];
  }
  const [D1, Dprime1]: [number, number] = [y[0], y[1]];

  // Cubic Hermite interpolation in u on the fixed grid, using the
  // ODE derivatives at the nodes (D' for D; D'' from `deriv` for D').
  const hermite = (y0: number, y1: number, m0: number, m1: number, t: number): number => {
    const t2 = t * t;
    const t3 = t2 * t;
    return (
      (2 * t3 - 3 * t2 + 1) * y0 +
      h * (t3 - 2 * t2 + t) * m0 +
      (-2 * t3 + 3 * t2) * y1 +
      h * (t3 - t2) * m1
    );
  };
  const stateAt = (a: number): [number, number] => {
    if (!(a >= aStart && a <= 1)) {
      throw new RangeError(`solveGrowth: a must be in [${aStart}, 1], got ${a}`);
    }
    const pos = (Math.log(a) - uStart) / h;
    const i = Math.min(steps - 1, Math.max(0, Math.floor(pos)));
    const t = pos - i;
    const D = hermite(gridD[i], gridD[i + 1], gridDprime[i], gridDprime[i + 1], t);
    const Dprime = hermite(gridDprime[i], gridDprime[i + 1], gridDsecond[i], gridDsecond[i + 1], t);
    return [D, Dprime];
  };

  return {
    D1,
    f1: Dprime1 / D1,
    DAt: (a: number) => stateAt(a)[0],
    fAt: (a: number) => {
      const [D, Dprime] = stateAt(a);
      return Dprime / D;
    },
  };
}
