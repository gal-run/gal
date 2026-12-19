// Growth-rate (f*sigma8) likelihood block — pure functions.
//
// Data: SDSS consensus BAO+RSD f*sigma8 measurements from Alam et al. (2021),
// "Completed SDSS-IV extended Baryon Oscillation Spectroscopic Survey:
// Cosmological implications..." (eBOSS DR16 summary), Phys. Rev. D 103,
// 083533 / arXiv:2007.08991, Table 2. Transcribed column: the BAO+RSD
// consensus f*sigma8(z_eff) values with their quoted 1-sigma errors, rows
// in table order: SDSS MGS (z=0.15), BOSS DR12 (0.38, 0.51), eBOSS DR16
// LRG (0.70), ELG (0.85), QSO (1.48). Each row below carries its sample
// label so a transcription slip is checkable against the table by eye.
//
// Approximations, stated plainly:
// - Diagonal errors. The two BOSS DR12 bins (z=0.38, 0.51) share galaxies
//   and are correlated at the ~0.2-0.4 level in the full consensus
//   covariance; neglecting that correlation slightly over-weights them.
// - No Alcock-Paczynski rescaling of the published values (they assume a
//   fiducial LCDM template). Near-LCDM backgrounds make this a small effect.
// - Linear, scale-independent growth from growth.ts (smooth-DE, no
//   radiation in the growth integration; initialised in the matter era).
//   Radiation-era (Meszaros) suppression is absorbed by the profiled sigma8
//   normalisation to first order; residual shape error at z < 2 is sub-%.
// This is a background-level growth block, not a full-shape RSD analysis.
//
// sigma8 enters linearly (f*sigma8 = sigma8 * f * D/D(1)), so it is
// profiled analytically, exactly like beta in bao.ts.
//
// Scope at this stack level: experimental/research block. Consumers are
// the regression tests only; the app likelihood (likelihood.ts/theory.ts)
// does not import it yet — wiring jointAllProfileAtNu into an app path is
// a follow-up product decision, not part of this PR.
//
// Rollback / merge order: revert is a clean single-commit revert (no app
// consumers). Required order: this PR before #2388 (exact growth ICs);
// when #2388 merges, re-pin the anchored/joint values marked PROVISIONAL
// in the tests (IC-systematic bands -> tight exact-IC pins).
//
// On double-counting Planck: the anchored mode's sigma8 prior (constant
// S8 about Planck 2018) and cmb.ts's distance priors (R, l_A, omega_b)
// are different Planck products. The distance priors compress peak
// *geometry* and carry no primordial-amplitude (A_s/sigma8) information,
// while the anchor supplies exactly that amplitude. Using both is the
// standard compressed-CMB joint-fit construction. The two products come
// from the same Planck release, so they are only approximately
// independent (residual correlation unmeasured and neglected at
// this level). The tests pin the joint chi2 with and without the anchor
// so the anchor's contribution is explicit. The anchor is used as a
// DELTA prior at the Planck central value — it is a constant-S8
// yardstick, NOT a calibrated Planck likelihood term, and no anchor
// uncertainty is propagated. Anchored chi2 differences are an
// UNQUANTIFIED delta-prior substitution: they are not likelihood
// ratios and no bound direction is claimed for them (a bound
// claim would need the anchor's uncertainty propagated). The
// regression suite measures their sensitivity to the anchor
// value over +-2% (the sweep's inner step is one sigma8-sigma,
// 0.74% — NOT one Planck S8-sigma, which is ~1.6%; the +-2%
// edges are ~1.3 S8-sigmas), and the
// profiled mode remains the calibrated amplitude statement.
// Anchored numbers at THIS level use exact growing-mode ICs
// under the equal-primordial-amplitude normalisation (growth.ts);
// they remain a delta-prior yardstick (anchor uncertainty not
// propagated), not a calibrated likelihood. (GrowthDomainError import is
// retained: it is the base class of the re-exported domain
// taxonomy consumers match on.)

import { baoChi2Profiled, type BaoProfiledResult } from "./bao";
import { jointBaoCmbChi2, type JointGridSpec } from "./cmb";
import { OMEGA_NU_H2_MINIMAL } from "./early";
import { GROWTH_MODEL_IS_APPROXIMATE, GrowthDomainError, GrowthOutOfDomainError, solveGrowth, type GrowthSolution } from "./growth";
import { ExchangeBackgroundError, type BackgroundVariant } from "./theory";

export type Fsigma8Point = {
  readonly z: number;
  readonly value: number;
  readonly sigma: number;
  readonly sample: string;
};

export const FSIGMA8_POINTS: readonly Fsigma8Point[] = [
  { z: 0.15, value: 0.53, sigma: 0.16, sample: "SDSS MGS" },
  { z: 0.38, value: 0.497, sigma: 0.045, sample: "BOSS DR12" },
  { z: 0.51, value: 0.459, sigma: 0.038, sample: "BOSS DR12" },
  { z: 0.70, value: 0.473, sigma: 0.041, sample: "eBOSS DR16 LRG" },
  { z: 0.85, value: 0.315, sigma: 0.095, sample: "eBOSS DR16 ELG" },
  { z: 1.48, value: 0.462, sigma: 0.045, sample: "eBOSS DR16 QSO" },
];

// Reference dataset: freeze entries so callers cannot corrupt it in place.
for (const p of FSIGMA8_POINTS) Object.freeze(p);
Object.freeze(FSIGMA8_POINTS);

function validateGrowthParams(nu: number, omega_m0: number): void {
  // The background divides by (1 - nu) and assumes flatness OL = 1 - Om:
  // fail closed instead of propagating NaN through the growth solve.
  // Domain is the physically motivated teaching interval |nu| <= 0.5 and
  // 0.01 <= omega_m0 <= 0.99: outside it the smooth-DE growth solve is
  // ill-conditioned (near-empty or near-EdS universes) and the twin-map
  // comparison meaningless. EFFECTIVE joint domain in anchored mode is
  // narrower: the twin density Om/(1-nu) must also lie in [0.01, 0.99]
  // (checked in fsigma8Chi2Anchored and prechecked over the whole grid
  // by jointAllProfileAtNu), so e.g. at nu=+0.5 only Om <= 0.495 is
  // anchored-usable and at nu=-0.5 only Om >= 0.015. The |nu| <= 0.5
  // box alone does not promise end-to-end evaluability in anchored
  // mode; profiled mode needs only this box.
  if (
    !Number.isFinite(nu) || !Number.isFinite(omega_m0) ||
    Math.abs(nu) > 0.5 || omega_m0 < 0.01 || omega_m0 > 0.99
  ) {
    throw new GrowthOutOfDomainError(
      `fsigma8: requires finite |nu| <= 0.5 and 0.01 <= omega_m0 <= 0.99 (got nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
}

function unitFromGrowth(growth: GrowthSolution): number[] {
  return FSIGMA8_POINTS.map((p) => {
    const a = 1 / (1 + p.z);
    return (growth.fAt(a) * growth.DAt(a)) / growth.D1;
  });
}

/** Unit predictions f(a) * D(a)/D(1) (i.e. f*sigma8 at sigma8 = 1). */
export function fsigma8UnitPredictions(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
): number[] {
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(`fsigma8UnitPredictions: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`);
  }
  validateGrowthParams(nu, omega_m0);
  return unitFromGrowth(
    solveGrowth({ nu, omega_m0, omega_lambda0: 1 - omega_m0, variant }),
  );
}

export type Fsigma8ProfiledResult = { chi2: number; sigma8: number };

/** chi2 profiled analytically over sigma8 (diagonal errors). */
export function fsigma8Chi2Profiled(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
): Fsigma8ProfiledResult {
  const q = fsigma8UnitPredictions(nu, omega_m0, variant);
  let sQD = 0;
  let sQQ = 0;
  for (let i = 0; i < q.length; i++) {
    const w = 1 / (FSIGMA8_POINTS[i].sigma ** 2);
    sQD += w * q[i] * FSIGMA8_POINTS[i].value;
    sQQ += w * q[i] * q[i];
  }
  if (!(sQQ > 0) || !Number.isFinite(sQQ)) {
    throw new GrowthDomainError(
      `fsigma8Chi2Profiled: degenerate growth solve (sQQ=${sQQ} at nu=${nu}, omega_m0=${omega_m0}); refusing a NaN profile`,
    );
  }
  const sigma8 = sQD / sQQ;
  let chi2 = 0;
  for (let i = 0; i < q.length; i++) {
    const r = FSIGMA8_POINTS[i].value - sigma8 * q[i];
    chi2 += (r / FSIGMA8_POINTS[i].sigma) ** 2;
  }
  if (!Number.isFinite(sigma8) || !Number.isFinite(chi2)) {
    throw new GrowthDomainError(
      `fsigma8Chi2Profiled: non-finite result (sigma8=${sigma8}, chi2=${chi2}) at nu=${nu}, omega_m0=${omega_m0}`,
    );
  }
  return { chi2, sigma8 };
}

/** Planck 2018 LCDM sigma8 at its reference density PLANCK_OMEGA_M_REF. */
export const PLANCK_SIGMA8_ANCHOR = 0.8111;
/** Planck 2018 1-sigma uncertainty on sigma8 (arXiv:1807.06209,
 * Table 2: sigma8 = 0.8111 +/- 0.0060). Exported for anchor-
 * sensitivity analyses; the anchored mode itself uses the central
 * value as a delta prior (see header). */
export const PLANCK_SIGMA8_SIGMA = 0.0060;
/** Planck 2018 reference matter density for the anchor above. */
export const PLANCK_OMEGA_M_REF = 0.3153;

/**
 * Omega_m-dependent Planck anchor at constant S8 = sigma8*sqrt(Om/0.3):
 * Planck constrains the S8 direction far better than sigma8 at arbitrary
 * Om, so the twin cosmology at density Om' is anchored to
 * 0.8111 * sqrt(0.3153 / Om') rather than to a fixed 0.8111 (a fixed value
 * would bias the anchored chi2 by up to ~8% in amplitude across the
 * 0.27-0.34 scan range). The residual bias of the constant-S8
 * approximation relative to a Planck-chain sigma8(Om') is an
 * UNMEASURED ESTIMATE of ~1% near the pivot Om' = 0.3153 (where
 * the correction factor is exactly 1 — the anchor returns the
 * Planck sigma8 there by construction, pinned in tests) and
 * grows away from there (teaching-level approximation;
 * subdominant to profile systematics).
 */
export function planckSigma8AnchorFor(omegaTwin: number): number {
  // Bounded to the module growth domain: as omegaTwin -> 0 the
  // constant-S8 anchor diverges, which is outside every regime this
  // module models.
  if (!(omegaTwin >= 0.01 && omegaTwin <= 0.99)) {
    throw new GrowthOutOfDomainError(
      `planckSigma8AnchorFor: requires 0.01 <= omegaTwin <= 0.99 (got ${omegaTwin})`,
    );
  }
  return PLANCK_SIGMA8_ANCHOR * Math.sqrt(PLANCK_OMEGA_M_REF / omegaTwin);
}

/**
 * CMB-anchored growth chi2. With a free sigma8 the *shape* f*D/D(1) is
 * nearly nu-degenerate (profiled chi2 varies by < ~0.05 across
 * nu in [-0.1, +0.15] at Om = 0.30; the measured values are pinned
 * in the regression suite and proto-fsigma8.expected.txt)
 * because nu mostly rescales the growth
 * amplitude. The amplitude test anchors sigma8 at the Planck LCDM value
 * for the LCDM *twin* cosmology (same E(z), Om' = Om/(1-nu)) sharing the
 * same primordial amplitude: sigma8_model(0) = anchor * D1_model/D1_twin.
 *
 * Why the ratio is close to (but not exactly) 1 despite identical
 * E(z): growth depends on the matter *fraction* Om(a) = Om0 a^-3 /
 * E^2(a), not on E(z) alone. At fixed E(z), Om(a) = (1 - nu) *
 * Om_twin(a) at every a — including the matter era, where Om(a) ->
 * 1 - nu rather than 1, which also moves the growing-mode
 * exponent p. Under EQUAL PRIMORDIAL AMPLITUDE (D ~ A a^p, A = 1
 * both sides) the two effects nearly cancel in D1: the ratio is
 * 1.00706 at (0.05, 0.30), aStart-invariant. (Under the former
 * D(aStart) = aStart convention the same ratio read 0.81649 —
 * the factor aStart^(1-p) = 0.81 at aStart=1e-3, an artifact of
 * the arbitrary start epoch; the ~17% "suppression" and the
 * anchored dChi2 = 25.7 built on it are RETRACTED.) What growth
 * discriminates at equal amplitude is the f(a) SHAPE, and the
 * amplitude anchor now adds only ~0.8 chi2 at nu=0.05. Measured
 * values are pinned once, in the regression suite pin tables
 * (and the prototype golden), not restated from memory here.
 *
 * What nu means here, physically: at fixed E(z) the conserved variant
 * changes only the growth *source* — Om(a) in the perturbation equation
 * carries the factor (1 - nu) relative to the twin. It is a growth-source
 * (effective G_eff-like) modification with an LCDM-identical expansion
 * history, which is exactly why distances cannot see it and growth can.
 *
 * Approximations: the anchor is planckSigma8AnchorFor(Om') (constant-S8,
 * estimated ~1% residual bias) unless an explicit value is passed. The twin's
 * different Om' also changes the transfer-function shape (Gamma ~ Om h
 * shifts ~5% here); at fixed primordial amplitude that moves sigma8 by
 * an estimated ~1-2% — comparable to the 0.7% equal-amplitude D1
 * effect itself — and is neglected; a Boltzmann-level treatment
 * would be needed to include
 * it. Read the anchored chi2 as a background-level estimate with ~1-2%
 * amplitude systematics, not a Boltzmann-grade number. Numerical values
 * use the exact growing-mode initial conditions of growth.ts (#2388);
 * the earlier EdS-transplant ICs biased D1 by ~+1.3% at nu=0.05 and
 * their provisional pins were discharged at this stack level.
 *
 * Parameter map (which Om each block consumes): BAO/CMB see only E(z),
 * i.e. the twin density Om' = Om/(1-nu); the growth source uses the
 * model's own Om0, so growth Om0 = (1-nu) * (expansion Omega_m). The
 * joint profiler grids the model's physical Om0 (the parameter the
 * model is defined in); cross-nu comparisons therefore hold the
 * PHYSICAL Om0 grid fixed while the effective twin interval
 * [OmMin/(1-nu), OmMax/(1-nu)] shifts with nu — that is the correct
 * like-for-like axis for a one-parameter model family, and it is why
 * skippedNodes must agree (asserted) but twin intervals need not.
 *
 * @param sigma8Anchor - the TWIN cosmology's sigma8 (the LCDM model at
 *   Om/(1-nu) sharing this E(z)), NOT the model's own present-day sigma8.
 *   The returned sigma8 is sigma8Anchor * D1_model/D1_twin. Defaults to
 *   planckSigma8AnchorFor(Om_twin).
 */
/** Anchored result: `illustrative` is true exactly on the exchange
 * path, where the anchor is a Planck-LCDM yardstick that is not
 * recombination-consistent — carried in-band so a direct caller
 * cannot quote the number as exclusion-grade without seeing the
 * flag. Conserved-variant results carry false. */
export type Fsigma8AnchoredResult = { chi2: number; sigma8: number; illustrative: boolean };

export function fsigma8Chi2Anchored(
  nu: number,
  omega_m0: number,
  sigma8Anchor?: number,
  variant: BackgroundVariant = "conserved",
): Fsigma8AnchoredResult {
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(`fsigma8Chi2Anchored: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`);
  }
  validateGrowthParams(nu, omega_m0);
  if (sigma8Anchor !== undefined && !(Number.isFinite(sigma8Anchor) && sigma8Anchor > 0)) {
    // Plain RangeError (caller error), like the missing-anchor
    // case below: domain errors are skippable by scans, and a
    // malformed anchor must never be skipped silently.
    throw new RangeError(
      `fsigma8Chi2Anchored requires a finite sigma8Anchor > 0 when given (got ${sigma8Anchor})`,
    );
  }
  // Reference LCDM sharing the primordial amplitude: for "conserved" the
  // exact E(z) twin at Om/(1-nu); for "exchange" (no LCDM twin exists)
  // plain LCDM at the same Om. NOTE for exchange callers: the anchor is
  // then a Planck-normalized yardstick, not a recombination-consistent
  // amplitude (see exchangeBaoGrowthProfileAtNu).
  const omegaTwin = variant === "exchange" ? omega_m0 : omega_m0 / (1 - nu);
  if (!(omegaTwin > 0 && omegaTwin < 1)) {
    throw new GrowthOutOfDomainError(
      variant === "exchange"
        ? `fsigma8Chi2Anchored: reference density Om = ${omegaTwin} outside (0, 1) (nu=${nu}, omega_m0=${omega_m0})`
        : `fsigma8Chi2Anchored: twin density Om/(1-nu) = ${omegaTwin} outside (0, 1) (nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  // Exchange mode has no recombination-consistent default anchor (the
  // Planck normalization is only a yardstick there): require the caller
  // to pass it explicitly so an illustrative number cannot be mistaken
  // for an exclusion-grade amplitude by omission.
  if (variant === "exchange" && sigma8Anchor === undefined) {
    // Plain RangeError, NOT GrowthOutOfDomainError: a missing
    // argument is a caller bug, and domain errors are the class
    // profile scans may legitimately skip — a caller mistake
    // must never be silently skipped as a grid exclusion.
    throw new RangeError(
      "fsigma8Chi2Anchored: variant 'exchange' requires an explicit sigma8Anchor (no recombination-consistent default exists)",
    );
  }
  // Twin-domain PRE-CHECK (before any solve): the twin must satisfy
  // the growth domain [0.01, 0.99] too, so an explicit anchor cannot
  // smuggle an out-of-domain twin past the anchor check. Decided
  // up front from omegaTwin alone — an internal solveGrowth failure
  // below is then never catch-wrapped and propagates unchanged.
  if (omegaTwin < 0.01 || omegaTwin > 0.99) {
    throw new GrowthOutOfDomainError(
      variant === "exchange"
        ? `fsigma8Chi2Anchored: reference density Om = ${omegaTwin} outside growth domain [0.01, 0.99] (nu=${nu}, omega_m0=${omega_m0})`
        : `fsigma8Chi2Anchored: twin density Om/(1-nu) = ${omegaTwin} outside growth domain [0.01, 0.99] (nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  const anchor = sigma8Anchor ?? planckSigma8AnchorFor(omegaTwin);
  const model = solveGrowth({ nu, omega_m0, omega_lambda0: 1 - omega_m0, variant });
  const twin = solveGrowth({ nu: 0, omega_m0: omegaTwin, omega_lambda0: 1 - omegaTwin });
  const sigma8 = anchor * (model.D1 / twin.D1);
  const q = unitFromGrowth(model);
  let chi2 = 0;
  for (let i = 0; i < q.length; i++) {
    const r = FSIGMA8_POINTS[i].value - sigma8 * q[i];
    chi2 += (r / FSIGMA8_POINTS[i].sigma) ** 2;
  }
  if (!Number.isFinite(sigma8) || !Number.isFinite(chi2)) {
    throw new GrowthDomainError(
      `fsigma8Chi2Anchored: non-finite result (sigma8=${sigma8}, chi2=${chi2}) at nu=${nu}, omega_m0=${omega_m0}`,
    );
  }
  return { chi2, sigma8, illustrative: variant === "exchange" };
}

export type JointAllProfilePoint = {
  readonly nu: number;
  readonly omega_m0: number;
  readonly h: number;
  readonly omega_b_h2: number;
  readonly sigma8: number;
  readonly chi2: number;
  readonly chi2Bao: number;
  readonly chi2Cmb: number;
  readonly chi2Growth: number;
  /** Grid Om nodes skipped as out-of-domain (twin density outside (0,1) or outside the anchor domain, anchored mode). */
  readonly skippedNodes: number;
  /** Actual Om range evaluated after any anchored-mode skips.
   * Cross-nu chi2 differences are like-for-like ONLY when the
   * evaluated ranges are equal — compare these fields (and
   * skippedNodes) before quoting a delta. */
  readonly evaluatedOmMin: number;
  readonly evaluatedOmMax: number;
  /** Grid/comparison identity for like-for-like deltas: two
   * points are comparable only if ALL of these agree (enforced
   * by profileDelta). */
  readonly omSteps: number;
  readonly growthMode: "profiled" | "anchored";
  readonly sigma8Anchor?: number;
};

/**
 * Like-for-like chi2 difference between two profile points:
 * `a.chi2 - b.chi2`, refusing (RangeError) when the points were
 * not evaluated over the same Om range with the same skip count.
 * Cross-nu deltas quoted from points with different evaluated
 * ranges compare different parameter volumes, so the check is
 * enforced here instead of living only in the type comment.
 */
export function profileDelta(a: JointAllProfilePoint, b: JointAllProfilePoint): number {
  if (
    a.evaluatedOmMin !== b.evaluatedOmMin ||
    a.evaluatedOmMax !== b.evaluatedOmMax ||
    a.skippedNodes !== b.skippedNodes ||
    a.omSteps !== b.omSteps ||
    a.growthMode !== b.growthMode ||
    a.sigma8Anchor !== b.sigma8Anchor
  ) {
    throw new RangeError(
      `profileDelta: points are not like-for-like (nu=${a.nu}: evaluated Om [${a.evaluatedOmMin}, ${a.evaluatedOmMax}], skipped ${a.skippedNodes}, omSteps ${a.omSteps}, ${a.growthMode}, anchor ${a.sigma8Anchor}; nu=${b.nu}: [${b.evaluatedOmMin}, ${b.evaluatedOmMax}], skipped ${b.skippedNodes}, omSteps ${b.omSteps}, ${b.growthMode}, anchor ${b.sigma8Anchor})`,
    );
  }
  return a.chi2 - b.chi2;
}

function safeDescribe(x: unknown): string {
  try {
    return JSON.stringify(x) ?? String(x);
  } catch {
    return Object.prototype.toString.call(x);
  }
}

function validateGrid(grid: JointGridSpec): void {
  // Arrays pass typeof === "object" but carry none of the named
  // fields; reject them explicitly instead of failing later on
  // undefined bounds with a cryptic message.
  if (grid === null || typeof grid !== "object" || Array.isArray(grid)) {
    throw new RangeError(`jointAllProfileAtNu: grid must be a non-null object (got ${safeDescribe(grid)})`);
  }
  for (const [name, steps] of [["omSteps", grid.omSteps], ["hSteps", grid.hSteps], ["wbSteps", grid.wbSteps]] as const) {
    if (!Number.isInteger(steps) || steps < 1) {
      throw new RangeError(`jointAllProfileAtNu: ${name} must be a positive integer (got ${steps})`);
    }
  }
  for (const [name, bounds] of [
    ["om", [grid.omMin, grid.omMax]],
    ["h", [grid.hMin, grid.hMax]],
    ["wb", [grid.wbMin, grid.wbMax]],
  ] as const) {
    if (!bounds.every(Number.isFinite) || bounds[0] > bounds[1]) {
      throw new RangeError(`jointAllProfileAtNu: ${name} bounds must be finite with min <= max (got ${bounds})`);
    }
  }
  if (!(grid.hMin > 0)) {
    throw new RangeError(`jointAllProfileAtNu: hMin must be > 0 (got ${grid.hMin})`);
  }
  if (!(grid.wbMin > 0)) {
    throw new RangeError(`jointAllProfileAtNu: wbMin must be > 0 (got ${grid.wbMin})`);
  }
  // Bound Om to the growth domain up front, so a scan cannot silently
  // minimise over a truncated grid via per-node domain skips.
  if (grid.omMin < 0.01 || grid.omMax > 0.99) {
    throw new RangeError(
      `jointAllProfileAtNu: om bounds must lie within [0.01, 0.99] (got [${grid.omMin}, ${grid.omMax}])`,
    );
  }
  // CMB scalar floor for EVERY node, checked at the deciding
  // corner up front (omega_m*h^2 is monotone in both): a grid
  // violating it used to pass validation and hard-fail mid-scan
  // inside distancePriorPredictions.
  if (!(grid.omMin * grid.hMin * grid.hMin > OMEGA_NU_H2_MINIMAL)) {
    throw new RangeError(
      `jointAllProfileAtNu: grid corner omMin*hMin^2 = ${grid.omMin * grid.hMin * grid.hMin} must exceed ${OMEGA_NU_H2_MINIMAL} (CMB scalar floor)`,
    );
  }
  // Weighted work bound: an Om node costs ~2 RK4 growth solves
  // (dominant), an (h, wb) cell one joint evaluation. The bound
  // therefore caps BOTH the Om-NODE count (<= 1000 nodes, i.e.
  // ~2000 growth solves ≈ well under a minute) and the total
  // cell count — a bare cell product would let omSteps=19999
  // through with ~40000 growth solves.
  // Same caller-trusted-grid boundary as cmb.ts.
  if (grid.omSteps + 1 > 1000) {
    throw new RangeError(
      `jointAllProfileAtNu: ${grid.omSteps + 1} Om nodes exceeds the 1000-Om-node work bound (~2 growth solves per node)`,
    );
  }
  const cellCount = (grid.omSteps + 1) * (grid.hSteps + 1) * (grid.wbSteps + 1);
  if (cellCount > 20_000) {
    throw new RangeError(`jointAllProfileAtNu: grid of ${cellCount} cells exceeds the 20000-cell work bound`);
  }
}

/**
 * Profile BAO+CMB+f*sigma8 over (Om, h, om_b) on a grid at fixed nu.
 * Conserved variant only: the CMB block (cmb.ts/early.ts) does not yet
 * treat exchange-variant early physics (anomalous dilution changes the
 * recombination-era expansion beyond the density-rescaling trick).
 * Exchange analyses use exchangeBaoGrowthProfileAtNu below.
 * Grid steps count INTERVALS: each axis evaluates steps+1 nodes
 * (endpoints inclusive), matching cmb.ts JointGridSpec usage.
 * nu and the grid (including Om in [0.01, 0.99]) are validated up front.
 * Skips can arise ONLY in anchored mode, when the twin density
 * leaves (0,1) OR leaves the anchor fit domain [0.01, 0.99] (e.g.
 * Om=0.01, nu=-0.5 -> twin 0.0067) for in-domain (nu, Om). By default ANY skip throws:
 * a minimum over a silently truncated Om grid is biased, and cross-nu
 * chi2 differences are like-for-like only over identical evaluated
 * ranges. Pass opts.allowSkips for exploratory scans; the result then
 * carries skippedNodes AND the evaluated Om range
 * (evaluatedOmMin/evaluatedOmMax) — cross-nu differences require
 * EQUAL evaluated ranges, not merely equal skip counts (the
 * standard grids here have 0 skips at every quoted nu, asserted
 * in tests). In profiled mode any GrowthDomainError propagates.
 * validateGrid also prechecks the CMB scalar floor at the
 * (omMin, hMin) corner, so a physically inadmissible grid fails
 * by name up front instead of mid-scan. opts.sigma8Anchor is
 * anchored-mode only (rejected in profiled mode).
 */
export function jointAllProfileAtNu(
  nu: number,
  grid: JointGridSpec,
  growthMode: "profiled" | "anchored" = "profiled",
  opts: { allowSkips?: boolean; sigma8Anchor?: number } = {},
): JointAllProfilePoint {
  if (opts === null || typeof opts !== "object" || Array.isArray(opts)) {
    throw new RangeError(`jointAllProfileAtNu: opts must be an object (got ${safeDescribe(opts)})`);
  }
  // A truthy non-boolean (e.g. the string "false") must not silently
  // enable skip mode and admit a truncated-grid minimum.
  if (opts.allowSkips !== undefined && typeof opts.allowSkips !== "boolean") {
    throw new RangeError(
      `jointAllProfileAtNu: allowSkips must be a boolean when given (got ${safeDescribe(opts.allowSkips)})`,
    );
  }
  // Runtime callers can pass any string: fail closed on a typo instead
  // of silently running profiled mode.
  if (growthMode !== "profiled" && growthMode !== "anchored") {
    throw new RangeError(
      `jointAllProfileAtNu: growthMode must be "profiled" or "anchored" (got ${safeDescribe(growthMode)})`,
    );
  }
  if (opts.sigma8Anchor !== undefined) {
    if (growthMode !== "anchored") {
      throw new RangeError("jointAllProfileAtNu: sigma8Anchor is only valid in anchored mode");
    }
    if (!(Number.isFinite(opts.sigma8Anchor) && opts.sigma8Anchor > 0)) {
      throw new RangeError(`jointAllProfileAtNu: sigma8Anchor must be finite and > 0 (got ${opts.sigma8Anchor})`);
    }
  }
  validateGrid(grid);
  // Validate nu once, against a mid-grid density, so a bad nu fails with a
  // profile-level error rather than as a skipped-everything scan.
  validateGrowthParams(nu, (grid.omMin + grid.omMax) / 2);
  // Effective-domain precheck (anchored mode): assert the WHOLE
  // grid's twin densities up front. Twin Om/(1-nu) is monotone in
  // Om, so the two corners decide; when skips are not accepted this
  // fails fast with the effective domain named, instead of dying
  // on the first out-of-domain node mid-scan.
  if (growthMode === "anchored" && !opts.allowSkips) {
    const twinLo = grid.omMin / (1 - nu);
    const twinHi = grid.omMax / (1 - nu);
    if (twinLo < 0.01 || twinHi > 0.99) {
      throw new RangeError(
        `jointAllProfileAtNu: anchored grid twin densities [${twinLo}, ${twinHi}] leave [0.01, 0.99] at nu=${nu}; ` +
          `the effective anchored Om range at this nu is [${Math.max(0.01, 0.01 * (1 - nu))}, ${Math.min(0.99, 0.99 * (1 - nu))}] — narrow the grid or pass { allowSkips: true }`,
      );
    }
  }
  let skippedNodes = 0;
  // Tracked from EVALUATED nodes only (seeded empty): the
  // placeholder below is never returned (the finite-chi2 guard
  // throws first when nothing evaluated), so its range fields
  // carry the same empty sentinels rather than claiming the
  // full grid was evaluated before any node ran.
  let evaluatedOmMin = Infinity;
  let evaluatedOmMax = -Infinity;
  let best: JointAllProfilePoint = {
    nu,
    omega_m0: grid.omMin,
    h: grid.hMin,
    omega_b_h2: grid.wbMin,
    sigma8: 0,
    chi2: Infinity,
    chi2Bao: Infinity,
    chi2Cmb: Infinity,
    chi2Growth: Infinity,
    skippedNodes: 0,
    evaluatedOmMin: Infinity,
    evaluatedOmMax: -Infinity,
    omSteps: grid.omSteps,
    growthMode,
    sigma8Anchor: opts.sigma8Anchor,
  };
  for (let i = 0; i <= grid.omSteps; i++) {
    const omega_m0 = grid.omMin + ((grid.omMax - grid.omMin) * i) / grid.omSteps;
    let growthPart: Fsigma8ProfiledResult | Fsigma8AnchoredResult;
    try {
      growthPart =
        growthMode === "anchored"
          ? fsigma8Chi2Anchored(nu, omega_m0, opts.sigma8Anchor)
          : fsigma8Chi2Profiled(nu, omega_m0);
      if (omega_m0 < evaluatedOmMin) evaluatedOmMin = omega_m0;
      if (omega_m0 > evaluatedOmMax) evaluatedOmMax = omega_m0;
    } catch (err) {
      // ONLY the pure-domain subclass is skippable: a numerical
      // failure (base GrowthDomainError: degenerate profile,
      // non-finite result) is a bug signal and propagates even
      // with allowSkips.
      if (err instanceof GrowthOutOfDomainError && growthMode === "anchored") {
        skippedNodes++;
        if (!opts.allowSkips) {
          throw new RangeError(
            `jointAllProfileAtNu: out-of-domain Om node at nu=${nu} (first skip at Om=${omega_m0}: ${err.message}); refusing a truncated-grid minimum — narrow the grid or pass { allowSkips: true }`,
          );
        }
        continue;
      }
      throw err;
    }
    for (let j = 0; j <= grid.hSteps; j++) {
      const h = grid.hMin + ((grid.hMax - grid.hMin) * j) / grid.hSteps;
      for (let k = 0; k <= grid.wbSteps; k++) {
        const omega_b_h2 = grid.wbMin + ((grid.wbMax - grid.wbMin) * k) / grid.wbSteps;
        const r = jointBaoCmbChi2(nu, omega_m0, h, omega_b_h2);
        const total = r.chi2 + growthPart.chi2;
        if (total < best.chi2) {
          best = {
            nu,
            omega_m0,
            h,
            omega_b_h2,
            sigma8: growthPart.sigma8,
            chi2: total,
            chi2Bao: r.chi2Bao,
            chi2Cmb: r.chi2Cmb,
            chi2Growth: growthPart.chi2,
            skippedNodes: 0,
            evaluatedOmMin,
            evaluatedOmMax,
            omSteps: grid.omSteps,
            growthMode,
            sigma8Anchor: opts.sigma8Anchor,
          };
        }
      }
    }
  }
  if (!Number.isFinite(best.chi2)) {
    throw new RangeError(
      `jointAllProfileAtNu: no finite chi2 on the grid at nu=${nu} (growthMode=${growthMode}, skippedNodes=${skippedNodes})`,
    );
  }
  // When allowSkips is false the first skip already threw above, so
  // reaching here with skippedNodes > 0 implies allowSkips: true.
  // Final object built once (result type is readonly).
  return { ...best, skippedNodes, evaluatedOmMin, evaluatedOmMax };
}

export type ExchangeProfilePoint = {
  nu: number;
  omega_m0: number;
  beta: number;
  sigma8: number;
  chi2: number;
  chi2Bao: number;
  chi2Growth: number;
  excludedCells: number;
  /**
   * True exactly when the winning cell's anchored growth result is
   * illustrative (propagated from Fsigma8AnchoredResult, not
   * recomputed from growthMode): the anchor is a Planck-LCDM
   * yardstick, NOT recombination-consistent for the exchange
   * variant, so the chi2 must not be quoted as exclusion-grade
   * evidence. Carried in the result (not just prose) so downstream
   * code can branch on it. Profiled mode returns false.
   */
  illustrative: boolean;
  /**
   * Always true at this stack level, in BOTH modes: exchange growth
   * uses the background-level smooth-DE perturbation approximation
   * (documented in growth.ts), so even a profiled
   * (`illustrative: false`) exchange chi2 is a background-level
   * estimate, not an exclusion-grade likelihood. Kept distinct
   * from `illustrative` (which is about the ANCHOR's consistency)
   * so the two caveats cannot be conflated.
   */
  growthModelApproximate: boolean;
};

/**
 * Exchange-variant profile over Om at fixed nu: DESI DR2 BAO (beta
 * profiled) + f*sigma8 (profiled or CMB-anchored). No CMB block yet —
 * see the jointAllProfileAtNu note on exchange early physics.
 *
 * Default growthMode is "profiled" because it is the honest default:
 * sigma8 is profiled out, so no external amplitude enters. The
 * "anchored" mode is ILLUSTRATIVE ONLY: it reuses the conserved
 * variant's Planck normalization, but the exchange background changes
 * the early-universe expansion, so that normalization is not
 * recombination-consistent for this variant. Read anchored exchange
 * chi2 values as "growth relative to a Planck-normalized
 * LCDM yardstick", not as an exclusion; anchored results carry
 * `illustrative: true` in-band (propagated from the anchored
 * result). The recombination-consistent joint treatment is in
 * cmb.ts (exchangeJointBaoCmbChi2, #2389).
 *
 * Excluded-cell semantics: cells whose BAO or growth evaluation is
 * out of domain (ExchangeBackgroundError / GrowthDomainError, or a
 * non-finite total) are counted in `excludedCells` and skipped.
 * By default ANY excluded cell makes the call THROW after the scan
 * (a minimum over a silently truncated Om grid is biased); pass
 * `opts.allowExcludedCells: true` to accept the partial-grid
 * result explicitly, in which case `excludedCells` reports how
 * many of the omSteps+1 nodes were skipped and cross-nu
 * comparisons are like-for-like only if the counts agree.
 *
 * Tie rule (deliberately different from baoScanBest, stated so
 * the two are never conflated): on an EXACT chi2 tie this scan
 * keeps the FIRST node, deterministically. baoScanBest fails
 * closed on ties unless allowTiedArgmin is set, because it
 * quotes an argmin nu; this profiler's consumers quote profile
 * VALUES and deltas (profileDelta-style), for which the tied
 * chi2 is identical whichever node is named — do not quote this
 * scan's omega_m0 as a unique best fit without a tie check.
 */
export function exchangeBaoGrowthProfileAtNu(
  nu: number,
  omGrid: { omMin: number; omMax: number; omSteps: number },
  growthMode: "profiled" | "anchored" = "profiled",
  opts: { sigma8Anchor?: number; allowExcludedCells?: boolean } = {},
): ExchangeProfilePoint {
  // Same opts contract as jointAllProfileAtNu: null/non-object
  // opts and truthy non-boolean flags fail closed with a named
  // RangeError instead of a bare TypeError downstream.
  if (opts === null || typeof opts !== "object" || Array.isArray(opts)) {
    throw new RangeError(`exchangeBaoGrowthProfileAtNu: opts must be an object (got ${safeDescribe(opts)})`);
  }
  if (opts.allowExcludedCells !== undefined && typeof opts.allowExcludedCells !== "boolean") {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: allowExcludedCells must be a boolean when given (got ${safeDescribe(opts.allowExcludedCells)})`,
    );
  }
  if (opts.sigma8Anchor !== undefined && !(Number.isFinite(opts.sigma8Anchor) && opts.sigma8Anchor > 0)) {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: sigma8Anchor must be finite and > 0 when given (got ${opts.sigma8Anchor})`,
    );
  }
  if (!Number.isFinite(nu) || !(nu < 1)) {
    throw new RangeError(`exchangeBaoGrowthProfileAtNu: finite nu < 1 required (got ${nu})`);
  }
  if (omGrid === null || typeof omGrid !== "object" || Array.isArray(omGrid)) {
    throw new RangeError(`exchangeBaoGrowthProfileAtNu: omGrid must be an object (got ${safeDescribe(omGrid)})`);
  }
  if (
    ![omGrid.omMin, omGrid.omMax].every(Number.isFinite) ||
    !(omGrid.omMin > 0 && omGrid.omMin <= omGrid.omMax && omGrid.omMax < 1) ||
    !Number.isInteger(omGrid.omSteps) || omGrid.omSteps < 1
  ) {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: omGrid must satisfy 0 < omMin <= omMax < 1, integer omSteps >= 1 (got ${JSON.stringify(omGrid)})`,
    );
  }
  if (growthMode !== "profiled" && growthMode !== "anchored") {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: growthMode must be "profiled" or "anchored" (got ${JSON.stringify(growthMode)})`,
    );
  }
  if (growthMode === "profiled" && opts.sigma8Anchor !== undefined) {
    throw new RangeError(
      "exchangeBaoGrowthProfileAtNu: sigma8Anchor is only valid in anchored mode (it would be silently ignored in profiled mode)",
    );
  }
  // Anchored exchange is illustrative-only (not recombination-
  // consistent), so the anchor must be supplied explicitly by the
  // caller — this function never synthesizes a Planck anchor.
  if (growthMode === "anchored" && !(opts.sigma8Anchor !== undefined && Number.isFinite(opts.sigma8Anchor) && opts.sigma8Anchor > 0)) {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: anchored mode requires an explicit finite sigma8Anchor > 0 in opts (got ${opts.sigma8Anchor})`,
    );
  }
  let excludedCells = 0;
  let best: ExchangeProfilePoint = {
    nu,
    omega_m0: omGrid.omMin,
    beta: 0,
    sigma8: 0,
    chi2: Infinity,
    chi2Bao: Infinity,
    chi2Growth: Infinity,
    excludedCells: 0,
    // Explicit zero-state: this placeholder is never returned (the
    // finite-chi2 guard below throws first); a winning cell sets
    // illustrative from its anchored result (false in profiled mode).
    illustrative: false,
    growthModelApproximate: GROWTH_MODEL_IS_APPROXIMATE,
  };
  for (let i = 0; i <= omGrid.omSteps; i++) {
    const omega_m0 = omGrid.omMin + ((omGrid.omMax - omGrid.omMin) * i) / omGrid.omSteps;
    let baoPart: BaoProfiledResult;
    let growthPart: Fsigma8ProfiledResult | Fsigma8AnchoredResult;
    try {
      baoPart = baoChi2Profiled(nu, omega_m0, "exchange");
      growthPart =
        growthMode === "anchored"
          ? fsigma8Chi2Anchored(nu, omega_m0, opts.sigma8Anchor, "exchange")
          : fsigma8Chi2Profiled(nu, omega_m0, "exchange");
    } catch (err) {
      if (err instanceof ExchangeBackgroundError || err instanceof GrowthDomainError) {
        excludedCells += 1;
        continue;
      }
      throw err;
    }
    const total = baoPart.chi2 + growthPart.chi2;
    // A non-finite total from finite-looking parts (e.g. Inf + -Inf,
    // or a NaN a future variant lets through) must count as an
    // excluded cell — silently never winning would hide it and a
    // later all-invalid grid would misreport excludedCells as 0.
    if (!Number.isFinite(total)) {
      excludedCells += 1;
      continue;
    }
    if (total < best.chi2) {
      best = {
        nu,
        omega_m0,
        beta: baoPart.beta,
        sigma8: growthPart.sigma8,
        chi2: total,
        chi2Bao: baoPart.chi2,
        chi2Growth: growthPart.chi2,
        excludedCells: 0,
        // Propagated from the winning cell's anchored result; in
        // profiled mode there is no anchor, hence false.
        // growthMode pins which union member growthPart is; the cast
        // narrows the union (declared type matches both producers).
        illustrative:
          growthMode === "anchored"
            ? (growthPart as Fsigma8AnchoredResult).illustrative
            : false,
        growthModelApproximate: GROWTH_MODEL_IS_APPROXIMATE,
      };
    }
  }
  if (!Number.isFinite(best.chi2)) {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: no finite chi2 at nu=${nu} (${excludedCells} out-of-domain cells excluded) — refusing an Infinity sentinel`,
    );
  }
  if (excludedCells > 0 && !opts.allowExcludedCells) {
    throw new RangeError(
      `exchangeBaoGrowthProfileAtNu: ${excludedCells} cells excluded at nu=${nu}; refusing a truncated-grid result — pass allowExcludedCells to accept it`,
    );
  }
  return { ...best, excludedCells };
}
