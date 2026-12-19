# Changelog — Imagined Cosmos (research/imagined-cosmos)

Behaviour changes to the physics layer that downstream callers can
observe, newest first. Science-claim changes are called out
explicitly; everything else is numerics/contract hardening.

## 2026-11-12 — OL=0 backgrounds accepted; analytic tol scale; in-place RK4 step (PR #2384)

- Matter-only `omega_lambda0 = 0` no longer rejected at
  construction: Ez/distances evaluate normally; the CPL
  teaching outputs are NaN there (documented undefined map).
  One shared `assertNuBelowOne` predicate (theory.ts) backs
  computePredictions, comovingDistance, and solveGrowth.
- comovingDistance tolerance scale is the analytic endpoint
  bound |z|*max(1/E) (E monotonic), replacing the 129-point
  trapezoid paid per call. Growth node loop uses an in-place
  RK4 step (bit-identical stage arithmetic, no per-interval
  allocations). FD oracle densities come from data.FIDUCIAL.

## 2026-11-11 — validation completed in computePredictions (PR #2384)
## 2026-11-12 — profileDelta compares grid identity; twin precheck unified (PR #2387, round 9)

- JointAllProfilePoint carries omSteps/growthMode/sigma8Anchor
  and profileDelta refuses points differing in any of them
  (not only evaluated range/skips). Evaluated Om ranges are
  tracked from evaluated nodes only (empty sentinels until
  the first node runs). The anchored twin prechecks collapse
  into the single growth-domain check that subsumes them.

## 2026-11-12 — NM seed fallback explicit; fit finiteness guards completed (PR #2386, round 9)

- boundedNelderMead returns the seed vertex explicitly when
  nothing strictly improves on it (no identity/coordinate
  search), honours the deadline from the first seed-simplex
  evaluation, and its docblock sits on quadraticForm again.
  soundHorizonStarFitMpc gains the output finiteness guard its
  drag sibling has; priorCholesky throws a named RangeError.
  Performance-stub test restores the original descriptor.

## 2026-11-12 — hook gate test-only; integrity before any solve (PR #2385, round 9)

- Hook gate narrowed to NODE_ENV exactly "test" (a dev server
  with the marker can no longer swap the dataset); non-finite
  data raise the integrity error before any solve; the beta
  integrity arm is labelled the defensive invariant it is.
  verify-desi: manifest unreadable exits 76 (cannot-check),
  distinct from byte divergence (1). Nested/root CI drift
  guard tolerates standalone checkouts explicitly.
## 2026-11-12 — restored seam-lost guards; deriv overflow named (PR #2388, round 9)

- Restored (verified by execution, not assumed): browser
  refusal in the BAO hook gate, the at-beta physical-chi2
  guard, suite env save/restore + Node>=22 assert, and the
  E^2 = 0 turnaround test — all lost at rebase seams in
  round 8's cascade and caught by exact-head review.
- Growth deriv names E^2 overflow at extreme nu instead of
  flowing Inf/NaN through RK4 stages; matter-dilution
  exponent has one definition (`matterExponentFor`).
## 2026-11-12 — records at the round-9 stack head (PR #2391, round 9)

- Records re-measured at this head (140-test suite 352.9 s;
  golden 130.6 s in-suite, 128.2 s standalone; 2026-11-12
  Israel Standard Time (UTC+02:00)) — identical figures in
  README and note §6.3. Golden transcript byte-identical
  across the round-9 cascade; all four whitepaper guards pass.

## 2026-11-12 — records at the round-8 stack head (PR #2391, round 8)

- Runtime records re-measured at this head and unified on one
  set of figures in README and note §6.3 (140-test suite
  358.3 s; golden 126.4 s in-suite, 130.2 s standalone;
  2026-11-12 Israel Standard Time (UTC+02:00)). Golden
  transcript byte-identical across the cascade; all four
  whitepaper guards pass on the final tree.

## 2026-11-11 — purity caveat restored; floor count cap exercised (PR #2389, round 8)

- cmb.ts header again states the module-global BAO dataset
  dependence (the purity NOTE a rebase seam had dropped);
  early.ts test hooks take the same {test, development}
  allow-list + browser refusal as bao.ts, and the anchor
  cache's size is stated once from measurement (~4 MB heap
  at the 65536-entry cap, Node 24). The suite now calls
  clearStandardAnchorCache() on teardown.
- `adaptiveSimpson` floor-accept COUNT cap is injectable
  (maxFloorAccepts, default 4096) and exercised: at cap 1 the
  x^0.7 integrand fails closed with typed exhaustion.
  exchangeExtendedE2 enforces the same z > -1 domain as
  exchangeSoundHorizonDimless. The round-6 delta figure
  below is corrected to its actual 8e-12.

## 2026-11-11 — exchange overflow kind; deriv inlines validated E^2 (PR #2388, round 8)

- The exchange overflow case (fp64 overflow of the matter
  term at very negative nu, e.g. -300) is its own classifier
  kind: sampling rejects it identically to the throwing path,
  while scan paths keep counting such cells as excluded via
  the per-cell ExchangeBackgroundError (their contract).
  `baoScanBest` boolean opts are typeof-guarded.
- Growth `deriv` inlines the already-validated E^2 closed
  form instead of calling exchangeE2 (with its six boundary
  validations) at every RK4 stage; validation runs once in
  resolveGrowthParams. Values unchanged (suite pins hold).
  proto-exchange-bao.py runs its scan under a __main__ guard.

## 2026-11-11 — shared physical-chi2 contract; chiStar oracle off LCDM (PR #2386, round 8)

- One `isPhysicalChi2` predicate (numerics.ts) now backs the
  finiteness/non-negativity check in the BAO profiled path,
  `baoChi2AtBeta`, and the CMB prior form — the at-beta and
  prior entry points previously returned unchecked quadratic
  forms. Nelder-Mead header claims are scoped to what the
  kernel does (inside contraction only; seed carries the
  caller's pre-scored result, tracked by coordinates).
- New tests: deadline with no monotonic clock fails closed by
  name (performance stubbed), in-scan expiry, and an
  independent trapezoid oracle for chi*/R/lA at nu != 0.
  The cmb.ts header now reports both density conventions'
  refined numbers and states that no quoted exclusion depends
  on the choice.

## 2026-11-11 — BAO integrity before any solve; twin opt-in at the wrapper (PR #2385, round 8)

- The componentwise-positive/finite data check runs BEFORE
  any Cholesky solve consumes the data vector, so NaN/Infinity
  data raise `BaoDataIntegrityError` (not a downstream bare
  RangeError); the now-unreachable non-finite-beta arms are
  removed. `baoChi2ProfiledOrInfinity` gains an explicit
  `allowTwinRegion` opt-in (boolean-typed) — the twin-region
  truncation is named at the call site instead of silent.
- Test-hook gate also refuses browser builds outright
  (`window` present), regardless of env factors. Suite env
  factors are saved/restored around the run. verify-desi:
  unclassified fetch failures exit 76 distinctly from genuine
  divergence (1); 3xx is unclassified, not divergence.
  Nested ci.yml gains the verify:desi step, with a drift guard
  pinning its setup block to the root gate's. `engine-strict`
  (.npmrc) + a suite-start Node>=22 assert.

## 2026-11-11 — validation completed in computePredictions (PR #2384, round 8)

- `nu >= 1` is rejected at construction for the CVC-1.0
  background; `omega_m0 >= 0` and finite `alpha` are checked in
  the same single validation block. Ez caller audit (this
  round): no in-repo caller of `Ez` exists outside theory.ts
  (optimizer/SolverLoop consume w0/wa via computeResiduals and
  distances via the sentinel-owning comovingDistance), so the
  fail-closed Ez cannot crash an existing app path; the E^2 = 0
  turnaround contract is pinned by test.
- Growth grids are Float64Array (exact 3*(steps+1)*8-byte
  footprint); eval try-body re-indented.
## 2026-11-11 — whitepaper records refreshed at the round-7 stack head (PR #2391, round 7)

- Runtime records unified on ONE measurement at this head
  (2026-11-12 Israel Standard Time (UTC+02:00), a GAL Runtime workstation,
  Node v24.21.0): profile script 124.6 s standalone (23:16),
  125.8 s in-suite, full 137-test suite 355.4 s (started 23:19,
  load average 1.20) — identical figures in README and note
  §6.3. The golden transcript is byte-identical across the
  round-7 cascade (physics values unchanged by the parent
  rounds' contract fixes), and all four whitepaper guards pass
  against the rebased tree.

## 2026-11-11 — one stamp-validated physics compile; parser branches pinned (PR #2390, round 7)

- New `scripts/build-physics.cjs` is the ONE physics compile
  (entry list + invocation) for the root gate, nested ci.yml,
  both verifiers, the regression suite, the bench, and the
  profile script. Shared builds (`IC_PHYSICS_BUILD_DIR`) carry
  a source-mtime stamp; consumers refuse stale/partial builds
  by name instead of testing outdated JS. Nested ci.yml uses
  `${{ runner.temp }}` instead of a hardcoded /tmp path.
- Union3 parser fail-closed branches (header, column identity,
  dropped-field identity, row arity, non-finite values, covmat
  shape) each have a named-throw test. Prototype subprocess
  timeout raised 120 s -> 300 s (gate-bound headroom). Bench
  record refreshed to one figure everywhere: 251 cells in
  97.6 ms = 0.389 ms/cell (2026-11-11).

## 2026-11-11 — coverage error typed by explicit path; changelog measurements pinned (PR #2389, round 7)

- `profileJointTopK` takes an explicit `coveragePath`
  ("conserved" | "exchange") selecting the coverage-error
  type; it is no longer inferred from `allowZeroDensities`.
  The round-6 entry's quoted measurement (chi2
  14.964960451088, 152 polish evaluations at nu=0) is now
  pinned by a test, and this file's formerly interleaved
  #2388/#2389 sections sit under single dated headings with
  the superseded "unchanged" claim pointing forward.
- `levelRegions` throws the named bracket error when a region
  is already open at the first scan point (was an opaque
  TypeError). Budgeted-floor accuracy asserts at the
  guarantee bound (2*tol; measured ~5e-15). Anchor-cache size
  restated from measurement (~4 MB heap at cap on Node 24).
  The golden-transcript test is renamed to say what it is: a
  drift guard.

## 2026-11-11 — caller-error taxonomy completed; exchange domain in the classifier (PR #2388, round 7)

- Missing/invalid `sigma8Anchor` arguments throw plain
  `RangeError` (caller errors), never the skippable
  `GrowthOutOfDomainError`; the anchored twin/reference-density
  precheck messages are variant-correct, and anchored exchange
  at Om > 1-nu is pinned evaluating (chi2 15.35 at nu=0.3,
  Om=0.8) while the conserved twin exclusion throws.
- `backgroundDomainIssue` carries an explicit exchange E^2 term
  (flat closure, monotone numerator): exchange validity is
  classified in the one predicate, sampled-equivalent to the
  throwing path in the suite. The unreachable TwinDomainError
  arm in `baoChi2ProfiledOrInfinity`'s catch is removed (the
  precheck decides twin exclusion deterministically).
  `allowTwinRegion` rejects non-booleans.
- `growthModelApproximate` derives from the single
  `GROWTH_MODEL_IS_APPROXIMATE` constant in growth.ts; the
  conserved flatness default is stated in the growth.ts header
  and pinned by an equality test; pin-table aliases
  (`PROVISIONAL_PINS`, `pinBand`) deleted in favour of
  `EXACT_IC_PINS`/`pinBandRel`.

## 2026-11-11 — like-for-like deltas enforced; aStart sensitivity made analytic (PR #2387, round 7)

- New `profileDelta(a, b)`: the like-for-like rule for cross-nu
  chi2 differences (equal `evaluatedOmMin/Max` and
  `skippedNodes`) is enforced in code, not only documented on
  the type. The allowSkips test now also pins the evaluated
  range itself ({0.3, 0.4} of a {0.3..0.6} grid).
- The aStart-sensitivity test now states and asserts what the
  3.59% is: under EdS-transplant ICs D1 scales exactly as
  aStart^(1-p) (no aStart->0 converged reference exists — the
  ratio between two starts equals the analytic convention
  factor, asserted against the closed-form growing-mode root).
- Work-bound message corrected to its real unit: 1000 Om
  NODES (~2 growth solves each), not "1000 growth solves".

## 2026-11-11 — monotonic deadline; NM cap/degeneracy pinned; refined convention check (PR #2386, round 7)

- `jointProfileAtNu` deadline clock never falls back to
  `Date.now()`: without `performance.now`, a requested deadline
  throws a named `RangeError` up front.
- `boundedNelderMead` refuses a degenerate initial simplex
  (offset vertex clamping onto the seed) by name instead of
  reporting zero-spread convergence; the hard eval cap —
  including seed-simplex evaluations — is pinned by kernel
  tests. In `cmb.ts` the 400 cap is now described as bounding
  polish evaluations (grid node evaluations are separate and
  reported via `gridChi2` provenance).
- New refined alternative-convention test: under the rescaled
  `omega_b` residual, the refined argmin stays at nu=-0.01..-0.02
  and the ±0.04 exclusions survive (measured dChi2 20.9 / 82.3);
  the flat-bottom location is not a convention artifact at the
  sampled nodes, its depth at -0.04 remains convention-marginal.

## 2026-11-11 — BAO integrity hoisted; hook gate is an allow-list (PR #2385, round 7)

- Data integrity (`componentwise positive and finite`) is now
  enforced on EVERY `baoChi2Profiled` call, before beta is formed:
  a single non-positive datum throws `BaoDataIntegrityError` even
  when it would still yield beta > 0. Previously the check lived
  only in the beta <= 0 branch.
- The BAO test-hook gate is an allow-list: `NODE_ENV` must be
  `"test"` or `"development"` (plus `IC_ALLOW_TEST_HOOKS=1`).
  Unset/`staging`/`production` refuse; the previous denylist
  (`!= "production"`) failed open on unenumerated values.
- `baoScanBest` range admissibility comes from the shared
  `backgroundDomainIssue` classifier at the range corners (one
  combined error message; twin handling unchanged).
- Root gate runs `npm run verify:desi` as its own named step;
  timezone labels in records now read "Israel Standard Time
  (UTC+02:00)" ("IST" alone is UTC+05:30 in common usage).

- New `scripts/build-physics.cjs` is the ONE physics compile
  (entry list + invocation) for the root gate, nested ci.yml,
  both verifiers, the regression suite, the bench, and the
  profile script. Shared builds (`IC_PHYSICS_BUILD_DIR`) carry
  a source-mtime stamp; consumers refuse stale/partial builds
  by name instead of testing outdated JS. Nested ci.yml uses
  `${{ runner.temp }}` instead of a hardcoded /tmp path.
- Union3 parser fail-closed branches (header, column identity,
  dropped-field identity, row arity, non-finite values, covmat
  shape) each have a named-throw test. Prototype subprocess
  timeout raised 120 s -> 300 s (gate-bound headroom). Bench
  record refreshed to one figure everywhere: 251 cells in
  97.6 ms = 0.389 ms/cell (2026-11-11).

## 2026-11-11 — theory surface fail-closed; speculative kernel removed (PR #2384)

Observer-visible changes at this stack level:

- `computePredictions` validates once (finite `nu`/`nu2`/densities,
  `omega_lambda0 != 0`, `H0 > 0`) before deriving any observable;
  previously only `comovingDistance` checked, so `H0 = 0` yielded
  plausible `w0`/`wa`/`Ez` values.
- `Ez` fails closed: `E^2(z) < 0` throws `RangeError` instead of
  silently clamping to `H = 0` (`E^2 = 0` still returns 0);
  `omegaLambdaEff` throws at an `E^2 = 0` turnaround instead of
  dividing by zero. `comovingDistance` keeps its signed-Infinity
  sentinel (endpoint precheck), and `chi(0) = 0` unconditionally.
- A non-finite magnitude estimate inside `comovingDistance` with
  `E^2 > 0` at both endpoints (overflow of a finite integrand)
  throws `QuadratureExhaustionError` instead of flattening into
  the non-expanding sentinel.
- `neumaierSum` removed from `numerics.ts`: it had no production
  caller (speculative, tracked in #2392); it returns with the
  consumer that needs it. Rollback: reverting restores it and
  its adversarial-cancellation test.

Also: `solveGrowth` Hermite queries use node second derivatives
cached at construction (no per-query derivative re-entry; same
values), and the growth header now says step-doubling
self-convergence rather than accuracy. New independent
finite-difference oracle validates `D1` at `nu != 0` (the numeric
pins are labelled regression-only).
## 2026-11-10 — whitepaper guard hardening (PR #2391, round 6)

- Note-vs-golden transcript guard compares line skeletons exactly
  and numeric fields within 1e-9 relative (byte-verbatim flaked on
  low-order digit drift from parent numerics). The profiler JSON
  now emits the full `regions4` list alongside `region4`.
- "Positive-only" interval wording replaced by "closed interval
  (both endpoints positive)"; the framing guard rejects
  `positive-only` in note and golden.
- `wpSectionOf` requires a heading boundary and exactly one match;
  `pinOnLine` permits documented multiplicity (every labelled
  digest must still equal the pin) and follows the new
  `file = digest` bao.ts header.
- One runtime record (2026-11-10 IST, UTC+02:00, a GAL Runtime workstation,
  Node v24.21.0) in README, note, and test comment: profile script
  129.6 s standalone, 131.9 s in-suite, full 124-test suite 377.1 s.
- Online-verification record carries full 64-hex digests and an
  unambiguous "Israel Standard Time (UTC+02:00)" label.

## 2026-11-10 — conserved polish realigned to the shared kernel (PR #2389, round 6)

Conserved-path changes in this PR, enumerated (supersedes the
"unchanged apart from error wording" claim in the 2026-11-10
round-5 entry below):

- Polish: this PR's extracted `polishJointMinimum` had reverted
  to Infinity-scored out-of-bounds candidates, a 1e-12 onBoundary
  threshold, and a soft eval cap. Round 6 replaces it with the
  shared `boundedNelderMead` kernel from #2386 (clamp-before-
  score, stored vertex == scored point, hard 400 cap counting
  performed evaluations, onBoundary at 1e-4 of spacing).
  Measured delta on the standard 675-node profile at nu=0:
  chi2 14.964960451088 vs the #2386-level 14.964960451080
  (delta 8e-12 — an earlier "<1e-14" here was an arithmetic
  slip; the suite pin asserts chi2/evals to 1e-9/exact;
  identical 152 polish evaluations). Boundary
  and interior onBoundary/converged cases are now asserted.
- Partial coverage: the shared profiler scans the whole grid
  collecting invalid-node counts before throwing (timing only;
  conserved error type/message family unchanged, RangeError).
- `jointProfileAtNu` deadline uses a monotonic clock and rejects
  a null/non-object grid by name; the Planck prior is deep-frozen.
- Rollback: reverting restores this PR's extracted polish; no
  quoted exchange value changes (golden re-verified in-suite).

## 2026-11-10 — exchange contract completion (PR #2388, round 6)

- Invalid-variant caller errors are plain RangeError everywhere
  (fsigma8 entry points, baoChi2AtBeta validated at its own
  boundary); GrowthDomainError is reserved for genuine domain
  exclusions, so a mistyped variant can never be scan-skipped.
  baoDomainRejected/backgroundDomainIssue are variant-aware —
  one predicate for throwing and Infinity-wrapper paths. The
  exchange profile rejects a profiled-mode sigma8Anchor instead
  of ignoring it. solveGrowth validation/defaulting is a single
  resolveGrowthParams pass (flatness default unchanged: in-repo
  callers pass omega_lambda0 explicitly, audited). Wording:
  growing-mode ICs are the matter-era ASYMPTOTIC of this
  radiation-free background; A = 1 is a convention motivated by
  (not identical to) a Planck A_s anchor. The exchange BAO
  Python prototype now runs offline in the suite against every
  golden line. No quoted number changed AT THAT ROUND (round 7 re-pins are itemised in its entry above).

## 2026-11-10 — growth-block contract completion (PR #2387, round 6)

- `jointAllProfileAtNu` results carry the evaluated Om range
  (`evaluatedOmMin/Max`): cross-nu deltas require equal evaluated
  ranges, not merely equal skip counts. `opts.sigma8Anchor` is
  supported in anchored mode and rejected in profiled mode; a
  base `GrowthDomainError` (e.g. a non-finite anchored result)
  propagates even with `allowSkips` (tested). The CMB scalar
  floor is prechecked at the grid corner by name instead of
  failing mid-scan. `fsigma8Chi2Profiled` has the same explicit
  finite-result guard as anchored mode. No quoted value changes;
  test wording now says internal ordering, never a bound
  direction. Rollback also restores the previous shared Python
  resolver/opt-out behaviour for the BAO oracle (see the
  2026-11-09 entry below).

## 2026-11-10 — shared bounded Nelder-Mead kernel (PR #2386, round 6)

- The joint profiler's polish moved to `boundedNelderMead` in
  numerics.ts. Candidates are clamped BEFORE scoring and the
  stored vertex is the scored point (the previous inline polish
  clamped a copy, so a vertex and its score could disagree);
  `refinement.evals` now counts evaluations actually performed
  (seed supplied, no final recompute) under the same hard 400
  cap; `onBoundary` uses the convergence fraction (1e-4 of
  spacing). Quoted refined values are unchanged within their
  suite tolerances (independent-minimizer oracle re-asserted).
- `jointProfileAtNu` rejects a null/non-object grid by name and
  its deadline uses a monotonic clock; the Planck prior constant
  is deep-frozen so its cached Cholesky factor cannot desync.
  Exclusion framing is unchanged and remains: +0.04 robust,
  -0.04 convention-marginal (shift -11.4 vs dChi2 21.9, quoted
  together below). Rollback: revert restores the inline polish.

## 2026-11-09 — conserved-profiler tightening (PR #2389)

The recombination PR also tightened the shared conserved profiler
path (jointProfileAtNu via profileJointTopK): the EXCHANGE path
adds fail-closed partial-coverage refusal, throwing the structured
ExchangeCoverageError instead of returning a truncated minimum.
At THIS round the conserved path's behaviour changed only in
error-type wording (jointProfileAtNu keeps throwing plain
RangeError, as before; no truncated minimum ever existed on
that path). Round 6 later made real conserved-path changes —
the 2026-11-10 round-6 entry above enumerates them and
supersedes any broader reading of "unchanged" here. skippedNodes became a
documented diagnostic; chi* quadrature unified at 1e-12. Consumers:
only the in-stack joint profilers and their tests. Rollback: revert
#2389 together with this entry; no external consumers exist in-repo.

Also in this round: the #2386 photon-density reference-temperature
correction (removing a spurious (2.7255/2.725)^4 double-scaling;
2.469e-5 is the canonical photon density AT T_CMB = 2.7255 K —
Fixsen 2009 temperature, the convention CAMB/Planck use — and the
code now keeps that reference exact) shifted the exchange profile
at the ~0.05 chi2 level (min 11.613 -> 11.612, dChi2(0) 5.14 ->
5.11, region [1.56e-4, 2.33e-3] -> [1.53e-4, 2.33e-3]); the golden
transcript was regenerated and conclusions are unchanged. The
chi* quadrature unification at 1e-12 moves conserved
sound-horizon values by ~2e-12 relative (measured on the
conserved integrand at the Planck point: 6.3e-14 absolute on
chi* = 0.0324389...; earlier wording claiming conserved numbers
"do not move" was imprecise — they move at that level, eight
orders below every quoted precision). Correction to the
#2388-era guidance below: consumers must NOT rely on
`allowSkips`-style best-effort joint-all minima; a partial grid
is refused by default everywhere in this stack, and the supported
move is narrowing the grid to the physical region.


## 2026-11-09 — exchange variant + exact growing-mode ICs (PR #2388)

### Exact growing-mode initial conditions

The growth solver's initial conditions changed from the
Einstein-de Sitter transplant (D = a, D' = a at aStart) to the
matter-era ASYMPTOTIC growing mode of this radiation-free
background, D ~ A a^p with p from `matterEraGrowingExponent`
(growth.ts), normalised at EQUAL CURVATURE AMPLITUDE (A = 1 for
every model). A = 1 is a convention motivated by a Planck A_s
anchor, not a transfer-function-normalised Planck amplitude. This intentionally re-pins — and in
one case RETRACTS — previously reported numbers:

- conserved D1 ratio (0.05 twin setup): 0.82665 (EdS) -> 0.81649
  (exact ICs, D(aStart) = aStart) -> 1.00706 (equal amplitude).
  The 0.81649 value carried the convention factor aStart^(1-p)
  = 0.81 at aStart=1e-3; at equal amplitude the ratio is
  aStart-invariant (asserted).
- anchored sigma8 at nu=+0.05: 0.670 -> 0.662 -> 0.81619.
- anchored dChi2 at nu=+0.05: ~23.5 -> ~25.7 -> 0.785. The
  growth-amplitude "teeth" were the normalisation convention;
  no anchored-amplitude exclusion survives at equal amplitude
  (residual discrimination is the f(a) shape). The same applies
  to the illustrative anchored exchange dChi2 (> 30 -> ~1.07).

Numbers quoted by #2385/#2387 bodies from before this change are
superseded by the re-pinned values in the regression suite.

### API tightenings

- `solveGrowth` has always rejected `aStart > 1e-2` at this stack
  level's parentage where the growing-mode IC applies; the bound
  is unchanged (a duplicated, unreachable check was removed; the
  single range check remains). No behaviour change, no break.
- `baoUnitPredictions`/`baoChi2Profiled` gained a `variant` third
  positional in this PR. A boolean third argument (the pre-#2388
  `allowTwinRegion`) now FAILS CLOSED with a named error at every
  entry point (no deprecated shim); callers pass
  `(nu, omega_m0, variant, allowTwinRegion)`.
- `baoChi2ProfiledOrInfinity` gained the same `variant` parameter;
  exchange domain failures map to the +Infinity rejection.
- `exchangeBaoGrowthProfileAtNu` results carry `illustrative: true`
  in anchored mode (the anchor is a Planck-LCDM yardstick, not
  recombination-consistent for exchange). Exchange growth throughout
  this stack uses the standard smooth-DE perturbation equation on
  the exchange background — a background-effect approximation, not
  the full Gómez-Valent & Solà interacting perturbation theory.
- `solveGrowth` flatness default (both variants): when
  `omega_m0` is supplied without `omega_lambda0`, Lambda defaults
  to `1 - omega_m0` (previously conserved silently inherited the
  fiducial Lambda, producing non-flat backgrounds nobody asked
  for); an explicitly non-flat exchange pair throws up front.
- `baoScanBest` throws on excluded cells unless `allowExcludedCells`,
  and on tied argmin when `allowTiedArgmin: false`.

### Rollback

Revert this PR's commits. Consumers are in-stack only (tests, eval,
later stack levels): the stacked children of #2388 (direct child
#2389, then #2390 and #2391 above it) must be reverted or
rebased first, in reverse stack order. After revert, the growth
solver returns to EdS-transplant ICs (D1 values shift back by the
~1.3% IC systematic; the re-pinned centres above revert with the
code). No data migrations, no external consumers.

## 2026-11-09 — anchored-growth honesty pass (PR #2387, review round)

- Anchored mode is now documented as what it is: a delta-prior
  constant-S8 yardstick, not a calibrated Planck likelihood,
  and EXPERIMENTAL at this stack level (do not quote anchored
  numbers as science; #2388 replaces both the growth ICs and
  the amplitude normalization underneath them). Anchored dChi2
  values are an unquantified delta-prior substitution — not
  likelihood ratios; no bound direction is claimed. Anchor
  sensitivity is measured in-suite (+/-1 sigma8-sigma (0.74%;
  not one S8-sigma, which is ~1.6%) and
  +/-2%: dChi2(0.05) moves 23.5 → 20.1–26.7, sign robust).
  `PLANCK_SIGMA8_SIGMA` exported for such analyses. No anchored
  number changes at the central anchor.
- Test prerequisite note: `IC_PYTHON` is refused whenever CI
  is defined (any value); developers with CI exported locally
  must unset IC_PYTHON (the resolver error says so).
- Rollback surface note: this PR also unified the test suite's
  Python resolver/opt-out (shared resolvePython), which the BAO
  oracle from #2385 uses too — reverting this PR alone restores
  the previous per-test IC_PYTHON/opt-out behaviour for the BAO
  oracle as well. Revert with that in mind.
- All provisional (pre-#2388) numeric pins single-sourced in one
  `PROVISIONAL_PINS` table in the regression suite with one
  relative band per quantity kind; fsigma8.ts comments no longer
  restate values that #2388 will move.
- proto-fsigma8 relabelled as a cross-implementation transcription
  check (same equations by design), not independent evidence.
- `jointAllProfileAtNu` anchored mode prechecks the whole grid's
  effective twin domain up front; array grid/opts rejected
  explicitly. `IC_PYTHON` refused under CI. Golden print-quantum
  written as an explicit half-last-digit formula.

## 2026-11-09 — joint profiler refinement (PR #2386, review round)

- `jointProfileAtNu` now refines each slice off the grid (bounded
  deterministic Nelder-Mead polish from the best grid node) and
  reports `gridChi2` + `nodeSpacing`. **Quoted values change:**
  refined profile minimum 12.142 at nu=-0.02, refined chi2(0) =
  14.965 (raw grid nodes unchanged: 15.218 / 33.388). The refined
  chi2(0) - min is 2.8 — most of the grid-node profile's apparent
  nu<0 offset was discretization; no central-value preference is
  claimed. Refined slices are stable to ~1e-8 under a half-step
  grid realignment (measured 1.5e-9..1.1e-8; asserted < 1e-6),
  separating the dChi2 > 10 exclusions at nu=+/-0.04 (21.9 /
  85.1) from grid systematics. Fit adequacy: min chi2 12.14 on
  12 dof (chi2/dof ~1.01); exclusions are conditional on the
  documented systematics budget (incl. the +1.7-sigma lA
  formula offset), not calibrated frequentist limits. The
  polish reports converged/evals/onBoundary; the five quoted
  slices converge strictly interior (asserted).
- The density-convention choice (rescaled fits, unrescaled
  omega_b residual) is a quantified systematic across the whole
  exclusion range: identical at nu=0; signed shifts +5.6
  (-0.02), -1.2 (+0.02), -11.4 (-0.04), -9.7 (+0.04)
  (regression-pinned to +-0.3). The +0.04 exclusion (85.1)
  towers over it; the -0.04 exclusion (21.9) exceeds it by only
  ~10.5 after full subtraction and is convention-marginal.
- `baoChi2AtBeta` enforces the shared -0.5 <= nu < 1 domain at
  its own boundary; `quadraticForm` rejects dimension mismatches
  itself; `dragSoundHorizonMpc` guards its output near the
  omega_m floor. Rollback for the profiler change: drop the
  polish block in cmb.ts — chi2 returns to grid-node values
  (pins recorded above).

## 2026-11-09 — BAO error taxonomy (PR #2385, review round)

- Corrupt-data profile failures (non-finite `q^T C^-1 d`, or
  non-positive/non-finite `beta` with a finite positive denominator)
  now throw the new `BaoDataIntegrityError`, distinct from the
  model-side `BaoProfileDegeneracyError`. `baoChi2ProfiledOrInfinity`
  maps only the degeneracy to `chi2 = +Infinity`; data corruption
  propagates loudly instead of masquerading as a sampling rejection.
- The twin-exclusion predicate is single-sourced as
  `isTwinExcluded(nu, omega_m0)`; the boundary `Om = 1 - nu`
  (twin Lambda' = 0) is documented and tested as excluded (open
  twin domain), and the region is renamed "non-positive-Lambda
  twin" accordingly.
- `baoScanBest.chi2Spread` is clamped at 0 when the winning cell
  sits in a truncated slice (was able to go negative);
  `truncatedSlices` flags the understatement.

## 2026-11-09 — fp64 numerics hardening (PR #2384, review rounds)

- `adaptiveSimpson` now fails closed: a non-finite integrand sample
  throws immediately, and exhausting `maxDepth` with an error estimate
  still above tolerance (and above the fp64 roundoff floor) throws
  `RangeError` instead of silently returning an out-of-tolerance
  value.
- `solveGrowth` validates its domain: `steps` integer >= 100,
  `aStart` in [1e-8, 1e-2] (matter-era growing-mode IC; the lower
  bound keeps `a^-3` overflow / log-span NaN out of the
  integrator), finite
  densities, `nu < 1`, `omega_m0 > 0`, `omega_lambda0 >= 0`, and
  `E^2(1) > 0`. Each previously returned a finite but meaningless
  D1/f1.
- `comovingDistance` returns `+Infinity` where `E^2 <= 0` on
  `[0, z]` (no expanding background) instead of throwing from inside
  the quadrature, restoring the pre-adaptive soft-fail sentinel that
  optimizer/likelihood probes rely on.

## 2026-11-07 — fp64 numerics layer + linear growth kernel (PR #2384)

- **Behaviour change:** `comovingDistance` switched from the fixed
  N=200 midpoint rule to adaptive Simpson quadrature (tol 1e-12).
  Distance values shift by up to ~7e-6 relative (worst at z=5) — the
  old rule's truncation error, eight orders above the fp64 floor.
  Affected callers: everything consuming
  `computePredictions(...).comovingDistance` (likelihood, optimizer,
  UI distances); pinned regression values were regenerated.
  **Rollback:** restore the midpoint integrator inside
  `comovingDistance` (theory.ts) — one function; the pinned values
  in `tests/physics-regression.test.cjs` and `eval/eval.mjs` revert
  to the pre-change constants with it. Measured cost of the new
  rule: ~26 us/call vs ~7.7 us/call at z=1.5 (3.4x, immaterial on
  every likelihood path measured).
- New `numerics.ts` (adaptive Simpson, Neumaier summation, RK4) and
  `growth.ts` (`solveGrowth`: linear D(a), f(a) on the CVC-1.0
  background, smooth-DE approximation documented in the header).
  No science-claim change.
