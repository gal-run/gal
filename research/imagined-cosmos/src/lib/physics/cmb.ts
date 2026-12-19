// Planck 2018 CMB distance priors + joint BAO+CMB chi2.
// NOTE on purity: the joint entry points read bao.ts's module-
// global BAO dataset (activePoints/activeCholesky, incl. its
// test-only override seam) via baoChi2AtBeta — results depend on
// that global dataset selection and are not reentrant across
// dataset swaps. In production the dataset is the frozen DR2
// constant; the override exists only under the test gate.
//
// Prior source: Chen, Huang & Wang (2019), "Distance Priors from Planck
// Final Release", JCAP 02 (2019) 028 / arXiv:1808.05724, Table 1 (base LCDM
// row, Planck TT,TE,EE+lowE): R = 1.7502 +/- 0.0046, l_A = 301.471 +/- 0.090,
// om_b = 0.02236 +/- 0.00015, correlations rho(R,lA)=0.46, rho(R,om_b)=-0.66,
// rho(lA,om_b)=-0.33. The asymmetric l_A error (+0.089/-0.090) is symmetrised
// to 0.090. Chen et al. verify these priors are stable across LCDM/wCDM/CPL
// chains; using the LCDM row for dark-energy tests is standard practice.
//
// Caveats (stated, not hidden): distance priors compress the full CMB under
// standard early-universe physics. They are an approximation for models that
// modify early expansion; here the running term rescales early densities and
// the priors should be read as the standard geometric projection, not a full
// Boltzmann (CLASS/CAMB) likelihood. This is the level at which most
// background-level dark-energy comparisons in the literature operate.
//
// Formula systematic (quantified, regression-pinned): at the Planck point
// the HS96/EH98 fit pair predicts l_A = 301.63 vs the prior mean 301.471
// (sigma 0.090) — a +1.7-sigma baseline offset baked into the likelihood
// (R and om_b pulls stay < 0.2 sigma). A small positive nu lowers l_A
// toward the prior at FIXED (Om, h, wb) — measured at nu=+0.04:
// lA -0.28%, rs* -1.36%, rd -1.55%, R -1.63% (chi* shrinks faster
// than rs*); regression-pinned. A formal vertex offset of order 1e-3 in nu is
// degenerate with this offset. We deliberately do NOT renormalise the
// Density-convention dependence, measured at the REFINED level
// (suite test "refined profile under the alternative density
// convention...", JOINT_GRID, sampled nu in {-0.04,-0.02,-0.01,0,
// +0.02,+0.04}): under the alternative rescaled-omega_b residual
// the refined argmin stays at nu=-0.01, chi2(0)-min moves
// 4.54 -> 4.44, and the exclusions survive (dChi2 = 20.9 at
// -0.04, 82.3 at +0.04). The headline (unrescaled-residual)
// convention is primary because the compressed prior's omega_b
// IS the present-day physical density the Planck chains
// constrain; but no exclusion quoted from this module depends
// on that choice — both conventions exclude, and the -0.04
// depth remains the convention-marginal figure either way.
// A formal vertex offset of order 1e-3 in nu is degenerate with
// this offset. We deliberately do NOT renormalise the
// fit onto the prior mean (that would hide the formula error inside the
// likelihood); the offset is pinned by tests and any nu statement from
// this module must be read as systematics-dominated at that scale.
//
// Joint fits: BAO predictions use rd computed from (Om, h, om_b) via early.ts
// (beta = c/(H0 rd)), so the BAO+CMB combination breaks the exact
// background degeneracy documented in bao.ts/early.ts.

import { baoChi2AtBeta } from "./bao";
import {
  assertExchangeDomain,
  distancePriorPredictions,
  exchangeDistancePriorPredictions,
  ExchangeDomainError,
  OMEGA_NU_H2_MINIMAL,
  type DistancePriorPredictions,
} from "./early";
import { boundedNelderMead, choleskyDecompose, isPhysicalChi2, quadraticForm } from "./numerics";

export const PLANCK_2018_DISTANCE_PRIOR = {
  R: 1.7502,
  lA: 301.471,
  omega_b_h2: 0.02236,
  sigma: [0.0046, 0.09, 0.00015] as const,
  correlation: [
    [1, 0.46, -0.66],
    [0.46, 1, -0.33],
    [-0.66, -0.33, 1],
  ] as const,
};
// Deep-frozen: the Cholesky factor is cached on first use, so a
// consumer mutating sigma/correlation afterwards must not be able
// to silently desync the prior from its cached covariance.
Object.freeze(PLANCK_2018_DISTANCE_PRIOR.sigma);
for (const row of PLANCK_2018_DISTANCE_PRIOR.correlation) Object.freeze(row);
Object.freeze(PLANCK_2018_DISTANCE_PRIOR.correlation);
Object.freeze(PLANCK_2018_DISTANCE_PRIOR);

// Lazy checked factor: computed on first use, not at import, so a
// corrupted tabulated constant fails at the first likelihood call
// (where callers already handle errors) instead of taking down
// every importer at module load. Still fail-closed: a
// non-positive-definite prior covariance throws a named error —
// a corrupt prior must never degrade into a silently wrong
// likelihood, and the data is a reviewed constant, not runtime
// input. Ops note: process start no longer validates the prior;
// the first CMB evaluation does.
let priorCholeskyCache: number[][] | null = null;
function priorCholesky(): number[][] {
  if (priorCholeskyCache === null) {
    const { sigma, correlation } = PLANCK_2018_DISTANCE_PRIOR;
    const cov = correlation.map((row, i) => row.map((rho, j) => rho * sigma[i] * sigma[j]));
    try {
      priorCholeskyCache = choleskyDecompose(cov);
    } catch (err) {
      throw new Error(
        `PLANCK_2018_DISTANCE_PRIOR covariance is not positive-definite: ${err instanceof Error ? err.message : String(err)}`,
      );
    }
  }
  return priorCholeskyCache;
}

function cmbChi2FromPredictions(pred: DistancePriorPredictions, omega_b_h2_today: number): number {
  const p = PLANCK_2018_DISTANCE_PRIOR;
  // omega_b_h2_today is the UNRESCALED present-day physical density:
  // the compressed prior measures today's density, while the fitting
  // formulas inside early.ts evaluate rescaled effective densities.
  const residual = [pred.R - p.R, pred.lA - p.lA, omega_b_h2_today - p.omega_b_h2];
  const chi2 = quadraticForm(priorCholesky(), residual);
  if (!isPhysicalChi2(chi2)) {
    throw new RangeError(
      `cmbChi2: non-physical chi2=${chi2} from the distance-prior form (R=${pred.R}, lA=${pred.lA})`,
    );
  }
  return chi2;
}

/** Planck distance-prior chi2. omega_b_h2_today: UNRESCALED present-day density.
 * Approximation at nu != 0: R/lA are computed from rescaled effective
 * densities while the omega_b residual and the prior covariance refer
 * to physical present-day densities; the compressed prior is not
 * internally re-derived for the modified background (see header). */
export function cmbChi2(nu: number, omega_m0: number, h: number, omega_b_h2_today: number): number {
  return cmbChi2FromPredictions(distancePriorPredictions(nu, omega_m0, h, omega_b_h2_today), omega_b_h2_today);
}

/** Joint DESI DR2 BAO + Planck distance-prior chi2 (rd computed, not profiled). */
export function jointBaoCmbChi2(
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2_today: number,
): { chi2: number; chi2Bao: number; chi2Cmb: number; predictions: DistancePriorPredictions } {
  const predictions = distancePriorPredictions(nu, omega_m0, h, omega_b_h2_today);
  const chi2Cmb = cmbChi2FromPredictions(predictions, omega_b_h2_today);
  const chi2Bao = baoChi2AtBeta(nu, omega_m0, predictions.beta);
  return { chi2: chi2Bao + chi2Cmb, chi2Bao, chi2Cmb, predictions };
}

export type JointGridSpec = {
  omMin: number;
  omMax: number;
  omSteps: number;
  hMin: number;
  hMax: number;
  hSteps: number;
  wbMin: number;
  wbMax: number;
  wbSteps: number;
};

/** Structured fail-closed coverage refusal (RangeError subclass so
 * existing RangeError handlers keep working). */
export class ExchangeCoverageError extends RangeError {
  readonly invalidNodes: number;
  readonly outOfDomain: number;
  readonly nonFinite: number;
  readonly firstBad: string;
  constructor(message: string, fields: { invalidNodes: number; outOfDomain: number; nonFinite: number; firstBad: string }) {
    super(message);
    this.name = "ExchangeCoverageError";
    Object.setPrototypeOf(this, ExchangeCoverageError.prototype);
    this.invalidNodes = fields.invalidNodes;
    this.outOfDomain = fields.outOfDomain;
    this.nonFinite = fields.nonFinite;
    this.firstBad = fields.firstBad;
  }
}

export type JointProfilePoint = {
  nu: number;
  omega_m0: number;
  h: number;
  omega_b_h2: number;
  /** Final chi2: Nelder-Mead-polished local minimum on the conserved
   *  path (jointProfileAtNu), best grid node on the exchange path
   *  (whose refinement is the two-stage grid in
   *  exchangeJointProfileRefined). Always <= gridChi2. */
  chi2: number;
  chi2Bao: number;
  chi2Cmb: number;
  /** Best raw grid-node chi2 before any polish. chi2 - gridChi2 is
   *  the discretization error removed at this slice; grid-node
   *  values alone move by ~10 chi2 units under a half-step grid
   *  shift at the standard grid. Equals chi2 on the exchange path. */
  gridChi2: number;
  /** Node spacing of the grid the minimum came from. */
  nodeSpacing: { om: number; h: number; wb: number };
  /** Grid nodes skipped as invalid (ExchangeDomainError out-of-domain
   *  OR non-finite chi2). Always set by this module's profilers;
   *  required in the type (the fail-closed coverage rule means a
   *  RETURNED point always carries 0 — any skip throws — so
   *  consumers never handle undefined for it). */
  skippedNodes: number;
  /** Set by exchangeJointProfileRefined: "refined" when the fine grid
   *  improved on the coarse best, "coarse-fallback" when the coarse point
   *  is returned unchanged (quoted precision is then coarse-step).
   *  Set on a FRESH object spread from the winning stage's result;
   *  no profiler return value is ever mutated after creation. */
  refinementStage?: "refined" | "coarse-fallback";
  /** Nelder-Mead refinement ("polish") status (conserved path,
   *  polishJointMinimum):
   *  converged (simplex collapsed below the 1e-4-of-spacing
   *  threshold before the cap), evals used, and whether the
   *  reported minimum sits ON a grid bound. The exchange path
   *  (grid-only) reports converged:false with evals:0. Consumers
   *  must not quote a conserved chi2 as a profile minimum without
   *  checking these flags. */
  refinement: { converged: boolean; evals: number; onBoundary: boolean };
};

type JointChi2Fn = (
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2: number,
) => { chi2: number; chi2Bao: number; chi2Cmb: number };

function validateJointGrid(
  nu: number,
  grid: JointGridSpec,
  opts: { allowZeroDensities?: boolean; allowZeroWidthAxes?: boolean } = {},
): void {
  if (grid === null || typeof grid !== "object" || Array.isArray(grid)) {
    throw new RangeError("joint profile: grid must be an object");
  }
  if (!Number.isFinite(nu) || !(nu < 1) || nu < -0.5) {
    throw new RangeError(`joint profile requires -0.5 <= nu < 1 (got nu=${nu})`);
  }
  for (const [name, steps] of [["omSteps", grid.omSteps], ["hSteps", grid.hSteps], ["wbSteps", grid.wbSteps]] as const) {
    if (!Number.isInteger(steps) || steps < 1) {
      throw new RangeError(`joint profile: ${name} must be a positive integer (got ${steps})`);
    }
  }
  for (const [name, bounds] of [
    ["om", [grid.omMin, grid.omMax]],
    ["h", [grid.hMin, grid.hMax]],
    ["wb", [grid.wbMin, grid.wbMax]],
  ] as const) {
    // Zero-width axes (allowZeroWidthAxes, exchange path only):
    // rejected on the CONSERVED path (nodeSpacing 0 would make
    // the Nelder-Mead polish simplex degenerate and its
    // convergence test meaningless). The exchange profiler is
    // grid-only — no simplex — and its two-stage refinement
    // legitimately produces collapsed fine windows at bounds, so
    // min == max stays legal there and CAN succeed (the returned
    // minimum then sits on the collapsed axis value).
    const zeroWidthOk = opts.allowZeroWidthAxes === true;
    if (!bounds.every(Number.isFinite) || (zeroWidthOk ? bounds[0] > bounds[1] : !(bounds[0] < bounds[1]))) {
      throw new RangeError(
        `joint profile: ${name} bounds must be finite with min ${zeroWidthOk ? "<=" : "<"} max (got ${bounds})`,
      );
    }
  }
  // Physical bounds: h must be positive (c/H0, r_s, lA change sign
  // otherwise and produce a spurious finite-chi2 argmin). Density
  // bounds: the conserved fits NaN at zero density, so the conserved
  // profiler requires omMin > 0 and wbMin > 0. The exchange chi2Fn
  // fails closed per node (ExchangeDomainError on non-positive
  // densities), so its profiler may admit zero bounds and surface
  // those nodes via the fail-closed partial-coverage rule instead.
  // CONTRACT: allowZeroDensities (omMin/wbMin >= 0 instead of > 0)
  // is DIAGNOSTIC-ONLY. It does not make zero-density nodes
  // evaluable — every such node is domain-rejected per node, so a
  // grid that actually CONTAINS a zero-density node always ends in
  // ExchangeCoverageError. The option exists so that failure names
  // the coverage problem (with node counts) instead of a bare
  // bound rejection. It does NOT affect the zero-width-axis rule
  // above; that is allowZeroWidthAxes alone.
  if (!(grid.hMin > 0)) {
    throw new RangeError(`joint profile: hMin must be > 0 (got ${grid.hMin})`);
  }
  const zeroOk = opts.allowZeroDensities === true;
  if (zeroOk ? !(grid.omMin >= 0) : !(grid.omMin > 0)) {
    throw new RangeError(`joint profile: omMin must be ${zeroOk ? ">= 0" : "> 0"} (got ${grid.omMin})`);
  }
  if (zeroOk ? !(grid.wbMin >= 0) : !(grid.wbMin > 0)) {
    throw new RangeError(`joint profile: wbMin must be ${zeroOk ? ">= 0" : "> 0"} (got ${grid.wbMin})`);
  }
  if (!(grid.omMax < 1)) {
    throw new RangeError(`joint profile: omMax must be < 1 (got ${grid.omMax})`);
  }
  // Cost model (measured at the #2386 level, a GAL Runtime workstation
  // 2026-11-10): a scalar conserved joint evaluation measured
  // 0.87 ms and the standard 675-node profile plus polish took
  // 0.55 s; exchange nodes cost more (early-sector integrals).
  // The cap below is a budget bound, not a latency guarantee.
  // TRUST BOUNDARY: grid sizes
  // are CALLER-TRUSTED input — do not expose the profilers on a
  // request path without an external work limiter; this cap is a
  // guardrail against accidents, not a DoS defence.
  const nodeCount = (grid.omSteps + 1) * (grid.hSteps + 1) * (grid.wbSteps + 1);
  if (nodeCount > 20_000) {
    throw new RangeError(`joint profile: grid of ${nodeCount} nodes exceeds the 20000-node work bound`);
  }
  // Corner rule: every node must satisfy the scalar domain
  // omega_m*h^2 > omega_nu,min (monotone in both, so the
  // (omMin, hMin) corner decides; for omMin = 0 the smallest nonzero
  // node decides) — validated up front so a scan never dies mid-grid
  // on one rejected node. The floor applies to BOTH paths: the
  // exchange predictor's own entry check is looser (densities > 0),
  // but it evaluates the same sound-horizon fits
  // (dragSoundHorizonMpc/soundHorizonStarFitMpc via the nu=0 anchors),
  // whose domain has this floor — so the exchange domain includes it
  // transitively, and the message names the fits, not either wrapper.
  // The deciding (smallest) node, used in both the predicate and the
  // message so the two can never disagree (omMin = 0 reports the
  // first nonzero node, not 0).
  const smallestOmNode = grid.omMin > 0 ? grid.omMin : grid.omMax / grid.omSteps;
  if (!(smallestOmNode * grid.hMin * grid.hMin > OMEGA_NU_H2_MINIMAL)) {
    throw new RangeError(
      `joint profile: smallest grid node (omega_m0=${smallestOmNode}) * hMin^2 = ${smallestOmNode * grid.hMin * grid.hMin} must exceed ${OMEGA_NU_H2_MINIMAL} (scalar domain of the sound-horizon fits shared by both prediction paths)`,
    );
  }
}

// Shared profiler for both variants. Grid validation and the
// RangeError-on-empty contract were introduced at the #2386 level of
// this stack (GAL round-1); this extraction preserves that contract
// for the conserved path and adds the fail-closed partial-coverage
// rule for exchange out-of-domain nodes (see below).
//
// Returns up to k basin seeds: grid points sorted by chi2, greedily
// thinned to Chebyshev index-distance >= 2 so each seed sits in a
// distinct coarse basin. Multi-start refinement over these seeds is
// what keeps a coarse-basin artifact from setting the quoted profile
// (single-start refinement produced 10-15-unit adjacent-node jumps).
// Exchange profiler grid relaxations (see validateJointGrid):
// zero-density bounds are diagnostic-only (zero nodes coverage-
// fail), zero-width axes are legal for the grid-only profiler.
const EXCHANGE_GRID_OPTS = { allowZeroDensities: true, allowZeroWidthAxes: true } as const;

function profileJointTopK(
  nu: number,
  grid: JointGridSpec,
  chi2Fn: JointChi2Fn,
  k: number,
  gridOpts: { allowZeroDensities?: boolean; allowZeroWidthAxes?: boolean } = {},
  checkDeadline: (() => void) | null = null,
  // Which profiler path is executing, stated EXPLICITLY by the
  // caller: it selects the coverage-error type below. (It was
  // previously inferred from gridOpts.allowZeroDensities, so any
  // future caller setting that flag for another reason would
  // have received a mislabelled ExchangeCoverageError.)
  coveragePath: "conserved" | "exchange" = "conserved",
): JointProfilePoint[] {
  if (!Number.isInteger(k) || k < 1) {
    throw new RangeError(`profileJointTopK: k must be a positive integer (got ${k})`);
  }
  validateJointGrid(nu, grid, gridOpts);
  let skippedNodes = 0;
  let nonFiniteNodes = 0;
  let firstBad = "";
  // Memory: the k = 1 path (both plain profilers) streams a single
  // best cell — O(1) in grid size. Only multi-seed refinement
  // (k > 1) materializes all cells for the sort + Chebyshev
  // thinning; that materialization is bounded by the 20,000-node
  // work bound enforced in validateJointGrid above (asserted in
  // the regression suite), so worst-case transient memory is
  // <= 20,000 small cell objects (one per node), never grid-unbounded.
  const cells: { i: number; j: number; k: number; point: JointProfilePoint }[] = [];
  let bestCell: (typeof cells)[number] | null = null;
  let finiteCells = 0;
  for (let i = 0; i <= grid.omSteps; i++) {
    checkDeadline?.();
    const omega_m0 = grid.omMin + ((grid.omMax - grid.omMin) * i) / grid.omSteps;
    for (let j = 0; j <= grid.hSteps; j++) {
      const h = grid.hMin + ((grid.hMax - grid.hMin) * j) / grid.hSteps;
      for (let kk = 0; kk <= grid.wbSteps; kk++) {
        const omega_b_h2 = grid.wbMin + ((grid.wbMax - grid.wbMin) * kk) / grid.wbSteps;
        let r: ReturnType<JointChi2Fn>;
        try {
          r = chi2Fn(nu, omega_m0, h, omega_b_h2);
        } catch (err) {
          // Out-of-domain node (exchange early-sector guards): skip and
          // count it rather than aborting the whole scan; surfaced on the
          // result. Only the dedicated ExchangeDomainError is caught —
          // every other error (including plain RangeErrors from the
          // conserved path or the runtime) propagates, as it did before
          // the exchange profiler existed.
          if (err instanceof ExchangeDomainError) {
            skippedNodes += 1;
            if (!firstBad) firstBad = `first: ExchangeDomainError at (Om=${omega_m0}, h=${h}, wb=${omega_b_h2}): ${err.message}`;
            continue;
          }
          throw err;
        }
        // A chi2Fn that returns NaN/Infinity without throwing must not
        // poison the sort or surface as an Infinity "best": count the
        // node invalid (the partial-coverage throw below then fires).
        if (!Number.isFinite(r.chi2)) {
          nonFiniteNodes += 1;
          if (!firstBad) firstBad = `first: non-finite chi2 at (Om=${omega_m0}, h=${h}, wb=${omega_b_h2})`;
          continue;
        }
        finiteCells += 1;
        // skippedNodes is stamped ONCE after the loop (final map
        // below); the 0 here is a placeholder, never a running count.
        const cell = {
          i, j, k: kk,
          point: {
            nu, omega_m0, h, omega_b_h2,
            chi2: r.chi2, chi2Bao: r.chi2Bao, chi2Cmb: r.chi2Cmb,
            gridChi2: r.chi2,
            nodeSpacing: {
              om: (grid.omMax - grid.omMin) / grid.omSteps,
              h: (grid.hMax - grid.hMin) / grid.hSteps,
              wb: (grid.wbMax - grid.wbMin) / grid.wbSteps,
            },
            skippedNodes: 0,
            refinement: { converged: false, evals: 0, onBoundary: false },
          },
        };
        if (k > 1) {
          cells.push(cell);
        } else if (bestCell === null || cell.point.chi2 < bestCell.point.chi2) {
          bestCell = cell;
        }
      }
    }
  }
  const invalidNodes = skippedNodes + nonFiniteNodes;
  const coverageError = (message: string) =>
    coveragePath === "exchange"
      ? new ExchangeCoverageError(message, { invalidNodes, outOfDomain: skippedNodes, nonFinite: nonFiniteNodes, firstBad })
      : new RangeError(message);
  // Fail closed rather than returning an empty/Infinity result when
  // every node was invalid.
  if (finiteCells === 0) {
    throw coverageError(
      `joint profile: no finite chi2 on the grid at nu=${nu} (${skippedNodes} out-of-domain, ${nonFiniteNodes} non-finite; ${firstBad || "no node evaluated"})`,
    );
  }
  // Fail closed on ANY partial coverage: an argmin over a truncated grid
  // is biased, and there is deliberately no opt-out — a caller who wants
  // an exploratory partial scan should narrow the grid to the physical
  // region instead. (skippedNodes is still reported on the result type
  // for diagnostics; on success it is always 0.)
  if (invalidNodes > 0) {
    throw coverageError(
      `joint profile: ${invalidNodes} invalid nodes at nu=${nu} (${skippedNodes} out-of-domain, ${nonFiniteNodes} non-finite; ${firstBad}); ` +
        `refusing a partial-coverage argmin — narrow the grid to the physical region`,
    );
  }
  if (k === 1) {
    // Streamed path: bestCell is non-null (finiteCells > 0 above).
    return [{ ...(bestCell as NonNullable<typeof bestCell>).point, skippedNodes: invalidNodes }];
  }
  cells.sort((a, b) => a.point.chi2 - b.point.chi2);
  const seeds: typeof cells = [];
  for (const cell of cells) {
    if (seeds.length >= k) break;
    const distinct = seeds.every(
      (s) => Math.max(Math.abs(s.i - cell.i), Math.abs(s.j - cell.j), Math.abs(s.k - cell.k)) >= 2,
    );
    if (distinct) seeds.push(cell);
  }
  return seeds.map((s) => ({ ...s.point, skippedNodes: invalidNodes }));
}

function profileJoint(
  nu: number,
  grid: JointGridSpec,
  chi2Fn: JointChi2Fn,
  checkDeadline: (() => void) | null = null,
): JointProfilePoint {
  return profileJointTopK(nu, grid, chi2Fn, 1, {}, checkDeadline)[0];
}

/**
 * The coarse grid behind every quoted exchange-profile number. Exported so
 * the regression tests and scripts/exchange-joint-profile.cjs share one
 * definition and cannot drift apart.
 */
export const EXCHANGE_PROFILE_COARSE: JointGridSpec = Object.freeze({
  omMin: 0.24, omMax: 0.46, omSteps: 22,
  // Widened (GAL round-9): on the OLD grid (h 0.600-0.78,
  // wb up to 0.0236) the coarse bests sat one node from the edges
  // (nu=+0.01 at h=0.604 vs old hMin 0.600; nu=-0.01 at wb=0.02353
  // vs old wbMax 0.0236), so truncation could inflate the edge
  // dChi2. These widened ranges leave several nodes of headroom:
  // the committed golden's REFINED rows now read h=0.604 (nu=+0.01)
  // and wb=0.02345 (nu=-0.01), strictly inside, and the regression
  // tests assert a full coarse step of margin at nu=+/-0.01.
  hMin: 0.55, hMax: 0.85, hSteps: 12,
  wbMin: 0.0200, wbMax: 0.0250, wbSteps: 5,
});

/**
 * Bounded Nelder-Mead polish of a grid profile minimum (conserved
 * path). The (Om, h, wb) valley is strongly tilted, so axis-wise
 * steps converge too slowly to remove the grid-shift systematic; a
 * simplex handles the tilt. Deterministic: fixed seed simplex
 * (best node + one node spacing per axis, reflected inside the
 * bounds), standard coefficients, hard evaluation cap. Candidate
 * points are CLAMPED into the grid bounds before scoring (shared
 * boundedNelderMead kernel); the grid incumbent is kept unless
 * the polish strictly improves it. `gridChi2` on the seed is
 * preserved so callers can see the discretization correction.
 */
function polishJointMinimum(
  nu: number,
  grid: JointGridSpec,
  seed: JointProfilePoint,
  checkDeadline: (() => void) | null = null,
): JointProfilePoint {
  // Shared bounded Nelder-Mead kernel (numerics.ts), identical
  // semantics to the #2386 conserved polish: candidates clamped
  // BEFORE scoring (never Infinity-scored), stored vertex equals
  // the scored point; the hard 400 cap bounds POLISH evaluations
  // only (grid evaluations are separate), onBoundary at the
  // convergence spacing
  // fraction. (This function previously carried its own simplex
  // with Infinity scoring and a 1e-12 boundary threshold — the
  // documented check-the-flags contract silently failed there.)
  const nodeSpacing = seed.nodeSpacing;
  const evalVec = (x: readonly number[]): JointProfilePoint => {
    const r = jointBaoCmbChi2(nu, x[0], x[1], x[2]);
    if (!Number.isFinite(r.chi2)) {
      throw new RangeError(
        `joint profile refinement: non-finite chi2 at (Om=${x[0]}, h=${x[1]}, wb=${x[2]}, nu=${nu})`,
      );
    }
    return {
      nu, omega_m0: x[0], h: x[1], omega_b_h2: x[2],
      chi2: r.chi2, chi2Bao: r.chi2Bao, chi2Cmb: r.chi2Cmb,
      gridChi2: seed.gridChi2, nodeSpacing, skippedNodes: seed.skippedNodes,
      refinement: { converged: false, evals: 0, onBoundary: false },
    };
  };
  const nm = boundedNelderMead<JointProfilePoint>({
    evaluate: evalVec,
    value: (pt) => pt.chi2,
    seed: { x: [seed.omega_m0, seed.h, seed.omega_b_h2], result: seed },
    lo: [grid.omMin, grid.hMin, grid.wbMin],
    hi: [grid.omMax, grid.hMax, grid.wbMax],
    spacing: [nodeSpacing.om, nodeSpacing.h, nodeSpacing.wb],
    maxEvals: 400,
    checkDeadline,
  });
  return {
    ...nm.result,
    refinement: { converged: nm.converged, evals: nm.evals, onBoundary: nm.onBoundary },
  };
}

/** Profile the joint chi2 over (Om, h, om_b) on a grid at fixed nu.
 * The returned minimum is REFINED off the grid (polishJointMinimum);
 * `gridChi2` records the best node and `nodeSpacing` the grid
 * resolution, so callers can bound discretization systematics
 * instead of discovering them via grid shifts (unrefined slice
 * values move ~10 chi2 units under a half-step shift at the
 * standard grid; refined values are asserted stable across
 * alignments in the regression suite). The exchange path keeps its
 * own two-stage grid refinement (exchangeJointProfileRefined). */
export function jointProfileAtNu(
  nu: number,
  grid: JointGridSpec,
  opts: { deadlineMs?: number } = {},
): JointProfilePoint {
  // Optional wall-clock deadline (cooperative cancellation; checked
  // per grid row / polish iteration, since synchronous CPU work
  // cannot be preempted mid-evaluation).
  if (opts === null || typeof opts !== "object" || Array.isArray(opts)) {
    throw new RangeError("jointProfileAtNu: opts must be an object");
  }
  if (opts.deadlineMs !== undefined && !(Number.isFinite(opts.deadlineMs) && opts.deadlineMs > 0)) {
    throw new RangeError(`jointProfileAtNu: deadlineMs must be finite and > 0 (got ${opts.deadlineMs})`);
  }
  // Monotonic clock (performance.now), never wall-clock Date.now:
  // an NTP step must not abort the scan early or disable the
  // guard. Without a monotonic clock a requested deadline cannot
  // be honoured — fail closed by name, no wall-clock fallback.
  const perf = (globalThis as { performance?: { now(): number } }).performance;
  if (opts.deadlineMs !== undefined && perf === undefined) {
    throw new RangeError("jointProfileAtNu: deadlineMs requires a monotonic clock (performance.now), unavailable in this runtime");
  }
  const monotonicNow = (): number => (perf as { now(): number }).now();
  const startedAt = opts.deadlineMs === undefined ? 0 : monotonicNow();
  const checkDeadline =
    opts.deadlineMs === undefined
      ? null
      : (): void => {
          if (monotonicNow() - startedAt > (opts.deadlineMs as number)) {
            throw new RangeError(`jointProfileAtNu: deadline of ${opts.deadlineMs} ms exceeded at nu=${nu}`);
          }
        };
  return polishJointMinimum(
    nu, grid, profileJoint(nu, grid, jointBaoCmbChi2, checkDeadline), checkDeadline,
  );
}

// ---------------------------------------------------------------------------
// Exchange variant. Same Planck priors, but predictions come from the
// recombination-consistent exchange early sector (early.ts) and the BAO
// block uses the exchange background shape. The caveat in the file header
// applies with extra force here: the priors were compressed under standard
// recombination, while the exchange variant changes the pre-recombination
// expansion rate itself. Read these chi2 values as the standard geometric
// projection used for background-level comparisons, not as a full
// Boltzmann likelihood.
// ---------------------------------------------------------------------------

/** Planck distance-prior chi2 for the exchange variant at (nu, Om, h, om_b). */
export function exchangeCmbChi2(nu: number, omega_m0: number, h: number, omega_b_h2: number): number {
  return cmbChi2FromPredictions(
    exchangeDistancePriorPredictions(nu, omega_m0, h, omega_b_h2),
    omega_b_h2,
  );
}

/** Joint DESI DR2 BAO + Planck distance-prior chi2 for the exchange variant. */
export function exchangeJointBaoCmbChi2(
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2: number,
): { chi2: number; chi2Bao: number; chi2Cmb: number; predictions: DistancePriorPredictions } {
  const predictions = exchangeDistancePriorPredictions(nu, omega_m0, h, omega_b_h2);
  const chi2Cmb = cmbChi2FromPredictions(predictions, omega_b_h2);
  const chi2Bao = baoChi2AtBeta(nu, omega_m0, predictions.beta, "exchange");
  return { chi2: chi2Bao + chi2Cmb, chi2Bao, chi2Cmb, predictions };
}

/** Profile the exchange joint chi2 over (Om, h, om_b) on a grid at fixed nu. */
export function exchangeJointProfileAtNu(nu: number, grid: JointGridSpec): JointProfilePoint {
  // Fail fast with the real reason: without this, an out-of-domain nu
  // would burn a full grid of per-node domain errors and surface as a
  // misleading "no finite chi2".
  assertExchangeDomain("exchangeJointProfileAtNu", nu);
  return profileJointTopK(nu, grid, exchangeJointBaoCmbChi2, 1, EXCHANGE_GRID_OPTS, null, "exchange")[0];
}

/**
 * Two-stage profile: coarse grid, then narrow grids (Om +/- 0.01,
 * h +/- 0.02, om_b +/- 0.0006) around the top-3 DISTINCT coarse basins
 * (profileJointTopK, Chebyshev-thinned seeds; multi-start). The
 * refinement marker is "refined" when any fine stage beats the coarse
 * best, else "coarse-fallback". Single shared
 * implementation for the regression tests and
 * scripts/exchange-joint-profile.cjs, so quoted and pinned profile values
 * cannot drift apart.
 */
export function exchangeJointProfileRefined(nu: number, coarse: JointGridSpec): JointProfilePoint {
  assertExchangeDomain("exchangeJointProfileRefined", nu);
  // Multi-start: refine around the top-3 DISTINCT coarse basins, not
  // only the single coarse best. Single-start refinement left
  // coarse-basin artifacts in the quoted profile (adjacent-node jumps
  // of 10-15 chi2 units at nu=+0.0005/-0.002 in the round-9 table).
  const seeds = profileJointTopK(nu, coarse, exchangeJointBaoCmbChi2, 3, EXCHANGE_GRID_OPTS, null, "exchange");
  const coarseBest = seeds[0];
  // Fine bounds are clamped to the coarse domain so an edge best point
  // cannot generate out-of-domain nodes (which would surface as skips).
  const clamp = (v: number, lo: number, hi: number): number => Math.min(Math.max(v, lo), hi);
  let best = coarseBest;
  let improved = false;
  for (const seed of seeds) {
    const fine: JointGridSpec = {
      omMin: clamp(seed.omega_m0 - 0.01, coarse.omMin, coarse.omMax),
      omMax: clamp(seed.omega_m0 + 0.01, coarse.omMin, coarse.omMax),
      omSteps: 10,
      hMin: clamp(seed.h - 0.02, coarse.hMin, coarse.hMax),
      hMax: clamp(seed.h + 0.02, coarse.hMin, coarse.hMax),
      hSteps: 10,
      wbMin: clamp(seed.omega_b_h2 - 0.0006, coarse.wbMin, coarse.wbMax),
      wbMax: clamp(seed.omega_b_h2 + 0.0006, coarse.wbMin, coarse.wbMax),
      wbSteps: 8,
    };
    const refined = exchangeJointProfileAtNu(nu, fine);
    if (refined.chi2 < best.chi2) {
      best = refined;
      improved = true;
    }
  }
  // The coarse best is always a candidate via the comparison above, so
  // refinement can only improve the quoted chi2. "coarse-fallback"
  // marks the cases where no fine stage improves (precision is then
  // the coarse step). Partial coverage cannot reach here:
  // profileJointTopK fails closed on any skipped node. The result is
  // a fresh object (never a mutated return value).
  return { ...best, refinementStage: improved ? "refined" : "coarse-fallback" };
}

// Discretization floor for quoted profile statistics: the refined stage
// samples Om/h/om_b at 0.002 / 0.004 / 0.00015 and the nu scan at 5e-4
// near the minimum, so a parabolic sigma_nu ~ 6e-4 is only ~1.2 nu
// samples wide. MEASURED residual non-monotonicity of the multi-start
// profile near the minimum is ~0.6 chi2 units (nu=+0.0025 vs +0.0030 in
// the golden); adjacent-node dChi2 STEPS on the steep flanks reach
// ~5 units per 5e-4 sample (that is slope, not noise). The vertex
// carries a ~+-2.5e-4 resolution floor and a ~1e-3 inter-grid
// systematic (argmin moved +1.0e-3 -> +2.0e-3 -> +1.5e-3 across the
// grids tried). Quote sigma_nu/vertex as formal grid statistics with
// those floors, never as sub-grid measurements; the derived
// dChi2<=4 edge (script output) is the defensible statement.
