// FP64 numerics — pure functions, zero dependencies.
//
// All arithmetic here is IEEE-754 binary64 (the JS `number` type). These
// helpers exist because algorithmic error, not roundoff, dominates this
// codebase: the former fixed N=200 midpoint comoving-distance integral had
// truncation error up to ~7e-6 relative at z=5, eight orders above the fp64
// floor. Adaptive quadrature closes that gap and
// keep long ODE integrations (growth.ts) at controlled accuracy. (A
// possible future GPU port is tracked in #2392; nothing here is
// claimed as its reference yet.)

/**
 * Quadrature non-convergence: depth or evaluation budget exhausted
 * while the error estimate was still above tolerance. Distinct
 * from a plain RangeError (bad inputs, non-finite samples) so
 * callers can tell "the integrand/domain is invalid" apart from
 * "valid integrand, tolerance unreachable at this budget" — the
 * latter is a numerical-capacity signal and must never be
 * flattened into a domain sentinel by callers.
 */
export class QuadratureExhaustionError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "QuadratureExhaustionError";
    Object.setPrototypeOf(this, QuadratureExhaustionError.prototype);
  }
}

/**
 * Non-finite integrand sample: the integrand itself is singular or
 * non-finite at a sampled point. A dedicated subclass so callers
 * (theory.ts) can map ONLY this case — the non-expanding-background
 * signal — to a domain sentinel, while every other RangeError
 * (bad tolerance, non-finite accumulated result, …) propagates.
 */
export class NonFiniteSampleError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "NonFiniteSampleError";
    Object.setPrototypeOf(this, NonFiniteSampleError.prototype);
  }
}

/**
 * Adaptive Simpson quadrature with Richardson extrapolation.
 * `tol` is an ABSOLUTE error target over [a, b] — callers whose
 * integral magnitude differs greatly from 1 must scale `tol` by
 * that magnitude themselves (theory.ts does, via a coarse
 * estimate); the achieved absolute error is additionally bounded
 * below by the fp64 roundoff floor (~8*eps*|integral| per
 * accepted leaf): a leaf whose error estimate reaches that floor
 * is accepted even when it exceeds `tol`, so the returned value
 * may exceed `tol` by up to roughly the floor summed over leaves.
 * b < a returns the signed integral.
 *
 * Fail-closed contract: non-finite integrand samples throw
 * NonFiniteSampleError immediately; exhausting `maxDepth` or `maxEvals`
 * above tolerance throws QuadratureExhaustionError instead of
 * silently returning an out-of-tolerance value.
 */
export function adaptiveSimpson(
  f: (x: number) => number,
  a: number,
  b: number,
  tol: number = 1e-12,
  maxDepth: number = 24,
  maxEvals: number = 20_000,
  // Floor-accept COUNT cap (the summed floor-error budget is
  // always `tol`). Injectable so tests can exercise the count
  // cap deterministically without a 4097-leaf integrand.
  maxFloorAccepts: number = 4096,
): number {
  // Fail closed at the boundary: non-finite endpoints/tolerance or a
  // non-positive tolerance would otherwise recurse to maxDepth and
  // return silent NaN/garbage instead of naming the bad input.
  if (!Number.isFinite(a) || !Number.isFinite(b) || !Number.isFinite(tol) || !(tol > 0)) {
    throw new RangeError(`adaptiveSimpson: requires finite a, b and tol > 0 (got a=${a}, b=${b}, tol=${tol})`);
  }
  if (!Number.isInteger(maxDepth) || maxDepth < 0 || maxDepth > 60) {
    throw new RangeError(`adaptiveSimpson: maxDepth must be an integer in [0, 60] (got ${maxDepth})`);
  }
  if (!Number.isInteger(maxEvals) || maxEvals < 100 || maxEvals > 1_000_000) {
    throw new RangeError(`adaptiveSimpson: maxEvals must be an integer in [100, 1000000] (got ${maxEvals})`);
  }
  if (a === b) return 0;
  const simpson = (lo: number, hi: number, flo: number, fm: number, fhi: number): number =>
    ((hi - lo) / 6) * (flo + 4 * fm + fhi);

  // Total-evaluation budget: a pathological integrand must not
  // burn unbounded CPU inside likelihood probes while chasing an
  // unreachable tolerance. Default 20k evaluations (~20x the
  // O(10^3) smooth production integrands need; callers with a
  // genuinely harder integrand pass maxEvals explicitly). Hitting
  // it throws QuadratureExhaustionError naming the count.
  let evals = 0;
  if (!Number.isInteger(maxFloorAccepts) || maxFloorAccepts < 0) {
    throw new RangeError(`adaptiveSimpson: maxFloorAccepts must be a non-negative integer (got ${maxFloorAccepts})`);
  }
  const MAX_FLOOR_ACCEPTS = maxFloorAccepts;
  let floorAccepts = 0;
  let floorErrSum = 0;
  // Sample once, fail fast: a non-finite sample (singular integrand)
  // would otherwise poison `delta` with NaN and force recursion over
  // the full 2^maxDepth tree before the final finiteness check fires.
  const sample = (x: number): number => {
    evals += 1;
    if (evals > maxEvals) {
      throw new QuadratureExhaustionError(
        `adaptiveSimpson: evaluation budget exceeded (${maxEvals} integrand evaluations on [${a}, ${b}] without convergence at tol ${tol})`,
      );
    }
    const y = f(x);
    if (!Number.isFinite(y)) {
      throw new NonFiniteSampleError(`adaptiveSimpson: non-finite integrand sample f(${x}) = ${y} on [${a}, ${b}]`);
    }
    return y;
  };

  const recurse = (
    lo: number,
    hi: number,
    flo: number,
    fm: number,
    fhi: number,
    whole: number,
    localTol: number,
    depth: number,
  ): number => {
    const m = (lo + hi) / 2;
    const flm = sample((lo + m) / 2);
    const frm = sample((m + hi) / 2);
    const left = simpson(lo, m, flo, flm, fm);
    const right = simpson(m, hi, fm, frm, fhi);
    const delta = left + right - whole;
    const errEst = Math.abs(delta) / 15;
    // Roundoff floor: delta itself carries ~eps-scale noise relative
    // to the magnitudes being summed, so a branch whose error
    // estimate is at that floor is converged to everything fp64 can
    // represent even if localTol is tighter. The floor scales with
    // the WHOLE integral's magnitude (rootWhole), not the branch's:
    // near a derivative-singular endpoint (e.g. an a^{1+3nu} factor)
    // branches shrink toward zero width and their own |whole|
    // underestimates the summation noise by orders of magnitude,
    // while the branch's absolute error is already negligible
    // against the total.
    const roundoffFloor =
      8 * Number.EPSILON * Math.max(Math.abs(rootWhole), Math.abs(whole), Number.MIN_VALUE);
    if (errEst < localTol) {
      return left + right + delta / 15;
    }
    // Floor-only acceptance is BUDGETED, twice over. (1) Count cap:
    // at most MAX_FLOOR_ACCEPTS such leaves. (2) Error budget: the
    // SUM of floor-accepted error estimates over the whole call
    // may not exceed the requested tol, so floor acceptance can
    // never degrade the caller's accuracy guarantee by more than
    // the tolerance itself, regardless of how the whole-integral
    // floor compares to a deep branch's local tolerance. A leaf
    // that would exceed either bound recurses instead and, at
    // depth 0, fails closed via QuadratureExhaustionError.
    // (Smooth production integrands use ~0 floor accepts; the
    // budget binds only for endpoint-singular integrands.)
    if (
      errEst <= roundoffFloor &&
      floorAccepts < MAX_FLOOR_ACCEPTS &&
      floorErrSum + errEst <= tol
    ) {
      floorAccepts += 1;
      floorErrSum += errEst;
      return left + right + delta / 15;
    }
    if (depth <= 0) {
      throw new QuadratureExhaustionError(
        `adaptiveSimpson: maxDepth (${maxDepth}) exhausted on [${lo}, ${hi}] with error estimate ${errEst} above local tolerance ${localTol}; integrand too non-smooth or tol too tight`,
      );
    }
    return (
      recurse(lo, m, flo, flm, fm, left, localTol / 2, depth - 1) +
      recurse(m, hi, fm, frm, fhi, right, localTol / 2, depth - 1)
    );
  };

  const m = (a + b) / 2;
  const fa = sample(a);
  const fm = sample(m);
  const fb = sample(b);
  const rootWhole = simpson(a, b, fa, fm, fb);
  const result = recurse(a, b, fa, fm, fb, rootWhole, tol, maxDepth);
  if (!Number.isFinite(result)) {
    throw new RangeError(`adaptiveSimpson: non-finite integral over [${a}, ${b}] (integrand singular or non-finite?)`);
  }
  return result;
}

/**
 * Cholesky decomposition A = L L^T of a symmetric positive-definite matrix.
 * Throws RangeError if a non-positive pivot is encountered (input not SPD),
 * on malformed shape, non-finite entries, or asymmetry beyond tolerance.
 * The decomposition reads the lower triangle; symmetry is verified first so
 * a non-symmetric input fails closed instead of silently discarding its
 * upper triangle.
 */
export function choleskyDecompose(
  a: readonly (readonly number[])[],
  opts: { symmetryTolerance?: number } = {},
): number[][] {
  // Relative symmetry tolerance (default 1e-10): inputs assembled from
  // rounded published values typically agree to ~1e-14 relative; callers
  // with coarser provenance may widen it explicitly. The check assumes a
  // reasonably conditioned matrix — it is a shape guard, not a
  // conditioning certificate.
  const symTol = opts.symmetryTolerance ?? 1e-10;
  if (!Number.isFinite(symTol) || symTol < 0) {
    throw new RangeError(`choleskyDecompose: symmetryTolerance must be finite and >= 0 (got ${symTol})`);
  }
  const n = a.length;
  if (n === 0 || a.some((row) => row.length !== n)) {
    throw new RangeError(
      `choleskyDecompose: input must be a non-empty square matrix (got ${n} rows, ` +
        `row lengths ${[...new Set(a.map((r) => r.length))].join("/")})`,
    );
  }
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      if (!Number.isFinite(a[i][j])) {
        throw new RangeError(`choleskyDecompose: non-finite entry at ${i},${j}`);
      }
    }
  }
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      // Per-pair relative scale (a single large entry must not mask
      // asymmetry among small entries).
      const scale = Math.max(Math.abs(a[i][j]), Math.abs(a[j][i]), 1e-300);
      if (Math.abs(a[i][j] - a[j][i]) > symTol * scale) {
        throw new RangeError(
          `choleskyDecompose: input is not symmetric at ${i},${j} (${a[i][j]} != ${a[j][i]})`,
        );
      }
    }
  }
  const L: number[][] = Array.from({ length: n }, () => new Array<number>(n).fill(0));
  for (let i = 0; i < n; i++) {
    for (let j = 0; j <= i; j++) {
      let sum = a[i][j];
      for (let k = 0; k < j; k++) sum -= L[i][k] * L[j][k];
      if (i === j) {
        if (!(sum > 0)) {
          throw new RangeError(`choleskyDecompose: non-positive pivot at ${i} (input not SPD)`);
        }
        L[i][j] = Math.sqrt(sum);
      } else {
        L[i][j] = sum / L[j][j];
      }
    }
  }
  return L;
}

/** A chi2 value is physical iff finite and >= 0 (allowing -0 and
 * a -1e-9 roundoff hair). ONE predicate for every chi2 producer
 * (bao.ts profiled/at-beta paths, cmb.ts prior form) so the
 * fail-closed contract cannot drift per entry point; each
 * caller throws its own typed error when this returns false. */
export function isPhysicalChi2(value: number): boolean {
  return Number.isFinite(value) && value >= -1e-9;
}

/** r^T C^-1 r given the Cholesky factor L of C (single shared kernel
 * for every Gaussian chi2 in this codebase). This wrapper validates
 * the residual dimension itself; L's shape/triangularity/finiteness
 * validation is delegated to choleskySolve (RangeError there). */
export function quadraticForm(L: readonly (readonly number[])[], r: readonly number[]): number {
  // Explicit dimension contract at THIS boundary (choleskySolve
  // would also throw, one frame down and with its own wording):
  // a residual shorter than L must never yield a partial form.
  if (r.length !== L.length) {
    throw new RangeError(`quadraticForm: residual length ${r.length} must match factor dimension ${L.length}`);
  }
  const cinvR = choleskySolve(L, r);
  let q = 0;
  for (let i = 0; i < r.length; i++) q += r[i] * cinvR[i];
  return q;
}

/**
 * Solve A x = b given L from choleskyDecompose(A), via forward/back
 * substitution. Validates shapes/finiteness and throws RangeError on
 * malformed input (fail closed, as choleskyDecompose does).
 */
export function choleskySolve(L: readonly (readonly number[])[], b: readonly number[]): number[] {
  const n = b.length;
  if (n === 0 || L.length !== n || L.some((row) => row.length !== n)) {
    throw new RangeError(
      `choleskySolve: L must be ${n}x${n} to match b (got ${L.length} rows, ` +
        `row lengths ${[...new Set(L.map((r) => r.length))].join("/")})`,
    );
  }
  // Matrix scale once (plain loop): recomputing a spread max inside
  // the validation loops is O(n^4) and can hit the argument limit.
  let scale = 1e-300;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) scale = Math.max(scale, Math.abs(L[i][j]));
  for (let i = 0; i < n; i++) {
    if (!Number.isFinite(b[i])) {
      throw new RangeError(`choleskySolve: non-finite b entry at ${i}`);
    }
    for (let j = 0; j <= i; j++) {
      if (!Number.isFinite(L[i][j])) {
        throw new RangeError(`choleskySolve: non-finite L entry at ${i},${j}`);
      }
    }
    if (!(L[i][i] > 0)) {
      throw new RangeError(`choleskySolve: non-positive L diagonal at ${i} (not a Cholesky factor)`);
    }
    // A Cholesky factor is lower-triangular: reject non-negligible entries
    // above the diagonal (e.g. the full symmetric matrix passed by
    // mistake), which would otherwise silently yield a wrong solution.
    // Tolerance scales by the matrix max-abs norm (a small diagonal
    // beside large entries elsewhere must not false-reject).
    for (let j = i + 1; j < n; j++) {
      if (!Number.isFinite(L[i][j])) {
        throw new RangeError(`choleskySolve: non-finite L entry at ${i},${j}`);
      }
      if (Math.abs(L[i][j]) > 1e-10 * scale) {
        throw new RangeError(
          `choleskySolve: L is not lower-triangular (entry ${i},${j} = ${L[i][j]}); pass choleskyDecompose output`,
        );
      }
    }
  }
  const y = new Array<number>(n).fill(0);
  const x = new Array<number>(n).fill(0);
  for (let i = 0; i < n; i++) {
    let sum = b[i];
    for (let k = 0; k < i; k++) sum -= L[i][k] * y[k];
    y[i] = sum / L[i][i];
  }
  for (let i = n - 1; i >= 0; i--) {
    let sum = y[i];
    for (let k = i + 1; k < n; k++) sum -= L[k][i] * x[k];
    x[i] = sum / L[i][i];
  }
  return x;
}

export type OdeDerivative = (u: number, y: readonly number[]) => number[];

/**
 * Fixed-step classical RK4 for y' = f(u, y) from u0 to u1.
 * Deterministic step count keeps results reproducible run-to-run and
 * step-doubling convergence checks trivial (halve error ~16x per doubling).
 */
export function integrateRK4(
  deriv: OdeDerivative,
  u0: number,
  u1: number,
  y0: readonly number[],
  steps: number,
): number[] {
  if (!Number.isInteger(steps) || steps <= 0) {
    throw new RangeError(`integrateRK4: steps must be a positive integer, got ${steps}`);
  }
  // Fail closed on malformed state: a derivative returning the wrong
  // length (or non-finite values) would otherwise propagate silent
  // NaN through every stage. Checked per stage below.
  if (!Number.isFinite(u0) || !Number.isFinite(u1) || y0.length === 0 || !y0.every(Number.isFinite)) {
    throw new RangeError(
      `integrateRK4: requires finite u0, u1 and a non-empty finite y0 (got u0=${u0}, u1=${u1}, y0=${JSON.stringify(y0)})`,
    );
  }
  const checkStage = (k: number[], stage: string): void => {
    if (!Array.isArray(k) || k.length !== y0.length || !k.every(Number.isFinite)) {
      throw new RangeError(
        `integrateRK4: derivative returned a malformed ${stage} stage (length ${Array.isArray(k) ? k.length : "n/a"} vs state ${y0.length}, or non-finite values)`,
      );
    }
  };
  const h = (u1 - u0) / steps;
  let y = [...y0];
  let u = u0;
  for (let i = 0; i < steps; i++) {
    const k1 = deriv(u, y);
    checkStage(k1, "k1");
    const k2 = deriv(
      u + h / 2,
      y.map((v, j) => v + (h / 2) * k1[j]),
    );
    checkStage(k2, "k2");
    const k3 = deriv(
      u + h / 2,
      y.map((v, j) => v + (h / 2) * k2[j]),
    );
    checkStage(k3, "k3");
    const k4 = deriv(
      u + h,
      y.map((v, j) => v + h * k3[j]),
    );
    checkStage(k4, "k4");
    y = y.map((v, j) => v + (h / 6) * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]));
    u += h;
  }
  return y;
}

/** One classical-RK4 step of size h, IN PLACE on y (same stage
 * arithmetic, in the same order, as integrateRK4 — results are
 * bit-identical). Caller-supplied scratch {k1,k2,k3,k4,tmp}
 * arrays (each y.length) make per-interval stepping allocation-
 * free; growth.ts's node loop uses this instead of paying
 * ~10^4 short-lived arrays per solveGrowth call. */
export function rk4StepInPlace(
  deriv: OdeDerivative,
  u: number,
  y: number[],
  h: number,
  scratch: { k1: number[]; k2: number[]; k3: number[]; k4: number[]; tmp: number[] },
): void {
  const { k1: s1, k2: s2, k3: s3, k4: s4, tmp } = scratch;
  const stage = (uu: number, base: readonly number[], out: number[]): void => {
    const k = deriv(uu, base);
    if (!Array.isArray(k) || k.length !== y.length || !k.every(Number.isFinite)) {
      throw new RangeError(
        `rk4StepInPlace: derivative returned a malformed stage (length ${Array.isArray(k) ? k.length : "n/a"} vs state ${y.length}, or non-finite values)`,
      );
    }
    for (let j = 0; j < y.length; j++) out[j] = k[j];
  };
  stage(u, y, s1);
  for (let j = 0; j < y.length; j++) tmp[j] = y[j] + (h / 2) * s1[j];
  stage(u + h / 2, tmp, s2);
  for (let j = 0; j < y.length; j++) tmp[j] = y[j] + (h / 2) * s2[j];
  stage(u + h / 2, tmp, s3);
  for (let j = 0; j < y.length; j++) tmp[j] = y[j] + h * s3[j];
  stage(u + h, tmp, s4);
  for (let j = 0; j < y.length; j++) y[j] += (h / 6) * (s1[j] + 2 * s2[j] + 2 * s3[j] + s4[j]);
}

export type BoundedNelderMeadResult<T> = {
  /** Best point found (the seed unless strictly improved). */
  x: number[];
  /** The evaluate() result AT x — vertex and score can never disagree. */
  result: T;
  /** value(result). */
  f: number;
  /** Objective evaluations PERFORMED by this call (the supplied seed
   * result is not counted; never exceeds maxEvals). */
  evals: number;
  converged: boolean;
  onBoundary: boolean;
};

/**
 * Bounded Nelder-Mead polish, generic over the objective's result
 * type. Candidate points are clamped into [lo, hi] BEFORE the
 * objective sees them, and the clamped point is what is stored —
 * a non-seed vertex's coordinates always equal its scored
 * coordinates. The SEED vertex is the stated exception: it
 * carries the caller's pre-scored `seed.result` and is NOT
 * re-evaluated (callers pass an already-scored grid best), so
 * its score is exactly as honest as the caller's.
 * Deterministic: seed simplex = seed point + one `spacing` step
 * per axis (reflected inside at a bound); coefficients reflect 1,
 * expand 2, contract 1/2 (INSIDE contraction only — no outside
 * contraction), shrink 1/2. Convergence:
 * simplex spread below `convergenceSpacingFraction` (default 1e-4)
 * of node spacing on every axis. `onBoundary` uses the SAME
 * spacing fraction, so a minimum within convergence distance of a
 * bound is never reported as strictly interior. The evaluation
 * cap is hard: an iteration starts only if its worst-case
 * (dimension + 2) evaluations fit under `maxEvals`.
 */
export function boundedNelderMead<T>(opts: {
  evaluate: (x: readonly number[]) => T;
  value: (result: T) => number;
  seed: { x: readonly number[]; result: T };
  lo: readonly number[];
  hi: readonly number[];
  spacing: readonly number[];
  maxEvals: number;
  checkDeadline?: (() => void) | null;
  convergenceSpacingFraction?: number;
}): BoundedNelderMeadResult<T> {
  const { evaluate, value, seed, lo, hi, spacing, maxEvals } = opts;
  const checkDeadline = opts.checkDeadline ?? null;
  const convFrac = opts.convergenceSpacingFraction ?? 1e-4;
  const n = seed.x.length;
  if (
    n === 0 || lo.length !== n || hi.length !== n || spacing.length !== n ||
    ![...seed.x, ...lo, ...hi, ...spacing].every(Number.isFinite) ||
    lo.some((v, i) => !(v < hi[i])) || spacing.some((v) => !(v > 0))
  ) {
    throw new RangeError(
      `boundedNelderMead: seed/lo/hi/spacing must be equal-length finite arrays with lo < hi and spacing > 0 (got n=${n})`,
    );
  }
  if (!Number.isInteger(maxEvals) || maxEvals < n) {
    throw new RangeError(`boundedNelderMead: maxEvals must be an integer >= dimension ${n} (got ${maxEvals})`);
  }
  if (!(convFrac > 0) || !Number.isFinite(convFrac)) {
    throw new RangeError(`boundedNelderMead: convergenceSpacingFraction must be finite and > 0 (got ${convFrac})`);
  }
  const clamp = (x: readonly number[]): number[] =>
    x.map((v, i) => Math.min(hi[i], Math.max(lo[i], v)));
  const seedX = clamp(seed.x);
  if (seedX.some((v, i) => v !== seed.x[i])) {
    throw new RangeError(`boundedNelderMead: seed point ${JSON.stringify(seed.x)} is outside [lo, hi]`);
  }
  const seedF = value(seed.result);
  if (!Number.isFinite(seedF)) {
    throw new RangeError(`boundedNelderMead: seed value must be finite (got ${seedF})`);
  }
  type Vertex = { x: number[]; result: T; f: number };
  let evals = 0;
  const evaluated = (raw: readonly number[]): Vertex => {
    const x = clamp(raw);
    const result = evaluate(x);
    evals += 1;
    const f = value(result);
    if (!Number.isFinite(f)) {
      throw new RangeError(`boundedNelderMead: objective returned non-finite value ${f} at ${JSON.stringify(x)}`);
    }
    return { x, result, f };
  };
  // Deadline is honoured from the very first evaluation, seed
  // simplex included (an already-expired deadline must not burn
  // n objective evaluations before noticing).
  checkDeadline?.();
  const simplex: Vertex[] = [{ x: seedX, result: seed.result, f: seedF }];
  for (let axis = 0; axis < n; axis++) {
    const x = [...seedX];
    x[axis] += spacing[axis];
    if (x[axis] > hi[axis]) x[axis] = seedX[axis] - spacing[axis];
    const vertex = evaluated(x);
    // Degenerate initial simplex: the offset vertex clamped back
    // onto the seed (seed at a bound, spacing wider than the
    // remaining range). Spread would read 0 and the loop below
    // would report converged=true without a single reflection —
    // refuse by name instead.
    if (vertex.x.every((v, i) => v === seedX[i])) {
      throw new RangeError(
        `boundedNelderMead: degenerate initial simplex on axis ${axis}: spacing ${spacing[axis]} at seed ${seedX[axis]} collapses onto the seed within [${lo[axis]}, ${hi[axis]}]`,
      );
    }
    simplex.push(vertex);
  }
  const sortSimplex = (): void => {
    simplex.sort((a, b) => a.f - b.f);
  };
  sortSimplex();
  let converged = false;
  while (evals + (n + 2) <= maxEvals) {
    checkDeadline?.();
    const spread = Math.max(
      ...Array.from({ length: n }, (_, axis) =>
        (Math.max(...simplex.map((p) => p.x[axis])) - Math.min(...simplex.map((p) => p.x[axis]))) / spacing[axis],
      ),
    );
    if (spread < convFrac) {
      converged = true;
      break;
    }
    const centroid = Array.from({ length: n }, (_, axis) =>
      simplex.slice(0, n).reduce((s, p) => s + p.x[axis], 0) / n,
    );
    const worst = simplex[n];
    const reflected = evaluated(centroid.map((c, axis) => c + (c - worst.x[axis])));
    if (reflected.f < simplex[0].f) {
      const expanded = evaluated(centroid.map((c, axis) => c + 2 * (c - worst.x[axis])));
      simplex[n] = expanded.f < reflected.f ? expanded : reflected;
    } else if (reflected.f < simplex[n - 1].f) {
      simplex[n] = reflected;
    } else {
      const contracted = evaluated(centroid.map((c, axis) => c + 0.5 * (worst.x[axis] - c)));
      if (contracted.f < worst.f) {
        simplex[n] = contracted;
      } else {
        for (let i = 1; i <= n; i++) {
          simplex[i] = evaluated(
            simplex[i].x.map((v, axis) => simplex[0].x[axis] + 0.5 * (v - simplex[0].x[axis])),
          );
        }
      }
    }
    sortSimplex();
  }
  // The seed is kept unless strictly improved, so the returned
  // point's provenance is unambiguous.
  // If nothing strictly improved on the seed, return the seed
  // vertex ITSELF (constructed explicitly — never searched for
  // by identity or coordinates, both of which can miss after
  // shrink steps replace vertices).
  const best: Vertex = simplex[0].f < seedF
    ? simplex[0]
    : { x: [...seedX], result: seed.result, f: seedF };
  const onBoundary = best.x.some(
    (v, i) => v <= lo[i] + convFrac * spacing[i] || v >= hi[i] - convFrac * spacing[i],
  );
  return { x: [...best.x], result: best.result, f: best.f, evals, converged, onBoundary };
}
