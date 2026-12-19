// DESI DR2 BAO likelihood (Gaussian, compressed distances) — pure functions.
//
// Data: official DESI DR2 all-tracer Gaussian BAO mean vector and covariance,
// DESI Collaboration (2025), arXiv:2503.14738, as distributed for likelihood
// use at https://github.com/CobayaSampler/bao_data/tree/master/desi_bao_dr2
// (retrieved 2026-11-07; sha256 by file:
// desi_gaussian_bao_ALL_GCcomb_mean.txt = 9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585
// desi_gaussian_bao_ALL_GCcomb_cov.txt = 252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509)
// Provenance: fixtures are byte-identical to CobayaSampler/bao_data at
// pinned commit bb0c1c9009dc76d1391300e169e8df38fd1096db;
// tests/fixtures/desi-manifest.json is the canonical digest record and
// the copies of the digests in this header, scripts/verify-desi-data.cjs,
// tests/prototypes/proto-bao.py and the regression suite are guarded
// against drift by an in-suite consistency test. `npm run verify:desi`
// re-verifies the fixtures offline; `--online` is a manual re-download
// check (never run by CI; see README).
// 13 measurements: DV/rd at z=0.295 and (DM/rd, DH/rd) pairs at
// z = 0.510 … 2.33. Row order follows the official mean file verbatim —
// including z=2.33, where the file itself lists DH before DM — and the
// regression tests compare every entry against the committed fixtures.
//
// Model side: with beta = c/(H0 * rd) every BAO prediction is linear in beta,
//   DM/rd = beta * int_0^z dz'/E(z'),  DH/rd = beta / E(z),
//   DV/rd = beta * (z * chi^2 / E(z))^(1/3),
// so chi2 can be profiled over beta analytically. BAO alone constrains only
// the combination H0*rd, never H0 or rd separately — no Boltzmann input is
// used or implied here.
//
// KEY STRUCTURAL FACT (exact degeneracy): for the conserved-matter H^2
// background with flatness, E^2(z; nu, Om) = Om'(1+z)^3 + (1 - Om') with
// Om' = Om/(1 - nu). The background is therefore *identical* to LCDM with a
// rescaled matter density: background distances (BAO, SNe) have exactly zero
// power to distinguish nu once (Om, beta) are free. nu is only constrained
// by probes sensitive to the physical matter density or its fraction — CMB
// (omega_m, rd) and growth (Om(a)/moved = (1-nu) * Om(a)/twin at fixed E(z);
// see growth.ts). The regression tests assert this degeneracy numerically.
// This module exists to make that statement quantitative and to serve as the
// BAO block of a joint likelihood, not to constrain nu by itself.
//
// Consumers & rollback: consumed by tests/physics-regression.test.cjs in
// this PR, and by the joint BAO+CMB block in stacked follow-up PR #2386
// (cmb.ts lands there, not in this PR). Nothing in the app UI path imports
// it. To disable/revert: drop the bao.ts import at the call site — the DR1
// CPL Gaussian in likelihood.ts is untouched by this module and remains
// the app-level BAO path.

import { computePredictions, exchangeEz, ExchangeBackgroundError, type BackgroundVariant } from "./theory";
import { adaptiveSimpson, choleskyDecompose, choleskySolve, isPhysicalChi2, quadraticForm } from "./numerics";

export type BaoKind = "DV" | "DM" | "DH";
export type BaoPoint = { z: number; kind: BaoKind; value: number };

export const DESI_DR2_BAO_POINTS: readonly BaoPoint[] = [
  { z: 0.29500000, kind: "DV", value: 7.94167639 },
  { z: 0.51000000, kind: "DM", value: 13.58758434 },
  { z: 0.51000000, kind: "DH", value: 21.86294686 },
  { z: 0.70600000, kind: "DM", value: 17.35069094 },
  { z: 0.70600000, kind: "DH", value: 19.45534918 },
  { z: 0.93400000, kind: "DM", value: 21.57563956 },
  { z: 0.93400000, kind: "DH", value: 17.64149464 },
  { z: 1.32100000, kind: "DM", value: 27.60085612 },
  { z: 1.32100000, kind: "DH", value: 14.17602155 },
  { z: 1.48400000, kind: "DM", value: 30.51190063 },
  { z: 1.48400000, kind: "DH", value: 12.81699964 },
  { z: 2.33, kind: "DH", value: 8.631545674846294 },
  { z: 2.33, kind: "DM", value: 38.988973961958784 },
];

export const DESI_DR2_BAO_COVARIANCE: readonly (readonly number[])[] = [
  [5.78998687e-03, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 2.83473742e-02, -3.26062007e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, -3.26062007e-02, 1.83928040e-01, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 3.23752442e-02, -2.37445646e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -2.37445646e-02, 1.11469198e-01, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 2.61732816e-02, -1.12938006e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -1.12938006e-02, 4.04183878e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 1.05336516e-01, -2.90308418e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -2.90308418e-02, 5.04233092e-02, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 5.83020277e-01, -1.95215562e-01, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -1.95215562e-01, 2.68336193e-01, 0.00000000e+00, 0.00000000e+00],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 1.02136194e-02, -2.31395216e-02],
  [0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, 0.00000000e+00, -2.31395216e-02, 2.82685779e-01],
];

// Runtime-immutable, not just type-level readonly: a caller mutating
// these arrays would silently corrupt the cached Cholesky factor below.
for (const p of DESI_DR2_BAO_POINTS) Object.freeze(p);
Object.freeze(DESI_DR2_BAO_POINTS);
for (const row of DESI_DR2_BAO_COVARIANCE) Object.freeze(row);
Object.freeze(DESI_DR2_BAO_COVARIANCE);

let cachedCholesky: number[][] | null = null;
function covarianceCholesky(): number[][] {
  if (cachedCholesky === null) {
    cachedCholesky = choleskyDecompose(DESI_DR2_BAO_COVARIANCE);
  }
  return cachedCholesky;
}

/**
 * The ONE background-domain classifier: returns the rejection kind
 * or null. baoDomainRejected (sampling precheck) and
 * validateBackgroundParams (typed throws) are both implemented in
 * terms of it, so the two paths cannot drift apart — editing the
 * domain is a one-place change here.
 */
function backgroundDomainIssue(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
): "range" | "twin" | "overflow" | null {
  if (!Number.isFinite(nu) || !(nu < 1) || !(omega_m0 > 0 && omega_m0 < 1)) return "range";
  if (variant === "exchange") {
    // Exchange validity is classified HERE, like everything else —
    // not discovered later by a throwing probe. With the BAO flat
    // closure (omega_lambda0 = 1 - omega_m0; exchangeE2 enforces
    // flatness on the throwing path) the exchange numerator
    // om*a^(-3(1-nu)) + ol - nu is monotone decreasing in a for
    // nu < 1, so its minimum on the data range sits at a = 1:
    // E^2 > 0 there is exactly om + ol - nu > 0. Written out
    // explicitly so a future closure change updates ONE place.
    const omega_lambda0 = 1 - omega_m0;
    if (!(omega_m0 + omega_lambda0 - nu > 0)) return "range";
    // Overflow edge: at very negative nu the matter term
    // a^(-3(1-nu)) overflows fp64 at data-range scale factors,
    // and exchangeE2 then throws ExchangeBackgroundError
    // (non-finite E^2) — the predicate must classify those
    // points identically (nu=-300 included), so finiteness at
    // a = 1/3.5 (z = 2.5, beyond the DR2 range) is required too.
    const numeratorAtDataEdge = omega_m0 * Math.pow(1 / 3.5, -3 * (1 - nu)) + omega_lambda0 - nu;
    // "overflow" is its own kind: sampling rejects it, but the
    // throwing validator must NOT range-throw it — scan paths
    // count such cells as excluded via the per-cell
    // ExchangeBackgroundError, which is their documented
    // contract.
    if (!Number.isFinite(numeratorAtDataEdge)) return "overflow";
    return null;
  }
  // The twin region exists only for the conserved variant.
  if (isTwinExcluded(nu, omega_m0)) return "twin";
  return null;
}

/** Sampling-domain predicate: true when the point is a sampling rejection. */
export function baoDomainRejected(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
): boolean {
  return backgroundDomainIssue(nu, omega_m0, variant) !== null;
}

// Test-only data override: the degenerate-denominator and
// corrupt-beta guards cannot be reached with the real (SPD,
// positive) DR2 data, so tests drive the PRODUCTION guards through
// a replaced data/covariance set instead of injected throws.
// Refused under NODE_ENV=production; never valid in a browser
// (no process global → the guard throws).
type BaoDataOverride = {
  points: readonly BaoPoint[];
  covariance: readonly (readonly number[])[];
  cholesky: number[][] | null;
};
let baoDataOverride: BaoDataOverride | null = null;
function activePoints(): readonly BaoPoint[] {
  return baoDataOverride ? baoDataOverride.points : DESI_DR2_BAO_POINTS;
}
function activeCholesky(): number[][] {
  if (baoDataOverride) {
    if (baoDataOverride.cholesky === null) {
      baoDataOverride.cholesky = choleskyDecompose(baoDataOverride.covariance);
    }
    return baoDataOverride.cholesky;
  }
  return covarianceCholesky();
}
// Single two-factor gate for EVERY BAO test hook (data override AND
// cache hooks): NODE_ENV on the explicit ALLOW-LIST {"test",
// "development"} AND the IC_ALLOW_TEST_HOOKS=1 marker. Anything else
// — unset, "production", "staging", a typo — refuses: a denylist
// ("!= production") fails open on every value nobody enumerated.
function assertBaoTestHooksEnabled(name: string): void {
  // Browser refusal comes FIRST: a bundled browser build with a
  // process polyfill could otherwise satisfy the env factors
  // below and enable the data override outside any test runner.
  if (typeof (globalThis as { window?: unknown }).window !== "undefined") {
    throw new Error(`${name}: refused in a browser build (test hooks are server/test-only)`);
  }
  const env = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env;
  const allowed = env !== undefined
    && (env.NODE_ENV === "test" || env.NODE_ENV === "development")
    && env.IC_ALLOW_TEST_HOOKS === "1";
  if (!allowed) {
    throw new Error(
      `${name}: refused outside a test environment (requires NODE_ENV in {"test", "development"} AND IC_ALLOW_TEST_HOOKS=1)`,
    );
  }
}

export function __setBaoDataOverrideForTests(
  data: { points: readonly BaoPoint[]; covariance: readonly (readonly number[])[] } | null,
): void {
  assertBaoTestHooksEnabled("__setBaoDataOverrideForTests");
  baoDataOverride = data ? { points: data.points, covariance: data.covariance, cholesky: null } : null;
}

/**
 * The (nu, Om) cell lies in the non-positive-Lambda-twin region
 * (Om/(1-nu) >= 1). This is a MODELING exclusion, not a numerical
 * failure: E^2 stays positive there, but the LCDM twin the degeneracy
 * analysis is built on would need Lambda <= 0. The boundary Om = 1-nu
 * exactly (twin Om' = 1, Lambda' = 0, an Einstein-de Sitter twin) is
 * physically allowed but is EXCLUDED with the region: the twin domain
 * is the open interval Om' in (0, 1), and one closed predicate
 * (isTwinExcluded) is used at every entry point so the boundary is
 * treated identically everywhere. Single-point entry points throw it;
 * baoScanBest catches it per cell and excludes the cell (counted in
 * BaoScanBest.excludedCells) instead of aborting the scan.
 */
export class TwinDomainError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "TwinDomainError";
    Object.setPrototypeOf(this, TwinDomainError.prototype);
  }
}

/**
 * The analytic beta profile is degenerate at this point (non-positive
 * or non-finite q^T C^-1 q from the MODEL vector). Typed so the
 * sampling-safe wrapper can classify it by `instanceof` instead of
 * matching message text; still a RangeError for existing catchers.
 * The sampling wrapper maps this to chi2 = +Infinity (a rejection).
 */
export class BaoProfileDegeneracyError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "BaoProfileDegeneracyError";
    Object.setPrototypeOf(this, BaoProfileDegeneracyError.prototype);
  }
}

/**
 * The DATA side of the profile is corrupt: with a finite positive
 * q^T C^-1 q, a non-finite q^T C^-1 d or a non-positive/non-finite
 * beta = c/(H0 rd) can only arise from a corrupted data vector or
 * covariance, never from model parameters. Deliberately NOT a
 * BaoProfileDegeneracyError: the sampling-safe wrapper must rethrow
 * it loudly instead of silently treating corrupt data as a sampling
 * rejection.
 */
export class BaoDataIntegrityError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "BaoDataIntegrityError";
    Object.setPrototypeOf(this, BaoDataIntegrityError.prototype);
  }
}

/**
 * The single twin-exclusion predicate, used by every entry point
 * (validateBackgroundParams, baoChi2ProfiledOrInfinity's precheck and
 * baoScanBest's fail-fast precheck): editing the sampling prior is a
 * one-place change. Closed at the boundary: Om = 1 - nu (twin
 * Lambda' = 0) counts as excluded — see TwinDomainError.
 */
export function isTwinExcluded(nu: number, omega_m0: number): boolean {
  return !(1 - nu > omega_m0);
}

function validateBackgroundParams(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
  allowTwinRegion = false,
): void {
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(
      `bao: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`,
    );
  }
  // The background divides by (1 - nu) and assumes flatness OL = 1 - Om:
  // fail closed instead of flowing NaN through the distance integrals.
  // Implemented via the shared classifier (backgroundDomainIssue)
  // so this typed-throw path and the sampling precheck cannot drift.
  const issue = backgroundDomainIssue(nu, omega_m0, variant);
  if (issue === "range") {
    throw new RangeError(
      `bao: requires finite nu < 1 and 0 < omega_m0 < 1 (got nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  // Twin-region policy: the non-positive-Lambda twin region is a
  // conserved-variant concept (the exchange background has no twin
  // constraint; exchangeE2 guards E^2 > 0). E^2 stays positive for
  // z >= 0 even when Om/(1-nu) >= 1, so BAO distances remain defined;
  // the region is excluded BY DEFAULT because downstream consumers
  // assume a physical twin density in (0,1). baoScanBest and
  // baoChi2Profiled opt in explicitly via allowTwinRegion
  // (baoChi2ProfiledOrInfinity does not: rejecting the region is its
  // purpose). Classification via the shared backgroundDomainIssue.
  if (variant === "exchange") {
    // Entry-level exchange domain probe: E^2 > 0 at z=0 and at
    // every ACTIVE dataset redshift (the same points the
    // integration uses), so bad params fail here, not mid-scan.
    // Goes through the cached backgroundEz closure (keyed by
    // nu/Om/variant below), so repeated per-cell validation in a
    // scan reuses one closure instead of rebuilding it per call.
    const Ez = backgroundEz(nu, omega_m0, "exchange");
    for (const z of [0, ...activePoints().map((p) => p.z)]) Ez(z);
  }
  if (variant === "conserved" && !allowTwinRegion && issue === "twin") {
    throw new TwinDomainError(
      `bao: twin density Om/(1-nu) >= 1 (non-positive-Lambda twin region, boundary Lambda'=0 included; got nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
}

// Shared-state contract: the Ez/chi caches below are process-global and
// shared by every caller (including concurrent/async ones — JS is
// single-threaded, so no torn reads, but eviction pressure is shared and
// clearBaoCaches() affects all callers). Entries are pure functions of
// their keys, so sharing can only cost recomputation, never correctness.
// computePredictions closures are cheap but rebuilt per call; scans
// evaluate thousands of (nu, omega_m0) cells, so cache Ez per cell key.
// Both caches are size-capped with oldest-first eviction (Map insertion
// order), so long MCMC/analysis processes cannot leak unboundedly and a
// mid-scan overflow costs one recomputation, not a wholesale flush.
// Memory bound: <= 4096 Ez closures + <= 4096 chi numbers. clearBaoCaches()
// lets tests drop the shared state explicitly.
let CACHE_CAP = 4096;
const ezCache = new Map<string, (z: number) => number>();
const chiCache = new Map<string, number>();
/** Test hook: override the cache cap (returns the previous value).
 * Lowering the cap trims both caches oldest-first to the new bound so the
 * stated memory bound holds immediately, not on the next insertion. This
 * mutates module-global state by design (the caches are shared); callers
 * MUST restore the previous cap in a finally block (the regression tests
 * do) so a throwing test cannot leave later ones under a tiny cap. */
export function setBaoCacheCapForTests(cap: number): () => void {
  assertBaoTestHooksEnabled("setBaoCacheCapForTests");
  if (!Number.isInteger(cap) || cap < 1) {
    throw new RangeError(`setBaoCacheCapForTests: cap must be a positive integer (got ${cap})`);
  }
  const prev = CACHE_CAP;
  CACHE_CAP = cap;
  for (const cache of [ezCache, chiCache]) {
    while (cache.size > CACHE_CAP) {
      cache.delete(cache.keys().next().value as string);
    }
  }
  // Return a restore closure (not the bare previous value): the
  // mutation cannot outlive the caller without an explicit action.
  let restored = false;
  return () => {
    if (!restored) {
      CACHE_CAP = prev;
      restored = true;
    }
  };
}
export function clearBaoCaches(): void {
  assertBaoTestHooksEnabled("clearBaoCaches");
  ezCache.clear();
  chiCache.clear();
}
/** Non-API test hooks (grouped; production callers must not use).
 * The failure-branch tests drive the real guards through
 * __setBaoDataOverrideForTests (above); there is deliberately no
 * fault-injection hook that throws from production code. */
export const __testHooks = {
  setBaoCacheCapForTests,
  clearBaoCaches,
  baoCacheSizes,
  __setBaoDataOverrideForTests,
} as const;

/** Test/diagnostic hook: current cache occupancy (bounds asserted in tests). */
export function baoCacheSizes(): { ez: number; chi: number } {
  assertBaoTestHooksEnabled("baoCacheSizes");
  return { ez: ezCache.size, chi: chiCache.size };
}
function cacheSet<K, V>(cache: Map<K, V>, key: K, value: V): void {
  // Re-inserting an existing key only refreshes its value; never evict an
  // unrelated live entry for a key that is already present.
  if (!cache.has(key) && cache.size >= CACHE_CAP) {
    const oldest = cache.keys().next().value as K;
    cache.delete(oldest);
  }
  cache.set(key, value);
}
function backgroundEz(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
): (z: number) => number {
  const key = `${nu}|${omega_m0}|${variant}`;
  let Ez = ezCache.get(key);
  if (Ez === undefined) {
    const omega_lambda0 = 1 - omega_m0;
    Ez =
      variant === "exchange"
        ? (z: number) => exchangeEz(z, nu, omega_m0, omega_lambda0)
        : computePredictions({ nu, omega_m0, omega_lambda0 }).Ez;
    cacheSet(ezCache, key, Ez);
  }
  return Ez;
}

/**
 * Validate the variant positional. A boolean third argument (the
 * pre-#2388 allowTwinRegion position) FAILS CLOSED with a named
 * error — silently reinterpreting it as conserved+allowTwin
 * would hide caller bugs, and every entry point in this module
 * now takes the same (variant, allowTwinRegion) pair.
 */
function normalizeVariantArgs(
  fnName: string,
  variant: BackgroundVariant,
  allowTwinRegion: boolean,
): { variant: BackgroundVariant; allowTwinRegion: boolean } {
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(
      `${fnName}: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)}); a boolean third argument is not accepted — pass the variant string and allowTwinRegion as the fourth argument`,
    );
  }
  // A truthy non-boolean ("yes" from a JS caller) must not silently
  // opt into the twin region — same strictness as the opts-object
  // validation in the scan entry points.
  if (typeof allowTwinRegion !== "boolean") {
    throw new RangeError(
      `${fnName}: allowTwinRegion must be a boolean (got ${JSON.stringify(allowTwinRegion)})`,
    );
  }
  return { variant, allowTwinRegion };
}

/** Dimensionless BAO predictions at beta = 1, in DESI_DR2_BAO_POINTS order. */
export function baoUnitPredictions(nu: number, omega_m0: number): number[];
export function baoUnitPredictions(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant,
  allowTwinRegion?: boolean,
): number[];
export function baoUnitPredictions(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
  allowTwinRegion = false,
): number[] {
  const args = normalizeVariantArgs("baoUnitPredictions", variant, allowTwinRegion);
  validateBackgroundParams(nu, omega_m0, args.variant, args.allowTwinRegion);
  return baoUnitPredictionsInternal(nu, omega_m0, args.variant);
}

// PRECONDITION: (nu, omega_m0) already passed
// validateBackgroundParams at the calling boundary (every caller —
// baoUnitPredictions, baoChi2ProfiledInternal — validates exactly
// once per public call). Do not re-validate here: validation is
// the shared parameter-range/twin classifier only (there is no
// E(z) probe), and re-running it per internal call would duplicate
// boundary work for no new information.
function baoUnitPredictionsInternal(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant,
): number[] {
  const pred = { Ez: backgroundEz(nu, omega_m0, variant) };
  // chi values are cached per (nu, omega_m0, variant, z) across calls so a
  // scan over shared redshifts evaluates each adaptive-Simpson integral once.
  const chi = (z: number): number => {
    const key = `${nu}|${omega_m0}|${variant}|${z}`;
    let v = chiCache.get(key);
    if (v === undefined) {
      v = adaptiveSimpson((zp) => 1 / pred.Ez(zp), 0, z, 1e-12);
      cacheSet(chiCache, key, v);
    }
    return v;
  };
  return activePoints().map((p) => {
    switch (p.kind) {
      case "DM":
        return chi(p.z);
      case "DH":
        return 1 / pred.Ez(p.z);
      case "DV":
        return Math.cbrt((p.z * chi(p.z) ** 2) / pred.Ez(p.z));
      default:
        // Unreachable for typed callers; a malformed runtime kind must
        // fail closed here, not flow into the profile as NaN.
        throw new RangeError(`baoUnitPredictions: unknown BAO kind ${JSON.stringify(p.kind)} at z=${p.z}`);
    }
  });
}

export type BaoProfiledResult = { chi2: number; beta: number };

/**
 * chi2 of the DR2 BAO Gaussian at (nu, omega_m0), profiled analytically
 * over beta = c/(H0*rd): beta_hat = (q^T C^-1 d)/(q^T C^-1 q).
 * `allowTwinRegion` mirrors the baoScanBest option of the same name
 * (default false: twin-region points throw TwinDomainError), so a
 * single-point evaluation can mirror a scan cell-for-cell.
 */
export function baoChi2Profiled(nu: number, omega_m0: number): BaoProfiledResult;
export function baoChi2Profiled(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant,
  allowTwinRegion?: boolean,
): BaoProfiledResult;
export function baoChi2Profiled(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
  allowTwinRegion = false,
): BaoProfiledResult {
  const args = normalizeVariantArgs("baoChi2Profiled", variant, allowTwinRegion);
  return baoChi2ProfiledInternal(nu, omega_m0, args.variant, args.allowTwinRegion);
}

/** Sampling-safe wrapper: returns +Infinity chi2 for out-of-domain
 * points instead of throwing, so an MCMC step crossing Om = 1-nu is
 * down-weighted, not aborted. PRIOR SEMANTICS (explicit): for
 * sampling use this imposes a hard prior truncating the parameter
 * space at Om = 1-nu (and at the other domain bounds) — the twin
 * region gets zero posterior mass by construction, which is correct
 * only when that truncation is the intended prior. By design it has
 * no allowTwinRegion option: the twin region IS one of the
 * rejections it exists to absorb.
 * `variant` selects the background (default conserved); exchange
 * domain failures (ExchangeBackgroundError, e.g. E^2 <= 0) are
 * likewise mapped to the +Infinity rejection. */
export function baoChi2ProfiledOrInfinity(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
  allowTwinRegion = false,
): BaoProfiledResult {
  // Single validated path: domain precheck returns the rejected
  // likelihood (beta NaN so the sentinel cannot be read as a
  // measurement). A degenerate profile, a twin-region point, or an
  // exchange-domain failure is likewise a sampling rejection;
  // anything else (a corrupted data vector raising
  // BaoDataIntegrityError, non-SPD data failing the Cholesky
  // factorization, ...) propagates loudly. Corrupt data must never
  // masquerade as a sampling rejection. An unknown variant string
  // (incl. a stray legacy boolean) is a caller bug, never a silent
  // conserved fallback: normalized-or-thrown here (boolean rejected
  // — this wrapper never had a boolean third argument).
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(
      `baoChi2ProfiledOrInfinity: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`,
    );
  }
  if (typeof allowTwinRegion !== "boolean") {
    throw new RangeError(
      "baoChi2ProfiledOrInfinity: allowTwinRegion must be a boolean (got " + JSON.stringify(allowTwinRegion) + ")",
    );
  }
  // ONE shared predicate with the throwing path (variant-aware:
  // the twin term applies to the conserved variant only).
  // TRUNCATION, named at the call site: the twin region is
  // rejected by default; allowTwinRegion: true evaluates it.
  const issue = backgroundDomainIssue(nu, omega_m0, variant);
  if (issue === "range" || issue === "overflow" || (issue === "twin" && !allowTwinRegion)) {
    return { chi2: Infinity, beta: Number.NaN };
  }
  try {
    return baoChi2Profiled(nu, omega_m0, variant, allowTwinRegion);
  } catch (err) {
    // No TwinDomainError arm: the precheck above decides twin
    // exclusion deterministically through the same classifier
    // the throwing path uses, so a twin point cannot reach this
    // catch. (ExchangeBackgroundError CAN: data-override points
    // may sit outside exchangeE2's z/flatness domain.)
    if (
      err instanceof BaoProfileDegeneracyError ||
      err instanceof ExchangeBackgroundError
    ) {
      return { chi2: Infinity, beta: Number.NaN };
    }
    throw err;
  }
}

function baoChi2ProfiledInternal(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant,
  allowTwinRegion: boolean,
): BaoProfiledResult {
  validateBackgroundParams(nu, omega_m0, variant, allowTwinRegion);
  const d = activePoints().map((p) => p.value);
  // Data integrity FIRST, before any solve consumes d: a
  // non-positive or non-finite datum is corruption
  // (BaoDataIntegrityError) — including NaN/Infinity, which
  // choleskySolve would otherwise surface as a bare RangeError.
  if (!d.every((v) => Number.isFinite(v) && v > 0)) {
    throw new BaoDataIntegrityError(
      `baoChi2Profiled: data vector is not componentwise positive and finite (corrupted data; nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  const L = activeCholesky();
  const q = baoUnitPredictionsInternal(nu, omega_m0, variant);
  const cinvQ = choleskySolve(L, q);
  const cinvD = choleskySolve(L, d);
  let qCinvD = 0;
  let qCinvQ = 0;
  for (let i = 0; i < q.length; i++) {
    qCinvD += q[i] * cinvD[i];
    qCinvQ += q[i] * cinvQ[i];
  }
  // Model-side degeneracy: q (the model vector) is orthogonal to or
  // outside the covariance metric. A sampling rejection.
  if (!(qCinvQ > 0) || !Number.isFinite(qCinvQ)) {
    throw new BaoProfileDegeneracyError(
      `baoChi2Profiled: degenerate profile denominator qCinvQ=${qCinvQ} (nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  // Data-side corruption: with qCinvQ finite and positive, qCinvD can
  // only be non-finite if the data vector/covariance is corrupted.
  if (!Number.isFinite(qCinvD)) {
    throw new BaoDataIntegrityError(
      `baoChi2Profiled: non-finite qCinvD=${qCinvD} with finite qCinvQ=${qCinvQ} — data vector or covariance corrupted (nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  const beta = qCinvD / qCinvQ;
  // beta classification is derived from the ACTIVE data on every
  // call (cinvD is already computed above; the checks are O(n)):
  //  - sign precondition established (d > 0, C^-1 d > 0, q > 0 —
  //    true for the shipped DR2 set, also pinned in the suite):
  //    qCinvD > 0 is then arithmetic, so beta <= 0 can only mean
  //    numeric corruption -> BaoDataIntegrityError;
  //  - otherwise (a legitimate future dataset whose C^-1 d has
  //    mixed signs): beta <= 0 is an ordinary profile rejection
  //    -> BaoProfileDegeneracyError (Infinity via the wrapper).
  // beta is necessarily finite here (qCinvQ finite > 0 and
  // qCinvD finite are both enforced above); the only live
  // distinction is the sign precondition.
  if (!(beta > 0)) {
    const signPrecondition = cinvD.every((v) => v > 0) && q.every((v) => v > 0);
    if (signPrecondition) {
      throw new BaoDataIntegrityError(
        `baoChi2Profiled: unphysical beta=${beta} (beta = c/(H0 rd) must be > 0; data vector or covariance corrupted; nu=${nu}, omega_m0=${omega_m0})`,
      );
    }
    throw new BaoProfileDegeneracyError(
      `baoChi2Profiled: non-positive profiled beta=${beta} for a dataset without the C^-1 d sign precondition (nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  const residual = d.map((di, i) => di - beta * q[i]);
  const chi2 = quadraticForm(L, residual);
  // Final-result finiteness check: a Gaussian chi2 is finite and
  // non-negative by construction; anything else means the data or
  // covariance was corrupted in a way the intermediate guards did
  // not catch. (-0 from an exact fit is fine; NaN fails isFinite.)
  if (!isPhysicalChi2(chi2)) {
    throw new BaoDataIntegrityError(
      `baoChi2Profiled: non-physical chi2=${chi2} (nu=${nu}, omega_m0=${omega_m0}) — data vector or covariance corrupted`,
    );
  }
  return { chi2, beta };
}

/** chi2 at fixed beta = c/(H0*rd) (for joint fits where rd is computed).
 * Validates ALL its inputs at its own boundary (nu/omega_m0 domain is
 * checked here, not only inside baoUnitPredictions; the twin-region
 * rejection likewise surfaces as this function's RangeError).
 * Domain note: although late-time distances alone are defined for
 * any finite nu < 1, this entry point enforces the same
 * -0.5 <= nu < 1 domain as every early-universe entry point in the
 * stack (early.ts/cmb.ts): its only purpose is joint fits where rd
 * comes from those formulas, and a direct caller must not be able
 * to evaluate the joint block outside the joint domain. */
export function baoChi2AtBeta(
  nu: number,
  omega_m0: number,
  beta: number,
  variant: BackgroundVariant = "conserved",
): number {
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(
      `baoChi2AtBeta: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`,
    );
  }
  if (!Number.isFinite(nu) || !(nu < 1) || nu < -0.5 || !(omega_m0 > 0 && omega_m0 < 1)) {
    throw new RangeError(
      `baoChi2AtBeta: requires finite -0.5 <= nu < 1 and 0 < omega_m0 < 1 (got nu=${nu}, omega_m0=${omega_m0})`,
    );
  }
  if (!Number.isFinite(beta) || !(beta > 0)) {
    throw new RangeError(`baoChi2AtBeta: beta must be finite and > 0 (got ${beta})`);
  }
  const L = activeCholesky();
  const q = baoUnitPredictions(nu, omega_m0, variant);
  const residual = activePoints().map((p, i) => p.value - beta * q[i]);
  const chi2 = quadraticForm(L, residual);
  // Same fail-closed physical-chi2 contract as the profiled path
  // (shared isPhysicalChi2 predicate).
  if (!isPhysicalChi2(chi2)) {
    throw new BaoDataIntegrityError(
      `baoChi2AtBeta: non-physical chi2=${chi2} (nu=${nu}, omega_m0=${omega_m0}, beta=${beta}) — data vector or covariance corrupted`,
    );
  }
  return chi2;
}

export type BaoScanBest = BaoProfiledResult & {
  nu: number;
  omega_m0: number;
  /**
   * True when another nu slice's minimum lies within tieToleranceChi2
   * (default 0.05, far below 1-sigma dChi2 = 1) of the best. The flag
   * covers the NU axis only (slice minima): on a single-nu scan it is
   * always false and says nothing about ties along Om. This is the
   * generic case on the exactly flat conserved profile (residual spread
   * is Om-grid discretization, measured 1e-4..1e-1 depending on omSteps),
   * where the returned argmin nu carries no information: quote chi2
   * values instead. The flag is grid-dependent by construction — with a
   * fine Om grid the discretization spread can fall below any fixed
   * window; pass tieToleranceChi2 explicitly when comparing across grids.
   */
  argminIsTie: boolean;
  /** Spread of per-nu slice minima above the best (max - best). On the
   * exactly flat conserved profile this is pure Om-grid discretization;
   * quote it alongside argminIsTie so a discretization-scale spread is
   * not read as a nu measurement. 0 on a single-nu scan. */
  chi2Spread: number;
  /** Cells excluded as non-positive-Lambda-twin region (TwinDomainError); 0 on physical grids. */
  excludedCells: number;
  /** nu slices whose every cell was excluded (no finite slice minimum);
   * chi2Spread/argminIsTie range over finite slice minima only. */
  emptySlices: number;
  /** nu slices with SOME excluded cells: their minima are over a
   * truncated Om range and are excluded from tie/spread statistics. */
  truncatedSlices: number;
  /** nu slices that DID enter the tie/spread statistics (finite
   * minimum, not truncated), so callers can see how many slices the
   * chi2Spread/argminIsTie actually range over without re-deriving
   * total-minus-parts. Total slices = included + truncated + empty. */
  includedSlices: number;
};

/**
 * Coarse deterministic grid argmin of the profiled chi2 (inclusive bounds).
 * nuSteps/omSteps count *intervals* (nodes = steps + 1 per axis). A
 * degenerate axis (min === max) evaluates the single node; its steps
 * value is ignored for stepping but must still be a non-negative integer. The returned
 * (nu, omega_m0) is a grid node; check argminIsTie before quoting nu.
 * Bounds are validated up front (finite, ordered, nuMax < 1, Om range in
 * (0,1)). Cells in the non-positive-Lambda-twin region are excluded and
 * counted in excludedCells; the DEFAULT is then fail-closed: if any
 * grid node would be excluded the scan THROWS BEFORE evaluating any
 * cell (a truncated-region best fit is too easy to misread) — pass
 * allowExcludedCells to accept the physical-part result explicitly.
 * Single-point entry
 * points throw TwinDomainError for such parameters instead; MCMC
 * samplers should use baoChi2ProfiledOrInfinity.
 *
 * TIED ARGMIN (the common case, not an edge case): the conserved
 * profile is exactly flat in nu (the twin degeneracy), so any
 * nu-spanning conserved scan ties and THROWS by default. Callers
 * scanning nu on the conserved variant must opt in and then read
 * chi2 (never the tied argmin nu):
 *
 *   const r = baoScanBest({ nuMin: -0.05, nuMax: 0.10, nuSteps: 30,
 *     omMin: 0.20, omMax: 0.45, omSteps: 50, allowTiedArgmin: true });
 *   r.chi2;         // ~10.27 — meaningful
 *   r.argminIsTie;  // true — do not quote r.nu
 *   r.chi2Spread;   // flatness across slices
 */
export function baoScanBest(opts: {
  nuMin: number;
  nuMax: number;
  nuSteps: number;
  omMin: number;
  omMax: number;
  omSteps: number;
  /** Chi2 window for argminIsTie (default 0.05). Must be finite and >= 0. */
  tieToleranceChi2?: number;
  /** Include non-positive-Lambda-twin cells (Om/(1-nu) >= 1,
   * conserved variant) instead of excluding them. Default false:
   * excluded (counted in excludedCells). E(z) is finite there for
   * z >= 0, but every downstream consumer in this stack assumes a
   * physical twin. */
  allowTwinRegion?: boolean;
  /** Accept a best fit computed over a scan with excluded cells
   * (default false: fail closed rather than return a silent
   * truncated-region result). */
  allowExcludedCells?: boolean;
  /** A tied argmin (argminIsTie) THROWS by default: the returned nu
   * would be an arbitrary grid node. Pass true to receive the tied
   * result explicitly (then quote chi2/chi2Spread, never nu). */
  allowTiedArgmin?: boolean;
  variant?: BackgroundVariant;
}): BaoScanBest {
  if (opts.variant !== undefined && opts.variant !== "conserved" && opts.variant !== "exchange") {
    throw new RangeError(
      `baoScanBest: opts.variant must be "conserved" or "exchange" (got ${JSON.stringify(opts.variant)})`,
    );
  }
  for (const flag of ["allowTwinRegion", "allowExcludedCells", "allowTiedArgmin"] as const) {
    if (opts[flag] !== undefined && typeof opts[flag] !== "boolean") {
      throw new RangeError(`baoScanBest: opts.${flag} must be a boolean (got ${JSON.stringify(opts[flag])})`);
    }
  }
  const tieTol = opts.tieToleranceChi2 ?? 0.05;
  if (!Number.isFinite(tieTol) || tieTol < 0) {
    throw new RangeError(`baoScanBest: tieToleranceChi2 must be finite and >= 0 (got ${tieTol})`);
  }
  for (const [name, bounds] of [["nu", [opts.nuMin, opts.nuMax]], ["om", [opts.omMin, opts.omMax]]] as const) {
    if (!bounds.every(Number.isFinite) || bounds[0] > bounds[1]) {
      throw new RangeError(`baoScanBest: ${name} bounds must be finite with min <= max (got ${bounds})`);
    }
  }
  // Physical admissibility of the scan RANGE comes from the ONE
  // classifier, evaluated at the range corners (bounds are finite
  // with min <= max by the check above, and "range" is monotone in
  // nu and in the omega extremes, so the corners decide). Twin
  // exclusion is NOT a range error here — it has its own precheck
  // and opt-ins below.
  if (
    backgroundDomainIssue(opts.nuMax, opts.omMin) === "range" ||
    backgroundDomainIssue(opts.nuMax, opts.omMax) === "range"
  ) {
    throw new RangeError(
      `baoScanBest: scan range outside the background domain (nu < 1 and 0 < omega_m0 < 1 required; got nu in [${opts.nuMin}, ${opts.nuMax}], omega_m0 in [${opts.omMin}, ${opts.omMax}])`,
    );
  }
  for (const [name, steps, degenerate] of [
    ["nuSteps", opts.nuSteps, opts.nuMax === opts.nuMin],
    ["omSteps", opts.omSteps, opts.omMax === opts.omMin],
  ] as const) {
    // Degenerate axes ignore the steps VALUE but still require a
    // non-negative integer (a fractional/negative steps almost always
    // signals a caller bug, e.g. swapped min/max).
    if (!Number.isInteger(steps) || steps < (degenerate ? 0 : 1)) {
      throw new RangeError(`baoScanBest: ${name} must be a non-negative integer (>= 1 unless the axis is degenerate) (got ${steps})`);
    }
    // Documented work bound: a scan is O(nuSteps x omSteps) profiled
    // evaluations; refuse accidental multi-million-cell hangs. The
    // per-axis cap applies only to non-degenerate axes (a degenerate
    // axis ignores its steps value entirely).
    if (!degenerate && steps > 2000) {
      throw new RangeError(`baoScanBest: ${name} must be <= 2000 (got ${steps})`);
    }
  }
  // Total-cell work bound: per-axis caps alone still allow 4M cells.
  const cellEstimate = (opts.nuMax === opts.nuMin ? 1 : opts.nuSteps + 1) * (opts.omMax === opts.omMin ? 1 : opts.omSteps + 1);
  if (cellEstimate > 25_000) {
    throw new RangeError(`baoScanBest: scan of ~${cellEstimate} cells exceeds the 25000-cell work bound (~1-3 ms per cell: seven adaptive-Simpson distance integrals)`);
  }
  const nuCount = opts.nuMax === opts.nuMin ? 0 : opts.nuSteps;
  const omCount = opts.omMax === opts.omMin ? 0 : opts.omSteps;
  const at = (min: number, max: number, i: number, count: number) =>
    count === 0 ? min : min + ((max - min) * i) / count;
  // Fail-fast twin precheck (conserved variant only — the twin region
  // is not an exchange exclusion): exclusion is a pure function of
  // the node coordinates (omega_m0 >= 1 - nu, the same predicate as
  // validateBackgroundParams), so when excluded cells are not accepted
  // there is no reason to evaluate thousands of cells before throwing.
  if (
    (opts.variant ?? "conserved") === "conserved" &&
    !opts.allowExcludedCells &&
    !(opts.allowTwinRegion ?? false)
  ) {
    for (let i = 0; i <= nuCount; i++) {
      const nu = at(opts.nuMin, opts.nuMax, i, nuCount);
      for (let j = 0; j <= omCount; j++) {
        const omega_m0 = at(opts.omMin, opts.omMax, j, omCount);
        if (isTwinExcluded(nu, omega_m0)) {
          throw new RangeError(
            `baoScanBest: scan cells were excluded (non-positive-Lambda twin region), first at nu=${nu}, omega_m0=${omega_m0}; ` +
              `refusing a truncated-region best fit — narrow the scan or pass allowExcludedCells to accept it explicitly`,
          );
        }
      }
    }
  }
  let excludedCells = 0;
  let bestSlice = -1;
  let best: BaoScanBest = {
    chi2: Infinity, beta: 0, nu: opts.nuMin, omega_m0: opts.omMin,
    argminIsTie: false, chi2Spread: 0, excludedCells: 0, emptySlices: 0, truncatedSlices: 0, includedSlices: 0,
  };
  const sliceMin: number[] = [];
  const sliceTruncated: boolean[] = [];
  for (let i = 0; i <= nuCount; i++) {
    const nu = at(opts.nuMin, opts.nuMax, i, nuCount);
    let sliceBest = Infinity;
    let sliceExcluded = 0;
    for (let j = 0; j <= omCount; j++) {
      const omega_m0 = at(opts.omMin, opts.omMax, j, omCount);
      let r: BaoProfiledResult;
      try {
        r = baoChi2ProfiledInternal(nu, omega_m0, opts.variant ?? "conserved", opts.allowTwinRegion ?? false);
      } catch (err) {
        // Modeling-exclusion cells for BOTH variants: conserved twin
        // region (TwinDomainError) and exchange domain failures
        // (ExchangeBackgroundError) count as excluded, never abort.
        if (err instanceof TwinDomainError || err instanceof ExchangeBackgroundError) {
          excludedCells++;
          sliceExcluded++;
          continue;
        }
        throw err;
      }
      if (r.chi2 < sliceBest) sliceBest = r.chi2;
      if (r.chi2 < best.chi2) {
        // Record the winning slice NOW (index i), never re-derive it
        // by value lookup later: on a degenerate-axis scan sliceMin
        // can hold repeated/borderline values, and indexOf could
        // pick a different slice than the cell that won.
        best = { ...r, nu, omega_m0, argminIsTie: false, chi2Spread: 0, excludedCells: 0, emptySlices: 0, truncatedSlices: 0, includedSlices: 0 };
        bestSlice = i;
      }
    }
    sliceMin.push(sliceBest);
    sliceTruncated.push(sliceExcluded > 0 && Number.isFinite(sliceBest));
  }
  best.excludedCells = excludedCells;
  best.emptySlices = sliceMin.filter((m) => !Number.isFinite(m)).length;
  best.truncatedSlices = sliceTruncated.filter(Boolean).length;
  best.includedSlices = sliceMin.filter((m, i) => Number.isFinite(m) && !sliceTruncated[i]).length;
  // (No post-scan excludedCells throw: with allowTwinRegion=false
  // the fail-fast precheck above already refused any grid touching
  // the twin region, and with allowTwinRegion=true no cell is
  // excluded — a second branch here would be unreachable. The
  // all-excluded case is caught by the finite-chi2 check below.)
  if (!Number.isFinite(best.chi2)) {
    throw new RangeError(
      `baoScanBest: no finite chi2 on the grid (nu [${opts.nuMin}, ${opts.nuMax}], omega_m0 [${opts.omMin}, ${opts.omMax}])`,
    );
  }
  best.argminIsTie = sliceMin.some((m, i) => i !== bestSlice && !sliceTruncated[i] && m <= best.chi2 + tieTol);
  let maxSlice = -Infinity;
  sliceMin.forEach((m, i) => { if (!sliceTruncated[i] && Number.isFinite(m) && m > maxSlice) maxSlice = m; });
  // Spread ranges over the same included (non-truncated, finite)
  // slice set as argminIsTie. If the winning cell sits in a truncated
  // slice (possible only with allowExcludedCells), its chi2 can be
  // below every included slice minimum, which would make the raw
  // difference negative; clamp at 0 — truncatedSlices > 0 flags that
  // the spread then understates the true range.
  best.chi2Spread = maxSlice > -Infinity ? Math.max(0, maxSlice - best.chi2) : 0;
  if (best.argminIsTie && opts.allowTiedArgmin !== true) {
    throw new RangeError(
      `baoScanBest: argmin nu is tied within tieToleranceChi2=${tieTol} (chi2Spread=${best.chi2Spread}); ` +
        `the returned nu would carry no information — use a finer Om grid (slice-minimum discretization ~1e-4..1e-1 must be well below tieToleranceChi2) or pass allowTiedArgmin: true`,
    );
  }
  return best;
}
