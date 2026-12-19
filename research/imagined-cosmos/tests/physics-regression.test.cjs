/* eslint-disable @typescript-eslint/no-require-imports -- Node's built-in test runner loads temporary CommonJS output. */
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { mkdtempSync, readFileSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join, resolve, isAbsolute } = require("node:path");
const { after, before, test } = require("node:test");

// Test-hook gate (bao.ts/early.ts): the __set*ForTests mutators
// require NODE_ENV on the {"test", "development"} allow-list AND
// this explicit marker, so they stay inert in any deployed
// process. Hook-caller audit (GAL r4): this file is the
// component's ONLY test suite (package.json `test`), hence its
// shared bootstrap; the only callers of
// __setBaoDataOverrideForTests / early __testHooks in the tree
// are below. Any future suite must set the same two factors
// before loading the physics modules.
const SAVED_NODE_ENV = process.env.NODE_ENV;
const SAVED_HOOKS = process.env.IC_ALLOW_TEST_HOOKS;
process.env.NODE_ENV = "test";
process.env.IC_ALLOW_TEST_HOOKS = "1";

const root = resolve(__dirname, "..");
let buildDir;
let data;
let likelihood;
let optimizer;
let theory;
let fitReportModule;
let loopState;
let numerics;
let growth;
let bao;
let sne;
let early;
let cmb;
let fsigma8;

before(() => {
  const nodeMajor = Number(process.versions.node.split(".")[0]);
  assert.ok(nodeMajor >= 22, `suite requires Node >= 22 (package engines), got ${process.versions.node}`);

  // ONE physics compile (scripts/build-physics.cjs) for every
  // consumer. CI compiles once and shares it via
  // IC_PHYSICS_BUILD_DIR — validated against its stamp here, so
  // a stale shared build fails LOUDLY instead of testing
  // yesterday's JS. Local runs compile into a fresh temp dir.
  const { compilePhysics, assertFreshBuild } = require(join(root, "scripts/build-physics.cjs"));
  const sharedBuildDir = process.env.IC_PHYSICS_BUILD_DIR;
  buildDir = sharedBuildDir ?? mkdtempSync(join(tmpdir(), "imagined-cosmos-physics-"));
  if (sharedBuildDir) assertFreshBuild(root, buildDir);
  else compilePhysics(root, buildDir);

  data = require(join(buildDir, "physics", "data.js"));
  likelihood = require(join(buildDir, "physics", "likelihood.js"));
  optimizer = require(join(buildDir, "physics", "optimizer.js"));
  theory = require(join(buildDir, "physics", "theory.js"));
  fitReportModule = require(join(buildDir, "physics", "fit-report.js"));
  loopState = require(join(buildDir, "solver", "loop-state.js"));
  numerics = require(join(buildDir, "physics", "numerics.js"));
  growth = require(join(buildDir, "physics", "growth.js"));
  bao = require(join(buildDir, "physics", "bao.js"));
  sne = require(join(buildDir, "physics", "sne.js"));
  early = require(join(buildDir, "physics", "early.js"));
  cmb = require(join(buildDir, "physics", "cmb.js"));
  fsigma8 = require(join(buildDir, "physics", "fsigma8.js"));
});

after(() => {
  if (!process.env.IC_PHYSICS_BUILD_DIR) rmSync(buildDir, { recursive: true, force: true });
  if (SAVED_NODE_ENV === undefined) delete process.env.NODE_ENV;
  else process.env.NODE_ENV = SAVED_NODE_ENV;
  if (SAVED_HOOKS === undefined) delete process.env.IC_ALLOW_TEST_HOOKS;
  else process.env.IC_ALLOW_TEST_HOOKS = SAVED_HOOKS;
});

function assertFiniteTrace(trace, parameter) {
  assert.ok(trace.length > 2, "trace should contain multiple visible steps");
  for (const step of trace) {
    for (const field of [parameter, "w0", "wa", "chi2_desi", "gradient", "step_size"]) {
      assert.ok(Number.isFinite(step[field]), `${field} must stay finite`);
    }
  }
}

function assertNonIncreasingChi2(trace) {
  for (let index = 1; index < trace.length; index += 1) {
    assert.ok(
      trace[index].chi2_desi <= trace[index - 1].chi2_desi + 1e-9,
      `chi2 increased at step ${index}: ${trace[index - 1].chi2_desi} -> ${trace[index].chi2_desi}`,
    );
  }
}

test("CVC-1.0 real optimizer trace converges to the analytic minimum", () => {
  const best = optimizer.bestFit(data.CONSTRAINTS);
  const trace = optimizer.optimizationTrace(data.CONSTRAINTS, 0, 40);
  const final = trace.at(-1);

  assertFiniteTrace(trace, "nu");
  assertNonIncreasingChi2(trace);
  assert.ok(
    trace.every((step) => Math.abs(step.nu) <= theory.LINEARIZED_NU_MAX_ABS),
    "nu left the declared first-order teaching range",
  );
  assert.ok(Math.abs(final.nu - best.nu) < 1e-4, `${final.nu} did not approach ${best.nu}`);
  assert.ok(Math.abs(final.chi2_desi - best.chi2_desi) < 1e-6);

  const residuals = likelihood.computeResiduals(
    theory.computePredictions({ nu: final.nu }),
    data.CONSTRAINTS,
  );
  assert.equal(likelihood.convergenceStatus(residuals, final.nu, best.nu), "needs_revision");
});

test("CVC-2.0 conditional optimizer trace remains finite and reaches its analytic minimum", () => {
  const best1 = optimizer.bestFit(data.CONSTRAINTS);
  const best2 = optimizer.bestFitCVC2(data.CONSTRAINTS);
  const trace = optimizer.optimizationTraceCVC2(data.CONSTRAINTS, best1.nu, 30);
  const final = trace.at(-1);

  assertFiniteTrace(trace, "nu2");
  assertNonIncreasingChi2(trace);
  assert.ok(Math.abs(final.nu2 - best2.nu2) < 1e-4, `${final.nu2} did not approach ${best2.nu2}`);
  assert.ok(Math.abs(final.chi2_desi - best2.chi2_desi) < 1e-6);

  const gradientEps = 1e-6;
  const chi2At = (nu2) => likelihood.computeResiduals(
    theory.computePredictions({ nu: best1.nu, nu2 }),
    data.CONSTRAINTS,
  ).chi2_desi;
  const numericalGradient = (chi2At(gradientEps) - chi2At(-gradientEps)) / (2 * gradientEps);
  assert.ok(
    Math.abs(trace[0].gradient - numericalGradient) < 1e-5,
    `reported CVC-2 gradient ${trace[0].gradient} disagrees with ${numericalGradient}`,
  );

  const cplOnlyPrediction = theory.computePredictions({ nu: best2.nu1, nu2: best2.nu2 });
  assert.throws(
    () => cplOnlyPrediction.Ez(1),
    /CVC-2\.0 background evolution is not implemented/,
  );
});

test("real CVC-2.0 CPL path uses the independently derived H4 coefficients", () => {
  const eps = 1e-6;
  const baseline = theory.computePredictions({ nu: 0, nu2: 0 });
  const shifted = theory.computePredictions({ nu: 0, nu2: eps });
  const dw0Dnu2 = (shifted.w0 - baseline.w0) / eps;
  const dwaDnu2 = (shifted.wa - baseline.wa) / eps;
  const expectedW0 = 2 * data.FIDUCIAL.alpha;
  const expectedWa = 6 * (1 + data.FIDUCIAL.omega_m0) * data.FIDUCIAL.alpha;

  assert.ok(Math.abs(dw0Dnu2 - expectedW0) < 1e-10);
  assert.ok(Math.abs(dwaDnu2 - expectedWa) < 1e-10);
  assert.ok(
    Math.abs(dwaDnu2 - 8 * data.FIDUCIAL.alpha) > 1e-3,
    "the former 8*alpha approximation must stay rejected",
  );
});

test("reported conditional nu width corresponds to delta chi2 = 1", () => {
  const best = optimizer.bestFit(data.CONSTRAINTS);
  for (const direction of [-1, 1]) {
    const prediction = theory.computePredictions({ nu: best.nu + direction * best.nu_err });
    const chi2 = likelihood.computeResiduals(prediction, data.CONSTRAINTS).chi2_desi;
    assert.ok(Math.abs(chi2 - best.chi2_desi - 1) < 1e-8);
  }
});

test("real theory path preserves the positive first-order H2 CPL slope and tangent", () => {
  const prediction = theory.computePredictions({ nu: 0.01 });
  assert.ok(prediction.wa > 0);
  assert.ok(Math.abs(prediction.cvcResidual) < 1e-12);
});

test("declared nu domain bounds first-order CPL truncation", () => {
  const alpha = data.FIDUCIAL.alpha;
  const omegaLambda = data.FIDUCIAL.omega_lambda0;
  for (const nu of [-theory.LINEARIZED_NU_MAX_ABS, theory.LINEARIZED_NU_MAX_ABS]) {
    const linearW0Shift = alpha * nu;
    const exactW0Shift = alpha * nu / (1 - nu);
    const linearWa = 3 * alpha * nu;
    const exactWa = 3 * alpha * nu * (1 - nu / omegaLambda) / (1 - nu) ** 2;

    assert.ok(Math.abs(linearW0Shift - exactW0Shift) / Math.abs(exactW0Shift) <= 0.101);
    assert.ok(Math.abs(linearWa - exactWa) / Math.abs(exactWa) <= 0.061);
  }
});

test("compressed likelihood records its assumptions and does not invent an H0 shift", () => {
  assert.equal(data.DESI_2024.wa_err, 0.29);
  assert.equal(data.DESI_2024.rho, -0.90);
  assert.match(data.DESI_2024.likelihood_note, /Illustrative Gaussian/);
  assert.equal(data.DESI_2024.published_desi_cmb_desy5_lcdm_preference_sigma, 3.9);

  const prediction = theory.computePredictions({ nu: 0.05 });
  const residuals = likelihood.computeResiduals(prediction, data.CONSTRAINTS);
  assert.equal(prediction.deltaH0, 0);
  assert.ok(
    Math.abs(
      residuals.pull_H0_shoes -
      (data.CONSTRAINTS.H0_planck - data.CONSTRAINTS.H0_shoes) /
        data.CONSTRAINTS.H0_shoes_err,
    ) < 1e-12,
  );
});

test("nu outside the first-order teaching domain is not labelled falsified", () => {
  const nu = theory.LINEARIZED_NU_MAX_ABS + 0.001;
  const residuals = likelihood.computeResiduals(
    theory.computePredictions({ nu }),
    data.CONSTRAINTS,
  );
  assert.equal(likelihood.convergenceStatus(residuals, nu, 0), "out_of_domain");
});

test("correlated CPL band propagates the reconstructed covariance", () => {
  const z = 1;
  const q = z / (1 + z);
  const expectedVariance =
    data.CONSTRAINTS.w0_err ** 2 +
    q ** 2 * data.CONSTRAINTS.wa_err ** 2 +
    2 * q * data.CONSTRAINTS.rho * data.CONSTRAINTS.w0_err * data.CONSTRAINTS.wa_err;
  const sigma = theory.cplMarginalSigma(
    z,
    data.CONSTRAINTS.w0_err,
    data.CONSTRAINTS.wa_err,
    data.CONSTRAINTS.rho,
  );

  assert.ok(Math.abs(sigma ** 2 - expectedVariance) < 1e-14);
  assert.equal(
    theory.cplMarginalSigma(
      0,
      data.CONSTRAINTS.w0_err,
      data.CONSTRAINTS.wa_err,
      data.CONSTRAINTS.rho,
    ),
    data.CONSTRAINTS.w0_err,
  );
  assert.ok(
    sigma < data.CONSTRAINTS.w0_err + q * data.CONSTRAINTS.wa_err,
    "negative covariance should narrow this positive-z marginal relative to a corner envelope",
  );
});

test("CVC-2 pause freezes progress and resume advances from the same trace index", () => {
  let state = { phase: "running", index: 3 };
  state = loopState.advanceResumableLoop(state, 8);
  assert.deepEqual(state, { phase: "running", index: 4 });

  state = loopState.transitionResumableLoop(state, "pause");
  assert.deepEqual(state, { phase: "paused", index: 4 });
  state = loopState.advanceResumableLoop(state, 8);
  assert.deepEqual(state, { phase: "paused", index: 4 }, "paused loop must not tick");

  state = loopState.transitionResumableLoop(state, "start");
  assert.deepEqual(state, { phase: "running", index: 4 });
  state = loopState.advanceResumableLoop(state, 8);
  assert.deepEqual(state, { phase: "running", index: 5 });

  const calls = [];
  const controls = {
    start: () => calls.push("startRevision"),
    pause: () => calls.push("pauseRevision"),
  };
  assert.equal(loopState.invokeResumableLoopControl("paused", controls), "start");
  assert.deepEqual(calls, ["startRevision"], "Resume must execute startRevision");
  assert.equal(loopState.invokeResumableLoopControl("running", controls), "pause");
  assert.deepEqual(calls, ["startRevision", "pauseRevision"]);
});

// ---------------------------------------------------------------------------------------------
// DESI DR2 extension (reproduction). DR1 above is untouched; these tests guard the new dataset.
// Published values are transcribed here independently of data.ts from arXiv:2503.14738v3,
// Eqs. 25-28 and Table 6.
// ---------------------------------------------------------------------------------------------

const DR2_PUBLISHED = {
  desi_cmb: { w0: -0.42, w0e: 0.21, wa: -1.75, wap: 0.58, wam: 0.58, dchi2: -12.5, sigma: 3.1, dic: -8.7 },
  desi_cmb_pantheonplus: { w0: -0.838, w0e: 0.055, wa: -0.62, wap: 0.22, wam: 0.19, dchi2: -10.7, sigma: 2.8, dic: -6.8 },
  desi_cmb_union3: { w0: -0.667, w0e: 0.088, wa: -1.09, wap: 0.31, wam: 0.27, dchi2: -17.4, sigma: 3.8, dic: -13.5 },
  desi_cmb_desy5: { w0: -0.752, w0e: 0.057, wa: -0.86, wap: 0.23, wam: 0.2, dchi2: -21.0, sigma: 4.2, dic: -17.2 },
};

// nu*, chi2_min, chi2(LCDM) for the published recipe; cross-checked against a separate Python implementation.
const DR2_PINNED = {
  desi_cmb: { nu: -0.0565, chi2min: 8.41, chi2lcdm: 9.91 },
  desi_cmb_pantheonplus: { nu: -0.0028, chi2min: 9.43, chi2lcdm: 9.44 },
  desi_cmb_union3: { nu: 0.0038, chi2min: 14.71, chi2lcdm: 14.72 },
  desi_cmb_desy5: { nu: 0.0275, chi2min: 18.12, chi2lcdm: 18.95 },
};

test("DR2 is added beside DR1: the DR1 dataset and its fit are unchanged", () => {
  assert.equal(data.DESI_2024.w0, -0.727);
  assert.equal(data.DESI_2024.w0_err, 0.067);
  assert.equal(data.DESI_2024.wa, -1.05);
  assert.equal(data.DESI_2024.wa_err, 0.29);
  assert.equal(data.DESI_2024.rho, -0.9);

  const report = fitReportModule.fitReport(data.CONSTRAINTS);
  assert.ok(Math.abs(report.nu - 0.0453) < 5e-5, `DR1 nu* moved to ${report.nu}`);
  assert.ok(Math.abs(report.chi2_min - 15.23) < 5e-3, `DR1 chi2_min moved to ${report.chi2_min}`);
  assert.equal(report.status, "needs_revision");
});

test("DR2 constants equal the published marginals of arXiv:2503.14738v3 (Eqs. 25-28, Table 6)", () => {
  assert.deepEqual(Object.keys(data.DESI_DR2_2025).sort(), Object.keys(DR2_PUBLISHED).sort());
  for (const [key, pub] of Object.entries(DR2_PUBLISHED)) {
    const c = data.DESI_DR2_2025[key];
    assert.equal(c.w0, pub.w0, key);
    assert.equal(c.w0_err, pub.w0e, key);
    assert.equal(c.wa, pub.wa, key);
    assert.equal(c.wa_err_plus, pub.wap, key);
    assert.equal(c.wa_err_minus, pub.wam, key);
    assert.ok(Math.abs(c.wa_err - (pub.wap + pub.wam) / 2) < 1e-12, `${key} wa_err must be the arithmetic mean`);
    assert.equal(c.published.delta_chi2_map, pub.dchi2, key);
    assert.equal(c.published.sigma, pub.sigma, key);
    assert.equal(c.published.delta_dic, pub.dic, key);
  }
  assert.equal(data.DESI_DR2_TABLE6.length, 12);
  for (const [key, pub] of Object.entries(DR2_PUBLISHED)) {
    const row = data.DESI_DR2_TABLE6.find(
      (r) => r.delta_chi2_map === pub.dchi2 && r.sigma === pub.sigma && r.delta_dic === pub.dic,
    );
    assert.ok(row, `${key}: Table 6 row missing`);
  }
});

test("DR2 correlations and chain moments in data.ts match the committed chain summary", () => {
  const summary = JSON.parse(readFileSync(join(root, "data", "desi-dr2-chain-moments.json"), "utf8"));
  for (const [key, c] of Object.entries(data.DESI_DR2_2025)) {
    const m = summary.combinations[key];
    assert.ok(m, `${key} missing from the chain summary`);
    assert.ok(Math.abs(c.rho - m.rho) < 5e-5, `${key} rho ${c.rho} vs ${m.rho}`);
    assert.ok(Math.abs(c.chain.w0 - m.w0.mean) < 5e-5, key);
    assert.ok(Math.abs(c.chain.w0_err - m.w0.std) < 5e-5, key);
    assert.ok(Math.abs(c.chain.wa - m.wa.mean) < 5e-5, key);
    assert.ok(Math.abs(c.chain.wa_err - m.wa.std) < 5e-5, key);
    assert.equal(m.files.length, 4, `${key}: four chains expected`);
    for (const f of m.files) assert.match(f.sha256, /^[0-9a-f]{64}$/);
  }
});

test("DR2 recipes build the expected Gaussians", () => {
  const published = data.dr2Constraints("desi_cmb_desy5");
  assert.equal(published.w0, -0.752);
  assert.ok(Math.abs(published.wa_err - 0.215) < 1e-12);
  assert.equal(published.rho, data.DESI_DR2_2025.desi_cmb_desy5.rho);

  const chain = data.dr2Constraints("desi_cmb_desy5", "chain-moments");
  assert.equal(chain.w0, data.DESI_DR2_2025.desi_cmb_desy5.chain.w0);
  assert.equal(chain.wa_err, data.DESI_DR2_2025.desi_cmb_desy5.chain.wa_err);

  const dr1Rho = data.dr2Constraints("desi_cmb_desy5", "published-rho-dr1");
  assert.equal(dr1Rho.rho, data.DESI_2024.rho);
  assert.equal(dr1Rho.w0, published.w0);
});

test("DR2 fit: production nu* and chi2 reproduce a brute-force scan and the pinned reference values", () => {
  for (const key of Object.keys(DR2_PINNED)) {
    const obs = data.dr2Constraints(key);
    const report = fitReportModule.fitReport(obs);

    let scanNu = 0;
    let scanBest = Infinity;
    for (let nu = -theory.LINEARIZED_NU_MAX_ABS; nu <= theory.LINEARIZED_NU_MAX_ABS; nu += 1e-4) {
      const chi2 = likelihood.computeResiduals(theory.computePredictions({ nu }), obs).chi2_desi;
      if (chi2 < scanBest) {
        scanBest = chi2;
        scanNu = nu;
      }
    }
    assert.ok(Math.abs(scanNu - report.nu) < 2e-4, `${key}: scan nu ${scanNu} vs analytic ${report.nu}`);
    assert.ok(Math.abs(scanBest - report.chi2_min) < 1e-5, key);

    const pin = DR2_PINNED[key];
    assert.ok(Math.abs(report.nu - pin.nu) < 1e-3, `${key} nu* ${report.nu} vs pinned ${pin.nu}`);
    assert.ok(Math.abs(report.chi2_min - pin.chi2min) < 0.02, `${key} chi2_min ${report.chi2_min}`);
    assert.ok(Math.abs(report.chi2_lcdm - pin.chi2lcdm) < 0.02, `${key} chi2(LCDM) ${report.chi2_lcdm}`);
    assert.ok(Math.abs(report.delta_chi2_vs_lcdm - (report.chi2_lcdm - report.chi2_min)) < 1e-12);
    assert.ok(report.delta_chi2_vs_lcdm >= -1e-12, "nu* cannot be worse than nu = 0");
    assert.ok(Math.abs(report.nu_err - optimizer.nuUncertainty(obs)) < 1e-12);
  }
});

test("DR2 verdicts: every combination stays 'needs revision' in all three recipes", () => {
  for (const key of Object.keys(DR2_PINNED)) {
    for (const recipe of ["published", "chain-moments", "published-rho-dr1"]) {
      const report = fitReportModule.fitReport(data.dr2Constraints(key, recipe));
      assert.equal(report.status, "needs_revision", `${key}/${recipe}: chi2_min ${report.chi2_min}`);
      assert.equal(report.verdict, "NEEDS REVISION");
      assert.ok(report.chi2_min > 4 && report.chi2_min < 25, `${key}/${recipe}`);
    }
  }
});

test("adaptive Simpson quadrature reaches fp64-level accuracy on analytic integrals", () => {
  const expIntegral = numerics.adaptiveSimpson((x) => Math.exp(x), 0, 1, 1e-13);
  assert.ok(
    Math.abs(expIntegral - (Math.E - 1)) < 1e-13,
    `integral of exp gave ${expIntegral}, expected ${Math.E - 1}`,
  );
  const sinIntegral = numerics.adaptiveSimpson((x) => Math.sin(x), 0, Math.PI, 1e-13);
  assert.ok(Math.abs(sinIntegral - 2) < 1e-13, `integral of sin gave ${sinIntegral}`);
});

test("numerics kernels fail closed on malformed inputs", () => {
  // Quadrature boundary guards: bad tolerances/endpoints used to
  // recurse to maxDepth and return silent NaN.
  assert.throws(() => numerics.adaptiveSimpson((x) => x, 0, 1, 0), /tol > 0/);
  assert.throws(() => numerics.adaptiveSimpson((x) => x, 0, 1, Number.NaN), /tol > 0/);
  assert.throws(() => numerics.adaptiveSimpson((x) => x, 0, Infinity), /finite a, b/);
  assert.throws(() => numerics.adaptiveSimpson((x) => x, 0, 1, 1e-12, -1), /maxDepth/);
  assert.equal(numerics.adaptiveSimpson((x) => x, 0.5, 0.5), 0);
  // A singular integrand (1/0 at the endpoint) names itself instead
  // of returning NaN; a shallow maxDepth keeps this fast either way.
  // It is a dedicated subclass so theory.ts can map ONLY the
  // non-expanding sample case to its sentinel and rethrow every
  // other RangeError.
  assert.throws(
    () => numerics.adaptiveSimpson((x) => 1 / x, 0, 1, 1e-12, 8),
    (err) => err instanceof numerics.NonFiniteSampleError && err instanceof RangeError,
  );
  // Depth exhaustion above tolerance fails closed: a discontinuous
  // integrand at absurd tolerance can never meet its error target.
  assert.throws(
    () => numerics.adaptiveSimpson((x) => (x < 0.5 ? 0 : 1), 0, 1, 1e-14, 6),
    /maxDepth \(6\) exhausted/,
  );
  // Documented b < a behaviour: signed integral (callers rely on it
  // via comovingDistance's negative-z branch).
  const fwd = numerics.adaptiveSimpson((x) => x * x, 0, 2);
  const rev = numerics.adaptiveSimpson((x) => x * x, 2, 0);
  assert.ok(Math.abs(fwd - 8 / 3) < 1e-12 && Math.abs(rev + 8 / 3) < 1e-12, `b<a signed: ${fwd} / ${rev}`);
  // Roundoff-floor accumulation: endpoint-singular integrands of
  // the PRODUCTION shape (early.ts integrates a^{1+3nu}-type
  // endpoints; in-domain |nu| <= 0.1 gives exponent in [0.7, 1.3]) are accepted partly
  // via the whole-integral roundoff floor. Floor acceptance is
  // budgeted (numerics.ts): <= 4096 leaves AND summed floor error
  // estimates <= the requested tol, so it cannot degrade the
  // stated accuracy by more than tol itself; assert the measured
  // errors sit inside that guarantee (not merely "finite"):
  // x^0.7 -> 1/1.7, x^0.85 -> 1/1.85 at tol 1e-12. (sqrt(x) and
  // x^0.55 at 1e-12 are genuinely uncertifiable at this depth and
  // correctly throw — asserted explicitly below. Those sub-0.7
  // exponents are out-of-domain stress cases only; production
  // endpoints are milder in their integrated form.)
  const e1 = Math.abs(numerics.adaptiveSimpson((x) => Math.pow(x, 0.7), 0, 1, 1e-12) - 1 / 1.7);
  const e2 = Math.abs(numerics.adaptiveSimpson((x) => Math.pow(x, 0.85), 0, 1, 1e-12) - 1 / 1.85);
  // Asserted at the GUARANTEE (tol + summed floor <= 2*tol), not
  // at a round 1e-11: measured errors are 5.3e-15 / 2.1e-15
  // (2026-11-11), ~400x inside the bound.
  assert.ok(e1 < 2e-12, `x^0.7 integral error ${e1} exceeds tol+summed-floor (2e-12)`);
  assert.ok(e2 < 2e-12, `x^0.85 integral error ${e2} exceeds tol+summed-floor (2e-12)`);
  // Certified accuracy where the floor-error budget binds: at tol
  // 1e-14 the uncapped floor could accept leaves whose summed
  // floor error (~1.1e-13) exceeds tol; the budgeted integrator
  // must still deliver the analytic value within ~2*tol. (The
  // guarantee asserted is ACCURACY, not an evaluation count —
  // counts are traversal-order implementation detail.)
  const budgetVal = numerics.adaptiveSimpson((x) => Math.pow(x, 0.7), 0, 1, 1e-14);
  assert.ok(Math.abs(budgetVal - 1 / 1.7) < 2e-14, `budgeted x^0.7 integral ${budgetVal} vs analytic ${1 / 1.7}`);
  // Genuinely uncertifiable at this depth: typed exhaustion, not
  // a silently floored accept.
  assert.throws(
    () => numerics.adaptiveSimpson((x) => Math.sqrt(x), 0, 1, 1e-12),
    (e) => e instanceof numerics.QuadratureExhaustionError,
  );
  // Floor COUNT cap (the second budgeted bound): x^0.7 at
  // tol 1e-12 needs many floor-accepted leaves; capping the
  // count at 1 forces recursion past them and the call fails
  // closed with typed exhaustion instead of silently accepting.
  assert.throws(
    () => numerics.adaptiveSimpson((x) => Math.pow(x, 0.7), 0, 1, 1e-12, 24, 200000, 1),
    (e) => e instanceof numerics.QuadratureExhaustionError,
  );
  // Evaluation budget: a pathological integrand fails closed on
  // the budget, with the count named, instead of burning CPU.
  // Evaluation budget: recursion is depth-first (~2 new samples
  // per level, ~123 to dive 60 deep), so maxEvals=100 (the API
  // floor) binds at depth ~48 — before maxDepth 60 can. The ONLY
  // way out is the budget branch, pinning it, not depth exhaustion.
  assert.throws(
    () => numerics.adaptiveSimpson((x) => Math.sin(1 / (x + 1e-9)) * Math.sign(Math.sin(37 * x)), 0, 1, 1e-14, 60, 100),
    (err) => err instanceof numerics.QuadratureExhaustionError && /evaluation budget exceeded/.test(err.message),
  );
  // A kinked but continuous integrand (|x - 0.5|, integral 0.25) is
  // non-smooth yet certifiable: it must still integrate, not throw.
  // (At a true discontinuity the Simpson error estimate decays only
  // linearly with branch width — exactly like localTol — so no
  // absolute tolerance is certifiable there at any depth.)
  const kinkIntegral = numerics.adaptiveSimpson((x) => Math.abs(x - 0.5), 0, 1, 1e-12, 24);
  assert.ok(Math.abs(kinkIntegral - 0.25) < 1e-9, `kink integral ${kinkIntegral}`);
  // Derivative-singular endpoint (x^0.88, integral 1/1.88 — the
  // a^{1+3nu} shape of the exchange sound-horizon integrand at
  // nu=-0.04): deep branches near x=0 cannot certify absolute
  // errors below the fp64 floor of the WHOLE integral — the
  // whole-scale roundoff floor must accept them (regression: the
  // production integrand threw maxDepth-exhausted at errEst
  // ~6e-20 under a branch-local floor).
  const powIntegral = numerics.adaptiveSimpson((x) => Math.pow(x, 0.88), 0, 1, 1e-12, 24);
  assert.ok(Math.abs(powIntegral - 1 / 1.88) < 1e-10, `x^0.88 integral ${powIntegral}`);
  // RK4 state guards: wrong-length or non-finite derivative stages.
  assert.throws(() => numerics.integrateRK4(() => [1, 2], 0, 1, [0], 10), /malformed k1 stage/);
  assert.throws(() => numerics.integrateRK4(() => [Number.NaN], 0, 1, [0], 10), /malformed k1 stage/);
  assert.throws(() => numerics.integrateRK4((_u, y) => [y[0]], 0, 1, [Number.NaN], 10), /non-empty finite y0/);
  // Sanity: the guards do not disturb a well-posed integration.
  const y = numerics.integrateRK4((_u, yy) => [yy[0]], 0, 1, [1], 200);
  assert.ok(Math.abs(y[0] - Math.E) < 1e-7, `RK4 exp growth ${y[0]}`);

  // Bounded Nelder-Mead shared kernel: every evaluated point is
  // clamped BEFORE scoring and the stored vertex equals the scored
  // point (the clamp-a-copy bug this kernel replaces). Boundary
  // optimum: bowl centred outside the box.
  const bowl = (cx, cy) => (x) => (x[0] - cx) ** 2 + (x[1] - cy) ** 2;
  const seen = [];
  const boundary = numerics.boundedNelderMead({
    evaluate: (x) => { seen.push([...x]); return bowl(2, -1)(x); },
    value: (f) => f,
    seed: { x: [0.2, 0.2], result: bowl(2, -1)([0.2, 0.2]) },
    lo: [0, 0], hi: [1, 1], spacing: [0.1, 0.1], maxEvals: 200,
  });
  assert.ok(seen.every((x) => x.every((v) => v >= 0 && v <= 1)), "objective must only ever see in-bounds points");
  assert.ok(Math.abs(boundary.x[0] - 1) < 1e-6 && Math.abs(boundary.x[1] - 0) < 1e-6, `boundary optimum ${boundary.x}`);
  assert.equal(boundary.onBoundary, true);
  assert.ok(boundary.evals <= 200, `evals ${boundary.evals} exceeds cap`);
  assert.ok(Math.abs(boundary.f - bowl(2, -1)(boundary.x)) < 1e-12, "reported f must be the objective at the reported x");
  const interior = numerics.boundedNelderMead({
    evaluate: bowl(0.3, 0.7),
    value: (f) => f,
    seed: { x: [0.2, 0.2], result: bowl(0.3, 0.7)([0.2, 0.2]) },
    lo: [0, 0], hi: [1, 1], spacing: [0.1, 0.1], maxEvals: 200,
  });
  assert.ok(Math.abs(interior.x[0] - 0.3) < 1e-4 && Math.abs(interior.x[1] - 0.7) < 1e-4, `interior optimum ${interior.x}`);
  assert.equal(interior.onBoundary, false);
  assert.equal(interior.converged, true);
});

test("comoving distance matches high-accuracy reference values", () => {
  // Reference: adaptive Simpson at tol 1e-13 on chi(z) = int_0^z dz'/E(z'),
  // in units of c/H0, cross-checked against a 200k-step trapezoid.
  const cOverH0 = 299792.458 / data.FIDUCIAL.H0;
  const lcdm = theory.computePredictions({ nu: 0 });
  const cases = [
    [lcdm, 1, 0.764679412412640],
    [lcdm, 5, 1.78643873527354],
    [theory.computePredictions({ nu: 0.05 }), 2, 1.17828565497833],
  ];
  for (const [pred, z, expected] of cases) {
    const got = pred.comovingDistance(z) / cOverH0;
    assert.ok(
      Math.abs(got - expected) / expected < 1e-9,
      `chi(z=${z}) = ${got}, expected ${expected}`,
    );
  }
  assert.equal(lcdm.comovingDistance(0), 0);
  // Soft-fail domain: E^2 <= 0 anywhere on [0, z] (here E^2(0) < 0)
  // returns the +Infinity sentinel instead of throwing, so optimizer
  // probes into unphysical corners keep their pre-adaptive contract.
  const unphysical = theory.computePredictions({ nu: 0.99, omega_m0: 0.01, omega_lambda0: 0.001 });
  assert.equal(unphysical.comovingDistance(1), Infinity);
  // chi(0) = 0 even on this unphysical background: the empty
  // integral is 0 whatever E^2 does on (0, z] (documented order).
  assert.equal(unphysical.comovingDistance(0), 0);
  // nu >= 1 is a parameter error (the closed form divides by
  // 1 - nu), never the non-expanding sentinel or a silent zero.
  assert.throws(() => theory.computePredictions({ nu: 1 }).comovingDistance(1), /nu < 1/);
  assert.throws(() => theory.computePredictions({ nu: 2 }).comovingDistance(1), /nu < 1/);
  // The non-expanding sentinel is SIGNED on the negative-z branch:
  // E^2 becomes negative before z=-0.5 for these densities.
  const negUnphysical = theory.computePredictions({ nu: 0.1, omega_m0: 0.3, omega_lambda0: 0.05 });
  assert.equal(negUnphysical.comovingDistance(-0.5), -Infinity);
  // Tiny-but-positive E^2 (E^2(0) ~ 1e-6 > 0, positive
  // throughout): the contract (theory.ts/numerics.ts) is a
  // FINITE certified value here — the magnitude-scaled
  // tolerance certifies it — or, on backgrounds where
  // certification genuinely fails, a typed
  // QuadratureExhaustionError; the +Infinity sentinel is
  // reserved for E^2 <= 0 and NaN never escapes. On THIS
  // background chi(2) is finite, pinned against the trapezoid.
  const tinyE2 = theory.computePredictions({ nu: 0.05, omega_m0: 1e-6, omega_lambda0: 0.05 });
  const trap200k = (f, a, b, n) => {
    let s = 0.5 * (f(a) + f(b));
    for (let i = 1; i < n; i++) s += f(a + ((b - a) * i) / n);
    return (s * (b - a)) / n;
  };
  const e2Tiny = (z) => (1e-6 * Math.pow(1 + z, 3) + 0.05 - 0.05) / (1 - 0.05);
  const trapChi = trap200k((z) => 1 / Math.sqrt(e2Tiny(z)), 0, 2, 200000);
  const tinyGot = tinyE2.comovingDistance(2) / cOverH0;
  assert.ok(Number.isFinite(tinyGot), `tiny-E2 chi must be finite, got ${tinyGot}`);
  assert.ok(Math.abs(tinyGot / trapChi - 1) < 1e-6, `tiny-E2 chi ${tinyGot} vs 200k trapezoid ${trapChi}`);
  // H0 validation: named RangeError, not Infinity/NaN/negative.
  assert.throws(() => theory.computePredictions({ H0: 0 }).comovingDistance(1), /H0 finite > 0/);
  assert.throws(() => theory.computePredictions({ H0: -70 }).comovingDistance(1), /H0 finite > 0/);
  assert.throws(() => theory.computePredictions({ H0: Number.NaN }).comovingDistance(1), /H0 finite > 0/);
  // Signed negative-z branch: z in (-1, 0) is the negative integral;
  // z <= -1 (non-positive scale factor) is a parameter error.
  assert.ok(lcdm.comovingDistance(-0.5) < 0, "negative z must give the signed (negative) distance");
  // Not antisymmetric (E(z) is not even): E < 1 for z < 0 makes
  // |chi(-0.5)| EXCEED chi(+0.5).
  assert.ok(Math.abs(lcdm.comovingDistance(-0.5)) > lcdm.comovingDistance(0.5),
    "|chi(-0.5)| must exceed chi(+0.5) since E(z<0) < 1");
  assert.throws(() => lcdm.comovingDistance(-1), /requires z > -1/);
  assert.throws(() => lcdm.comovingDistance(-2), /requires z > -1/);
  // Non-finite inputs are parameter errors, not the Infinity sentinel.
  assert.throws(() => theory.computePredictions({ nu: Number.NaN }).comovingDistance(1), /must be finite/);
  assert.throws(() => lcdm.comovingDistance(Number.NaN), /must be finite/);
});

test("linear growth reproduces the Einstein-de Sitter oracle D(a) = a", () => {
  const eds = growth.solveGrowth({ nu: 0, omega_m0: 1, omega_lambda0: 0 });
  assert.ok(Math.abs(eds.D1 - 1) < 1e-8, `EdS D(1) = ${eds.D1}, expected 1`);
  assert.ok(Math.abs(eds.f1 - 1) < 1e-8, `EdS f(1) = ${eds.f1}, expected 1`);
  assert.ok(Math.abs(eds.DAt(0.5) - 0.5) < 1e-8, `EdS D(0.5) = ${eds.DAt(0.5)}`);
  // Fixed-grid queries: the whole trajectory (not just endpoints)
  // reproduces the oracle, including just above aStart where a
  // per-query step count used to collapse to ~1 RK4 step.
  for (const a of [0.001001, 0.01, 0.1, 0.37, 0.83]) {
    assert.ok(Math.abs(eds.DAt(a) - a) < 1e-9, `EdS D(${a}) = ${eds.DAt(a)}`);
    assert.ok(Math.abs(eds.fAt(a) - 1) < 1e-8, `EdS f(${a}) = ${eds.fAt(a)}`);
  }
});

test("linear growth pins converged LCDM and RVM values (equal primordial amplitude)", () => {
  // REGRESSION pins (drift detection, not validation): values
  // produced by this kernel. Validation at nu != 0 comes from
  // the independent finite-difference oracle and the Python
  // prototype; at nu = 0 from EdS/Carroll-Press-Turner.
  // D(1) under D ~ A a^p, A = 1. LCDM (p = 1: unchanged by the
  // normalisation) also matches Carroll-Press-Turner (0.7870) to
  // ~1e-3. At the SAME Om0 the nu=0.05 background is a different
  // E(z) (not the twin comparison — see the twin test), and its
  // D1 is HIGHER: the old "suppression" at fixed Om0 was the
  // D(aStart) = aStart convention factor.
  const lcdm = growth.solveGrowth({ nu: 0 });
  const rvm = growth.solveGrowth({ nu: 0.05 });
  assert.ok(Math.abs(lcdm.D1 - 0.78781260287) < 1e-8, `LCDM D(1) = ${lcdm.D1}`);
  assert.ok(Math.abs(rvm.D1 - 0.80248779689) < 1e-8, `nu=0.05 D(1) = ${rvm.D1}`);
  assert.ok(rvm.D1 > lcdm.D1, "at fixed Om0 and equal A, nu=0.05 D1 exceeds LCDM (different E(z))");
  // Growth rate f ~ Om^0.55 ~ 0.53 for LCDM (growth-index approximation).
  assert.ok(lcdm.f1 > 0.5 && lcdm.f1 < 0.56, `LCDM f(1) = ${lcdm.f1}`);
});

test("linear growth 2000-step default agrees with 8000 steps to the documented accuracy", (t) => {
  // The step-doubling comparison behind growth.ts's header claim,
  // executed rather than asserted in prose. Measured agreement is
  // 5-8e-12 relative (D1 and f1; measured deltas emitted via
  // t.diagnostic below); the bound keeps ~6x headroom.
  for (const params of [
    { nu: 0 }, { nu: 0.05 }, { nu: -0.05 },
    { nu: 0.05, variant: "exchange" }, { nu: -0.05, variant: "exchange" },
  ]) {
    const coarse = growth.solveGrowth({ ...params, steps: 2000 });
    const fine = growth.solveGrowth({ ...params, steps: 8000 });
    const relD = Math.abs(coarse.D1 - fine.D1) / Math.abs(fine.D1);
    const relF = Math.abs(coarse.f1 - fine.f1) / Math.abs(fine.f1);
    t.diagnostic(`nu=${params.nu}: measured 2000-vs-8000 relD=${relD.toExponential(3)} relF=${relF.toExponential(3)}`);
    assert.ok(relD < 5e-11, `nu=${params.nu}: D1 2000-vs-8000 rel diff ${relD}`);
    assert.ok(relF < 5e-11, `nu=${params.nu}: f1 2000-vs-8000 rel diff ${relF}`);
  }
});

test("solveGrowth fails closed on out-of-domain parameters", () => {
  // Each of these previously returned a finite but meaningless D1/f1.
  assert.throws(() => growth.solveGrowth({ nu: 0, steps: 0 }), /steps must be an integer in \[100, 1000000\]/);
  assert.throws(() => growth.solveGrowth({ nu: 0, steps: 1_000_001 }), /steps must be an integer in \[100, 1000000\]/);
  assert.throws(() => growth.solveGrowth({ nu: 0, aStart: 1e-300 }), /aStart must be in \[1e-8, 1e-2\]/);
  assert.throws(() => growth.solveGrowth({ nu: 0, steps: -5 }), /steps must be an integer in \[100, 1000000\]/);
  assert.throws(() => growth.solveGrowth({ nu: 0, steps: 2000.5 }), /steps must be an integer in \[100, 1000000\]/);
  assert.throws(() => growth.solveGrowth({ nu: 0, aStart: 0.5 }), /aStart must be in \[1e-8, 1e-2\]/);
  assert.throws(() => growth.solveGrowth({ nu: 0, aStart: 0.02 }), /aStart must be in \[1e-8, 1e-2\]/);
  assert.throws(() => growth.solveGrowth({ nu: 1 }), /requires nu < 1/);
  assert.throws(() => growth.solveGrowth({ nu: Number.NaN }), /must be finite/);
  assert.throws(() => growth.solveGrowth({ nu: 0, omega_m0: 0 }), /0 < omega_m0 <= 1/);
  assert.throws(() => growth.solveGrowth({ nu: 0, omega_lambda0: -0.1 }), /omega_lambda0 >= 0/);
  assert.throws(
    () => growth.solveGrowth({ nu: 0.99, omega_m0: 0.01, omega_lambda0: 0 }),
    /E\^2\(1\) .* <= 0/,
  );
  // Boundary values that must still work: aStart exactly 1e-2, EdS.
  const edge = growth.solveGrowth({ nu: 0, omega_m0: 1, omega_lambda0: 0, aStart: 1e-2 });
  assert.ok(Math.abs(edge.D1 - 1) < 1e-6, `EdS with aStart=1e-2: D1=${edge.D1}`);
});

test("growth at nu != 0 matches an independent finite-difference oracle", () => {
  // The D1 pins elsewhere in this suite are REGRESSION pins: they
  // detect drift, they cannot validate the equation (the same
  // kernel produced them). This oracle is independent: centred
  // finite differences of the growth ODE on a ln-a grid with a
  // ghost-point initial condition, coefficients re-derived here
  // from the Friedmann closed forms (no growth.ts code, no RK4),
  // equal-primordial-amplitude ICs D = aStart^p, D' = p*aStart^p.
  // Measured agreement at N=20000 (2026-11-11): 3.6e-8 / 4.2e-8 /
  // 3.4e-8 relative (conserved +0.05/-0.04, exchange +0.05),
  // shrinking ~h^2 (N=100000: <= 2e-9) — the RK4 kernel and this
  // discretization converge to the same solution of the stated ODE.
  const fdGrowthD1 = (nu, om, ol, aStart, N, variant) => {
    const m = variant === "exchange" ? 3 * (1 - nu) : 3;
    const fric = 2 - m / 2;
    const p = (-fric + Math.sqrt(fric * fric + 6 * (1 - nu))) / 2;
    const u0 = Math.log(aStart);
    const h = -u0 / N;
    const coef = (i) => {
      const a = Math.exp(u0 + i * h);
      const M = om * Math.pow(a, -m);
      const Nn = M + ol - nu;
      const E2 = Nn / (1 - nu);
      return { P: 2 - (m * M) / (2 * Nn), S: 1.5 * (M / E2) };
    };
    const D = new Float64Array(N + 1);
    D[0] = Math.pow(aStart, p);
    const Dp0 = p * D[0];
    const c0 = coef(0);
    D[1] = D[0] + h * Dp0 + ((h * h) / 2) * (c0.S * D[0] - c0.P * Dp0);
    for (let i = 1; i <= N - 1; i++) {
      const { P, S } = coef(i);
      const cNext = 1 / (h * h) + P / (2 * h);
      const cCur = -2 / (h * h) - S;
      const cPrev = 1 / (h * h) - P / (2 * h);
      D[i + 1] = (-cCur * D[i] - cPrev * D[i - 1]) / cNext;
    }
    return D[N];
  };
  for (const [nu, variant] of [[0.05, "conserved"], [-0.04, "conserved"], [0.05, "exchange"]]) {
    const rk4 = growth.solveGrowth({ nu, variant }).D1;
    const fd = fdGrowthD1(nu, 0.315, 0.685, 1e-3, 20000, variant);
    assert.ok(
      Math.abs(fd / rk4 - 1) < 2e-7,
      `nu=${nu} ${variant}: FD oracle ${fd} vs solveGrowth ${rk4} (rel ${Math.abs(fd / rk4 - 1)})`,
    );
  }
});

test("Hermite DAt/fAt interior points match an 8000-step reference grid", () => {
  // Measured 2026-11-11: max relative delta 8.6e-12 over the
  // points below; asserted bound 1e-9 leaves >100x headroom while
  // still catching any interpolation-order regression.
  for (const nu of [0, 0.05]) {
    const coarse = growth.solveGrowth({ nu, steps: 2000 });
    const fine = growth.solveGrowth({ nu, steps: 8000 });
    for (const a of [0.01, 0.1, 0.5, 0.9]) {
      assert.ok(Math.abs(coarse.DAt(a) / fine.DAt(a) - 1) < 1e-9,
        `nu=${nu} a=${a} DAt: ${coarse.DAt(a)} vs ${fine.DAt(a)}`);
      assert.ok(Math.abs(coarse.fAt(a) / fine.fAt(a) - 1) < 1e-9,
        `nu=${nu} a=${a} fAt: ${coarse.fAt(a)} vs ${fine.fAt(a)}`);
    }
  }
});

test("the DR1 combination is more disfavoured by DR2 than by DR1", () => {
  const dr1 = fitReportModule.fitReport(data.CONSTRAINTS);
  const dr2 = fitReportModule.fitReport(data.dr2Constraints("desi_cmb_desy5"));
  assert.ok(dr2.chi2_min > dr1.chi2_min, `${dr2.chi2_min} vs ${dr1.chi2_min}`);
});

test("fitReport separates a Gaussian on the line from one far off it", () => {
  const alpha = data.FIDUCIAL.alpha;
  const base = { H0_planck: 67.4, H0_shoes: 73.04, H0_shoes_err: 1.04 };
  const onLine = fitReportModule.fitReport({
    w0: -1 + 0.05 * alpha, w0_err: 0.05, wa: 3 * 0.05 * alpha, wa_err: 0.2, rho: -0.9, ...base,
  });
  assert.ok(onLine.chi2_min < 1e-12);
  assert.equal(onLine.status, "converged");
  assert.ok(onLine.delta_chi2_vs_lcdm > 0);

  // Tight errors on a point far from the line, with the best nu still inside the teaching domain.
  const far = fitReportModule.fitReport({ w0: -0.99, w0_err: 0.01, wa: -0.5, wa_err: 0.05, rho: 0, ...base });
  assert.ok(Math.abs(far.nu) < theory.LINEARIZED_NU_MAX_ABS, `far nu* ${far.nu} left the domain`);
  assert.ok(far.chi2_min > 25, `far chi2_min ${far.chi2_min}`);
  assert.equal(far.status, "falsified");
  assert.equal(far.verdict, "STRONGLY DISFAVOURED");
});

test("theory surface validates once and Ez fails closed", () => {
  // Validation happens at computePredictions, before any derived
  // observable exists to be read.
  assert.throws(() => theory.computePredictions({ nu: 0, H0: 0 }), /H0 finite > 0/);
  assert.throws(() => theory.computePredictions({ nu: Number.NaN }), /must be finite/);
  assert.throws(() => theory.computePredictions({ nu: 0, omega_lambda0: -0.1 }), /omega_lambda0 >= 0/);
  // Ez no longer clamps negative E^2 to a silent H = 0:
  const unphysical = theory.computePredictions({ nu: 0.99, omega_m0: 0.01, omega_lambda0: 0.001 });
  assert.throws(() => unphysical.Ez(0), /no real expanding background/);
  assert.throws(() => unphysical.omegaLambdaEff(0), /no real expanding background/);
  // Physical points are untouched:
  const lcdm = theory.computePredictions({ nu: 0 });
  assert.equal(lcdm.Ez(0), 1);
  // E^2 == 0 EXACTLY (binary-fraction densities: numerator
  // 0.25 + 0.25 - 0.5 = 0 at z=0): Ez returns a genuine 0
  // (turnaround), omegaLambdaEff refuses the 0/0 fraction.
  const turnaround = theory.computePredictions({ nu: 0.5, omega_m0: 0.25, omega_lambda0: 0.25 });
  assert.equal(turnaround.Ez(0), 0);
  assert.throws(() => turnaround.omegaLambdaEff(0), /turnaround/);
  // nu >= 1 is rejected at construction (validate-once), before
  // any Ez-derived observable can be read:
  assert.throws(() => theory.computePredictions({ nu: 2 }), /nu < 1/);
  assert.throws(() => theory.computePredictions({ nu: 0, omega_lambda0: 5e-324 }), /alpha .* must be finite/);
});
test("Cholesky solve recovers a known solution and rejects non-SPD input", () => {
  const A = [
    [4, 1, 1],
    [1, 3, 0],
    [1, 0, 2],
  ];
  const xTrue = [1, -2, 0.5];
  const b = A.map((row) => row.reduce((s, a, j) => s + a * xTrue[j], 0));
  const x = numerics.choleskySolve(numerics.choleskyDecompose(A), b);
  for (let i = 0; i < 3; i += 1) {
    assert.ok(Math.abs(x[i] - xTrue[i]) < 1e-12, `x[${i}] = ${x[i]}, expected ${xTrue[i]}`);
  }
  assert.throws(
    () => numerics.choleskyDecompose([[1, 2], [2, 1]]),
    /not SPD/,
  );
});

test("DESI DR2 BAO data encode the official 13-point mean and an SPD covariance", () => {
  assert.equal(bao.DESI_DR2_BAO_POINTS.length, 13);
  const cov = bao.DESI_DR2_BAO_COVARIANCE;
  assert.equal(cov.length, 13);
  for (let i = 0; i < 13; i += 1) {
    assert.equal(cov[i].length, 13);
    for (let j = 0; j < 13; j += 1) {
      assert.equal(cov[i][j], cov[j][i], `covariance asymmetric at ${i},${j}`);
    }
  }
  // Positive-definite: Cholesky must not throw.
  numerics.choleskyDecompose(cov);
  // Independent literal anchors (deliberately NOT derived from the
  // fixture): the next test proves embedded == fixture entry by
  // entry, so these two literals are the guard against fixture and
  // embedded table drifting TOGETHER in a bad regeneration.
  // Tolerance = half the last published digit (8 decimals).
  assert.ok(Math.abs(bao.DESI_DR2_BAO_POINTS[0].value - 7.94167639) <= 5e-9,
    `DV(0.295) drifted from official file 9ac154ab: ${bao.DESI_DR2_BAO_POINTS[0].value}`);
  assert.ok(Math.abs(bao.DESI_DR2_BAO_POINTS[12].value - 38.98897396) <= 5e-9,
    `DM(2.33) drifted from official file 9ac154ab: ${bao.DESI_DR2_BAO_POINTS[12].value}`);
});

test("embedded DESI DR2 tables match the sha256-pinned official files entry by entry", () => {
  // Offline, complete transcription check: every mean value and every one
  // of the 169 covariance entries is compared against byte-identical
  // copies of the official files in tests/fixtures/ (digests asserted).
  const { createHash } = require("node:crypto");
  const fixtures = {
    "desi_gaussian_bao_ALL_GCcomb_mean.txt":
      "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585",
    "desi_gaussian_bao_ALL_GCcomb_cov.txt":
      "252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509",
  };
  const texts = {};
  for (const [file, digest] of Object.entries(fixtures)) {
    const buf = readFileSync(join(root, "tests", "fixtures", file));
    assert.equal(createHash("sha256").update(buf).digest("hex"), digest, `${file} digest drifted`);
    texts[file] = buf.toString("utf8");
  }
  const kindOf = (q) => q.replace("_over_rs", "");
  const filePoints = texts["desi_gaussian_bao_ALL_GCcomb_mean.txt"]
    .split("\n")
    .filter((l) => l && !l.startsWith("#"))
    .map((l) => {
      const f = l.trim().split(/\s+/);
      return { z: Number(f[0]), value: Number(f[1]), kind: kindOf(f[2]) };
    });
  assert.equal(filePoints.length, 13);
  filePoints.forEach((p, i) => {
    const e = bao.DESI_DR2_BAO_POINTS[i];
    assert.equal(e.z, p.z, `point ${i} z`);
    assert.equal(e.value, p.value, `point ${i} value`);
    assert.equal(e.kind, p.kind, `point ${i} kind (file order, incl. DH-before-DM at z=2.33)`);
  });
  const fileCov = texts["desi_gaussian_bao_ALL_GCcomb_cov.txt"]
    .trim()
    .split("\n")
    .map((l) => l.trim().split(/\s+/).map(Number));
  assert.equal(fileCov.length, 13);
  for (let i = 0; i < 13; i += 1) {
    for (let j = 0; j < 13; j += 1) {
      assert.equal(bao.DESI_DR2_BAO_COVARIANCE[i][j], fileCov[i][j], `cov[${i}][${j}]`);
    }
  }
});

test("BAO entry points fail closed on invalid parameters and scan options", () => {
  assert.throws(() => bao.baoChi2Profiled(1, 0.3), /nu < 1/);
  assert.throws(() => bao.baoChi2Profiled(0, 1), /0 < omega_m0 < 1/);
  // Twin density Om/(1-nu) >= 1 (non-positive-Lambda twin) throws at the
  // single-point entry points, as the dedicated modeling-exclusion type.
  assert.throws(
    () => bao.baoChi2Profiled(0.5, 0.6),
    (err) => err instanceof bao.TwinDomainError && err instanceof RangeError,
  );
  assert.throws(() => bao.baoChi2Profiled(0.9, 0.2), /twin density/);
  assert.throws(() => bao.baoUnitPredictions(Number.NaN, 0.3), /finite nu < 1/);
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0.1, nuSteps: 0, omMin: 0.3, omMax: 0.3, omSteps: 1 }),
    /nuSteps must be a non-negative integer/,
  );
  // Scan-level domain validation: bad ranges fail up front, named as scan
  // errors, not as mid-scan cell errors.
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 1.0, nuSteps: 4, omMin: 0.3, omMax: 0.3, omSteps: 1 }),
    /scan range outside the background domain/,
  );
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.0, omMax: 0.3, omSteps: 4 }),
    /scan range outside the background domain/,
  );
  assert.throws(
    () => numerics.choleskyDecompose([[1, 0], [0]]),
    /square matrix/,
  );
  assert.throws(
    () => numerics.choleskyDecompose([[Number.NaN]]),
    /non-finite entry/,
  );
  // Asymmetric input must fail closed, not silently reduce to one triangle.
  assert.throws(
    () => numerics.choleskyDecompose([[2, 0.5], [0.1, 2]]),
    /not symmetric/,
  );
  // choleskySolve validates its factor and RHS instead of emitting NaNs.
  assert.throws(
    () => numerics.choleskySolve([[1, 0]], [1, 2]),
    /must be 2x2/,
  );
  assert.throws(
    () => numerics.choleskySolve([[1, 0], [0, -1]], [1, 2]),
    /non-positive L diagonal/,
  );
  assert.throws(
    () => numerics.choleskySolve([[1, 0], [0, 1]], [1, Number.NaN]),
    /non-finite b entry/,
  );
  // A full symmetric matrix is not a Cholesky factor: reject, don't solve.
  assert.throws(
    () => numerics.choleskySolve([[2, 0.5], [0.5, 2]], [1, 2]),
    /not lower-triangular/,
  );
});

// The pure-Python oracle takes ~60 s (dense scans; qvec-memoized,
// E inlined — output byte-identical to the unoptimized golden). It runs
// UNGATED so a green suite proves the oracle executed: offline against
// the committed fixtures (PROTO_OFFLINE=1 forbids the download fallback
// in test mode), byte-diff vs the committed golden, child bounded by
// its own timeout+SIGKILL (a test timeout cannot preempt a blocked
// synchronous child). Missing python3 hard-fails; the explicit
function pythonOptOutAllowed(env) {
  // Any DEFINED CI (including "" or "false") counts as CI: the opt-out
  // is a local-developer affordance only. An explicitly nominated
  // IC_PYTHON interpreter is NEVER opt-out-eligible: its ENOENT is
  // the documented loud typo failure, not "python unavailable".
  return env.IC_ALLOW_NO_PYTHON === "1" && env.CI === undefined && env.IC_PYTHON === undefined;
}

// IC_ALLOW_NO_PYTHON=1 opt-out is refused when CI is set, so the
// oracle cannot be silently skipped in CI by an ambient env var.
// python3 (>=3.10) is a documented test prerequisite for this suite.
// Shared interpreter resolution for ALL Python-oracle tests in this
// file: IC_PYTHON, when set, must be an absolute path and is the SOLE
// candidate (a typo fails loudly instead of silently falling back to
// PATH python3); otherwise "python3". The >= 3.10 floor is asserted
// from the interpreter's own -V output before any oracle runs.
function resolvePython(env = process.env) {
  const pinned = env.IC_PYTHON;
  if (pinned !== undefined) {
    // CI gate: under any DEFINED CI the interpreter is the one CI
    // provisioned (setup-python), never an ambient env nomination —
    // an env var must not be able to redirect the CI oracle to an
    // arbitrary binary. Same "defined CI counts as CI" rule as the
    // IC_ALLOW_NO_PYTHON opt-out.
    if (env.CI !== undefined) {
      throw new Error("IC_PYTHON is refused when CI is set: CI uses its provisioned python3 (developers with CI exported locally: unset IC_PYTHON)");
    }
    if (!isAbsolute(pinned)) {
      throw new Error(`IC_PYTHON must be an absolute path when set (got ${JSON.stringify(pinned)})`);
    }
    return pinned;
  }
  return "python3";
}
function assertPythonFloor(py) {
  const out = execFileSync(py, ["-V"], { encoding: "utf8" });
  const m = /Python (\d+)\.(\d+)/.exec(out);
  assert.ok(m, `could not parse python version from ${JSON.stringify(out)}`);
  const [maj, min] = [Number(m[1]), Number(m[2])];
  assert.ok(maj > 3 || (maj === 3 && min >= 10), `python >= 3.10 required (got ${out.trim()} from ${py})`);
}

test("independent BAO prototype reproduces its golden output (offline, fixtures)", { timeout: 700000 }, (t) => {
  let stdout;
  const py = resolvePython();
  try {
    assertPythonFloor(py);
    stdout = execFileSync(py, [join(root, "tests/prototypes/proto-bao.py")], {
      encoding: "utf8",
      timeout: 600000,
      killSignal: "SIGKILL",
      env: { ...process.env, PROTO_OFFLINE: "1" },
    });
  } catch (err) {
    // Strict opt-out parsing lives in pythonOptOutAllowed: only
    // the exact value "1" opts out, and ANY defined CI (even
    // CI="") refuses — a defined-but-empty CI must never let the
    // oracle be skipped silently.
    if (err && err.code === "ENOENT" && pythonOptOutAllowed(process.env)) {
      t.skip("INDEPENDENT EVIDENCE NOT RUN: python3 unavailable; prototype golden not executed (explicit IC_ALLOW_NO_PYTHON=1)");
      return;
    }
    throw err;
  }
  const expected = readFileSync(join(root, "tests/prototypes/proto-bao.expected.txt"), "utf8");
  // Labelled-line numeric compare (not byte diff): %.3f values near a
  // rounding boundary can render differently across Python/platform
  // builds; skeletons must match exactly, numbers within 1e-3+quantum.
  const labelled = (text) =>
    text.replace(/\r\n/g, "\n").trim().split("\n").map((line) => ({
      skeleton: line.replace(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g, "#"),
      values: [...line.matchAll(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g)].map((m) => Number(m[0])),
    }));
  const got = labelled(stdout);
  const want = labelled(expected);
  assert.equal(got.length, want.length, "prototype line count changed");
  got.forEach((g, li) => {
    assert.equal(g.skeleton, want[li].skeleton, `line ${li} label changed`);
    assert.equal(g.values.length, want[li].values.length, `line ${li} value count changed`);
    g.values.forEach((v, vi) => {
      assert.ok(Math.abs(v - want[li].values[vi]) <= 1.1e-3 + 1e-6 * Math.abs(want[li].values[vi]),
        `line ${li} value ${vi}: got ${v}, golden ${want[li].values[vi]}`);
    });
  });
});

test("baoScanBest degenerate axis ignores steps; flat profile reports argminIsTie", () => {
  // min === max on nu: steps is ignored (documented), single node evaluated.
  const single = bao.baoScanBest({
    nuMin: 0, nuMax: 0, nuSteps: 0, omMin: 0.3, omMax: 0.3, omSteps: 0,
  });
  assert.ok(Number.isFinite(single.chi2));
  assert.equal(single.argminIsTie, false);
  // Conserved-variant BAO profile is exactly flat in nu (twin map): any
  // nu-spanning scan must flag the argmin as a tie.
  const flat = bao.baoScanBest({
    nuMin: -0.05, nuMax: 0.05, nuSteps: 4, omMin: 0.25, omMax: 0.35, omSteps: 20, allowTiedArgmin: true,
  });
  assert.equal(flat.argminIsTie, true, "flat conserved profile must report a tied argmin");
  assert.throws(
    () => bao.baoScanBest({ nuMin: -0.05, nuMax: 0.05, nuSteps: 4, omMin: 0.25, omMax: 0.35, omSteps: 20 }),
    /argmin nu is tied/,
  );
  // Non-tied control: a tiny positive window (1e-9, fp64-identity scale)
  // on an Om grid shifted so NO grid node is an exact twin of another
  // slice's node (omMin 0.2513: twin coincidences like Om=0.285 at
  // nu=+0.05 mapping to Om'=0.30 would tie slices to ~1e-13 and make a
  // zero-window assertion round-off fragile). We do NOT claim
  // discretization always separates slices — only that the flag tracks
  // the window on a grid without exact twin nodes.
  const strict = bao.baoScanBest({
    nuMin: -0.05, nuMax: 0.05, nuSteps: 4, omMin: 0.2513, omMax: 0.3513, omSteps: 20,
    tieToleranceChi2: 1e-9,
  });
  // Self-validating (no hand-tuned grid faith): assert the grid really
  // has no exact twin coincidences and its slice spread exceeds the
  // window — if a future grid edit breaks either precondition, THIS
  // assertion fails loudly instead of the flag assertion going flaky.
  const omNodes = Array.from({ length: 21 }, (_, i) => 0.2513 + (0.1 * i) / 20);
  const nuNodes = Array.from({ length: 5 }, (_, i) => -0.05 + (0.1 * i) / 4);
  for (const nu of nuNodes) {
    for (const om of omNodes) {
      assert.ok(!omNodes.some((o2) => Math.abs(o2 - om / (1 - nu)) < 1e-12) || nu === 0,
        `twin coincidence at nu=${nu}, Om=${om}`);
    }
  }
  assert.ok(strict.chi2Spread > 1e-9, `spread ${strict.chi2Spread} must exceed the 1e-9 window`);
  assert.equal(strict.argminIsTie, false, "1e-9 window on a twin-free grid must not report a tie");
  assert.throws(
    () => bao.baoScanBest({
      nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.3, omMax: 0.3, omSteps: 1, tieToleranceChi2: -1,
    }),
    /tieToleranceChi2/,
  );
});

test("baoScanBest excludes non-positive-Lambda-twin cells instead of aborting", () => {
  // Rectangle straddling Om = 1-nu, Om nodes shifted (+0.01) so none sits
  // exactly on a boundary (fp-fragile equality): nu in {0,0.1,...,0.5},
  // Om in {0.21,...,0.91}. Excluded (Om >= 1-nu boundary crossed):
  // nu=0.1..0.5 -> 1+2+3+4+5 = 15 cells.
  // Without allowExcludedCells the truncated scan now FAILS CLOSED
  // (a silent truncated-region best fit is too easy to misread).
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0.5, nuSteps: 5, omMin: 0.21, omMax: 0.91, omSteps: 7 }),
    /truncated-region best fit/,
  );
  const r = bao.baoScanBest({
    nuMin: 0, nuMax: 0.5, nuSteps: 5, omMin: 0.21, omMax: 0.91, omSteps: 7, allowExcludedCells: true,
  });
  assert.equal(r.excludedCells, 15);
  assert.ok(Number.isFinite(r.chi2));
  assert.ok(r.omega_m0 < 1 - r.nu, "best fit must lie in the physical (Lambda>0 twin) region");
});

test("baoChi2ProfiledOrInfinity returns Infinity out of domain (MCMC-safe)", () => {
  const inDomain = bao.baoChi2ProfiledOrInfinity(0, 0.3);
  assert.ok(Number.isFinite(inDomain.chi2));
  const twin = bao.baoChi2ProfiledOrInfinity(0.5, 0.6); // Om/(1-nu) >= 1
  assert.equal(twin.chi2, Infinity);
  assert.ok(Number.isNaN(twin.beta), "rejected beta must be NaN, not a usable 0");
});

test("degenerate beta profile: typed error, Infinity only via the sampling wrapper", () => {
  // The degenerate-denominator guard is driven through the
  // PRODUCTION path via a data override: points at z = 0 make the
  // model vector q identically zero (chi(0) = 0 for DM/DV), so
  // qCinvQ = 0 — the real guard fires, no injected throw.
  const degenerate = {
    points: [
      { z: 0, kind: "DM", value: 1 },
      { z: 0, kind: "DV", value: 1 },
    ],
    covariance: [[1, 0], [0, 1]],
  };
  bao.__testHooks.__setBaoDataOverrideForTests(degenerate);
  try {
    assert.throws(
      () => bao.baoChi2Profiled(0, 0.3),
      (err) => err instanceof bao.BaoProfileDegeneracyError && err instanceof RangeError,
    );
    const rejected = bao.baoChi2ProfiledOrInfinity(0, 0.3);
    assert.equal(rejected.chi2, Infinity);
    assert.ok(Number.isNaN(rejected.beta));
  } finally {
    bao.__testHooks.__setBaoDataOverrideForTests(null);
  }
  // Override cleared: the ordinary DR2 evaluation is unaffected.
  assert.ok(Number.isFinite(bao.baoChi2Profiled(0, 0.3).chi2));
});

test("corrupt-data beta failure is a distinct BaoDataIntegrityError and is never sampled away", () => {
  // An unphysical beta with a finite positive denominator can only
  // come from corrupted data. Driven through the production guard
  // with sign-flipped data values (beta < 0). It must be a
  // DIFFERENT typed error from the model-side degeneracy, and the
  // sampling wrapper must rethrow it — corrupt data silently read
  // as a sampling rejection would bias a posterior without a trace.
  const corrupt = {
    points: bao.DESI_DR2_BAO_POINTS.map((p) => ({ ...p, value: -p.value })),
    covariance: bao.DESI_DR2_BAO_COVARIANCE,
  };
  bao.__testHooks.__setBaoDataOverrideForTests(corrupt);
  try {
    assert.throws(
      () => bao.baoChi2Profiled(0, 0.3),
      (err) =>
        err instanceof bao.BaoDataIntegrityError &&
        !(err instanceof bao.BaoProfileDegeneracyError) &&
        err instanceof RangeError,
    );
    assert.throws(
      () => bao.baoChi2ProfiledOrInfinity(0, 0.3),
      (err) => err instanceof bao.BaoDataIntegrityError,
    );
  } finally {
    bao.__testHooks.__setBaoDataOverrideForTests(null);
  }
  assert.ok(Number.isFinite(bao.baoChi2ProfiledOrInfinity(0, 0.3).chi2));
});

test("positive data with mixed-sign C^-1 d: beta<=0 is a profile rejection, not data corruption", () => {
  // Active-data classification: d > 0 componentwise (physical
  // distances) but C^-1 d has a negative component, so the
  // shipped-data sign precondition does NOT hold and a
  // non-positive profiled beta is a legitimate model rejection —
  // BaoProfileDegeneracyError (Infinity via the sampling wrapper),
  // never the loud integrity error reserved for corrupted data.
  const mixedSign = {
    points: [
      { z: 0.5, kind: "DM", value: 10 },
      { z: 0.5, kind: "DH", value: 1 },
    ],
    covariance: [[1, 0.99], [0.99, 1]],
  };
  const L = numerics.choleskyDecompose(mixedSign.covariance);
  const cinvd = numerics.choleskySolve(L, [10, 1]);
  assert.ok(cinvd.some((v) => v < 0), `fixture must violate the sign precondition, got C^-1 d=${cinvd}`);
  bao.__testHooks.__setBaoDataOverrideForTests(mixedSign);
  try {
    assert.throws(
      () => bao.baoChi2Profiled(0, 0.3),
      (err) =>
        err instanceof bao.BaoProfileDegeneracyError &&
        !(err instanceof bao.BaoDataIntegrityError),
    );
    assert.equal(bao.baoChi2ProfiledOrInfinity(0, 0.3).chi2, Infinity);
  } finally {
    bao.__testHooks.__setBaoDataOverrideForTests(null);
  }
});

test("bao cache test hooks require the same two-factor gate as the data override", () => {
  const saved = process.env.IC_ALLOW_TEST_HOOKS;
  try {
    delete process.env.IC_ALLOW_TEST_HOOKS;
    assert.throws(() => bao.setBaoCacheCapForTests(8), /IC_ALLOW_TEST_HOOKS=1/);
    assert.throws(() => bao.clearBaoCaches(), /IC_ALLOW_TEST_HOOKS=1/);
    assert.throws(() => bao.baoCacheSizes(), /IC_ALLOW_TEST_HOOKS=1/);
  } finally {
    if (saved === undefined) delete process.env.IC_ALLOW_TEST_HOOKS;
    else process.env.IC_ALLOW_TEST_HOOKS = saved;
  }
  // Gate restored: the hooks work again for the rest of the suite.
  assert.ok(Number.isFinite(bao.baoCacheSizes().ez));
});

test("shipped DR2 data satisfies the beta-sign precondition (C^-1 d all positive)", () => {
  // The loud BaoDataIntegrityError on beta <= 0 rests on this
  // precondition: q_i > 0 (distances) and (C^-1 d)_i > 0 for all
  // i, hence qCinvD > 0 for every model point. If a future
  // dataset breaks it, this test fails and the beta branch must
  // be reclassified before that dataset ships (bao.ts).
  const L = numerics.choleskyDecompose(bao.DESI_DR2_BAO_COVARIANCE);
  const d = bao.DESI_DR2_BAO_POINTS.map((p) => p.value);
  const cinvd = numerics.choleskySolve(L, d);
  assert.ok(d.every((v) => v > 0), "all shipped data values must be positive");
  assert.ok(cinvd.every((v) => v > 0), `C^-1 d must be all-positive, got min ${Math.min(...cinvd)}`);
});

test("baoScanBest refuses an all-excluded grid even with allowExcludedCells", () => {
  // Justifies the post-scan finite-chi2 guard: every cell in the
  // twin region, exclusions explicitly allowed — the scan must
  // still fail closed rather than report an Infinity best fit.
  assert.throws(
    () => bao.baoScanBest({
      nuMin: 0.75, nuMax: 0.75, nuSteps: 0, omMin: 0.5, omMax: 0.5, omSteps: 0,
      allowExcludedCells: true,
    }),
    /no finite chi2 on the grid/,
  );
});

test("twin boundary Om = 1-nu (Lambda' = 0) is excluded by the one shared predicate", () => {
  // The boundary twin is Einstein-de Sitter (physical), but the twin
  // domain is OPEN at Om' = 1 and every entry point must agree.
  assert.equal(bao.isTwinExcluded(0.5, 0.5), true);
  assert.equal(bao.isTwinExcluded(0, 0.999), false);
  assert.throws(() => bao.baoChi2Profiled(0.5, 0.5), (err) => err instanceof bao.TwinDomainError);
  assert.equal(bao.baoChi2ProfiledOrInfinity(0.5, 0.5).chi2, Infinity);
  // Just inside the domain everything evaluates.
  assert.ok(Number.isFinite(bao.baoChi2Profiled(0.5, 0.499).chi2));
});

test("baoScanBest reports empty and truncated nu slices", () => {
  // Binary-exact nodes: nu in {0, 0.25, 0.5, 0.75}, Om in {0.25, 0.375, 0.5}.
  // Excluded iff Om >= 1-nu: nu=0.5 loses Om=0.5 only (truncated slice,
  // 1 cell); nu=0.75 loses every Om node (empty slice, 3 cells).
  const r = bao.baoScanBest({
    nuMin: 0, nuMax: 0.75, nuSteps: 3, omMin: 0.25, omMax: 0.5, omSteps: 2,
    allowExcludedCells: true, allowTiedArgmin: true,
  });
  assert.equal(r.excludedCells, 4);
  assert.equal(r.truncatedSlices, 1);
  assert.equal(r.emptySlices, 1);
  // 4 slices total: 2 fully included (nu=0, 0.25) + 1 truncated + 1 empty.
  assert.equal(r.includedSlices, 2);
  assert.equal(r.includedSlices + r.truncatedSlices + r.emptySlices, 4);
  assert.ok(Number.isFinite(r.chi2));
  assert.ok(r.omega_m0 < 1 - r.nu, "best fit must lie in the physical region");
});

test("python resolver: IC_PYTHON absolute-and-sole contract", () => {
  // Hermetic env objects (never process.env): this test itself runs
  // under CI, where the resolver must refuse IC_PYTHON outright.
  assert.equal(resolvePython({}), "python3");
  assert.throws(() => resolvePython({ IC_PYTHON: "relative/python3" }), /IC_PYTHON must be an absolute path/);
  assert.equal(resolvePython({ IC_PYTHON: "/definitely/not/python3" }), "/definitely/not/python3");
  // Sole candidate: the bogus absolute path surfaces ENOENT rather
  // than silently falling back to PATH python3.
  assert.throws(
    () => assertPythonFloor(resolvePython({ IC_PYTHON: "/definitely/not/python3" })),
    (err) => err.code === "ENOENT",
  );
  // CI gate: any DEFINED CI refuses an env-nominated interpreter,
  // even an absolute, plausible one ("" and "false" count as CI).
  for (const ciVal of ["true", "", "false"]) {
    assert.throws(
      () => resolvePython({ IC_PYTHON: "/usr/bin/python3", CI: ciVal }),
      /IC_PYTHON is refused when CI is set/,
    );
  }
  assert.equal(resolvePython({ CI: "true" }), "python3");
});

test("baoScanBest enforces the total-cell work bound", () => {
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0.1, nuSteps: 400, omMin: 0.2, omMax: 0.4, omSteps: 400 }),
    /25000-cell work bound/,
  );
});

test("verify-desi fails closed on a corrupted fixture (exit 1)", () => {
  const { cpSync, mkdtempSync, writeFileSync, readFileSync: rfs } = require("node:fs");
  const { tmpdir } = require("node:os");
  const { spawnSync } = require("node:child_process");
  const tmp = mkdtempSync(join(tmpdir(), "ic-verify-desi-"));
  cpSync(join(root, "scripts"), join(tmp, "scripts"), { recursive: true });
  cpSync(join(root, "tests/fixtures"), join(tmp, "tests/fixtures"), { recursive: true });
  const meanPath = join(tmp, "tests/fixtures/desi_gaussian_bao_ALL_GCcomb_mean.txt");
  const bytes = Buffer.from(rfs(meanPath));
  // Corrupt a byte inside the FIRST numeric token of the first data
  // line. The offset is derived deterministically from the parsed
  // token itself: locate the first whitespace-delimited numeric
  // token after any #-comment header lines, and assert the flipped
  // byte lies inside that token's span.
  const text = bytes.toString("utf8");
  const dataLines = text.split("\n").filter((l) => l.trim() && !l.trim().startsWith("#"));
  const firstToken = dataLines[0].trim().split(/\s+/).find((tok) => /^-?\d/.test(tok));
  assert.ok(firstToken, "fixture must contain a numeric first data token");
  const at = text.indexOf(firstToken);
  assert.ok(at >= 0 && text.slice(at, at + firstToken.length) === firstToken, "flip offset must be inside the first data token");
  bytes[at] ^= 0x01; // '0'<->'1'-adjacent digit flip: still numeric text, wrong value
  writeFileSync(meanPath, bytes);
  const res = spawnSync(process.execPath, [join(tmp, "scripts/verify-desi-data.cjs")], { encoding: "utf8" });
  assert.equal(res.status, 1, `corrupted fixture must exit 1 (got ${res.status}: ${res.stdout} ${res.stderr})`);
  assert.ok(/FAIL mean/.test(res.stderr), `expected FAIL mean, got: ${res.stderr}`);
});

test("verify-desi error classification: divergence vs network", () => {
  const { classifyFetchError } = require(join(root, "scripts/verify-desi-data.cjs"));
  assert.equal(classifyFetchError(new Error("HTTP 404")), "divergence");
  // 429/5xx are "throttled" (exit 75, retry later) — distinct from
  // a dead network (exit 77), so a caller can tell a transient
  // upstream failure from an unreachable one.
  assert.equal(classifyFetchError(new Error("HTTP 429")), "throttled");
  assert.equal(classifyFetchError(new Error("HTTP 503")), "throttled");
  assert.equal(classifyFetchError(new Error("upstream body exceeds 5242880 bytes")), "divergence");
  const en = new Error("getaddrinfo ENOTFOUND");
  en.cause = { code: "ENOTFOUND" };
  assert.equal(classifyFetchError(en), "network");
  const to = new TypeError("fetch failed");
  to.cause = { code: "UND_ERR_CONNECT_TIMEOUT" };
  assert.equal(classifyFetchError(to), "network");
  assert.equal(classifyFetchError(new TypeError("fetch failed")), "network");
  // A non-numeric status line is NOT divergence (no real status was
  // observed); an AbortSignal/body-read timeout is retryable.
  assert.equal(classifyFetchError(new Error("HTTP banana")), "unknown");
  const timeoutErr = new Error("The operation was aborted due to timeout");
  timeoutErr.name = "TimeoutError";
  assert.equal(classifyFetchError(timeoutErr), "throttled");
});

test("bao caches evict oldest-first at the cap", () => {
  // Tiny injected cap: eviction is exercised with 9 cheap calls, not 4097
  // full prediction evaluations. The production default stays 4096.
  const restoreCap = bao.setBaoCacheCapForTests(8);
  try {
    bao.clearBaoCaches();
    for (let i = 0; i < 9; i++) {
      bao.baoUnitPredictions(0, 0.2 + i * 0.01);
    }
    const sizes = bao.baoCacheSizes();
    assert.equal(sizes.ez, 8, `ez cache must cap at 8 (got ${sizes.ez})`);
    assert.ok(sizes.chi <= 8, `chi cache must cap at 8 (got ${sizes.chi})`);
    // Evicted entries recompute identically (pure functions of the key).
    assert.deepEqual(bao.baoUnitPredictions(0, 0.2), bao.baoUnitPredictions(0, 0.2));
  } finally {
    restoreCap();
    bao.clearBaoCaches();
  }
});

test("TS reproduces the prototype golden at nu != 0 (RVM best + profile rows)", () => {
  // Cross-implementation check beyond nu=0 pins: golden values from
  // proto-bao.expected.txt (RVM scan best chi2=10.271; profile slice
  // bests 10.272/10.274/10.272 at nu=-0.05/+0.05/+0.10). TS grids match
  // the prototype's (Om step 0.002 for the 2D scan, 0.001 for slices).
  // Only chi2 is pinned: on the exactly flat conserved profile the
  // argmin nu is a tie (asserted via argminIsTie), never a measurement.
  const rvm = bao.baoScanBest({
    nuMin: -0.1, nuMax: 0.1, nuSteps: 100, omMin: 0.2, omMax: 0.45, omSteps: 125, allowTiedArgmin: true,
  });
  assert.ok(Math.abs(rvm.chi2 - 10.271) < 0.01, `TS RVM best chi2 = ${rvm.chi2} vs golden 10.271`);
  assert.equal(rvm.argminIsTie, true);
  for (const [nu, golden] of [[-0.05, 10.272], [0.05, 10.274], [0.1, 10.272]]) {
    const slice = bao.baoScanBest({
      nuMin: nu, nuMax: nu, nuSteps: 1, omMin: 0.2, omMax: 0.45, omSteps: 250,
    });
    assert.ok(
      Math.abs(slice.chi2 - golden) < 0.01,
      `TS slice(${nu}) = ${slice.chi2} vs golden ${golden}`,
    );
  }
  // Embedded tables are runtime-frozen (mutation cannot corrupt the
  // cached Cholesky factor).
  assert.ok(Object.isFrozen(bao.DESI_DR2_BAO_POINTS) && Object.isFrozen(bao.DESI_DR2_BAO_POINTS[0]));
  assert.ok(Object.isFrozen(bao.DESI_DR2_BAO_COVARIANCE) && Object.isFrozen(bao.DESI_DR2_BAO_COVARIANCE[0]));
});

test("clearBaoCaches drops shared Ez/chi state; recomputation is identical", () => {
  const before = bao.baoChi2Profiled(0.03, 0.31);
  bao.clearBaoCaches();
  const after = bao.baoChi2Profiled(0.03, 0.31);
  // Pure functions of (nu, Om): a cold cache must reproduce bit-identical
  // results, proving the caches hold no hidden state beyond memoization.
  assert.equal(after.chi2, before.chi2);
  assert.equal(after.beta, before.beta);
});

test("BAO chi2 profiled over H0*rd matches the independent Python prototype", () => {
  // Reference values from the committed independent prototype
  // (tests/prototypes/proto-bao.py; Simpson quadrature + own Cholesky)
  // on the official files (sha256-verified inside the prototype).
  const atPlanckOm = bao.baoChi2Profiled(0, 0.315);
  assert.ok(
    Math.abs(atPlanckOm.chi2 - 14.154) < 0.02,
    `chi2(nu=0, Om=0.315) = ${atPlanckOm.chi2}, expected 14.154`,
  );
  // beta = c/(H0 rd) ~ 30 for H0 ~ 67-70, rd ~ 147 Mpc: unit sanity.
  assert.ok(atPlanckOm.beta > 28 && atPlanckOm.beta < 33, `beta = ${atPlanckOm.beta}`);

  const bestLcdm = bao.baoScanBest({
    nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.25, omMax: 0.35, omSteps: 100,
  });
  assert.ok(Math.abs(bestLcdm.chi2 - 10.274) < 0.02, `LCDM best chi2 = ${bestLcdm.chi2}`);
  assert.ok(
    Math.abs(bestLcdm.omega_m0 - 0.297) < 0.003,
    `LCDM best Om = ${bestLcdm.omega_m0}, expected ~0.297`,
  );
});

test("background degeneracy: BAO chi2 invariant under the (nu,Om)->(0,Om/(1-nu)) twin map", () => {
  // Tested at nu = +0.05, -0.08, +0.10 below (not only at nu = 0).
  // E^2(z; nu, Om) with flatness equals LCDM E^2 with Om' = Om/(1-nu),
  // so the profiled BAO chi2 must agree to fp64 accuracy. This is why BAO
  // distances alone cannot constrain nu for the conserved-matter variant.
  for (const [nu, om] of [[0.05, 0.30], [-0.08, 0.33], [0.1, 0.27]]) {
    const moved = bao.baoChi2Profiled(nu, om);
    const reference = bao.baoChi2Profiled(0, om / (1 - nu));
    // The twin map is an exact algebraic identity; observed fp64 spread
    // is ~1e-13, so assert at 1e-9 (drift that breaks the identity shows
    // up long before 1e-6).
    assert.ok(
      Math.abs(moved.chi2 - reference.chi2) < 1e-9,
      `chi2(${nu}, ${om}) = ${moved.chi2} vs LCDM twin ${reference.chi2}`,
    );
    assert.ok(Math.abs(moved.beta - reference.beta) < 1e-9);
  }
});

// DESI provenance verifier executes offline in the default suite: fixture
// digests pinned to upstream CobayaSampler/bao_data@bb0c1c90 (the --online
// upstream-byte comparison is a manual provenance step, not CI).
test("DESI provenance verifier passes offline", () => {
  execFileSync(
    process.execPath,
    [resolve(__dirname, "../scripts/verify-desi-data.cjs")],
    { encoding: "utf8" },
  );
});

// Shipped Ez matches the closed-form conserved twin identity at nu != 0
// (GAL round-6): E^2(nu,Om)(z) == Om/(1-nu)*(1+z)^3 + 1 - Om/(1-nu).
test("computePredictions Ez matches closed-form twin identity", () => {
  for (const [nu, om] of [[0.05, 0.30], [-0.03, 0.28], [0.09, 0.35]]) {
    const preds = theory.computePredictions({ nu, omega_m0: om, omega_lambda0: 1 - om });
    for (const z of [0, 0.5, 1, 2, 5]) {
      const closed = (om / (1 - nu)) * (1 + z) ** 3 + (1 - om / (1 - nu));
      const got = preds.Ez(z) ** 2;
      assert.ok(Math.abs(got - closed) / closed < 1e-12, `E^2(nu=${nu}, Om=${om}, z=${z}): ${got} vs ${closed}`);
    }
  }
});

// Degenerate scan axes still require a non-negative integer steps value.
test("baoScanBest validates steps on degenerate axes", () => {
  const ok = bao.baoScanBest({ nuMin: 0, nuMax: 0, nuSteps: 0, omMin: 0.30, omMax: 0.30, omSteps: 0 });
  assert.ok(Number.isFinite(ok.chi2));
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0, nuSteps: 0.5, omMin: 0.30, omMax: 0.30, omSteps: 0 }),
    /nuSteps must be a non-negative integer/,
  );
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0, nuSteps: 0, omMin: 0.30, omMax: 0.30, omSteps: -1 }),
    /omSteps must be a non-negative integer/,
  );
});

// Twin-degeneracy status at equal primordial amplitude: D1 does
// differ between model and twin (Om(a) differs by (1-nu) at fixed
// E(z)), but only by 0.7% at nu=0.05 — the former >0.05 absolute
// separation was the D(aStart) = aStart convention. Amplitude
// does NOT materially break the degeneracy; the f(a) shape and
// the early-universe sector do the discriminating work.
test("growth amplitude barely splits the twin at equal A: D1 ratio within 1%", () => {
  const moved = growth.solveGrowth({ nu: 0.05, omega_m0: 0.30, omega_lambda0: 0.70 });
  const twinOm = 0.30 / 0.95;
  const twin = growth.solveGrowth({ nu: 0, omega_m0: twinOm, omega_lambda0: 1 - twinOm });
  const sep = moved.D1 / twin.D1 - 1;
  assert.ok(sep > 0.001 && sep < 0.02, `D1 relative separation = ${sep} (nonzero but sub-percent)`);
});

// Digest drift tripwire: the pinned DESI digests appear in bao.ts (header),
// scripts/verify-desi-data.cjs and tests/prototypes/proto-bao.py; all four
// sites (incl. this test's expectations) must carry the same strings.
// (Full single-sourcing across TS/CJS/Python would need a generated file;
// this assertion makes silent drift impossible instead.)
test("DESI pinned digests agree across manifest, bao.ts, verifier and prototype", () => {
  const { readFileSync } = require("node:fs");
  // Single source: tests/fixtures/desi-manifest.json. The verifier
  // consumes it at runtime; bao.ts/prototype carry header pins that
  // must equal it.
  const manifest = JSON.parse(readFileSync(join(root, "tests/fixtures/desi-manifest.json"), "utf8"));
  assert.equal(manifest.commit, "bb0c1c9009dc76d1391300e169e8df38fd1096db");
  const { DESI_UPSTREAM } = require(join(root, "scripts/verify-desi-data.cjs"));
  assert.equal(DESI_UPSTREAM.mean.sha256, manifest.files[DESI_UPSTREAM.mean.file]);
  assert.equal(DESI_UPSTREAM.cov.sha256, manifest.files[DESI_UPSTREAM.cov.file]);
  // Filename-to-digest MAPPING, not bare substring presence: each
  // header pin must pair the digest with its own file on one line
  // (swapping the mean/cov digests in a header must fail here).
  for (const rel of ["src/lib/physics/bao.ts", "tests/prototypes/proto-bao.py"]) {
    const src = readFileSync(join(root, rel), "utf8");
    for (const [file, digest] of Object.entries(manifest.files)) {
      const line = src.split("\n").find((l) => l.includes(digest));
      assert.ok(line, `${rel} missing digest for ${file} (${digest.slice(0, 12)}…)`);
      assert.ok(
        line.includes(file),
        `${rel}: digest ${digest.slice(0, 12)}… not paired with ${file} on its pin line: ${line.trim()}`,
      );
    }
  }
});

// Twin-region inclusion is opt-in (GAL): with allowTwinRegion the same
// straddling rectangle evaluates every cell (E(z) is finite for z >= 0
// there); the scalar entry point throws by default and evaluates only
// when it opts in the same way, so it can mirror a scan cell-for-cell.
test("baoScanBest allowTwinRegion evaluates twin cells; scalar mirrors only on opt-in", () => {
  const grid = { nuMin: 0, nuMax: 0.5, nuSteps: 5, omMin: 0.21, omMax: 0.91, omSteps: 7 };
  const excluded = bao.baoScanBest({ ...grid, allowExcludedCells: true });
  assert.equal(excluded.excludedCells, 15);
  const included = bao.baoScanBest({ ...grid, allowTwinRegion: true });
  assert.equal(included.excludedCells, 0);
  assert.ok(Number.isFinite(included.chi2));
  assert.throws(() => bao.baoChi2Profiled(0.5, 0.6), (err) => err instanceof bao.TwinDomainError);
  // The opted-in scalar evaluation matches the scan's cell evaluation:
  // a degenerate 1x1 twin-region scan must return the identical chi2.
  const scalar = bao.baoChi2Profiled(0.5, 0.6, "conserved", true);
  const cell = bao.baoScanBest({
    nuMin: 0.5, nuMax: 0.5, nuSteps: 0, omMin: 0.6, omMax: 0.6, omSteps: 0, allowTwinRegion: true,
  });
  assert.ok(Number.isFinite(scalar.chi2));
  assert.equal(cell.chi2, scalar.chi2);
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0.1, nuSteps: 3000, omMin: 0.3, omMax: 0.31, omSteps: 1 }),
    /nuSteps must be <= 2000/,
  );
});

test("bao test-hook gate is an allow-list: staging/unset NODE_ENV refuse even with the marker", () => {
  const savedEnv = process.env.NODE_ENV;
  try {
    for (const bad of ["staging", "production", "prod", ""]) {
      process.env.NODE_ENV = bad;
      assert.throws(() => bao.baoCacheSizes(), /NODE_ENV in \{"test", "development"\}/,
        `NODE_ENV=${JSON.stringify(bad)} must refuse`);
    }
    delete process.env.NODE_ENV;
    assert.throws(() => bao.baoCacheSizes(), /NODE_ENV in \{"test", "development"\}/,
      "unset NODE_ENV must refuse");
  } finally {
    process.env.NODE_ENV = savedEnv;
  }
  assert.ok(Number.isFinite(bao.baoCacheSizes().ez), "gate restored for the rest of the suite");
});

test("a single non-positive datum is data corruption even when beta would stay positive", () => {
  // Hoisted integrity check: one negative distance among positives
  // with identity covariance still yields qCinvD > 0 (hence
  // beta > 0), so the old beta<=0-branch placement never saw it.
  // It is corruption on every call now.
  const oneBad = {
    points: [
      { z: 0.5, kind: "DM", value: -1 },
      { z: 0.5, kind: "DH", value: 30 },
    ],
    covariance: [[1, 0], [0, 1]],
  };
  const nanBad = {
    points: [
      { z: 0.5, kind: "DM", value: Number.NaN },
      { z: 0.5, kind: "DH", value: 30 },
    ],
    covariance: [[1, 0], [0, 1]],
  };
  bao.__testHooks.__setBaoDataOverrideForTests(oneBad);
  try {
    assert.throws(
      () => bao.baoChi2Profiled(0, 0.3),
      (err) => err instanceof bao.BaoDataIntegrityError && /not componentwise positive/.test(err.message),
    );
    assert.throws(
      () => bao.baoChi2ProfiledOrInfinity(0, 0.3),
      (err) => err instanceof bao.BaoDataIntegrityError,
    );
  } finally {
    bao.__testHooks.__setBaoDataOverrideForTests(null);
  }
  // Non-finite datum: same integrity error, raised BEFORE any
  // solve (not choleskySolve's bare RangeError from downstream).
  bao.__testHooks.__setBaoDataOverrideForTests(nanBad);
  try {
    assert.throws(
      () => bao.baoChi2Profiled(0, 0.3),
      (err) => err instanceof bao.BaoDataIntegrityError && /not componentwise positive/.test(err.message),
    );
  } finally {
    bao.__testHooks.__setBaoDataOverrideForTests(null);
  }
});

test("early-universe helpers reproduce Planck-scale oracles within formula tolerances", () => {
  // Planck 2018 LCDM reference: Om=0.315, h=0.674, om_b=0.02237.
  // Tolerances reflect fitting-formula systematics (HS96/EH98/Cuesta),
  // documented in early.ts: NOT Boltzmann-code accuracy.
  const pred = early.distancePriorPredictions(0, 0.315, 0.674, 0.02237);
  assert.ok(Math.abs(pred.zStar - 1091.92) < 0.5, `z* (HS96) = ${pred.zStar}`);
  assert.ok(Math.abs(pred.rsStarMpc - 144.43) < 0.4, `rs* = ${pred.rsStarMpc} Mpc (Planck 144.43)`);
  assert.ok(Math.abs(pred.rdMpc - 147.09) < 0.4, `rd = ${pred.rdMpc} Mpc (Planck 147.09)`);
  assert.ok(Math.abs(pred.R - 1.7502) < 0.002, `R = ${pred.R} (prior mean 1.7502)`);
  assert.ok(Math.abs(pred.lA - 301.471) < 0.35, `lA = ${pred.lA} (prior mean 301.471)`);
  assert.ok(Math.abs(pred.beta - 30.25) < 0.15, `beta = ${pred.beta}`);

  // Independent integral cross-check of the rs* fit (agreement ~0.2%).
  const cOverH0 = 299792.458 / (100 * 0.674);
  const rsIntegralMpc = early.soundHorizonDimless(pred.zStar, 0, 0.315, 0.674, 0.02237) * cOverH0;
  assert.ok(
    Math.abs(rsIntegralMpc - pred.rsStarMpc) / pred.rsStarMpc < 0.0035,
    `integral rs* = ${rsIntegralMpc} vs fit ${pred.rsStarMpc}`,
  );

  // CMB prior chi2 at the (unfitted) Planck point: formula-level, not
  // ~0 — pinned to a narrow band so likelihood drift fails loudly.
  const chi2Planck = cmb.cmbChi2(0, 0.315, 0.674, 0.02237);
  assert.ok(chi2Planck > 2.5 && chi2Planck < 5.5, `cmbChi2(Planck point) = ${chi2Planck}`);
  // Baseline-offset systematic, pinned (cmb.ts header): the fit pair
  // sits at lA pull ~ +1.7 sigma at the Planck point while R/om_b stay
  // sub-sigma. Any drift in this offset must be a deliberate change.
  const P = cmb.PLANCK_2018_DISTANCE_PRIOR;
  const pullLA = (pred.lA - P.lA) / P.sigma[1];
  const pullR = (pred.R - P.R) / P.sigma[0];
  assert.ok(pullLA > 1.2 && pullLA < 2.2, `lA pull = ${pullLA} sigma (expected ~+1.7)`);
  assert.ok(Math.abs(pullR) < 0.2, `R pull = ${pullR} sigma (header claims < 0.2)`);
  const pullWb = (0.02237 - P.omega_b_h2) / P.sigma[2];
  assert.ok(Math.abs(pullWb) < 0.2, `om_b pull = ${pullWb} sigma (header claims < 0.2)`);
});

// One shared standard grid for the joint-profile tests: the
// convention/alignment comparisons are only meaningful on
// IDENTICAL grids, so the literal lives exactly once.
const JOINT_GRID = {
  omMin: 0.27, omMax: 0.34, omSteps: 14,
  hMin: 0.64, hMax: 0.72, hSteps: 8,
  wbMin: 0.0214, wbMax: 0.0234, wbSteps: 4,
};
const shiftedJointGrid = () => {
  const g = JOINT_GRID;
  const half = (lo, hi, steps) => (g[hi] - g[lo]) / g[steps] / 2;
  return {
    ...g,
    omMin: g.omMin + half("omMin", "omMax", "omSteps"), omMax: g.omMax + half("omMin", "omMax", "omSteps"),
    hMin: g.hMin + half("hMin", "hMax", "hSteps"), hMax: g.hMax + half("hMin", "hMax", "hSteps"),
    wbMin: g.wbMin + half("wbMin", "wbMax", "wbSteps"), wbMax: g.wbMax + half("wbMin", "wbMax", "wbSteps"),
  };
};

test("joint BAO+CMB breaks the background degeneracy on nu", (t) => {
  // Contract, stated exactly. jointProfileAtNu REFINES each slice
  // off the grid (bounded Nelder-Mead polish), and that changes what
  // is assertable: refined slice values are stable under grid
  // realignment (asserted below, measured < 1e-3), whereas raw grid
  // nodes move by ~10 chi2 (gridChi2 pins keep that visible). The
  // earlier grid-node profile showed chi2(0) - min ~= 18; refined,
  // it is 2.8 — most of the apparent nu<0 "preference" was grid
  // discretization, and the remainder is inside the documented
  // systematics (lA formula baseline offset ~+1.7 sigma; density-
  // convention choice ~<6 chi2 at |nu|=0.02, separate test). So:
  // (a) PHYSICS assertions on refined values — interior minimum at
  // small |nu|, steep outward rise, dChi2 > 10 at nu = +/-0.04
  // (measured 21.9 / 85.1, both far above the <1e-6 alignment
  // systematic), chi2(0) - min < 5 (NO preference claimed);
  // GOODNESS OF FIT, stated: best joint chi2 12.14 for 16 data
  // (13 BAO + 3 prior) minus 4 fitted (nu, Om, h, wb) = 12 dof
  // (chi2/dof ~= 1.01) — adequate, but the CMB block carries the
  // known +1.7-sigma lA formula offset (cmb.ts header), so the
  // exclusions below are CONDITIONAL on the documented
  // systematics budget, not calibrated frequentist limits.
  // (b) DRIFT PINS — refined centres and raw grid-node centres on
  // this exact grid, so profiler drift cannot silently falsify the
  // quoted numbers. Pins are not evidence; (a) is.
  const grid = JOINT_GRID;
  const nus = [-0.04, -0.02, 0, 0.02, 0.04];
  const pts = nus.map((nu) => cmb.jointProfileAtNu(nu, grid));
  for (const p of pts) assert.ok(Number.isFinite(p.chi2), `joint chi2(${p.nu}) = ${p.chi2}`);
  const argminIdx = pts.reduce((bi, p, i) => (p.chi2 < pts[bi].chi2 ? i : bi), 0);
  const argmin = pts[argminIdx];
  const min = argmin.chi2;
  assert.ok(Math.abs(argmin.nu) <= 0.02, `profile argmin at nu=${argmin.nu} (must be small-|nu|)`);
  // Refinement invariants: refined <= grid node, point inside bounds,
  // node spacing reported.
  for (const p of pts) {
    // The quoted minima are only quotable because the polish
    // converged off-boundary — assert it, don't assume it.
    assert.equal(p.refinement.converged, true, `nu=${p.nu}: polish did not converge (evals=${p.refinement.evals})`);
    assert.equal(p.refinement.onBoundary, false, `nu=${p.nu}: minimum pinned on a grid bound`);
    assert.ok(p.chi2 <= p.gridChi2 + 1e-12, `refined ${p.chi2} > grid ${p.gridChi2} at nu=${p.nu}`);
    assert.ok(p.omega_m0 >= grid.omMin && p.omega_m0 <= grid.omMax, `refined Om ${p.omega_m0} outside grid`);
    assert.ok(p.h >= grid.hMin && p.h <= grid.hMax, `refined h ${p.h} outside grid`);
    assert.ok(p.omega_b_h2 >= grid.wbMin && p.omega_b_h2 <= grid.wbMax, `refined wb ${p.omega_b_h2} outside grid`);
    assert.ok(Math.abs(p.nodeSpacing.om - (grid.omMax - grid.omMin) / grid.omSteps) < 1e-15);
    assert.ok(Math.abs(p.chi2 - (p.chi2Bao + p.chi2Cmb)) < 1e-9, `block sum != total at nu=${p.nu}`);
  }
  // Drift pins, re-measured 2026-11-09 with the refined profiler:
  // refined min 12.142 at nu=-0.02, refined chi2(0) = 14.965; raw
  // grid nodes on this grid are 15.218 / 33.388 (unchanged values —
  // the grid phase is untouched, only the polish is new).
  assert.ok(Math.abs(min - 12.142) < 0.25, `refined profile min ${min} vs quoted 12.142`);
  assert.ok(Math.abs(pts[2].chi2 - 14.965) < 0.25, `refined chi2(0) ${pts[2].chi2} vs quoted 14.965`);
  assert.ok(Math.abs(argmin.gridChi2 - 15.218) < 0.5, `grid-node min ${argmin.gridChi2} vs quoted 15.218`);
  assert.ok(Math.abs(pts[2].gridChi2 - 33.388) < 0.5, `grid-node chi2(0) ${pts[2].gridChi2} vs quoted 33.388`);
  // No central-value preference is claimed: chi2(0) sits within 5 of
  // the minimum (measured 2.82), inside the systematics budget. The
  // tilt is CMB-block-driven (measured at the refined points: CMB
  // 3.61 -> 1.43 from nu=0 to the argmin, BAO 11.35 -> 10.71).
  assert.ok(pts[2].chi2 - min < 5, `chi2(0)-min = ${pts[2].chi2 - min} must stay inside the systematics budget (< 5)`);
  assert.ok(argmin.chi2Cmb < pts[2].chi2Cmb, "the small tilt toward the argmin is CMB-block-driven");
  // Exclusions at percent-level nu, on refined values.
  assert.ok(pts[0].chi2 - min > 10, `nu=-0.04 must be excluded (dChi2 vs min = ${pts[0].chi2 - min}, measured ~21.9)`);
  assert.ok(pts[4].chi2 - min > 10, `nu=+0.04 must be excluded (dChi2 vs min = ${pts[4].chi2 - min}, measured ~85.1)`);
  // Grid-alignment systematic of the REFINED values: same profile on
  // a half-step-shifted grid must agree slice-by-slice. The bound
  // asserted IS the bound quoted (measured ~1e-8 on 2026-11-09:
  // deltas 1.5e-9..1.1e-8; asserted < 1e-6, two decades of margin,
  // seven below the >10 exclusion threshold). (Raw grid nodes
  // still move ~10 — see gridChi2 — which is why no claim uses
  // node values.)
  const offsetGrid = shiftedJointGrid();
  const off = nus.map((nu) => cmb.jointProfileAtNu(nu, offsetGrid));
  const offArgmin = off[off.reduce((bi, p, i) => (p.chi2 < off[bi].chi2 ? i : bi), 0)];
  assert.ok(Math.abs(offArgmin.nu) <= 0.02, `offset-grid argmin at nu=${offArgmin.nu}`);
  let worstAlign = 0;
  for (let i = 0; i < nus.length; i += 1) {
    worstAlign = Math.max(worstAlign, Math.abs(pts[i].chi2 - off[i].chi2));
    assert.ok(
      Math.abs(pts[i].chi2 - off[i].chi2) < 1e-6,
      `refined slice nu=${nus[i]}: nominal ${pts[i].chi2} vs offset ${off[i].chi2} (alignment systematic must stay << 10)`,
    );
  }
  t.diagnostic(`refined min chi2=${min.toFixed(3)} (dof=12, chi2/dof=${(min / 12).toFixed(2)}); worst alignment delta=${worstAlign.toExponential(2)}; dChi2(-0.04)=${(pts[0].chi2 - min).toFixed(2)} dChi2(+0.04)=${(pts[4].chi2 - min).toFixed(2)}`);
  assert.ok(off[0].chi2 - offArgmin.chi2 > 10, `offset grid: nu=-0.04 dChi2 = ${off[0].chi2 - offArgmin.chi2}`);
  assert.ok(off[4].chi2 - offArgmin.chi2 > 10, `offset grid: nu=+0.04 dChi2 = ${off[4].chi2 - offArgmin.chi2}`);
  assert.ok(pts[0].chi2 > pts[1].chi2 && pts[4].chi2 > pts[3].chi2 && pts[3].chi2 > pts[2].chi2, "profile must rise outward from the small-|nu| region");
});

test("refined joint minimum survives an independent minimizer and a fine local grid", () => {
  // Oracle independence: the SHIFT_PINS/profile pins elsewhere are
  // outputs of the code under test. Here the refined minimum is
  // checked by (a) a coordinate-descent minimizer (different
  // algorithm from Nelder-Mead) over jointBaoCmbChi2, and (b) a
  // brute-force fine local grid around the refined point — neither
  // may beat the refined chi2 materially.
  for (const nu of [-0.02, -0.04]) {
    const p = cmb.jointProfileAtNu(nu, JOINT_GRID);
    assert.ok(p.refinement.evals <= 400, `polish evals ${p.refinement.evals} exceeds the hard cap`);
    assert.equal(p.refinement.onBoundary, false, `interior minimum at nu=${nu} wrongly reported onBoundary`);
    assert.equal(p.refinement.converged, true, `interior polish at nu=${nu} must converge`);
    // (a) pattern search (axis + face-diagonal moves — the valley
    // is tilted, axis-only descent stalls) from the grid centre:
    let x = [0.305, 0.68, 0.0224];
    let fx = cmb.jointBaoCmbChi2(nu, x[0], x[1], x[2]).chi2;
    const steps = [0.01, 0.01, 0.0002];
    const dirs = [];
    for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) for (const c of [-1, 0, 1]) {
      if (a || b || c) dirs.push([a, b, c]);
    }
    for (let round = 0; round < 300; round++) {
      let improved = false;
      for (const d of dirs) {
        const y = x.map((v, i2) => v + d[i2] * steps[i2]);
        const fy = cmb.jointBaoCmbChi2(nu, y[0], y[1], y[2]).chi2;
        if (fy < fx) { x = y; fx = fy; improved = true; }
      }
      if (!improved) {
        steps.forEach((v, i2) => { steps[i2] = v / 2; });
        if (steps[0] < 1e-6) break;
      }
    }
    assert.ok(Math.abs(fx - p.chi2) < 0.05, `nu=${nu}: coordinate descent ${fx} vs refined ${p.chi2}`);
    // (b) fine local grid (±1 node spacing, 9^3 nodes):
    let localBest = Infinity;
    for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) for (let k = -4; k <= 4; k++) {
      const r = cmb.jointBaoCmbChi2(nu,
        p.omega_m0 + (i * p.nodeSpacing.om) / 4,
        p.h + (j * p.nodeSpacing.h) / 4,
        p.omega_b_h2 + (k * p.nodeSpacing.wb) / 4);
      localBest = Math.min(localBest, r.chi2);
    }
    assert.ok(localBest >= p.chi2 - 0.05, `nu=${nu}: fine local grid beats refined minimum (${localBest} < ${p.chi2})`);
  }
  // Scalar decomposition identity + ragged-L rejection (new public
  // surface coverage):
  const s0 = cmb.jointBaoCmbChi2(0.01, 0.31, 0.67, 0.0224);
  assert.ok(Math.abs(s0.chi2 - (s0.chi2Bao + s0.chi2Cmb)) < 1e-12, "joint total must equal BAO+CMB blocks");
  assert.throws(() => numerics.quadraticForm([[1, 0], [0]], [1, 2]), RangeError);
  assert.throws(() => numerics.quadraticForm([[1, 0, 0], [0, 1, 0]], [1, 2]), RangeError);
  // Deadline: an essentially-expired monotonic deadline aborts named
  // without depending on how fast the host runs the grid.
  assert.throws(() => cmb.jointProfileAtNu(0, JOINT_GRID, { deadlineMs: 1e-6 }), /deadline of 0.000001 ms exceeded/);
  // Grid shape guards name their error (no TypeError from property
  // access on null/string grids).
  for (const badGrid of [null, "grid", []]) {
    assert.throws(
      () => cmb.jointProfileAtNu(0, badGrid),
      (err) => err instanceof RangeError && /grid must be an object/.test(err.message),
    );
  }
  // Boundary optimum: truncating Om below the interior optimum
  // (~0.305) pins the refined minimum on omMax; it must be REPORTED
  // onBoundary (spacing-scaled tolerance), with evals within cap.
  const boundP = cmb.jointProfileAtNu(0, { ...JOINT_GRID, omMin: 0.24, omMax: 0.28 });
  assert.equal(boundP.refinement.onBoundary, true, `boundary-pinned minimum not reported (Om=${boundP.omega_m0})`);
  assert.ok(Math.abs(boundP.omega_m0 - 0.28) <= 1e-4 * boundP.nodeSpacing.om + 1e-12, `Om=${boundP.omega_m0} vs omMax 0.28`);
  assert.ok(boundP.refinement.evals <= 400, `boundary polish evals ${boundP.refinement.evals}`);
});

test("density-convention choice is a bounded, measured systematic on the joint profile", () => {
  // The headline convention (cmb.ts): R/lA from rescaled effective
  // densities, omega_b residual from the UNRESCALED present-day
  // density — one correlated Gaussian mixing the two, because the
  // compressed prior is not re-derived for the modified background.
  // The alternative (rescaled omega_b residual) is computable by
  // hand; quantify what the choice costs on identical grid nodes
  // (grid-vs-grid isolates the convention from refinement).
  // Measured 2026-11-09, signed (alt - headline): identical at
  // nu=0; +5.593 at -0.02; -1.173 at +0.02; -11.392 at -0.04;
  // -9.746 at +0.04. CONSEQUENCE, stated: the refined exclusions
  // (dChi2 21.9 at -0.04, 85.1 at +0.04) exceed this systematic,
  // but at -0.04 the margin after subtracting the full shift is
  // only ~10.5 — the -0.04 exclusion is convention-marginal, NOT
  // systematic-robust at the same level as +0.04. Any nu statement
  // from this module carries this systematic; it is one reason
  // chi2(0)-min ~= 2.8 is not a preference.
  const p = cmb.PLANCK_2018_DISTANCE_PRIOR;
  const cov = p.correlation.map((row, i) => row.map((rho, j) => rho * p.sigma[i] * p.sigma[j]));
  const L = numerics.choleskyDecompose(cov);
  const grid = JOINT_GRID;
  const altGridMin = (nu) => {
    let bestAlt = Infinity;
    for (let i = 0; i <= grid.omSteps; i += 1) {
      const om = grid.omMin + ((grid.omMax - grid.omMin) * i) / grid.omSteps;
      for (let j = 0; j <= grid.hSteps; j += 1) {
        const h = grid.hMin + ((grid.hMax - grid.hMin) * j) / grid.hSteps;
        for (let k = 0; k <= grid.wbSteps; k += 1) {
          const wb = grid.wbMin + ((grid.wbMax - grid.wbMin) * k) / grid.wbSteps;
          const pred = early.distancePriorPredictions(nu, om, h, wb);
          const chi2CmbAlt = numerics.quadraticForm(
            L,
            [pred.R - p.R, pred.lA - p.lA, wb / (1 - nu) - p.omega_b_h2],
          );
          const total = chi2CmbAlt + bao.baoChi2AtBeta(nu, om, pred.beta);
          if (total < bestAlt) bestAlt = total;
        }
      }
    }
    return bestAlt;
  };
  // Signed-shift pins with a deliberately systematics-sized band
  // (+-0.6, ~5% of the largest shift): these are raw grid-node
  // differences, so the band is sized to grid/refinement noise,
  // not to quadrature tolerance — an orthogonal numerics tweak
  // inside its own tolerance must not fail this convention test.
  // The science content is the SIGN and order of magnitude plus
  // the documented budget ceiling (< 12 everywhere in
  // |nu| <= 0.04); tighter drift control lives in the refined
  // profile pins, whose alignment stability is asserted < 1e-6.
  const SHIFT_PINS = { "-0.04": -11.392, "-0.02": 5.593, "0.02": -1.173, "0.04": -9.746 };
  for (const nu of [-0.04, -0.02, 0, 0.02, 0.04]) {
    const headline = cmb.jointProfileAtNu(nu, grid).gridChi2;
    const alt = altGridMin(nu);
    const shift = alt - headline;
    if (nu === 0) {
      assert.ok(Math.abs(shift) < 1e-9, `nu=0: conventions must coincide (${alt} vs ${headline})`);
    } else {
      const pin = SHIFT_PINS[String(nu)];
      assert.ok(Math.abs(shift - pin) < 0.6, `nu=${nu}: convention shift ${shift} vs pinned ${pin} (+-0.6)`);
      assert.equal(Math.sign(shift), Math.sign(pin), `nu=${nu}: convention shift sign flipped (${shift} vs ${pin})`);
      assert.ok(Math.abs(shift) < 12, `nu=${nu}: convention shift ${shift} exceeds the documented budget ceiling (< 12)`);
    }
  }
  // The quoted fixed-point rescaling shifts (cmb.ts header) are
  // pinned, not just narrated: at the Planck point, nu=+0.04 vs 0.
  const pN = early.distancePriorPredictions(0.04, 0.3153, 0.6736, 0.02236);
  const p0 = early.distancePriorPredictions(0, 0.3153, 0.6736, 0.02236);
  const rShift = (pN.R / p0.R - 1) * 100;
  const lAShift = (pN.lA / p0.lA - 1) * 100;
  assert.ok(rShift > -1.70 && rShift < -1.58, `R rescaling shift ${rShift}% vs quoted ~-1.64%`);
  assert.ok(lAShift > -0.33 && lAShift < -0.23, `lA rescaling shift ${lAShift}% vs quoted ~-0.28%`);
});

test("joint entry points enforce one shared domain and fail closed on shape errors", () => {
  // baoChi2AtBeta shares the early-universe nu floor at its own
  // boundary (a direct caller must not evaluate the joint block
  // outside the joint domain).
  assert.throws(() => bao.baoChi2AtBeta(-0.6, 0.315, 30), /-0\.5 <= nu < 1/);
  assert.throws(() => bao.baoChi2AtBeta(1, 0.315, 30), /-0\.5 <= nu < 1/);
  assert.ok(Number.isFinite(bao.baoChi2AtBeta(-0.5, 0.315, 30)));
  // quadraticForm rejects a residual that does not match the factor
  // dimension at its own boundary (no partial quadratic forms).
  const L3 = numerics.choleskyDecompose([[4, 1, 1], [1, 3, 0], [1, 0, 2]]);
  assert.throws(() => numerics.quadraticForm(L3, [1, 2]), /residual length 2 must match factor dimension 3/);
  assert.ok(Number.isFinite(numerics.quadraticForm(L3, [1, 2, 3])));
  // dragSoundHorizonMpc near the omega_m floor: the rescaled cb
  // density underflows toward 0 and rd must never come back as a
  // silent Infinity/NaN — finite positive or a named RangeError.
  const wnu = early.OMEGA_NU_H2_MINIMAL;
  for (const wm of [wnu * (1 + 1e-9), wnu * (1 + 1e-6), wnu * 1.01]) {
    try {
      const rd = early.dragSoundHorizonMpc(wm, 0.0224, -0.4);
      assert.ok(Number.isFinite(rd) && rd > 0, `rd=${rd} at omega_m_h2=${wm}`);
    } catch (err) {
      assert.ok(err instanceof RangeError, `expected RangeError at omega_m_h2=${wm}, got ${err}`);
    }
  }
});

test("baoChi2AtBeta at the profiled beta reproduces baoChi2Profiled", () => {
  // Pins the beta convention shared by the profiled and fixed-beta paths.
  for (const [nu, om] of [[0, 0.315], [0.03, 0.30], [-0.02, 0.32]]) {
    const prof = bao.baoChi2Profiled(nu, om);
    const atBeta = bao.baoChi2AtBeta(nu, om, prof.beta);
    // Exchange variant at its OWN profiled beta must round-trip too.
    assert.ok(Math.abs(atBeta - prof.chi2) < 1e-9, `(${nu}, ${om}): atBeta ${atBeta} vs profiled ${prof.chi2}`);
  }
});

test("scalar entry points validate their own inputs (zStar, baoChi2AtBeta)", () => {
  // zStar previously returned NaN silently for negative densities
  // (fractional powers); every exported scalar now fails closed.
  assert.throws(() => early.zStar(-1, 0.0224), /zStar requires/);
  assert.throws(() => early.zStar(0.143, Number.NaN), /zStar requires/);
  assert.throws(() => early.referenceZDragEH98(0, 0.0224), /referenceZDragEH98 requires/);
  assert.ok(Number.isFinite(early.zStar(0.143, 0.0224)));
  assert.throws(() => bao.baoChi2AtBeta(1.5, 0.3, 30), /baoChi2AtBeta: requires/);
  assert.throws(() => bao.baoChi2AtBeta(0, 1.2, 30), /baoChi2AtBeta: requires/);
  assert.throws(() => bao.baoChi2AtBeta(0, 0.3, -1), /beta must be/);
  assert.throws(() => bao.baoChi2AtBeta(0, 0.3, 30, "x"), /variant must be/);
  const profEx = bao.baoChi2Profiled(0.02, 0.3, "exchange");
  assert.ok(
    Math.abs(bao.baoChi2AtBeta(0.02, 0.3, profEx.beta, "exchange") - profEx.chi2) < 1e-9,
    "exchange at-beta must reproduce the exchange profiled chi2",
  );
  // Infinite densities satisfy naive > comparisons: they must still
  // throw RangeError, never flow into the fits as silent NaN.
  assert.throws(() => early.dragSoundHorizonMpc(Infinity, 0.0224, 0), /finite densities/);
  assert.throws(() => early.soundHorizonStarFitMpc(0.143, Infinity, 0), /finite densities/);
  assert.throws(() => early.distancePriorPredictions(0, 0.315, Infinity, 0.02237), /finite inputs/);
  assert.throws(() => early.distancePriorPredictions(0, 0.315, 0.674, Infinity), /finite inputs/);
});

test("Planck prior covariance is positive-definite; omega_b residual is unrescaled", () => {
  // Rebuild the prior covariance from the exported constant and
  // factor it: cmb.ts factors lazily on first use, so this proves
  // PD by an independent path, not only by first-call success.
  const p = cmb.PLANCK_2018_DISTANCE_PRIOR;
  const cov = p.correlation.map((row, i) => row.map((rho, j) => rho * p.sigma[i] * p.sigma[j]));
  const L = numerics.choleskyDecompose(cov);
  assert.ok(L.every((row, i) => row[i] > 0), "prior Cholesky diagonal must be positive");
  // omega_b contract at nu != 0 with wb != the Planck central value:
  // cmbChi2 must equal the manual quadratic form whose omega_b
  // residual uses the UNRESCALED present-day density, and must differ
  // materially from the (wrong) rescaled-residual value.
  const nu = 0.04, om = 0.315, h = 0.674, wb = 0.0215;
  const pred = early.distancePriorPredictions(nu, om, h, wb);
  const chi2With = (wbResid) =>
    numerics.quadraticForm(L, [pred.R - p.R, pred.lA - p.lA, wbResid - p.omega_b_h2]);
  const got = cmb.cmbChi2(nu, om, h, wb);
  assert.ok(Math.abs(got - chi2With(wb)) < 1e-9, `cmbChi2 ${got} vs unrescaled manual ${chi2With(wb)}`);
  assert.ok(Math.abs(got - chi2With(wb / (1 - nu))) > 0.5,
    `cmbChi2 must differ from the rescaled-residual value ${chi2With(wb / (1 - nu))}`);
});

test("early-sector density convention: fits and z* use rescaled densities", () => {
  // distancePriorPredictions' zStar must be the HS96 value at the
  // EFFECTIVE densities omega/(1-nu) (same value the rs* fit uses
  // internally); at nu=0 it reduces to the plain HS96 value.
  const nu = 0.04, om = 0.315, h = 0.674, wb = 0.02237;
  const pred = early.distancePriorPredictions(nu, om, h, wb);
  const scale = 1 / (1 - nu);
  const expected = early.zStar(om * h * h * scale, wb * scale);
  assert.ok(Math.abs(pred.zStar - expected) < 1e-12, `zStar ${pred.zStar} vs rescaled HS96 ${expected}`);
  const atZero = early.distancePriorPredictions(0, om, h, wb);
  assert.ok(Math.abs(atZero.zStar - early.zStar(om * h * h, wb)) < 1e-12);
});

test("rescaling shifts at nu=+0.04 are measured and pinned (systematics budget)", () => {
  const base = early.distancePriorPredictions(0, 0.31137, 0.67441, 0.022413);
  const p = early.distancePriorPredictions(0.04, 0.31137, 0.67441, 0.022413);
  const pct = (x, y) => (x / y - 1) * 100;
  // Systematics-sized bands (+/-0.05 percentage points around the
  // measured centres), not 0.01%-level pins: the locked content is the
  // SIGN and ORDER of magnitude of each shift (the rescaling systematics
  // budget), so an integration-tolerance tweak must not break this
  // test — but a sign flip or a budget change must.
  assert.ok(Math.abs(pct(p.lA, base.lA) - -0.282) < 0.05, `lA shift ${pct(p.lA, base.lA)}%`);
  assert.ok(Math.abs(pct(p.rsStarMpc, base.rsStarMpc) - -1.356) < 0.05, `rs* shift ${pct(p.rsStarMpc, base.rsStarMpc)}%`);
  assert.ok(Math.abs(pct(p.rdMpc, base.rdMpc) - -1.546) < 0.05, `rd shift ${pct(p.rdMpc, base.rdMpc)}%`);
  assert.ok(p.lA < base.lA && p.rsStarMpc < base.rsStarMpc && p.rdMpc < base.rdMpc,
    "positive nu lowers lA, rs* and rd at fixed parameters");
});

test("rs* fit matches the published Planck value", () => {
  const p = early.distancePriorPredictions(0, 0.3153, 0.6736, 0.02237);
  assert.ok(Math.abs(p.rsStarMpc - 144.43) <= 0.26, `rs* fit ${p.rsStarMpc} vs Planck 144.43+-0.26`);
});

test("early fit entry points fail closed on non-physical densities", () => {
  assert.throws(() => early.dragSoundHorizonMpc(0.0001, 0.022, 0), /dragSoundHorizonMpc requires/);
  assert.throws(() => early.soundHorizonStarFitMpc(0.14, -0.01, 0), /soundHorizonStarFitMpc requires/);
  assert.throws(() => early.soundHorizonDimless(1090, 0, 1.5, 0.67, 0.022), /soundHorizonDimless requires/);
  assert.throws(() => early.soundHorizonDimless(1090, -0.6, 0.3, 0.67, 0.022), /soundHorizonDimless requires/);
});

test("joint grid validation: omMax<1 and node-count bound fail fast", () => {
  const grid = { omMin: 0.27, omMax: 0.34, omSteps: 2, hMin: 0.64, hMax: 0.72, hSteps: 2, wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2 };
  assert.throws(() => cmb.jointProfileAtNu(0, { ...grid, omMax: 1.01 }), /omMax must be < 1/);
  assert.throws(() => cmb.jointProfileAtNu(0, { ...grid, omSteps: 100, hSteps: 100, wbSteps: 100 }), /20000-node work bound/);
  // Zero-width axes are an explicit error, not a silent fixed
  // parameter (degenerate refinement simplex).
  assert.throws(() => cmb.jointProfileAtNu(0, { ...grid, omMax: grid.omMin }), /om bounds must be finite with min < max/);
});

test("jointProfileAtNu validates grids and nu (fail closed)", () => {
  const grid = {
    omMin: 0.30, omMax: 0.32, omSteps: 2,
    hMin: 0.67, hMax: 0.68, hSteps: 1,
    wbMin: 0.0223, wbMax: 0.0224, wbSteps: 1,
  };
  assert.throws(() => cmb.jointProfileAtNu(0, { ...grid, omSteps: 0 }), /positive integer/);
  assert.throws(() => cmb.jointProfileAtNu(1, grid), /-0.5 <= nu < 1/);
  assert.throws(() => cmb.jointProfileAtNu(0, { ...grid, hMin: 0, hMax: 0.68 }), /hMin must be > 0/);
  assert.throws(() => cmb.jointProfileAtNu(0, { ...grid, wbMin: -0.01 }), /wbMin must be > 0/);
});

test("scalar early/CMB entry points fail closed on invalid parameters", () => {
  assert.throws(() => early.distancePriorPredictions(0, 0.315, -0.67, 0.02237), /h > 0/);
  assert.throws(() => early.distancePriorPredictions(0, 0.315, 0.674, -0.001), /omega_b_h2 > 0/);
  assert.throws(() => early.distancePriorPredictions(1, 0.315, 0.674, 0.02237), /nu < 1/);
  assert.throws(() => cmb.cmbChi2(0, -0.1, 0.674, 0.02237), RangeError);
  assert.throws(() => cmb.jointBaoCmbChi2(-0.9, 0.315, 0.674, 0.02237), RangeError);
  // E^2 <= 0 fails closed (no clamp): future z with OL < nu.
  assert.throws(() => early.extendedEz(-0.5, 0.9, 0.3, 0.674), /E\^2 <= 0/);
  // Degenerate densities: wb = 0 and wm <= wnu_min must throw, not NaN.
  assert.throws(() => early.distancePriorPredictions(0, 0.315, 0.674, 0), /omega_b_h2 > 0/);
  assert.throws(() => early.distancePriorPredictions(0, 0.001, 0.674, 0.02237), /omega_m0\*h\^2/);
  assert.throws(() => cmb.cmbChi2(0, 0.315, 0.674, 0), /omega_b_h2 > 0/);
  assert.throws(() => early.soundHorizonDimless(-1, 0, 0.315, 0.674, 0.02237), /z > -1/);
  assert.throws(() => early.soundHorizonDimless(-0.5, 0.9, 0.3, 0.674, 0.02237), /a\^4 E\^2 <= 0/);
});

test("boundedNelderMead: hard cap counts seed-simplex evals; degenerate simplex refuses", () => {
  const bowl = (x) => (x[0] - 0.3) ** 2 + (x[1] - 0.7) ** 2;
  const base = {
    evaluate: bowl, value: (f) => f,
    seed: { x: [0.2, 0.2], result: bowl([0.2, 0.2]) },
    lo: [0, 0], hi: [1, 1], spacing: [0.1, 0.1],
  };
  // Cap == dimension: only the n simplex-seed evaluations fit, so
  // the iteration loop never starts: evals == n exactly (seed
  // vertices ARE counted) and converged is honestly false.
  const capped = numerics.boundedNelderMead({ ...base, maxEvals: 2 });
  assert.equal(capped.evals, 2);
  assert.equal(capped.converged, false);
  // One iteration's worst case more: still capped, still honest.
  const oneIter = numerics.boundedNelderMead({ ...base, maxEvals: 2 + 4 });
  assert.ok(oneIter.evals <= 6, `evals ${oneIter.evals} exceeds cap 6`);
  assert.equal(oneIter.converged, false);
  // Degenerate simplex: seed at the lower bound with spacing
  // wider than the whole range clamps the offset vertex back
  // onto the seed — must refuse by name, never report a
  // zero-spread "converged" result.
  assert.throws(
    () => numerics.boundedNelderMead({
      ...base,
      seed: { x: [0, 0.2], result: bowl([0, 0.2]) },
      spacing: [2, 0.1], maxEvals: 100,
    }),
    /degenerate initial simplex/,
  );
});

test("refined profile under the alternative density convention keeps its argmin and exclusions", () => {
  // The grid-node convention test above measures the systematic
  // at raw nodes; this one answers the sharper question — where
  // do the REFINED minimum and chi2(0) land under the alternative
  // (rescaled omega_b residual)? Test-side pattern search seeded
  // at the headline refined point. Measured 2026-11-11: refined
  // shifts -2.56/-0.21/+0.09/0/-1.42/-4.48 at nu=-0.04..+0.04,
  // alt argmin at nu=-0.01 (same sampled node as headline),
  // chi2(0)-min 4.44 vs headline 4.54, alt exclusions
  // dChi2(-0.04)=20.9 and dChi2(+0.04)=82.3. The flat-bottom
  // LOCATION is therefore not an artifact of the convention
  // choice at these nodes; the -0.04 depth remains the
  // convention-marginal one, as documented.
  const P = cmb.PLANCK_2018_DISTANCE_PRIOR;
  const cov = P.correlation.map((row, i) => row.map((rho, j) => rho * P.sigma[i] * P.sigma[j]));
  const L = numerics.choleskyDecompose(cov);
  const grid = JOINT_GRID;
  const lo = [grid.omMin, grid.hMin, grid.wbMin];
  const hi = [grid.omMax, grid.hMax, grid.wbMax];
  const altChi2 = (nu, om, h, wb) => {
    const pred = early.distancePriorPredictions(nu, om, h, wb);
    return numerics.quadraticForm(L, [pred.R - P.R, pred.lA - P.lA, wb / (1 - nu) - P.omega_b_h2])
      + bao.baoChi2AtBeta(nu, om, pred.beta);
  };
  const refineAlt = (nu, seed) => {
    let x = [...seed];
    let fx = altChi2(nu, x[0], x[1], x[2]);
    const step = [0.005, 0.005, 0.0003];
    for (let round = 0; round < 60; round++) {
      let improved = false;
      for (let ax = 0; ax < 3; ax++) {
        for (const sgn of [1, -1]) {
          const y = [...x];
          y[ax] = Math.min(hi[ax], Math.max(lo[ax], y[ax] + sgn * step[ax]));
          if (y[ax] === x[ax]) continue;
          const fy = altChi2(nu, y[0], y[1], y[2]);
          if (fy < fx) { x = y; fx = fy; improved = true; }
        }
      }
      if (!improved) {
        for (let i = 0; i < 3; i++) step[i] /= 2;
        if (step[0] < 1e-6) break;
      }
    }
    return fx;
  };
  const nus = [-0.04, -0.02, -0.01, 0, 0.02, 0.04];
  const alt = nus.map((nu) => {
    const head = cmb.jointProfileAtNu(nu, grid);
    return { nu, head: head.chi2, alt: refineAlt(nu, [head.omega_m0, head.h, head.omega_b_h2]) };
  });
  const altMin = Math.min(...alt.map((p) => p.alt));
  const altArgmin = alt.find((p) => p.alt === altMin).nu;
  assert.ok(altArgmin === -0.01 || altArgmin === -0.02, `alt argmin moved to ${altArgmin}`);
  const byNu = Object.fromEntries(alt.map((p) => [p.nu, p]));
  assert.ok(Math.abs(byNu[0].alt - byNu[0].head) < 1e-6, "conventions coincide at nu=0 (refined)");
  assert.ok(byNu[-0.04].alt - altMin > 15, `alt dChi2(-0.04)=${byNu[-0.04].alt - altMin}`);
  assert.ok(byNu[0.04].alt - altMin > 50, `alt dChi2(+0.04)=${byNu[0.04].alt - altMin}`);
  for (const p of alt) {
    assert.ok(Math.abs(p.alt - p.head) < 5, `nu=${p.nu}: refined convention shift ${p.alt - p.head}`);
  }
});

// Pins for THIS stack level: exact growing-mode ICs under the
// EQUAL-PRIMORDIAL-AMPLITUDE normalisation (D ~ A a^p with A = 1
// for every model — the convention a Planck A_s anchor motivates). History, so
// the numbers' provenance is never a mystery: under the former
// D(aStart) = aStart convention the same quantities read D1 ratio
// 0.81649 / anchored sigma8 0.662 / anchored dChi2 25.7, but that
// ratio carried the factor aStart^(1-p) = 0.81 at aStart=1e-3 —
// an artifact of the arbitrary start epoch, not physics. At
// equal amplitude the conserved D1 ratio is 1.00706 (aStart-
// invariant, asserted below) and the anchored dChi2 collapses
// to ~0.8: the growth-amplitude "teeth" were the convention.
// Bands: one absolute band (+-0.25) for joint totals/deltas
// (deterministic fp64), one relative band per other quantity
// kind. #2389's recombination-consistent sector re-pins again.
const EXACT_IC_PINS = {
  bandChi2Abs: 0.25,
  bandChi2Rel: 0.04,
  bandSigma8Rel: 0.02,
  d1Ratio: 1.00706, // D1(0.05, 0.30)/D1(0, 0.30/0.95) at equal A; also in the prototype golden
  anchoredSigma8: 0.81619, // default anchor at (0.05, 0.30)
  anchoredDChi2: 0.785, // anchored chi2(0.05) - chi2(0) at Om = 0.30
  jointChi2Minus: 21.5299, // joint-all anchored totals at nu = -0.01 / 0 / +0.02
  jointChi2Zero: 38.9081,
  jointChi2Plus: 50.8335,
  jointBlocksMinus: [12.1454, 3.8667, 5.5179], // BAO / CMB / growth per nu
  jointBlocksZero: [10.4740, 22.9139, 5.5202],
  jointBlocksPlus: [12.5339, 32.6609, 5.6387],
  jointDeltaPlus: 11.9254, // chi2(+0.02) - chi2(0)
  jointDeltaMinus: 17.3782, // chi2(0) - chi2(-0.01)
  jointProfiledDeltaPlus: 11.8023, // same difference, profiled growth mode
  sweepEdgeLowFactor: 1.383, // dChi2(0.05) at anchor factor 0.98
  sweepEdgeHighFactor: 0.162, // dChi2(0.05) at anchor factor 1.02
  // Profiled-mode pins (same single table; bands are the per-quantity
  // tolerances stated here, not literals at the assertion sites):
  profiledUnit: [0.566, 0.587, 0.585, 0.570, 0.552, 0.464],
  profiledUnitTol: 0.002,
  profiledSigma8: 0.839,
  profiledSigma8Tol: 0.006,
  profiledChi2: 5.59,
  profiledChi2Tol: 0.1,
  anchoredChi2Zero: 5.64, // anchored chi2(0, Om=0.30); uses pinBandRel()
};
// The #2387-level name for this same single table (renamed at this
// stack level when the exact-IC pins landed).
const pinBandRel = (centre) => EXACT_IC_PINS.bandChi2Rel * Math.abs(centre);

test("f*sigma8 predictions and sigma8 profiling match prototype values", () => {
  // Reference values from the committed cross-implementation prototype
  // (tests/prototypes/proto-fsigma8.py; own RK4 growth integrator).
  // Full catalogue pin: all six (z, value, sigma, sample) tuples against
  // Alam et al. (2021) Table 2 BAO+RSD consensus f*sigma8 column — a slip
  // in any row (not just the endpoints) must fail here.
  assert.deepEqual(
    fsigma8.FSIGMA8_POINTS.map((p) => [p.z, p.value, p.sigma, p.sample]),
    [
      [0.15, 0.53, 0.16, "SDSS MGS"],
      [0.38, 0.497, 0.045, "BOSS DR12"],
      [0.51, 0.459, 0.038, "BOSS DR12"],
      [0.70, 0.473, 0.041, "eBOSS DR16 LRG"],
      [0.85, 0.315, 0.095, "eBOSS DR16 ELG"],
      [1.48, 0.462, 0.045, "eBOSS DR16 QSO"],
    ],
  );

  const unit = fsigma8.fsigma8UnitPredictions(0, 0.315);
  for (let i = 0; i < 6; i += 1) {
    assert.ok(
      Math.abs(unit[i] - EXACT_IC_PINS.profiledUnit[i]) < EXACT_IC_PINS.profiledUnitTol,
      `unit[${i}] = ${unit[i]}, expected ~${EXACT_IC_PINS.profiledUnit[i]}`,
    );
  }

  const prof = fsigma8.fsigma8Chi2Profiled(0, 0.30);
  assert.ok(Math.abs(prof.sigma8 - EXACT_IC_PINS.profiledSigma8) < EXACT_IC_PINS.profiledSigma8Tol, `sigma8_hat = ${prof.sigma8}`);
  assert.ok(Math.abs(prof.chi2 - EXACT_IC_PINS.profiledChi2) < EXACT_IC_PINS.profiledChi2Tol, `chi2 = ${prof.chi2}`);

  // Shape degeneracy: with sigma8 free, f*sigma8 shape barely sees nu.
  // Measured chi2 = 5.6016/5.5909/5.5676 at nu = -0.05/0/+0.1 (max |dChi2|
  // 0.034, matching the fsigma8.ts comment); assert < 0.1 on both sides.
  // The prototype's looser < 0.25 bound reflects its coarser RK4 grid:
  // proto-vs-TS chi2 spread is ~0.02-0.03 (5.57 vs 5.59 profiled), so the
  // TS test can afford 0.1 near nu=0. At wider |nu| the shape degeneracy
  // itself degrades slowly; prototype golden measures 5.56 (+0.15) and 5.61
  // (-0.10), so the widened range uses the prototype's 0.25 bound.
  const profPlus = fsigma8.fsigma8Chi2Profiled(0.1, 0.30);
  const profMinus = fsigma8.fsigma8Chi2Profiled(-0.05, 0.30);
  assert.ok(
    Math.abs(profPlus.chi2 - prof.chi2) < 0.1,
    `profiled chi2 must be ~flat in nu (${prof.chi2} -> ${profPlus.chi2})`,
  );
  assert.ok(
    Math.abs(profMinus.chi2 - prof.chi2) < 0.1,
    `profiled chi2 must be ~flat in nu (${prof.chi2} -> ${profMinus.chi2})`,
  );
  for (const nuWide of [0.15, -0.1]) {
    const wide = fsigma8.fsigma8Chi2Profiled(nuWide, 0.30);
    assert.ok(
      Math.abs(wide.chi2 - prof.chi2) < 0.25,
      `profiled chi2 at nu=${nuWide} = ${wide.chi2} vs ${prof.chi2} at nu=0`,
    );
  }
  // Shape flatness across the quoted Om range, not only at Om=0.30:
  // max |dChi2(nu) - dChi2(0)| over Om in [0.27, 0.34], nu in {-0.05, +0.1}
  // must stay under the same 0.1 bound.
  let maxDev = 0;
  for (const om of [0.27, 0.29, 0.31, 0.34]) {
    const base = fsigma8.fsigma8Chi2Profiled(0, om).chi2;
    for (const nu of [-0.05, 0.1]) {
      maxDev = Math.max(maxDev, Math.abs(fsigma8.fsigma8Chi2Profiled(nu, om).chi2 - base));
    }
  }
  assert.ok(maxDev < 0.1, `max flatness deviation over Om grid = ${maxDev}`);
});

test("growth under the twin map at equal primordial amplitude: D1 ratio is aStart-invariant", () => {
  // The physics statement at this level: the twin shares E(z)
  // exactly and Om(a) differs by (1-nu), yet under EQUAL
  // PRIMORDIAL AMPLITUDE (D ~ A a^p, A = 1 both sides — the
  // convention motivated by a Planck A_s anchor) the D1 ratio is 1.00706, NOT the
  // 0.81649 of the former D(aStart) = aStart convention (that
  // factor was aStart^(1-p) = 0.81 at aStart=1e-3: an artifact of
  // the arbitrary start epoch). Growth amplitude barely
  // discriminates the conserved variant from its twin; the
  // residual discrimination is the f(a) SHAPE (profiled mode).
  const model = growth.solveGrowth({ nu: 0.05, omega_m0: 0.30, omega_lambda0: 0.70 });
  const twinOm = 0.30 / 0.95;
  const twin = growth.solveGrowth({ nu: 0, omega_m0: twinOm, omega_lambda0: 1 - twinOm });
  const ratio = model.D1 / twin.D1;
  assert.ok(Math.abs(ratio / EXACT_IC_PINS.d1Ratio - 1) < 0.002, `D1 ratio = ${ratio} (equal-amplitude value ${EXACT_IC_PINS.d1Ratio})`);
  // aStart invariance — the property the old convention lacked.
  // Reference ratio at the SAME steps=4000 as the 3e-4 runs, so
  // the comparison isolates the IC/aStart change from any
  // step-count change.
  const modelRef = growth.solveGrowth({ nu: 0.05, omega_m0: 0.30, omega_lambda0: 0.70, steps: 4000 });
  const twinRef = growth.solveGrowth({ nu: 0, omega_m0: twinOm, omega_lambda0: 1 - twinOm, steps: 4000 });
  const ratioRef = modelRef.D1 / twinRef.D1;
  const m2 = growth.solveGrowth({ nu: 0.05, omega_m0: 0.30, omega_lambda0: 0.70, aStart: 3e-4, steps: 4000 });
  const t2 = growth.solveGrowth({ nu: 0, omega_m0: twinOm, omega_lambda0: 1 - twinOm, aStart: 3e-4, steps: 4000 });
  assert.ok(Math.abs(m2.D1 / t2.D1 / ratioRef - 1) < 1e-5, `aStart drift: ${m2.D1 / t2.D1} vs same-steps reference ${ratioRef}`);
  // Step convergence at production steps (2000 vs 8000).
  const modelFine = growth.solveGrowth({ nu: 0.05, omega_m0: 0.30, omega_lambda0: 0.70, steps: 8000 });
  const twinFine = growth.solveGrowth({ nu: 0, omega_m0: twinOm, omega_lambda0: 1 - twinOm, steps: 8000 });
  assert.ok(
    Math.abs(modelFine.D1 / twinFine.D1 / ratio - 1) < 1e-9,
    `2000-vs-8000-step ratio drift: ${modelFine.D1 / twinFine.D1} vs ${ratio}`,
  );
  assert.ok(ratio > 0.99 && ratio < 1.02, "equal-amplitude ratio must sit near 1 (no material amplitude suppression)");
});

test("default anchor uses the twin density at nu != 0", () => {
  const nu = 0.05;
  const om = 0.3;
  const anchored = fsigma8.fsigma8Chi2Anchored(nu, om);
  const model = growth.solveGrowth({ nu, omega_m0: om, omega_lambda0: 1 - om });
  const twinOm = om / (1 - nu);
  const twin = growth.solveGrowth({ nu: 0, omega_m0: twinOm, omega_lambda0: 1 - twinOm });
  const expected = fsigma8.planckSigma8AnchorFor(twinOm) * (model.D1 / twin.D1);
  assert.ok(Math.abs(anchored.sigma8 - expected) < 1e-9,
    `anchored sigma8 ${anchored.sigma8} vs twin-anchor expectation ${expected}`);
  // One absolute numeric pin (not only definitional identity):
  // equal-amplitude anchored sigma8(0.05, 0.30) = 0.81619 (was
  // 0.662 under the D(aStart)=aStart convention).
  assert.ok(
    Math.abs(anchored.sigma8 - EXACT_IC_PINS.anchoredSigma8) < EXACT_IC_PINS.bandSigma8Rel * EXACT_IC_PINS.anchoredSigma8,
    `default-anchor sigma8(0.05, 0.30) = ${anchored.sigma8} vs pin ${EXACT_IC_PINS.anchoredSigma8}`,
  );
});

test("python opt-out cannot soften the oracle contract under CI", () => {
  assert.equal(pythonOptOutAllowed({ IC_ALLOW_NO_PYTHON: "1" }), true);
  assert.equal(pythonOptOutAllowed({ IC_ALLOW_NO_PYTHON: "1", CI: "true" }), false);
  // Defined-but-falsy CI values still count as CI (some runners export
  // CI="" or CI="false"); only a fully absent CI allows the opt-out.
  assert.equal(pythonOptOutAllowed({ IC_ALLOW_NO_PYTHON: "1", CI: "" }), false);
  assert.equal(pythonOptOutAllowed({ IC_ALLOW_NO_PYTHON: "1", CI: "false" }), false);
  assert.equal(pythonOptOutAllowed({ CI: "true" }), false);
  assert.equal(pythonOptOutAllowed({}), false);
  assert.equal(pythonOptOutAllowed({ IC_ALLOW_NO_PYTHON: "1", IC_PYTHON: "/definitely/not/python3" }), false,
    "explicitly nominated interpreter must fail loudly, never skip");
});

test("joint BAO+CMB+anchored-growth profile pins the combined constraint", () => {
  // Decomposition first (measured at this head, anchored mode,
  // equal primordial amplitude; every number below is PINNED in
  // EXACT_IC_PINS.jointBlocks* and asserted, not only narrated):
  //   nu=-0.01: total 21.5299 = BAO 12.1454 + CMB 3.8667 + growth 5.5179
  //   nu= 0.00: total 38.9081 = BAO 10.4740 + CMB 22.9139 + growth 5.5202
  //   nu=+0.02: total 50.8335 = BAO 12.5339 + CMB 32.6609 + growth 5.6387
  // The growth block is nearly nu-flat now — at equal amplitude
  // it no longer supplies the joint tilt.
  // The step from -0.01 to 0 is CMB-driven (+19.0 = 22.9139-3.8667 from the pins above), partly
  // offset by BAO (-1.7); the growth block moves ~1. So the joint
  // ordering at THIS level is background/CMB-driven, not RSD-driven —
  // the growth block's discriminating role is the anchored-amplitude
  // effect at larger |nu| (previous test), not this ordering.
  // Pins: structural ordering/monotonicity, plus centres and deltas
  // from EXACT_IC_PINS under the one shared absolute band (exact
  // growing-mode ICs are IN at this level). Recombination
  // consistency in #2389 moves the centres again and re-pins there.
  const grid = {
    omMin: 0.27, omMax: 0.34, omSteps: 14,
    hMin: 0.64, hMax: 0.72, hSteps: 8,
    wbMin: 0.0214, wbMax: 0.0234, wbSteps: 4,
  };
  const atMinus = fsigma8.jointAllProfileAtNu(-0.01, grid, "anchored");
  const atZero = fsigma8.jointAllProfileAtNu(0, grid, "anchored");
  const atPlus = fsigma8.jointAllProfileAtNu(0.02, grid, "anchored");
  // Centres: EXACT_IC_PINS, absolute band for totals, relative
  // band for per-block centres (decomposition asserted in-suite).
  assert.ok(Math.abs(atMinus.chi2 - EXACT_IC_PINS.jointChi2Minus) < EXACT_IC_PINS.bandChi2Abs, `joint-all chi2(-0.01) = ${atMinus.chi2}`);
  assert.ok(Math.abs(atZero.chi2 - EXACT_IC_PINS.jointChi2Zero) < EXACT_IC_PINS.bandChi2Abs, `joint-all chi2(0) = ${atZero.chi2}`);
  assert.ok(Math.abs(atPlus.chi2 - EXACT_IC_PINS.jointChi2Plus) < EXACT_IC_PINS.bandChi2Abs, `joint-all chi2(+0.02) = ${atPlus.chi2}`);
  for (const [pt, blocks, label] of [
    [atMinus, EXACT_IC_PINS.jointBlocksMinus, "-0.01"],
    [atZero, EXACT_IC_PINS.jointBlocksZero, "0"],
    [atPlus, EXACT_IC_PINS.jointBlocksPlus, "+0.02"],
  ]) {
    assert.ok(Math.abs(pt.chi2Bao - blocks[0]) < pinBandRel(blocks[0]), `nu=${label} BAO block ${pt.chi2Bao} vs ${blocks[0]}`);
    assert.ok(Math.abs(pt.chi2Cmb - blocks[1]) < pinBandRel(blocks[1]), `nu=${label} CMB block ${pt.chi2Cmb} vs ${blocks[1]}`);
    assert.ok(Math.abs(pt.chi2Growth - blocks[2]) < pinBandRel(blocks[2]), `nu=${label} growth block ${pt.chi2Growth} vs ${blocks[2]}`);
  }
  // Per-block structure (decomposition above): CMB term rises steeply
  // with nu; growth term stays a minority contribution at these nu.
  assert.ok(atZero.chi2Cmb - atMinus.chi2Cmb > 10, `CMB step -0.01->0 = ${atZero.chi2Cmb - atMinus.chi2Cmb}`);
  assert.ok(atPlus.chi2Cmb > atZero.chi2Cmb, "CMB term must keep rising to +0.02");
  for (const pt of [atMinus, atZero, atPlus]) {
    assert.ok(pt.chi2Growth < 12, `growth term at nu=${pt.nu} = ${pt.chi2Growth} (minority contribution)`);
    assert.ok(Math.abs(pt.chi2 - (pt.chi2Bao + pt.chi2Cmb + pt.chi2Growth)) < 1e-9, "block sum must equal total");
    // Profiler recomputation oracle: the returned argmin node's blocks
    // must reproduce EXACTLY from the scalar entry points at that node
    // (each block is independently oracle-pinned elsewhere: BAO by
    // proto-bao, CMB at the Planck point, growth by proto-fsigma8).
    // This pins the profiler's node selection and decomposition, so
    // the joint totals above are not hand-pasted numbers only.
    const bc = cmb.jointBaoCmbChi2(pt.nu, pt.omega_m0, pt.h, pt.omega_b_h2);
    const gr = fsigma8.fsigma8Chi2Anchored(pt.nu, pt.omega_m0);
    assert.ok(Math.abs(bc.chi2Bao - pt.chi2Bao) < 1e-9, `BAO block recompute at nu=${pt.nu}`);
    assert.ok(Math.abs(bc.chi2Cmb - pt.chi2Cmb) < 1e-9, `CMB block recompute at nu=${pt.nu}`);
    assert.ok(Math.abs(gr.chi2 - pt.chi2Growth) < 1e-9, `growth block recompute at nu=${pt.nu}`);
    assert.ok(Math.abs(gr.sigma8 - pt.sigma8) < 1e-12, `sigma8 recompute at nu=${pt.nu}`);
  }
  // Delta pins: the IC systematic is largely common-mode across nu
  // (same D1 rescaling), so differences are stabler than centres;
  // same shared absolute band via EXACT_IC_PINS.
  assert.ok(Math.abs((atPlus.chi2 - atZero.chi2) - EXACT_IC_PINS.jointDeltaPlus) < EXACT_IC_PINS.bandChi2Abs, `dChi2(+0.02 vs 0) = ${atPlus.chi2 - atZero.chi2}`);
  assert.ok(Math.abs((atZero.chi2 - atMinus.chi2) - EXACT_IC_PINS.jointDeltaMinus) < EXACT_IC_PINS.bandChi2Abs, `dChi2(0 vs -0.01) = ${atZero.chi2 - atMinus.chi2}`);
  // Internal consistency (no mixed-head pins): pinned deltas ARE
  // the differences of the pinned totals, to 1e-3.
  assert.ok(Math.abs(EXACT_IC_PINS.jointDeltaPlus - (EXACT_IC_PINS.jointChi2Plus - EXACT_IC_PINS.jointChi2Zero)) < 1e-3,
    "jointDeltaPlus must equal jointChi2Plus - jointChi2Zero");
  assert.ok(Math.abs(EXACT_IC_PINS.jointDeltaMinus - (EXACT_IC_PINS.jointChi2Zero - EXACT_IC_PINS.jointChi2Minus)) < 1e-3,
    "jointDeltaMinus must equal jointChi2Zero - jointChi2Minus");
  assert.ok(atMinus.chi2 < atZero.chi2 && atZero.chi2 < atPlus.chi2, "anchored joint ordering -0.01 < 0 < +0.02");
  // Cross-nu comparisons are like-for-like: no Om node was skipped at any
  // of the compared nu values (see jointAllProfileAtNu docs).
  for (const pt of [atMinus, atZero, atPlus]) {
    assert.equal(pt.skippedNodes, 0);
    assert.equal(pt.evaluatedOmMin, grid.omMin, "evaluated Om range must be the full grid");
    assert.equal(pt.evaluatedOmMax, grid.omMax, "evaluated Om range must be the full grid");
  }
  assert.ok(atPlus.chi2 - atZero.chi2 > 10, "internal ordering only: anchored joint chi2(+0.02) exceeds chi2(0) by >10 at this level (no bound-direction claim)");
  // Anchor contribution made explicit: same profile with sigma8 free.
  // At equal amplitude the anchor adds ~0.13 at nu=+0.02 (was ~4.2
  // under the old convention): BAO+CMB geometry carries the tilt.
  const profMinus = fsigma8.jointAllProfileAtNu(-0.01, grid, "profiled");
  const profZero = fsigma8.jointAllProfileAtNu(0, grid, "profiled");
  const profPlus = fsigma8.jointAllProfileAtNu(0.02, grid, "profiled");
  assert.ok(profMinus.chi2 < profZero.chi2 && profZero.chi2 < profPlus.chi2, "profiled ordering matches anchored");
  assert.ok(Math.abs((profPlus.chi2 - profZero.chi2) - EXACT_IC_PINS.jointProfiledDeltaPlus) < EXACT_IC_PINS.bandChi2Abs, `profiled dChi2(+0.02 vs 0) = ${profPlus.chi2 - profZero.chi2}`);
  assert.ok(
    atPlus.chi2 - profPlus.chi2 > 0 && atPlus.chi2 - profPlus.chi2 < 1,
    `anchor contribution at nu=+0.02 = ${atPlus.chi2 - profPlus.chi2} (sub-unity at equal amplitude)`,
  );
  // At nu=0 the twin is the model itself: sigma8 is the Om-dependent
  // anchor. Tolerance is physical (1e-9), not bit-level: the ratio
  // divides two separate solveGrowth integrations, so this asserts the
  // twin identity, not solver determinism.
  assert.ok(
    Math.abs(atZero.sigma8 / fsigma8.planckSigma8AnchorFor(atZero.omega_m0) - 1) < 1e-9,
    `anchored sigma8 at nu=0 must equal the anchor (got ${atZero.sigma8})`,
  );
  assert.ok(Object.isFrozen(fsigma8.FSIGMA8_POINTS) && Object.isFrozen(fsigma8.FSIGMA8_POINTS[0]));
});

test("profiled jointAll propagates node domain errors (no silent skip)", () => {
  const grid = { omMin: 0.27, omMax: 0.34, omSteps: 2, hMin: 0.64, hMax: 0.72, hSteps: 2, wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2 };
  assert.throws(() => fsigma8.jointAllProfileAtNu(0.6, grid, "profiled"), (e) => e instanceof growth.GrowthDomainError);
  // Physical-floor path: the (omMin, hMin) corner is below the CMB
  // scalar floor (omega_m h^2 at h=0.1, Om=0.01) and is now
  // rejected by validateGrid BY NAME before the scan — still a
  // plain RangeError, crucially NOT a GrowthOutOfDomainError
  // (which anchored mode could skip).
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0, { omMin: 0.01, omMax: 0.05, omSteps: 2, hMin: 0.1, hMax: 0.2, hSteps: 1, wbMin: 0.022, wbMax: 0.023, wbSteps: 1 }, "profiled"),
    (e) => e instanceof RangeError && !(e instanceof growth.GrowthOutOfDomainError) && /grid corner omMin\*hMin\^2/.test(e.message),
  );
  assert.throws(() => fsigma8.jointAllProfileAtNu(0, null), /grid must be a non-null object/);
  // Anchored mode with allowSkips: a BASE GrowthDomainError
  // (non-finite anchored result from an overflowing explicit
  // anchor) still propagates — only GrowthOutOfDomainError may
  // become a skip.
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0, grid, "anchored", { allowSkips: true, sigma8Anchor: 1e308 }),
    (e) => e instanceof growth.GrowthDomainError && !(e instanceof growth.GrowthOutOfDomainError),
  );
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0, grid, "profiled", { sigma8Anchor: 0.81 }),
    /sigma8Anchor is only valid in anchored mode/,
  );
  // The low corner now fails by name at VALIDATION (same CMB floor
  // message family), before any node is evaluated.
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0, { omMin: 0.01, omMax: 0.05, omSteps: 2, hMin: 0.1, hMax: 0.2, hSteps: 1, wbMin: 0.022, wbMax: 0.023, wbSteps: 1 }, "anchored", { allowSkips: true }),
    /grid corner omMin\*hMin\^2/,
  );
});

test("growth D1 is aStart-invariant under equal primordial amplitude", () => {
  // The discharged history: under D(aStart) = aStart with exact
  // ICs, D1 scaled exactly as aStart^(1-p) (~3.7% between 1e-3 and
  // 3e-4 at nu=0.05) — pure convention. Under the equal-amplitude
  // normalisation (D(aStart) = aStart^p, A = 1) D1 must NOT move
  // with aStart beyond integration/asymptotic error. Step size
  // held fixed (steps scale with ln(1/aStart)) so RK4 error
  // cannot masquerade as sensitivity.
  const stepsFor = (aStart) => Math.round(4000 * Math.log(1 / aStart) / Math.log(1e3));
  const a = growth.solveGrowth({ nu: 0.05, omega_m0: 0.3, omega_lambda0: 0.7, aStart: 1e-3, steps: stepsFor(1e-3) });
  const b = growth.solveGrowth({ nu: 0.05, omega_m0: 0.3, omega_lambda0: 0.7, aStart: 3e-4, steps: stepsFor(3e-4) });
  const sens = a.D1 / b.D1;
  assert.ok(Math.abs(sens - 1) < 1e-3, `D1 aStart sensitivity ${sens} (must be ~1 at equal amplitude)`);
});

test("jointAllProfileAtNu rejects bogus growthMode and null opts", () => {
  const grid = { omMin: 0.27, omMax: 0.34, omSteps: 2, hMin: 0.64, hMax: 0.72, hSteps: 2, wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2 };
  assert.throws(() => fsigma8.jointAllProfileAtNu(0, grid, "bogus"), /growthMode must be/);
  assert.throws(() => fsigma8.jointAllProfileAtNu(0, grid, "profiled", null), /opts must be an object/);
  // Arrays are typeof "object" but carry no named fields: rejected
  // explicitly at both boundaries, not via undefined-field fallout.
  assert.throws(() => fsigma8.jointAllProfileAtNu(0, [0.27, 0.34]), /grid must be a non-null object/);
  assert.throws(() => fsigma8.jointAllProfileAtNu(0, grid, "profiled", []), /opts must be an object/);
});

test("fsigma8 entry points fail closed on invalid parameters and grids", () => {
  assert.throws(() => fsigma8.fsigma8Chi2Profiled(1, 0.3), /\|nu\| <= 0.5/);
  assert.throws(() => fsigma8.fsigma8Chi2Profiled(0, 1), /0.01 <= omega_m0 <= 0.99/);
  assert.throws(() => fsigma8.fsigma8Chi2Anchored(0, 0.3, Number.NaN), /finite sigma8Anchor/);
  assert.throws(() => fsigma8.fsigma8Chi2Anchored(0, 0.3, 0), /sigma8Anchor > 0/);
  assert.throws(() => fsigma8.fsigma8Chi2Anchored(0, 0.3, -0.8), /sigma8Anchor > 0/);
  assert.throws(() => fsigma8.fsigma8Chi2Profiled(0.6, 0.3), /\|nu\| <= 0.5/);
  assert.throws(() => fsigma8.fsigma8Chi2Profiled(0, 0.005), /0.01 <= omega_m0 <= 0.99/);
  // Twin density Om/(1-nu) >= 1 is unphysical for the anchored comparison.
  assert.throws(() => fsigma8.fsigma8Chi2Anchored(0.5, 0.6), /twin density/);
  // planckSigma8AnchorFor domain failures are GrowthDomainError (skippable
  // class), not plain RangeError.
  assert.throws(
    () => fsigma8.planckSigma8AnchorFor(1.5),
    (err) => err instanceof growth.GrowthDomainError,
  );
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0, {
      omMin: 0.001, omMax: 0.34, omSteps: 2,
      hMin: 0.64, hMax: 0.72, hSteps: 2,
      wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2,
    }),
    /om bounds must lie within \[0.01, 0.99\]/,
  );
  // jointAllProfileAtNu validates nu up front...
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(2, {
      omMin: 0.27, omMax: 0.34, omSteps: 2,
      hMin: 0.64, hMax: 0.72, hSteps: 2,
      wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2,
    }),
    /\|nu\| <= 0.5/,
  );
  // ...and skips (counts) Om nodes whose twin leaves (0,1) in anchored mode
  // only under the explicit allowSkips opt-in: nu=0.5, Om in {0.3,0.4,0.5,0.6}
  // -> twins {0.6,0.8,1.0,1.2}, so exactly 2 nodes are skipped. (Default
  // fail-closed behavior is asserted in its own test below.)
  const partial = fsigma8.jointAllProfileAtNu(0.5, {
    omMin: 0.3, omMax: 0.6, omSteps: 3,
    hMin: 0.64, hMax: 0.72, hSteps: 2,
    wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2,
  }, "anchored", { allowSkips: true });
  assert.equal(partial.skippedNodes, 2);
  assert.ok(Number.isFinite(partial.chi2));
  // The evaluated range is exactly the unskipped prefix
  // {0.3, 0.4} — the cross-nu like-for-like guarantee consumers
  // (and profileDelta) rely on.
  assert.ok(Math.abs(partial.evaluatedOmMin - 0.3) < 1e-12, `evaluatedOmMin=${partial.evaluatedOmMin}`);
  assert.ok(Math.abs(partial.evaluatedOmMax - 0.4) < 1e-12, `evaluatedOmMax=${partial.evaluatedOmMax}`);
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0, {
      omMin: 0.27, omMax: 0.34, omSteps: 0,
      hMin: 0.64, hMax: 0.72, hSteps: 8,
      wbMin: 0.0214, wbMax: 0.0234, wbSteps: 4,
    }),
    /omSteps must be a positive integer/,
  );
});

test("CMB-anchored growth at equal amplitude: no amplitude teeth remain", () => {
  // Default anchor is Om-dependent (constant S8): at nu=0, Om=0.30 the
  // twin is the model itself, so sigma8 = 0.8111*sqrt(0.3153/0.30) = 0.8315
  // (definitional check on the exported constants, 1e-3 tolerance).
  // Constant-S8 anchor vs Planck sigma8 at the reference density:
  // exact by construction at the pivot (residual 0 there); the
  // "~1%" figure quoted in fsigma8.ts is an estimate of the
  // divergence AWAY from the pivot vs a Planck chain, unmeasured
  // here. At Om=0.30 the anchor is 0.83153 (+2.52% vs 0.8111) —
  // that is the constant-S8 direction, not a bias measurement.
  assert.ok(Math.abs(fsigma8.planckSigma8AnchorFor(0.3153) - 0.8111) < 1e-9,
    `anchor at pivot = ${fsigma8.planckSigma8AnchorFor(0.3153)} (Planck sigma8 0.8111)`);
  assert.ok(Math.abs(fsigma8.planckSigma8AnchorFor(0.30) - 0.83153) < 1e-4,
    `anchor(0.30) = ${fsigma8.planckSigma8AnchorFor(0.30)}`);
  const atZero = fsigma8.fsigma8Chi2Anchored(0, 0.30);
  const atMoved = fsigma8.fsigma8Chi2Anchored(0.05, 0.30);
  assert.ok(Math.abs(atZero.chi2 - EXACT_IC_PINS.anchoredChi2Zero) < pinBandRel(EXACT_IC_PINS.anchoredChi2Zero), `anchored chi2(0) = ${atZero.chi2}`);
  assert.ok(Math.abs(atZero.sigma8 - 0.8315) < 1e-3, `anchored sigma8(0) = ${atZero.sigma8}`);
  // THE retracted headline, pinned at its corrected value: at
  // equal primordial amplitude the anchored dChi2(0.05) is 0.785,
  // NOT 25.7 — the former number was the aStart^(1-p) convention
  // factor, and any claim built on it does not survive. The
  // residual 0.8 is the f(a)-shape difference, well inside any
  // systematics budget: NO amplitude exclusion is claimed.
  const dChi2 = atMoved.chi2 - atZero.chi2;
  assert.ok(
    Math.abs(dChi2 - EXACT_IC_PINS.anchoredDChi2) < 0.15,
    `anchored dChi2(nu=0.05) = ${dChi2}, expected ${EXACT_IC_PINS.anchoredDChi2} +- 0.15 (equal amplitude)`,
  );
  assert.ok(dChi2 < 4, "no sigma8-amplitude exclusion survives at equal amplitude");
  assert.ok(
    Math.abs(atMoved.sigma8 - EXACT_IC_PINS.anchoredSigma8) < 0.002,
    `anchored sigma8(nu=0.05) = ${atMoved.sigma8}, expected ${EXACT_IC_PINS.anchoredSigma8} +- 0.002`,
  );
  // Explicit fixed anchor still honored (back-compat): 0.8111 * D1 ratio
  // (ratio is 1 at nu=0; 1e-9 physical tolerance, as above).
  const fixed = fsigma8.fsigma8Chi2Anchored(0, 0.30, 0.8111);
  assert.ok(Math.abs(fixed.sigma8 / 0.8111 - 1) < 1e-9, `fixed-anchor sigma8 = ${fixed.sigma8}`);
  // The explicit anchor denotes the TWIN's sigma8: at nu != 0 the result
  // scales by D1_model/D1_twin (1.00706 at (0.05, 0.30), proto-pinned).
  const moved = fsigma8.fsigma8Chi2Anchored(0.05, 0.30, 0.9);
  assert.ok(
    Math.abs(moved.sigma8 - 0.9 * EXACT_IC_PINS.d1Ratio) < 0.002,
    `explicit-anchor sigma8(nu=0.05) = ${moved.sigma8}, expected 0.9*${EXACT_IC_PINS.d1Ratio}`,
  );
});

test("anchored dChi2 anchor-value sensitivity is measured and pinned", () => {
  // The anchored mode applies the Planck sigma8 as a DELTA prior
  // (fsigma8.ts header), so its dChi2 is an unquantified
  // substitution, not a likelihood ratio; this test quantifies its
  // anchor sensitivity. Sweep the twin anchor over +/-1 Planck
  // sigma (PLANCK_SIGMA8_SIGMA = 0.0060, ~0.74%) and +/-2% (~2.7
  // sigma). Measured at Om=0.30 under EQUAL PRIMORDIAL AMPLITUDE:
  // dChi2(0.05 vs 0) = 0.785 central, 1.383/0.162 at -/+2% — the
  // whole sweep now lives inside +-1.4, i.e. the anchored
  // statistic carries no exclusion at any anchor in the sweep.
  // Assert the shape: monotone in the anchor factor, centre and
  // edges pinned, span pinned, and EVERY point < 4.
  const om = 0.30;
  const dAt = (factor) => {
    const a0 = fsigma8.planckSigma8AnchorFor(om) * factor;
    const a5 = fsigma8.planckSigma8AnchorFor(om / 0.95) * factor;
    return fsigma8.fsigma8Chi2Anchored(0.05, om, a5).chi2 - fsigma8.fsigma8Chi2Anchored(0, om, a0).chi2;
  };
  const oneSigma = fsigma8.PLANCK_SIGMA8_SIGMA / fsigma8.PLANCK_SIGMA8_ANCHOR;
  const factors = [0.98, 1 - oneSigma, 1, 1 + oneSigma, 1.02];
  const ds = factors.map(dAt);
  for (let i = 1; i < ds.length; i += 1) {
    assert.ok(ds[i] < ds[i - 1], `dChi2 must decrease as the anchor rises (factor ${factors[i]}: ${ds[i]} vs ${ds[i - 1]})`);
  }
  assert.ok(
    Math.abs(ds[2] - EXACT_IC_PINS.anchoredDChi2) < 0.15,
    `central-anchor dChi2 = ${ds[2]} vs pin ${EXACT_IC_PINS.anchoredDChi2}`,
  );
  assert.ok(ds.every((d) => d > 0 && d < 4), `sweep must stay in (0, 4): ${ds.join(", ")}`);
  // Edges and span pinned to the measured centres (shared band).
  assert.ok(Math.abs(ds[0] - EXACT_IC_PINS.sweepEdgeLowFactor) < pinBandRel(EXACT_IC_PINS.sweepEdgeLowFactor), `ds[0]=${ds[0]} vs ${EXACT_IC_PINS.sweepEdgeLowFactor}`);
  assert.ok(Math.abs(ds[4] - EXACT_IC_PINS.sweepEdgeHighFactor) < pinBandRel(EXACT_IC_PINS.sweepEdgeHighFactor), `ds[4]=${ds[4]} vs ${EXACT_IC_PINS.sweepEdgeHighFactor}`);
  assert.ok(Math.abs((ds[0] - ds[4]) - 1.221) < pinBandRel(1.221), `sweep span ${ds[0] - ds[4]} vs measured 1.221`);
  assert.ok(ds[0] - ds[4] > 0.5, `anchor sweep must move dChi2 materially (got ${ds[0] - ds[4]}); a flat sweep would mean the anchor is not actually applied`);
});

test("cross-implementation fsigma8 prototype reproduces its golden output", (t) => {
  // The golden file is only evidence if something executes the prototype.
  // Interpreter resolution order: IC_PYTHON (must be absolute; sole
  // candidate when set), else /usr/bin/python3, else PATH python3;
  // the version is asserted >= 3.10. Args-array form only (no shell).
  // Comparison is numeric per printed field (not byte diff): interpreter
  // repr/rounding variation must not flake a physics oracle.
  // python3 absence: HARD FAILURE (the golden is cited evidence); a
  // developer may opt out explicitly with IC_ALLOW_NO_PYTHON=1 (refused under CI) — never
  // on ambient CI truthiness (CI='false' must not soften the contract).
  const { readFileSync } = require("node:fs");
  // ONE resolver for every oracle in this file (resolvePython +
  // assertPythonFloor, contract-tested above) — no per-test
  // re-implementation to drift from the IC_PYTHON/CI rules.
  let python;
  try {
    python = resolvePython(process.env);
    assertPythonFloor(python);
  } catch (err) {
    if (err && err.code === "ENOENT" && pythonOptOutAllowed(process.env)) {
      t.skip("INDEPENDENT EVIDENCE NOT RUN: python3 >= 3.10 unavailable; prototype golden not executed (explicit IC_ALLOW_NO_PYTHON=1)");
      return;
    }
    throw err;
  }
  // Anchor-constants single-sourcing: the prototype's Planck anchor
  // formula must use the same constants the TS exports (parsed, not
  // grepped loosely).
  const protoSrc = readFileSync(join(root, "tests/prototypes/proto-fsigma8.py"), "utf8");
  const anchorMatch = /return ([0-9.]+) \* math\.sqrt\(([0-9.]+) \//.exec(protoSrc);
  assert.ok(anchorMatch, "proto planck_anchor_for formula not found");
  assert.equal(Number(anchorMatch[1]), fsigma8.PLANCK_SIGMA8_ANCHOR);
  assert.equal(Number(anchorMatch[2]), fsigma8.PLANCK_OMEGA_M_REF);
  const stdout = execFileSync(python, [join(root, "tests/prototypes/proto-fsigma8.py")], {
    encoding: "utf8",
    timeout: 120000,
    killSignal: "SIGKILL",
  });
  const expected = readFileSync(join(root, "tests/prototypes/proto-fsigma8.expected.txt"), "utf8");
  // Labelled-line compare (GAL): each line's non-numeric skeleton must
  // match exactly (prose/reordering drift fails), numbers compare with
  // tolerance. Positional token alignment across lines is not used.
  const quantumOf = (raw) => {
    const m = /^-?\d+(?:\.(\d+))?(?:e(-?\d+))?$/.exec(raw);
    if (!m) return 0;
    if (m[1] === undefined && m[2] === undefined) {
      // A bare integer outside parentheses would carry a quantum of
      // ~0.5 — a "0" could drift to 0.4 undetected. Golden values
      // print with decimals by construction; treat a bare integer as
      // a format error in the golden, not a value with a tolerance.
      // (Deliberate: a future integer-valued field must print with
      // decimals or become a parenthesised label, never pass here.)
      assert.fail(`bare integer value token "${raw}" outside parentheses in golden/output (print with decimals or move into a label)`);
    }
    // Half the place value of the last printed digit (the largest
    // error correct rounding can produce), times a 1.02 guard for
    // repr asymmetry between interpreters.
    const decimals = (m[1] ?? "").length;
    const exponent = m[2] ? Number(m[2]) : 0;
    return 0.5 * 10 ** (exponent - decimals) * 1.02;
  };
  // Numbers inside parentheses are LABEL parameters (e.g. the
  // "(0, 0.315)" case tags and prose thresholds): they belong to the
  // skeleton and must match EXACTLY, never as values with a print
  // quantum (an integer tag like "0" would otherwise carry a ~0.5
  // quantum and could drift by 0.4 undetected).
  // Word-boundary guarded: digits glued to identifiers (sigma8, chi2,
  // D1) are label text, not values.
  const NUM = /(?<![A-Za-z0-9_.])-?\d+(?:\.\d+)?(?:e[+-]?\d+)?(?![A-Za-z0-9_])/g;
  // Split each line into parenthesised label segments (kept verbatim
  // in the skeleton, excluded from values) and outside segments
  // (numbers become values). Segment-wise processing — placeholder
  // masking would leak its own marker digits into the value stream.
  const labelled = (text) =>
    text.trimEnd().split("\n").map((line) => {
      const segments = line.split(/(\([^)]*\))/g);
      let skeleton = "";
      const values = [];
      segments.forEach((seg, si) => {
        if (si % 2 === 1) {
          skeleton += seg;
        } else {
          skeleton += seg.replace(NUM, "#");
          for (const m of seg.matchAll(NUM)) values.push({ v: Number(m[0]), q: quantumOf(m[0]) });
        }
      });
      return { skeleton, values };
    });
  const got = labelled(stdout);
  const want = labelled(expected);
  assert.equal(got.length, want.length, "prototype line count changed");
  got.forEach((g, li) => {
    assert.equal(g.skeleton, want[li].skeleton, `line ${li} label changed`);
    assert.equal(g.values.length, want[li].values.length, `line ${li} value count changed`);
    g.values.forEach((gv, vi) => {
      const w = want[li].values[vi];
      // Per-field: print quantum (last-digit flip) or 1e-6 relative,
      // whichever is larger — a systematic drift beyond one printed
      // digit in D1/sigma8/chi2 fails, float noise does not.
      assert.ok(
        Math.abs(gv.v - w.v) <= Math.max(w.q, 1e-6 * Math.max(1, Math.abs(w.v))),
        `line ${li} value ${vi}: got ${gv.v}, golden ${w.v}`,
      );
    });
  });
});

// Anchored joint scans fail closed on truncated grids by default (GAL):
// at nu=0.5 the twin density Om/(1-nu) leaves (0,1) for Om > 0.5.
test("jointAllProfileAtNu anchored throws on skipped nodes unless allowSkips", () => {
  const grid = {
    omMin: 0.30, omMax: 0.60, omSteps: 3,
    hMin: 0.67, hMax: 0.67, hSteps: 1,
    wbMin: 0.0224, wbMax: 0.0224, wbSteps: 1,
  };
  // The whole-grid twin-domain precheck fires before any node is
  // evaluated (fail fast, effective domain named).
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0.5, grid, "anchored"),
    /anchored grid twin densities .* leave \[0\.01, 0\.99\]/,
  );
  const exploratory = fsigma8.jointAllProfileAtNu(0.5, grid, "anchored", { allowSkips: true });
  assert.ok(exploratory.skippedNodes > 0, `skippedNodes=${exploratory.skippedNodes}`);
  // A truthy non-boolean must not enable skip mode ("false" included).
  assert.throws(
    () => fsigma8.jointAllProfileAtNu(0.5, grid, "anchored", { allowSkips: "false" }),
    /allowSkips must be a boolean/,
  );
});
test("exchange golden file is parsed and diffed against TS pins", { timeout: 300000 }, () => {
  const golden = readFileSync(join(__dirname, "prototypes", "proto-exchange-bao.expected.txt"), "utf8");
  const best = /Exchange global best: chi2=(-?[0-9.]+) nu=(-?[0-9.]+) Om=(-?[0-9.]+) beta=(-?[0-9.]+)/.exec(golden);
  assert.ok(best, "golden best line must parse");
  assert.ok(best.slice(1).every((v) => Number.isFinite(Number(v))), `golden best values must be finite: ${best.slice(1)}`);
  // Identical grid to the prototype's global scan (nu -0.1..0.1 step
  // 0.005; Om 0.15..0.50 step 0.001) so the tolerance is not
  // grid-resolution dependent.
  const scan = bao.baoScanBest({ nuMin: -0.1, nuMax: 0.1, nuSteps: 40, omMin: 0.15, omMax: 0.5, omSteps: 350, variant: "exchange", allowExcludedCells: true, allowTiedArgmin: true });
  // The quoted global best must come from the FULL grid: on this
  // validated exchange grid no cell is excludable (exchangeE2 domain
  // holds), so any exclusion would silently truncate the comparison.
  assert.equal(scan.excludedCells, 0, "golden scan must not be truncated");
  assert.ok(Math.abs(scan.chi2 - Number(best[1])) < 0.05, `TS ${scan.chi2} vs golden ${best[1]}`);
  assert.ok(Math.abs(scan.nu - Number(best[2])) < 0.01, `TS nu ${scan.nu} vs golden ${best[2]}`);
  assert.ok(Math.abs(scan.omega_m0 - Number(best[3])) < 0.002, `TS Om ${scan.omega_m0} vs golden ${best[3]}`);
  assert.ok(Math.abs(scan.beta - Number(best[4])) < 0.05, `TS beta ${scan.beta} vs golden ${best[4]}`);
});

test("independent exchange-BAO prototype reproduces its golden output (offline, fixtures)", { timeout: 300000 }, (t) => {
  // Executed like proto-bao.py (same resolver/opt-out contract):
  // the golden is not decoration — every line, including the
  // per-nu exchange table and the conserved control block, is
  // compared skeleton-exact and value-wise.
  let stdout;
  const py = resolvePython();
  try {
    assertPythonFloor(py);
    stdout = execFileSync(py, [join(root, "tests/prototypes/proto-exchange-bao.py")], {
      encoding: "utf8",
      timeout: 240000,
      killSignal: "SIGKILL",
    });
  } catch (err) {
    if (err && err.code === "ENOENT" && pythonOptOutAllowed(process.env)) {
      t.skip("INDEPENDENT EVIDENCE NOT RUN: python3 unavailable; exchange prototype golden not executed (explicit IC_ALLOW_NO_PYTHON=1)");
      return;
    }
    throw err;
  }
  const expected = readFileSync(join(root, "tests/prototypes/proto-exchange-bao.expected.txt"), "utf8");
  const labelled = (text) =>
    text.replace(/\r\n/g, "\n").trim().split("\n").map((line) => ({
      skeleton: line.replace(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g, "#"),
      values: [...line.matchAll(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g)].map((m) => Number(m[0])),
    }));
  const got = labelled(stdout);
  const want = labelled(expected);
  assert.equal(got.length, want.length, "exchange prototype line count changed");
  got.forEach((g, li) => {
    assert.equal(g.skeleton, want[li].skeleton, `line ${li} label changed`);
    assert.equal(g.values.length, want[li].values.length, `line ${li} value count changed`);
    g.values.forEach((v, vi) => {
      assert.ok(Number.isFinite(v), `line ${li} value ${vi} not finite`);
      assert.ok(Math.abs(v - want[li].values[vi]) <= 1e-3 + 1e-9 * Math.abs(want[li].values[vi]),
        `line ${li} value ${vi}: got ${v}, golden ${want[li].values[vi]}`);
    });
  });
});

test("exchange fail-closed behaviours claimed in the brief are exercised", () => {
  // (a) ExchangeBackgroundError is the typed E^2<=0 failure. When
  // do exchange exclusions actually fire? On PHYSICAL grids
  // (|nu| O(0.1), flat, z >= 0) exchange E^2 > 0 always, so
  // excludedCells stays 0 there (asserted just below). The
  // reachable corners are: extreme |nu| overflow (nu=-300,
  // asserted at the end of this test), non-flat direct callers
  // (OL < 0 below), and future (z < 0) evaluation. Both comments
  // in this file about exclusions refer to this list.
  assert.throws(
    () => theory.exchangeEz(0.5, 0.9, 0.3, -2),
    (err) => err instanceof theory.ExchangeBackgroundError,
  );
  const scan = bao.baoScanBest({ nuMin: -0.2, nuMax: 0.2, nuSteps: 4, omMin: 0.2, omMax: 0.4, omSteps: 4, variant: "exchange", allowTiedArgmin: true });
  assert.equal(scan.excludedCells, 0);
  assert.ok(Number.isFinite(scan.chi2));
  // (b) anchored exchange requires an explicit sigma8Anchor.
  assert.throws(() => fsigma8.fsigma8Chi2Anchored(0.01, 0.3, undefined, "exchange"), /sigma8Anchor/);
  assert.throws(
    () => fsigma8.exchangeBaoGrowthProfileAtNu(0, { omMin: 0.25, omMax: 0.35, omSteps: 2 }, "anchored"),
    /explicit finite sigma8Anchor/,
  );
  // (c) solveGrowth rejects unknown variants and late aStart.
  assert.throws(() => growth.solveGrowth({ nu: 0, omega_m0: 0.3, omega_lambda0: 0.7, variant: "x" }), /variant must be/);
  assert.throws(() => growth.solveGrowth({ nu: 0, omega_m0: 0.3, omega_lambda0: 0.7, aStart: 0.1 }), /aStart must be in \[1e-8, 1e-2\]/);
  // (d2) sampling wrapper maps a wildly negative-nu exchange point
  // to Infinity (ExchangeBackgroundError caught), never throws/NaN.
  assert.equal(bao.baoChi2ProfiledOrInfinity(-300, 0.3, "exchange").chi2, Infinity);
  assert.throws(() => bao.baoScanBest({ nuMin: -0.1, nuMax: 0.1, nuSteps: 2, omMin: 0.2, omMax: 0.4, omSteps: 2, variant: "x" }), /opts\.variant must be/);
  // Invalid variant = caller error (plain RangeError), NEVER a
  // GrowthDomainError an exchange scan could count as a skip.
  assert.throws(
    () => fsigma8.fsigma8Chi2Anchored(0, 0.3, 0.81, "x"),
    (e) => e instanceof RangeError && !(e instanceof growth.GrowthDomainError) && /variant must be/.test(e.message),
  );
  assert.throws(
    () => fsigma8.fsigma8UnitPredictions(0, 0.3, "x"),
    (e) => e instanceof RangeError && !(e instanceof growth.GrowthDomainError) && /variant must be/.test(e.message),
  );
  assert.throws(
    () => fsigma8.exchangeBaoGrowthProfileAtNu(0, { omMin: 0.25, omMax: 0.35, omSteps: 2 }, "profiled", { sigma8Anchor: 0.81 }),
    /sigma8Anchor is only valid in anchored mode/,
  );
  // (d) exported growing exponent matches the analytic roots.
  assert.ok(Math.abs(growth.matterEraGrowingExponent("conserved", 0) - 1) < 1e-12);
  assert.ok(growth.matterEraGrowingExponent("exchange", 0.05) < 1);
});

test("variant positional contract, exchange sampling wrapper, illustrative tag, flatness default", () => {
  // A boolean third argument (the pre-#2388 allowTwinRegion slot)
  // FAILS CLOSED at every variant-taking entry point — silently
  // reinterpreting it would hide caller bugs. The modern form is
  // (variant, allowTwinRegion).
  assert.throws(() => bao.baoChi2Profiled(0.5, 0.6, true), /variant must be "conserved" or "exchange".*boolean third argument is not accepted/);
  assert.throws(() => bao.baoUnitPredictions(0.5, 0.6, true), /variant must be "conserved" or "exchange"/);
  const modern = bao.baoChi2Profiled(0.5, 0.6, "conserved", true);
  assert.ok(Number.isFinite(modern.chi2));
  assert.equal(bao.baoUnitPredictions(0.5, 0.6, "conserved", true).length, bao.DESI_DR2_BAO_POINTS.length);
  assert.throws(() => bao.baoChi2Profiled(0, 0.3, "bogus"), /variant must be/);
  // Sampling wrapper on the exchange path: finite in-domain; the
  // twin-region precheck is conserved-only, so a twin-region point is
  // a rejection for conserved but a legitimate exchange evaluation.
  // (For flat exchange backgrounds E^2 > 0 at all z >= 0 when nu < 1,
  // so the ExchangeBackgroundError -> Infinity mapping guards the
  // remaining non-physical corners rather than a reachable scan cell.)
  const exOk = bao.baoChi2ProfiledOrInfinity(0.02, 0.3, "exchange");
  assert.ok(Number.isFinite(exOk.chi2));
  assert.equal(bao.baoChi2ProfiledOrInfinity(0.5, 0.6, "conserved").chi2, Infinity);
  assert.ok(Number.isFinite(bao.baoChi2ProfiledOrInfinity(0.5, 0.6, "exchange").chi2));
  // Anchored exchange results carry the illustrative tag in-band.
  const grid = { omMin: 0.28, omMax: 0.32, omSteps: 2 };
  const prof = fsigma8.exchangeBaoGrowthProfileAtNu(0, grid, "profiled");
  const anch = fsigma8.exchangeBaoGrowthProfileAtNu(0, grid, "anchored", { sigma8Anchor: 0.811 });
  assert.equal(prof.illustrative, false);
  assert.equal(anch.illustrative, true);
  // Exchange flatness: omega_m0-only call defaults lambda = 1 - Om
  // (equals the explicit flat call); an explicitly non-flat pair
  // throws up front with the named message.
  const dflt = growth.solveGrowth({ nu: 0.05, variant: "exchange", omega_m0: 0.28 });
  const expl = growth.solveGrowth({ nu: 0.05, variant: "exchange", omega_m0: 0.28, omega_lambda0: 0.72 });
  assert.ok(Math.abs(dflt.D1 - expl.D1) < 1e-12, `${dflt.D1} vs ${expl.D1}`);
  assert.throws(
    () => growth.solveGrowth({ nu: 0.05, variant: "exchange", omega_m0: 0.28, omega_lambda0: 0.6 }),
    /assumes flatness/,
  );
  // Variant validation everywhere (no silent conserved fallback):
  assert.throws(() => bao.baoChi2ProfiledOrInfinity(0, 0.3, true), /variant must be/);
  assert.throws(() => bao.baoChi2ProfiledOrInfinity(0, 0.3, "bogus"), /variant must be/);
  assert.throws(() => growth.matterEraGrowingExponent("bogus", 0), /variant must be/);
  assert.throws(() => growth.matterEraGrowingExponent("conserved", 1), /nu < 1/);
  assert.throws(() => growth.solveGrowth({ nu: 0, omega_m0: 1.5, omega_lambda0: 0 }), /omega_m0 <= 1/);
  assert.throws(() => growth.solveGrowth({ nu: 0, omega_m0: 0.3, omega_lambda0: Number.NaN }), /must be finite/);
  // Reachable exchange exclusion: at nu=-300 the exchange E^2
  // overflows fp64 in-range (E^2=Infinity), so every cell is a
  // genuine ExchangeBackgroundError exclusion — counted, and the
  // profiler refuses the truncated result by default.
  assert.throws(() => theory.exchangeE2(2.33, -300, 0.3, 0.7),
    (err) => err instanceof theory.ExchangeBackgroundError);
  assert.throws(
    () => fsigma8.exchangeBaoGrowthProfileAtNu(-300, { omMin: 0.28, omMax: 0.32, omSteps: 2 }, "profiled"),
    /no finite chi2 .*3 out-of-domain cells excluded/,
  );
});

test("exchange illustrative flag propagates from the anchored result; mixed grids count excluded cells", () => {
  // Direct callers see the flag in-band (not only via the profiler):
  const direct = fsigma8.fsigma8Chi2Anchored(0.05, 0.30, 0.85, "exchange");
  assert.equal(direct.illustrative, true);
  assert.equal(fsigma8.fsigma8Chi2Anchored(0.05, 0.30).illustrative, false);
  // Mixed grid: Om nodes below the 0.01 growth-domain floor are
  // excluded, the rest evaluate. Default refuses the truncated
  // result; allowExcludedCells accepts it WITH the count.
  const omGrid = { omMin: 0.004, omMax: 0.04, omSteps: 9 };
  assert.throws(
    () => fsigma8.exchangeBaoGrowthProfileAtNu(0.05, omGrid, "profiled"),
    /cells excluded .* refusing a truncated-grid result/,
  );
  const mixed = fsigma8.exchangeBaoGrowthProfileAtNu(0.05, omGrid, "profiled", { allowExcludedCells: true });
  assert.equal(mixed.excludedCells, 2, `excludedCells=${mixed.excludedCells} (nodes 0.004, 0.008)`);
  assert.ok(Number.isFinite(mixed.chi2));
  assert.equal(mixed.illustrative, false);
  // The smooth-DE growth model is approximate in BOTH modes; only
  // the anchor-consistency flag differs.
  assert.equal(mixed.growthModelApproximate, true);
  const anch = fsigma8.exchangeBaoGrowthProfileAtNu(
    0.05, { omMin: 0.27, omMax: 0.34, omSteps: 2 }, "anchored", { sigma8Anchor: 0.85 },
  );
  assert.equal(anch.illustrative, true);
  assert.equal(anch.growthModelApproximate, true);
  assert.equal(anch.excludedCells, 0);
});

test("exchange growth sits below conserved at fixed nu > 0 (smooth-DE perturbation approx)", () => {
  const ex = growth.solveGrowth({ nu: 0.05, variant: "exchange" });
  const co = growth.solveGrowth({ nu: 0.05, variant: "conserved" });
  // Equal primordial amplitude (exchange p = 0.9404 at nu = 0.05);
  // D(1) pinned against the independent prototype's exchange
  // solver (proto-fsigma8.py golden). The exchange-conserved gap
  // is now 0.0062 (was 0.12 under the old convention): exchange
  // still sits below, but the material-suppression reading is
  // retracted with the convention.
  assert.ok(Math.abs(ex.D1 - 0.79632027) < 1e-6, `exchange D(1) = ${ex.D1}`);
  assert.ok(ex.D1 < co.D1, `exchange ${ex.D1} must be below conserved ${co.D1}`);
  assert.ok(
    co.D1 - ex.D1 > 0.003 && co.D1 - ex.D1 < 0.02,
    `exchange-conserved gap ${co.D1 - ex.D1} (sub-percent at equal amplitude)`,
  );

  const grid = { omMin: 0.22, omMax: 0.42, omSteps: 40 };
  const atZero = fsigma8.exchangeBaoGrowthProfileAtNu(0, grid, "anchored", { sigma8Anchor: fsigma8.PLANCK_SIGMA8_ANCHOR });
  // ILLUSTRATIVE anchor only (Planck yardstick, not recombination-
  // consistent): this pin locks current behavior and is EXPECTED to be
  // superseded by #2389's recombination-consistent joint treatment.
  const atMoved = fsigma8.exchangeBaoGrowthProfileAtNu(0.05, grid, "anchored", { sigma8Anchor: fsigma8.PLANCK_SIGMA8_ANCHOR });
  // At equal primordial amplitude the illustrative anchored
  // exchange dChi2 is ~1.07 (was > 30 under the old convention):
  // no exclusion statement survives here either.
  assert.ok(
    Math.abs((atMoved.chi2 - atZero.chi2) - 1.07) < 0.3,
    `anchored exchange dChi2(nu=0.05) = ${atMoved.chi2 - atZero.chi2}, expected ~1.07`,
  );
  assert.ok(atMoved.chi2 - atZero.chi2 < 4, "no anchored exchange exclusion at equal amplitude");
});

test("exchange variant reduces to conserved at nu = 0 (to integration noise)", () => {
  const exBao = bao.baoChi2Profiled(0, 0.30, "exchange");
  const coBao = bao.baoChi2Profiled(0, 0.30, "conserved");
  assert.ok(Math.abs(exBao.chi2 - coBao.chi2) < 1e-9, `${exBao.chi2} vs ${coBao.chi2}`);
  const exG = growth.solveGrowth({ nu: 0, variant: "exchange" });
  const coG = growth.solveGrowth({ nu: 0, variant: "conserved" });
  assert.ok(Math.abs(exG.D1 - coG.D1) / coG.D1 < 1e-10, `${exG.D1} vs ${coG.D1} (relative, floating-point integration noise)`);
});

test("exchange variant: BAO profile is NOT flat in nu (shape testable)", () => {
  // Cross-validated against the committed independent prototype
  // (tests/prototypes/proto-exchange-bao.py):
  // global best chi2 ~ 9.71 at nu ~ +0.02; nu = +0.10 slice ~ 17.7.
  const global = bao.baoScanBest({
    nuMin: -0.05, nuMax: 0.10, nuSteps: 30, omMin: 0.20, omMax: 0.45, omSteps: 50,
    variant: "exchange", allowTiedArgmin: true,
  });
  // Loose pin (grid-node values): global best 9.71 at nu=+0.02 vs LCDM
  // 10.27 on a matching grid. The locked statement is the smallness of
  // the improvement: one extra parameter buying |dChi2| < 1 is not
  // evidence for nu != 0 (asserted explicitly below).
  assert.ok(Math.abs(global.chi2 - 9.71) < 0.3, `exchange BAO best chi2 = ${global.chi2}`);
  assert.ok(global.nu > 0.0 && global.nu < 0.04, `exchange BAO best nu = ${global.nu}`);
  const lcdmControl = bao.baoScanBest({
    nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.20, omMax: 0.45, omSteps: 50,
  });
  assert.ok(
    lcdmControl.chi2 - global.chi2 > 0 && lcdmControl.chi2 - global.chi2 < 1.0,
    `exchange improvement over LCDM must stay < 1 chi2 (got ${lcdmControl.chi2 - global.chi2})`,
  );
  const slice10 = bao.baoScanBest({
    nuMin: 0.10, nuMax: 0.10, nuSteps: 1, omMin: 0.20, omMax: 0.45, omSteps: 50,
    variant: "exchange",
  });
  assert.ok(
    slice10.chi2 - global.chi2 > 5,
    `exchange profile must curve upward (dChi2 = ${slice10.chi2 - global.chi2})`,
  );
});

test("shipped exchangeEz satisfies the Friedmann constraint and fails closed", () => {
  // Calls the real theory.ts code (eval/eval.mjs re-derives the closed
  // form independently; this test binds the shipped function to it).
  for (const nu of [-0.05, 0.02, 0.08]) {
    for (const z of [0, 0.5, 1.5, 4]) {
      const e2 = theory.exchangeEz(z, nu, 0.315, 0.685) ** 2;
      const rhs = 0.315 * (1 + z) ** (3 * (1 - nu)) + 0.685 + nu * (e2 - 1);
      assert.ok(Math.abs(e2 - rhs) < 1e-12, `constraint residual at nu=${nu}, z=${z}: ${e2 - rhs}`);
      // Normalization and monotone sanity.
      assert.ok(e2 > 0);
    }
  }
  assert.ok(Math.abs(theory.exchangeEz(0, 0.05, 0.315, 0.685) - 1) < 1e-15, "E(0) must be 1");
  assert.throws(() => theory.exchangeEz(1, 1, 0.315, 0.685), /1 - nu > 0/);
  assert.throws(() => theory.exchangeEz(-0.99, 0.9, 0.3, 0.7), /E\^2 <= 0/);
});


test("exact ICs follow the analytic matter-era growing mode (both variants)", () => {
  // Independent analytic check (no prototype): with D ~ a^p initial
  // data, D(a)/a^p must stay ~constant deep in the matter era, where
  // p solves p^2 + (2 - m/2) p - (3/2)(1 - nu) = 0, m = 3 (conserved)
  // or 3(1-nu) (exchange). An EdS transplant (p=1 data) would show a
  // decaying-mode transient instead.
  for (const [variant, m] of [["conserved", 3], ["exchange", 3 * 0.95]]) {
    const nu = 0.05;
    const fric = 2 - m / 2;
    const p = (-fric + Math.sqrt(fric * fric + 6 * (1 - nu))) / 2;
    const sol = growth.solveGrowth({ nu, variant });
    const ratios = [2e-3, 5e-3, 1e-2].map((a) => sol.DAt(a) / a ** p);
    const spread = Math.max(...ratios) / Math.min(...ratios) - 1;
    assert.ok(spread < 0.02, `${variant}: D/a^p drift over matter era = ${spread} (p=${p})`);
  }
});
test("exchange decoupling/drag redshifts: nu=0 identity, monotonicity, convergence", () => {
  const wm = 0.315 * 0.674 ** 2;
  const wb = 0.02237;
  // At nu = 0 the fixed-point factor is 1, so identity holds to the
  // fixed-point tolerance (FIXED_POINT_TOLERANCE = 1e-10 absolute on z in
  // early.ts) — assert at 1e-9 relative rather than bit equality, so a
  // harmless reordering of the fit evaluation cannot flake this test.
  assert.ok(Math.abs(early.zStarExchange(wm, wb, 0) / early.zStar(wm, wb) - 1) < 1e-9);
  assert.ok(Math.abs(early.zDragExchange(wm, wb, 0) / early.referenceZDragEH98(wm, wb) - 1) < 1e-9);
  // Monotonicity across nu (prototype: z* 1088.1/1091.9/1096.1 and
  // z_d 1032.5/1020.7/1008.3 at nu = -0.01/0/+0.01).
  assert.ok(early.zStarExchange(wm, wb, -0.01) < early.zStarExchange(wm, wb, 0));
  assert.ok(early.zStarExchange(wm, wb, 0) < early.zStarExchange(wm, wb, 0.01));
  assert.ok(early.zDragExchange(wm, wb, -0.01) > early.zDragExchange(wm, wb, 0));
  assert.ok(early.zDragExchange(wm, wb, 0) > early.zDragExchange(wm, wb, 0.01));
  // Convergence (fail-closed throw would fire otherwise) at the ends of the
  // teaching domain |nu| = 0.1.
  for (const nu of [-0.1, 0.1]) {
    assert.ok(Number.isFinite(early.zStarExchange(wm, wb, nu)), `z* diverged at nu=${nu}`);
    assert.ok(Number.isFinite(early.zDragExchange(wm, wb, nu)), `z_d diverged at nu=${nu}`);
  }
});

test("exchange early sector fails closed outside its parameter domain", () => {
  // 1 - nu <= 0 flips the Friedmann constraint: must throw, not clamp.
  assert.throws(() => early.exchangeExtendedE2(1, 1, 0.315, 0.674), /1 - nu > 0/);
  assert.throws(() => early.exchangeExtendedE2(1, 1.5, 0.315, 0.674), /1 - nu > 0/);
  assert.throws(
    () => early.exchangeSoundHorizonDimless(1090, 1, 0.315, 0.674, 0.02237),
    /1 - nu > 0/,
  );
  // E^2 <= 0 is reachable only out of domain (here z < 0 at the |nu| edge
  // with Om near 1): must throw rather than feed NaN into distances/chi2.
  assert.throws(() => early.exchangeExtendedE2(-0.99, 0.1, 0.99, 0.674), /not finite positive/);
  // Documented teaching domain |nu| <= 0.1, as the dedicated error type (a
  // RangeError subclass, so generic RangeError handling still catches it).
  assert.throws(
    () => early.exchangeExtendedE2(1, 0.5, 0.315, 0.674),
    (err) => err instanceof early.ExchangeDomainError && err instanceof RangeError,
  );
  assert.throws(() => early.exchangeExtendedE2(1, -0.5, 0.315, 0.674), /exchange domain/);
  // The predictions entry point validates before any fixed-point work.
  assert.throws(
    () => early.exchangeDistancePriorPredictions(1, 0.315, 0.674, 0.02237),
    /1 - nu > 0/,
  );
});

test("exchange early sector reduces exactly to conserved at nu = 0", () => {
  // Ratio-anchoring makes nu = 0 reduce to the conserved pipeline exactly:
  // fixed point factor is 1, and the exchange/standard integrals coincide.
  // Tolerance 1e-11 relative: both sides integrate at 1e-12 absolute
  // Simpson tolerance, so the assertion keeps a decade of margin for
  // path-dependent quadrature differences instead of matching the
  // quadrature budget exactly.
  const cons = early.distancePriorPredictions(0, 0.315, 0.674, 0.02237);
  const exch = early.exchangeDistancePriorPredictions(0, 0.315, 0.674, 0.02237);
  for (const field of ["R", "lA", "zStar", "rsStarMpc", "rdMpc", "beta"]) {
    assert.ok(
      Math.abs(exch[field] - cons[field]) / cons[field] < 1e-11,
      `${field}: exchange ${exch[field]} vs conserved ${cons[field]}`,
    );
  }
  assert.ok(
    Math.abs(cmb.exchangeCmbChi2(0, 0.315, 0.674, 0.02237) - cmb.cmbChi2(0, 0.315, 0.674, 0.02237)) < 1e-9,
  );
  assert.ok(
    Math.abs(
      cmb.exchangeJointBaoCmbChi2(0, 0.315, 0.674, 0.02237).chi2 -
      cmb.jointBaoCmbChi2(0, 0.315, 0.674, 0.02237).chi2,
    ) < 1e-9,
  );
});

test("exchange extended background normalises and matches theory.ts without radiation", () => {
  // Friedmann normalisation: E^2(0) = 1 identically (pins the (OL - nu)
  // sign convention shared with theory.ts).
  for (const nu of [-0.05, 0, 0.05]) {
    assert.ok(
      Math.abs(early.exchangeExtendedE2(0, nu, 0.315, 0.674) - 1) < 1e-12,
      `E^2(0, nu=${nu}) != 1`,
    );
  }
  // Radiation-free limit (h huge => Or -> 0): early.ts and theory.ts must
  // describe the same exchange background, or the CMB and BAO blocks would
  // silently integrate different expansion histories.
  for (const nu of [-0.05, 0.05]) {
    for (const z of [0.5, 1, 2, 5]) {
      const extended = early.exchangeExtendedEz(z, nu, 0.315, 1e4);
      const bare = theory.exchangeEz(z, nu, 0.315, 1 - 0.315);
      assert.ok(
        Math.abs(extended - bare) / bare < 1e-8,
        `E(z=${z}, nu=${nu}): extended ${extended} vs theory.ts ${bare}`,
      );
    }
  }
  // Finite-h parity including radiation: extended E^2 must reduce to
  // theory.ts exchange E^2 plus the Or (1+z)^4 term it adds.
  for (const nu of [-0.02, 0.03]) {
    for (const z of [10, 1100]) {
      const om = 0.315;
      const h = 0.674;
      const or0 = early.omegaR0(h);
      const ext = early.exchangeExtendedE2(z, nu, om, h);
      // Independent arithmetic (theory.exchangeE2 rightly rejects the
      // radiation-inclusive ol = 1-om-or0 as non-flat in its own terms):
      const bare = (om * (1 + z) ** (3 * (1 - nu)) + (1 - om - or0) - nu + or0 * (1 + z) ** 4) / (1 - nu);
      assert.ok(
        Math.abs(ext - bare) / bare < 1e-12,
        `finite-h parity z=${z} nu=${nu}: ${ext} vs ${bare}`,
      );
    }
  }
});

test("exchange domain boundaries: |nu|=max accepted, beyond/NaN rejected typed", () => {
  const M = early.EXCHANGE_NU_MAX;
  for (const nu of [M, -M]) {
    assert.ok(Number.isFinite(early.exchangeExtendedE2(1, nu, 0.315, 0.674)), `nu=${nu} must be accepted`);
  }
  for (const nu of [M + 1e-12, -M - 1e-12, Number.NaN, Infinity]) {
    assert.throws(
      () => early.exchangeExtendedE2(1, nu, 0.315, 0.674),
      (e) => e instanceof early.ExchangeDomainError,
      `nu=${nu} must throw ExchangeDomainError`,
    );
  }
});

test("exchange joint profiler: grid validation, domain and convergence failures", () => {
  const base = {
    omMin: 0.3, omMax: 0.32, omSteps: 2,
    hMin: 0.67, hMax: 0.67, hSteps: 1,
    wbMin: 0.0223, wbMax: 0.0223, wbSteps: 1,
  };
  // validateJointGrid rejections.
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, omSteps: 0 }), /positive integer/);
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, hSteps: 1.5 }), /positive integer/);
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, wbMin: 0.023, wbMax: 0.022 }), /min <= max/);
  // Physical bounds (GAL round-9): h must be > 0, densities >= 0 —
  // rejected at grid validation, before any node evaluation.
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, hMin: 0, hMax: 0.67 }), /hMin must be > 0/);
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, hMin: -0.5, hMax: 0.67 }), /hMin must be > 0/);
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, omMin: -0.1 }), /omMin must be >= 0/);
  // omMin = 0 is admitted by exchange validation; its nodes then fail
  // closed per-node (partial-coverage), never silently.
  assert.throws(
    () => cmb.exchangeJointProfileAtNu(0, { ...base, omMin: 0, omMax: 0.31, omSteps: 2 }),
    /partial-coverage|no finite chi2/,
  );
  assert.throws(() => cmb.exchangeJointProfileAtNu(0, { ...base, wbMin: -0.01, wbMax: 0.0223 }), /wbMin must be >= 0/);
  // nu domain is asserted at the entry point, before grid validation.
  assert.throws(() => cmb.exchangeJointProfileAtNu(1, base), /exchange domain/);
  // Zero (not negative) density passes grid validation but is an
  // INPUT-domain failure per node (finite-positive check at the
  // fixed-point entry): wb=0 slices throw ExchangeDomainError, are
  // skip-counted, and the profile then FAILS CLOSED on partial
  // coverage (no opt-out). An all-invalid grid (wb=0 everywhere)
  // surfaces as "no finite chi2".
  // ExchangeNonConvergenceError is reserved for iteration failures on
  // valid inputs; exercised in its own test below via the iteration-cap
  // hook (no valid-input grid fails to converge at the default cap, by
  // the contraction argument in early.ts).
  // The thrown error carries the exact skip count. Nodes = steps+1 per
  // axis with no degenerate dedup, so this grid evaluates Om x3, h x2
  // (hMin=hMax=0.67 evaluated twice), wb in {0, 0.01115, 0.0223}. Only
  // the wb=0 slice is out of domain (finite-positive check; wb=0.01115
  // evaluates to a huge finite chi2 — probe-verified), so skips =
  // 3 Om x 2 h x 1 wb = 6.
  // Assert the STRUCTURED fields, not message wording: the count
  // follows from the grid arithmetic above (3 Om x 2 h x the one
  // wb=0 node), carried on the error object itself.
  let coverageErr = null;
  try {
    cmb.exchangeJointProfileAtNu(0, { ...base, wbMin: 0, wbMax: 0.0223, wbSteps: 2 });
  } catch (e) {
    coverageErr = e;
  }
  assert.ok(coverageErr instanceof cmb.ExchangeCoverageError, `expected ExchangeCoverageError, got ${coverageErr}`);
  assert.equal(coverageErr.invalidNodes, 6, `invalidNodes=${coverageErr.invalidNodes}`);
  assert.equal(coverageErr.outOfDomain, 6, `outOfDomain=${coverageErr.outOfDomain}`);
  assert.equal(coverageErr.nonFinite, 0, `nonFinite=${coverageErr.nonFinite}`);
  // The explicit coveragePath is what keeps the classes apart:
  // the CONSERVED profiler over an invalid-node grid must throw
  // a plain RangeError, never the exchange-typed error (the
  // mislabelling the explicit path exists to prevent).
  assert.throws(
    () => cmb.jointProfileAtNu(0, { ...base, wbMin: 0, wbMax: 0.0223, wbSteps: 2 }),
    (err) => err instanceof RangeError && !(err instanceof cmb.ExchangeCoverageError),
  );
  assert.throws(
    () => cmb.exchangeJointProfileAtNu(0, { ...base, wbMin: 0, wbMax: 0 }),
    /no finite chi2/,
  );
  assert.throws(
    () => early.zStarExchange(-0.1, 0.0223, 0),
    (err) => err instanceof early.ExchangeDomainError,
  );
  // Out-of-domain nu fails fast at the entry point with the real reason,
  // not after a grid of per-node errors.
  assert.throws(
    () => cmb.exchangeJointProfileAtNu(0.5, base),
    (err) => err instanceof early.ExchangeDomainError && /exchange domain/.test(err.message),
  );
  const fine = cmb.exchangeJointProfileAtNu(0, base);
  assert.equal(fine.skippedNodes, 0);
  assert.ok(Number.isFinite(fine.chi2));
});

test("exchange nu=0 baseline: lA pull quantifies the vertex degeneracy", () => {
  // The fit-pair baseline at Planck parameters is offset in lA by ~+1.7
  // sigma; small positive nu absorbs it, which is why the joint profile's
  // formal vertex near +0.0015 is not a measurement (see early.ts header).
  const pred = early.exchangeDistancePriorPredictions(0, 0.315, 0.674, 0.02237);
  const prior = cmb.PLANCK_2018_DISTANCE_PRIOR;
  const pullR = Math.abs(pred.R - prior.R) / prior.sigma[0];
  const pullLA = (pred.lA - prior.lA) / prior.sigma[1];
  const pullWb = Math.abs(0.02237 - prior.omega_b_h2) / prior.sigma[2];
  assert.ok(pullLA > 1.5 && pullLA < 2.0, `lA baseline pull = ${pullLA} sigma`);
  assert.ok(pullR < 0.2 && pullWb < 0.2, `R/wb pulls ${pullR}/${pullWb} must stay small`);
});

test("profile script output matches its committed drift-guard transcript (slow)", { timeout: 900000 }, () => {
  // SLOW LANE (documented budget): ~130-240 s script (multi-start
  // refinement + tsc entry-point compile; measured 132 s
  // standalone, up to ~240 s under suite/machine load — child
  // timeout 600 s, test timeout 900 s; the component gate job
  // allows 20 min and the full suite measures ~3-4 min locally,
  // so this test is ~60% of suite wall time by design). It stays
  // in the default suite ungated per founder policy (goldens are
  // not skippable evidence); if gate load ever makes it flake,
  // the fix is a bigger runner budget, not a skip. Honest scope: the golden is produced by the
  // same profiler, so this is a DRIFT GUARD on quoted numbers, not
  // independent evidence for them. The independent cross-checks are
  // proto-recomb.py (early sector) and the per-nu refined pins in
  // "joint BAO+CMB constrains exchange nu..." above, which recompute
  // via the public profiler entry points.
  // Compares the full table numerically against the committed golden
  // and pins vertex/sigma within the stated +-2.5e-4 resolution floor.
  const stdout = execFileSync(
    process.execPath,
    [join(root, "scripts/exchange-joint-profile.cjs")],
    { cwd: root, encoding: "utf8", timeout: 600000, killSignal: "SIGKILL" },
  );
  const golden = readFileSync(join(root, "scripts/exchange-joint-profile.expected.txt"), "utf8");
  // Structural compare (GAL round-10): table rows keyed by exact nu with
  // named fields, then the fit/region/bound lines — a row or column
  // reordering fails here. Tolerance per field: print quantum) as in the proto-golden test.
  const parseTable = (text) => {
    const rows = new Map();
    for (const line of text.split("\n")) {
      const m = /^\s*(-?\d\.\d{4})\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d\.\d+)\s+(\d\.\d+)\s+(\d\.\d+)\s*$/.exec(line);
      if (m) rows.set(Number(m[1]), { chi2: Number(m[2]), dChi2: Number(m[3]), om: Number(m[4]), h: Number(m[5]), wb: Number(m[6]) });
    }
    return rows;
  };
  const got = parseTable(stdout);
  const want = parseTable(golden);
  assert.deepEqual([...got.keys()], [...want.keys()], "script scan nu rows changed");
  // Print quanta per column (script formats): chi2/dChi2 6 decimals,
  // Om/h 3, wb 5. Tolerance = 1.01 x print quantum (QUANTA) so a
  // last-digit flip in the coarse columns cannot flake the test.
  const QUANTA = { chi2: 1.01e-6, dChi2: 1.01e-6, om: 1.01e-3, h: 1.01e-3, wb: 1.01e-5 }; // 1.01x print quantum per column (a last-digit flip must not flake)
  for (const [nu, w] of want) {
    const g = got.get(nu);
    for (const f of ["chi2", "dChi2", "om", "h", "wb"]) {
      // Tolerance pins the PRINTED digits: 1.01 x print quantum per
      // column (QUANTA) PLUS a 1e-9 relative term (cross-engine
      // last-ulp repr noise scales with magnitude; at chi2 ~ 210
      // the pure quantum 1.01e-6 is 5e-9 relative — tighter than
      // repr noise). Still far below any physics drift: a 1e-4
      // absolute drift on chi2 ~ 210 fails by two orders.
      assert.ok(
        Math.abs(g[f] - w[f]) <= QUANTA[f] + 1e-9 * Math.abs(w[f]),
        `nu=${nu} ${f}: ${g[f]} vs golden ${w[f]}`,
      );
    }
  }
  // Named-field tail compare ONLY (never free-text floats — prose
  // like "whitepaper s6.3" must not enter the token stream):
  // parabolic-fit vertex/sigma, every dChi2<=L region edge, the
  // outer bound, and dChi2(0). Each is extracted by an explicit
  // labelled regex and compared field-wise.
  const tailFields = (text) => {
    const fields = {};
    const fit = /vertex nu = ([0-9.e+-]+), sigma_nu = ([0-9.e+-]+)/.exec(text);
    assert.ok(fit, "parabolic fit line missing");
    fields.vertex = Number(fit[1]);
    fields.sigma = Number(fit[2]);
    fields.regions = [...text.matchAll(/dChi2<=(\d+) regions: nu in (.+?)(?: \(|$)/gm)].map((m) => ({
      level: Number(m[1]),
      edges: [...m[2].matchAll(/\[([0-9.e+-]+), ([0-9.e+-]+)\]/g)].map((b) => [Number(b[1]), Number(b[2])]),
    }));
    fields.bound = Number(/outer \|nu\| edge ([0-9.e+-]+)/.exec(text)?.[1]);
    fields.dChi2ZeroProse = Number(/\(dChi2=([0-9.]+)\)/.exec(text)?.[1]);
    return fields;
  };
  const gotTail = tailFields(stdout);
  const wantTail = tailFields(golden);
  assert.ok(Math.abs(gotTail.vertex - wantTail.vertex) <= 1e-6, `vertex ${gotTail.vertex} vs ${wantTail.vertex}`);
  assert.ok(Math.abs(gotTail.sigma - wantTail.sigma) <= 1e-6, `sigma ${gotTail.sigma} vs ${wantTail.sigma}`);
  assert.deepEqual(gotTail.regions.map((r) => r.level), wantTail.regions.map((r) => r.level));
  gotTail.regions.forEach((r, i) => {
    assert.equal(r.edges.length, wantTail.regions[i].edges.length, `region count at level ${r.level}`);
    r.edges.forEach((e, j) => {
      assert.ok(Math.abs(e[0] - wantTail.regions[i].edges[j][0]) <= 1e-5 && Math.abs(e[1] - wantTail.regions[i].edges[j][1]) <= 1e-5,
        `level ${r.level} region ${j}: ${e} vs ${wantTail.regions[i].edges[j]}`);
    });
  });
  assert.ok(Math.abs(gotTail.bound - wantTail.bound) <= 1e-6, `bound ${gotTail.bound} vs ${wantTail.bound}`);
  const vertex = Number(/vertex nu = ([0-9.e-]+)/.exec(stdout)?.[1]);
  const sigma = Number(/sigma_nu = ([0-9.e-]+)/.exec(stdout)?.[1]);
  // Vertex/sigma pins derive from the GOLDEN's fit line (single
  // source; the structural tail compare above already pins them at
  // print precision — this asserts the parsed values are the quoted
  // grid statistics, within the stated inter-grid spread).
  const fitOf = (text) => /vertex nu = ([0-9.e+-]+), sigma_nu = ([0-9.e+-]+)/.exec(text);
  const [gVertex, gSigma] = [Number(fitOf(golden)[1]), Number(fitOf(golden)[2])];
  // Tolerance hierarchy (single statement, cmb.ts header is the
  // source): resolution floor ~2.5e-4 (half the 5e-4 fine-sample
  // spacing) < this test's allowances (vertex 7.5e-4 = 3x floor,
  // sigma 2.5e-4 = 1x floor — sigma is a width, less sensitive to
  // node placement) < inter-grid systematic ~1e-3. The allowances
  // absorb same-code rerun noise; they do NOT span the systematic.
  assert.ok(Math.abs(vertex - gVertex) <= 7.5e-4, `vertex ${vertex} vs golden ${gVertex} (3x resolution floor)`);
  assert.ok(Math.abs(sigma - gSigma) <= 2.5e-4, `sigma ${sigma} vs golden ${gSigma} (1x resolution floor)`);
  const bound = Number(/outer \|nu\| edge ([0-9.e-]+)/.exec(stdout)?.[1]);
  // Systematic envelope = the recorded pre-current-grid edges
  // [2.19e-3, 3.08e-3] widened by the same resolution margin: a
  // legitimately coarser grid inside that envelope must not fail.
  assert.ok(bound > 1.5e-3 && bound < 3.2e-3, `derived bound ${bound} outside the documented inter-grid systematic envelope [1.5e-3, 3.2e-3]`);
  // Structured payload: the script's final JSON line is the
  // machine-readable source; it must exist in both output and golden,
  // agree field-wise, and cross-check against the parsed table/prose
  // (so prose and payload cannot drift apart in either direction).
  const jsonOf = (text) => {
    const m = /^JSON (\{.+\})$/m.exec(text);
    assert.ok(m, "script output must end with a JSON summary line");
    return JSON.parse(m[1]);
  };
  const js = jsonOf(stdout);
  const jw = jsonOf(golden);
  assert.ok(Math.abs(js.minChi2 - jw.minChi2) <= 1.01e-6, `JSON minChi2 ${js.minChi2} vs golden ${jw.minChi2}`);
  assert.equal(js.argminNu, jw.argminNu);
  assert.ok(Math.abs(js.dChi2AtZero - jw.dChi2AtZero) <= 1e-5, `JSON dChi2AtZero ${js.dChi2AtZero} vs golden ${jw.dChi2AtZero}`);
  assert.ok(Math.abs(js.boundEdge - jw.boundEdge) <= 1e-6, `JSON boundEdge ${js.boundEdge} vs golden ${jw.boundEdge}`);
  // Independent committed literal (not parsed from the golden
  // file): the same value pinned from a second source, so a
  // systematic shared by script and golden regeneration cannot
  // move both unnoticed without a deliberate edit here.
  assert.ok(Math.abs(js.boundEdge - 0.0023341950579696315) <= 1e-9, `boundEdge ${js.boundEdge} vs committed literal`);
  assert.ok(Math.abs(js.vertexNu - 0.0012165063784548194) <= 1e-9, `vertexNu ${js.vertexNu} vs committed literal`);
  assert.ok(Math.abs(js.sigmaNu - 0.0006055160133205693) <= 1e-9, `sigmaNu ${js.sigmaNu} vs committed literal`);
  // Independent vertex check: refit the parabola HERE from the
  // parsed printed table (monotone bracket, dChi2 < 12, centred
  // coordinates; 3x3 solved by this test's own elimination) and
  // compare against the script's JSON fit. Printed chi2 carries
  // 6 decimals, so agreement is expected at ~1e-5, not ulp.
  {
    const rowsT = [...got.entries()].map(([nu, r]) => ({ nu, chi2: r.chi2 })).sort((a, b2) => a.nu - b2.nu);
    const minT = Math.min(...rowsT.map((r) => r.chi2));
    let iM = rowsT.findIndex((r) => r.chi2 === minT);
    let iL = iM;
    while (iL > 0 && rowsT[iL - 1].chi2 >= rowsT[iL].chi2 && rowsT[iL - 1].chi2 - minT < 12) iL--;
    let iH = iM;
    while (iH < rowsT.length - 1 && rowsT[iH + 1].chi2 >= rowsT[iH].chi2 && rowsT[iH + 1].chi2 - minT < 12) iH++;
    const raw = rowsT.slice(iL, iH + 1).map((r) => [r.nu, r.chi2 - minT]);
    const c0 = raw.reduce((sm, q) => sm + q[0], 0) / raw.length;
    const ptsT = raw.map(([nu, y]) => [(nu - c0) / 1e-3, y]);
    const mom = (p, q2) => ptsT.reduce((sm, [x, y]) => sm + x ** p * y ** q2, 0);
    // Normal equations for y = A x^2 + B x + C via moments.
    const Mx = [[mom(4, 0), mom(3, 0), mom(2, 0)], [mom(3, 0), mom(2, 0), mom(1, 0)], [mom(2, 0), mom(1, 0), ptsT.length]];
    const vx = [mom(2, 1), mom(1, 1), mom(0, 1)];
    // Gaussian elimination with partial pivoting (independent of
    // the script's Cramer solve).
    for (let col = 0; col < 3; col++) {
      let piv = col;
      for (let rr = col + 1; rr < 3; rr++) if (Math.abs(Mx[rr][col]) > Math.abs(Mx[piv][col])) piv = rr;
      [Mx[col], Mx[piv]] = [Mx[piv], Mx[col]];
      [vx[col], vx[piv]] = [vx[piv], vx[col]];
      for (let rr = col + 1; rr < 3; rr++) {
        const fct = Mx[rr][col] / Mx[col][col];
        for (let cc = col; cc < 3; cc++) Mx[rr][cc] -= fct * Mx[col][cc];
        vx[rr] -= fct * vx[col];
      }
    }
    const sol = [0, 0, 0];
    for (let rr = 2; rr >= 0; rr--) {
      sol[rr] = (vx[rr] - (rr < 2 ? Mx[rr][rr + 1] * sol[rr + 1] : 0) - (rr < 1 ? Mx[rr][rr + 2] * sol[rr + 2] : 0)) / Mx[rr][rr];
    }
    const [A2, B2] = sol;
    const vertexT = c0 + 1e-3 * (-B2 / (2 * A2));
    const sigmaT = 1e-3 / Math.sqrt(A2);
    assert.ok(Math.abs(vertexT - js.vertexNu) <= 5e-5, `test-refit vertex ${vertexT} vs script ${js.vertexNu}`);
    assert.ok(Math.abs(sigmaT - js.sigmaNu) <= 5e-5, `test-refit sigma ${sigmaT} vs script ${js.sigmaNu}`);
  }
  // Recorded historical edges: provenance ONLY (the script
  // derives nothing from them). The assertion is a transcription
  // pin — output and golden must carry the identical record —
  // explicitly NOT evidence for any spread or bound claim.
  assert.deepEqual(js.recordedHistoricalEdges, jw.recordedHistoricalEdges);
  assert.deepEqual(js.recordedHistoricalEdges, [3.08e-3, 2.24e-3, 2.19e-3]);
  const argminRow = got.get(js.argminNu);
  assert.ok(Math.abs(argminRow.chi2 - js.minChi2) <= 1.01e-6, "JSON minChi2 must match the table argmin row");
  assert.ok(Math.abs(got.get(0).dChi2 - js.dChi2AtZero) <= 1.01e-6, "JSON dChi2AtZero must match the table nu=0 row");
  assert.ok(Math.abs(js.boundEdge - bound) <= 1e-6, "JSON boundEdge must match the prose bound");
  assert.ok(Array.isArray(js.region4), "region4 must be present (null only on the disjoint path)");
  assert.ok(js.region4[0] > 0 && js.region4[1] > js.region4[0], "region4 must be a positive ordered interval");
});

test("profile script level sets: disjoint regions quote no single bound", () => {
  // Pure helper behind scripts/exchange-joint-profile.cjs: a
  // disjoint dChi2<=4 set is reported in full with NO bound
  // (the script prints the regions and exits 0); a single region
  // yields its outer |nu| edge. Synthetic scans, exact
  // interpolation arithmetic.
  const { levelRegions, singleRegionBound } = require(join(root, "scripts/profile-regions.cjs"));
  const disjoint = [[0, 9], [1, 3], [2, 9], [3, 2], [4, 9]];
  const regs = levelRegions(disjoint, 4);
  assert.equal(regs.length, 2);
  assert.ok(Math.abs(regs[0][0] - 5 / 6) < 1e-12 && Math.abs(regs[0][1] - 7 / 6) < 1e-12, `region0 ${regs[0]}`);
  assert.equal(singleRegionBound(regs), null, "disjoint set must quote no single bound");
  const single = levelRegions([[0, 9], [1, 3], [2, 9]], 4);
  assert.equal(single.length, 1);
  assert.ok(Math.abs(singleRegionBound(single) - 7 / 6) < 1e-12);
  assert.throws(() => levelRegions([[0, 9], [1, 3]], 4), /still open at scan endpoint/);
  // A region already open at the FIRST scan point gets the same
  // named bracket error, not an opaque TypeError on dchi2[-1].
  assert.throws(() => levelRegions([[0, 3], [1, 9]], 4), /open at scan start/);
});

test("exchange recombination matches the cross-implementation prototype and moves the sound horizon", () => {
  // Reference values from the committed cross-implementation prototype
  // (tests/prototypes/proto-recomb.py; fixed-step Simpson + Cramer solve).
  // Observed TS-vs-prototype agreement is <= 2e-5 relative on every field
  // (largest: lA, whose prototype chi integral uses 4000 Simpson steps);
  // tolerances below are 1e-4 relative, 5x that observed agreement.
  // Physics: nu = +0.01 cuts the physical matter density at recombination
  // by ~(1+z*)^{-3nu} ~ 0.81, slowing pre-recombination expansion and
  // inflating the sound horizons; nu < 0 does the reverse.
  const atZero = early.exchangeDistancePriorPredictions(0, 0.315, 0.674, 0.02237);
  const plus = early.exchangeDistancePriorPredictions(0.01, 0.315, 0.674, 0.02237);
  const minus = early.exchangeDistancePriorPredictions(-0.01, 0.315, 0.674, 0.02237);
  const proto = { zStar: 1096.140, rsStarMpc: 154.5558, rdMpc: 159.3743, R: 1.79072, lA: 288.4680, beta: 27.9089 };
  for (const field of Object.keys(proto)) {
    assert.ok(
      Math.abs(plus[field] - proto[field]) / proto[field] < 1e-4,
      `${field}(nu=0.01) = ${plus[field]} vs prototype ${proto[field]}`,
    );
  }
  // Measured sound-horizon shifts at |nu| = 0.01 are +7.0% / -7.4% of the
  // nu = 0 value; assert > 5% relative moves in the physical directions.
  assert.ok(plus.rsStarMpc > 1.05 * atZero.rsStarMpc, "nu > 0 must inflate rs*");
  assert.ok(minus.rsStarMpc < 0.95 * atZero.rsStarMpc, "nu < 0 must shrink rs*");
  // The physics statement behind the huge fixed-parameter chi2: at
  // nu = +0.01 the acoustic scale misses the Planck prior by >100 sigma
  // (|288.47 - 301.471| / 0.09 ~ 144) before any parameter compensation.
  assert.ok(
    Math.abs(plus.lA - cmb.PLANCK_2018_DISTANCE_PRIOR.lA) / cmb.PLANCK_2018_DISTANCE_PRIOR.sigma[1] > 50,
    `lA pull at nu=0.01 = ${Math.abs(plus.lA - cmb.PLANCK_2018_DISTANCE_PRIOR.lA) / cmb.PLANCK_2018_DISTANCE_PRIOR.sigma[1]} sigma`,
  );
});

test("exchange redshifts are self-consistent fixed points across the domain", () => {
  // The fixed-point claim, asserted properly: for the returned z, one
  // more application of the map (rescale densities by (1+z)^{-3nu}/(1-nu)
  // and re-evaluate the standard fit) reproduces z to <1e-9 relative,
  // across a (wm, wb, nu) grid spanning the domain. Finiteness alone
  // would not prove convergence to the fixed point.
  for (const nu of [-0.1, -0.01, 0.01, 0.1]) {
    for (const wm of [0.12, 0.143, 0.17]) {
      for (const wb of [0.021, 0.02237, 0.024]) {
        for (const [exchangeFn, fit] of [[early.zStarExchange, early.zStar], [early.zDragExchange, early.referenceZDragEH98]]) {
          const z = exchangeFn(wm, wb, nu);
          const f = Math.pow(1 + z, -3 * nu) / (1 - nu);
          const zNext = fit(wm * f, wb * f);
          assert.ok(
            Math.abs(zNext / z - 1) < 1e-9,
            `z=${z} not a fixed point at nu=${nu}, wm=${wm}, wb=${wb} (next=${zNext})`,
          );
        }
      }
    }
  }
});

test("exchange sound-horizon a-space integrand matches the z-space E(z) form", () => {
  // exchangeSoundHorizonDimless integrates in a (finite at a = 0, where the
  // z-space form diverges), re-expressing the same E^2. Lock the two
  // expressions together on a finite interval where both are defined:
  // rs(z1) - rs(z2) = int_{z1}^{z2} cs(z)/E(z) dz.
  const nu = 0.03;
  const om = 0.315;
  const h = 0.674;
  const wb = 0.02237;
  const z1 = 900;
  const z2 = 1400;
  const diff =
    early.exchangeSoundHorizonDimless(z1, nu, om, h, wb) -
    early.exchangeSoundHorizonDimless(z2, nu, om, h, wb);
  const rbPre = (3 * wb) / (4 * early.OMEGA_GAMMA_H2);
  const viaZ = numerics.adaptiveSimpson(
    (z) => {
      const a = 1 / (1 + z);
      const cs = 1 / Math.sqrt(3 * (1 + rbPre * Math.pow(a, 1 + 3 * nu)));
      return cs / early.exchangeExtendedEz(z, nu, om, h);
    },
    z1,
    z2,
    1e-13,
  );
  assert.ok(
    Math.abs(diff - viaZ) / viaZ < 1e-9,
    `a-space segment ${diff} vs z-space integral ${viaZ}`,
  );
});

test("independent recomb prototype reproduces its golden output", (t) => {
  // The golden file is only evidence if something executes the prototype:
  // run it and compare every printed field numerically (relative 1e-6) —
  // not byte-for-byte, since libm/platform differences can flip the last
  // printed digit of a 3-6-decimal float without any physics drift.
  // Hard-fails when python3 is missing (the golden is cited evidence);
  // a developer may opt out explicitly with IC_ALLOW_NO_PYTHON=1 —
  // never on an ambient env var (GAL round-9).
  let stdout;
  try {
    stdout = execFileSync("python3", [join(root, "tests/prototypes/proto-recomb.py")], {
      encoding: "utf8",
    });
  } catch (err) {
    if (err && err.code === "ENOENT" && process.env.IC_ALLOW_NO_PYTHON === "1" && !process.env.CI) {
      t.skip("INDEPENDENT EVIDENCE NOT RUN: python3 unavailable; prototype golden not executed (explicit IC_ALLOW_NO_PYTHON=1)");
      return;
    }
    throw err;
  }
  // Keep each token's raw string: the tolerance per field is the larger
  // of 1e-6 relative and 0.51x the token's print quantum, so a 3-decimal
  // field can absorb a last-digit libm flip (GAL round-10).
  const quantumOf = (raw) => {
    const m = /^-?(\d+)(?:\.(\d+))?(?:e(-?\d+))?$/.exec(raw);
    if (!m) return 0;
    const dec = (m[2] ?? "").length;
    const exp = m[3] ? Number(m[3]) : 0;
    return 0.51 * 10 ** (exp - dec);
  };
  const parseRows = (text) =>
    text
      .split("\n")
      .map((l) => l.trim())
      .filter(Boolean)
      .map((l, li) => {
        const row = {};
        for (const tok of l.split(/\s+/)) {
          const eq = tok.indexOf("=");
          assert.ok(eq > 0, `line ${li}: malformed token "${tok}" (no key=value)`);
          const raw = tok.slice(eq + 1);
          const v = Number(raw);
          assert.ok(Number.isFinite(v), `line ${li}: non-numeric value in "${tok}"`);
          row[tok.slice(0, eq)] = { v, q: quantumOf(raw) };
        }
        return row;
      });
  const got = parseRows(stdout);
  const want = parseRows(readFileSync(join(root, "tests/prototypes/proto-recomb.expected.txt"), "utf8"));
  assert.equal(got.length, want.length, "prototype row count changed");
  got.forEach((row, i) => {
    assert.deepEqual(
      Object.keys(row).sort(),
      Object.keys(want[i]).sort(),
      `row ${i} key set changed`,
    );
    for (const [k, { v, q }] of Object.entries(want[i])) {
      assert.ok(
        Math.abs(row[k].v - v) <= Math.max(1e-6 * Math.max(1, Math.abs(v)), q),
        `row ${i} field ${k}: got ${row[k].v}, golden ${v}`,
      );
    }
  });
});

test("joint BAO+CMB constrains exchange nu at the few-permille level", () => {
  // Two-stage (coarse + locally refined) profile, regenerable with
  // scripts/exchange-joint-profile.cjs. Values re-measured after the
  // GAL round-9/10 coarse-grid widenings (h 0.55-0.85, wb
  // 0.0200-0.0250) and MULTI-START refinement (top-3 coarse basins):
  // minimum chi2 = 11.61 at nu = +0.0015; chi2 = 12.43 (+0.001),
  // 16.75 (0), 33.82 (+0.005), 34.81 (-0.002), 157.57 (+0.01),
  // 210.85 (-0.01). (Single-start refinement had inflated the -0.002
  // and +0.0005 rows to 56.21/26.73 via coarse-basin trapping.)
  // A parabolic fit gives sigma_nu ~ 6.1e-4 (vertex +1.22e-3, monotone-bracket fit) — formal
  // grid statistics with a ~+-2.5e-4 resolution floor and ~1e-3
  // inter-grid systematic (cmb.ts discretization note); the quoted
  // result is the dChi2<=4 edge |nu| <= 2.34e-3 derived by the script.
  // Across the grids tried the minimum moved 12.82 -> 11.09 -> 11.61,
  // the argmin +0.001 -> +0.002 -> +0.0015 and the edge
  // 3.08e-3 -> 2.24e-3 -> 2.19e-3 -> 2.34e-3: that spread is the
  // grid systematic, which is exactly why only the bound is quoted.
  // (Distance-prior-level statement; see cmb.ts/early.ts caveats.
  // dChi2(nu=0) = 5.11, so the dChi2<=4 set excludes 0 with both endpoints positive and
  // excludes nu=0; read |nu| <= 2.34e-3 strictly as an UPPER LIMIT
  // under fitting-formula baseline systematics (~1e-3, sized in
  // early.ts), never as a detection of nu != 0.)
  // Shared grid + refinement with scripts/exchange-joint-profile.cjs.
  // Headline pins are DERIVED from the committed golden transcript
  // (single source of truth — no duplicated literals to drift):
  const goldenText = readFileSync(join(root, "scripts/exchange-joint-profile.expected.txt"), "utf8");
  const goldenChi2 = new Map();
  for (const line of goldenText.split("\n")) {
    const m = /^\s*(-?\d\.\d{4})\s+(\d+\.\d+)\s+/.exec(line);
    if (m) goldenChi2.set(Number(m[1]), Number(m[2]));
  }
  const refined = (nu) => cmb.exchangeJointProfileRefined(nu, cmb.EXCHANGE_PROFILE_COARSE);
  const argmin = refined(0.0015);
  const atZero = refined(0);
  const nearMin = refined(0.001);
  const atPlusHalf = refined(0.005);
  const atMinusSmall = refined(-0.002);
  const atPlus = refined(0.01);
  const atMinus = refined(-0.01);
  for (const pt of [argmin, atZero, nearMin, atPlusHalf, atMinusSmall, atPlus, atMinus]) {
    const g = goldenChi2.get(pt.nu);
    assert.ok(g !== undefined, `golden row for nu=${pt.nu} missing`);
    assert.ok(Math.abs(pt.chi2 - g) < (Math.abs(pt.nu) >= 0.01 ? 0.1 : 0.05),
      `refined chi2(${pt.nu}) = ${pt.chi2} vs golden ${g}`);
  }
  // Refinement marker: the standard grid genuinely refines at the argmin.
  assert.equal(argmin.refinementStage, "refined");
  // The argmin node itself is pinned: BOTH neighbours on the scan grid
  // (+0.001 and 0) sit above it, not merely one side.
  assert.ok(argmin.chi2 < nearMin.chi2, "+0.0015 must sit below +0.001 (grid argmin)");
  assert.ok(argmin.chi2 < atZero.chi2, "+0.0015 must sit below 0 (grid argmin)");
  assert.ok(atMinus.chi2 > atPlus.chi2, "asymmetry: -0.01 must be worse than +0.01");
  // Boundary headroom (GAL round-9/10): the refined bests at nu=±0.01
  // sit strictly inside the widened coarse ranges with at least a FULL
  // coarse step of margin on h and wb, so truncation cannot manufacture
  // the edge dChi2 or the asymmetry.
  const g = cmb.EXCHANGE_PROFILE_COARSE;
  for (const pt of [atPlus, atMinus]) {
    assert.ok(pt.h > g.hMin + (g.hMax - g.hMin) / g.hSteps && pt.h < g.hMax - (g.hMax - g.hMin) / g.hSteps,
      `h=${pt.h} too close to coarse edge at nu=${pt.nu}`);
    assert.ok(pt.omega_b_h2 > g.wbMin + (g.wbMax - g.wbMin) / g.wbSteps && pt.omega_b_h2 < g.wbMax - (g.wbMax - g.wbMin) / g.wbSteps,
      `wb=${pt.omega_b_h2} too close to coarse edge at nu=${pt.nu}`);
    assert.ok(pt.omega_m0 > g.omMin && pt.omega_m0 < g.omMax,
      `Om=${pt.omega_m0} outside coarse range at nu=${pt.nu}`);
  }
  // Refined fine grids are clamped to the coarse domain: no node on the
  // standard profile (including the h-edge points at |nu| = 0.01) is
  // skipped as out-of-domain.
  for (const pt of [argmin, atPlus, atMinus]) {
    assert.equal(pt.skippedNodes, 0, `skippedNodes at nu=${pt.nu} must be 0`);
  }
  // The permille-scale width, measured against the argmin (+0.0015):
  // 0.003-0.004 away costs > 9 chi2 units (>3 sigma for one parameter,
  // formally).
  assert.ok(
    atPlusHalf.chi2 - argmin.chi2 > 9,
    `dChi2(+0.005 vs argmin +0.0015) = ${atPlusHalf.chi2 - argmin.chi2}, expected > 9`,
  );
  assert.ok(
    atMinusSmall.chi2 - argmin.chi2 > 9,
    `dChi2(-0.002 vs argmin +0.0015) = ${atMinusSmall.chi2 - argmin.chi2}, expected > 9`,
  );
  // Percent-level running is excluded by a wide margin on both sides; the
  // negative side is worse (multiplicative exp(-21 nu) asymmetry, early.ts).
  assert.ok(
    atPlus.chi2 - argmin.chi2 > 100,
    `dChi2(+0.01 vs argmin) = ${atPlus.chi2 - argmin.chi2}, expected > 100`,
  );
});

test("refined profiler marks coarse-fallback when refinement cannot improve", () => {
  // Single-point coarse grid: fine bounds clamp to the same point, so the
  // refined stage reproduces the coarse chi2 exactly and the result is
  // marked coarse-fallback (quoted precision = the coarse point itself).
  const single = {
    omMin: 0.304, omMax: 0.304, omSteps: 1,
    hMin: 0.676, hMax: 0.676, hSteps: 1,
    wbMin: 0.02255, wbMax: 0.02255, wbSteps: 1,
  };
  const r = cmb.exchangeJointProfileRefined(0.001, single);
  assert.equal(r.refinementStage, "coarse-fallback");
  assert.ok(Number.isFinite(r.chi2));
});

test("standard-anchor memoization: cached and fresh results agree", () => {
  // Fresh triple (not used by any other test): first call populates the
  // cache (size +1), second call hits it (size unchanged) and returns
  // identical results — cached and freshly computed anchors agree.
  // Fresh cache: first call must add exactly one entry, the repeat
  // call none (a hit) — size equality at a full cache would also be
  // consistent with evict+recompute, so start empty.
  early.clearStandardAnchorCache();
  const a = early.exchangeDistancePriorPredictions(0.005, 0.31137, 0.67441, 0.022413);
  assert.equal(early.standardAnchorCacheSize(), 1, "first call populates exactly one anchor");
  const b = early.exchangeDistancePriorPredictions(0.005, 0.31137, 0.67441, 0.022413);
  assert.deepEqual(b, a);
  assert.equal(early.standardAnchorCacheSize(), 1, "second call must hit the cache");
  assert.ok(early.STANDARD_ANCHOR_CACHE_MAX > 0, "cap exported");
});

test("standard-anchor cache evicts least-recently-used at the cap", () => {
  // Real eviction exercise (not the capacity constant): shrink the
  // cap to 3 via the grouped test hook, fill A/B/C, refresh A,
  // insert D — B (the least-recently-used) must be the evicted key
  // while A survives; evicted-entry results recompute identically.
  const restore = early.__testHooks.setStandardAnchorCacheMax(3);
  try {
    early.clearStandardAnchorCache();
    const call = (om) => early.exchangeDistancePriorPredictions(0.005, om, 0.67441, 0.022413);
    const keyOf = (om) => `${om}|0.67441|0.022413`;
    call(0.30011);
    const b1 = call(0.30022);
    call(0.30033);
    assert.equal(early.standardAnchorCacheSize(), 3);
    call(0.30011); // refresh A (true LRU on hit)
    call(0.30044); // insert D -> evict LRU (B)
    assert.equal(early.standardAnchorCacheSize(), 3, "size must stay at the cap");
    const keys = early.__testHooks.standardAnchorCacheKeys();
    assert.ok(!keys.includes(keyOf(0.30022)), `B must be evicted, keys=${keys}`);
    assert.ok(keys.includes(keyOf(0.30011)), `refreshed A must survive, keys=${keys}`);
    const b2 = call(0.30022); // recompute after eviction
    assert.deepEqual(b2, b1, "evicted anchor must recompute identically");
  } finally {
    restore();
    early.clearStandardAnchorCache();
  }
});


test("exchange non-convergence and non-domain errors propagate (not skipped)", () => {
  // The profiler's catch is exactly ExchangeDomainError: an iteration
  // failure (ExchangeNonConvergenceError, forced here via the cap hook)
  // must ESCAPE exchangeJointProfileAtNu unwrapped — widening the catch
  // to RangeError would turn this into a partial-coverage throw and
  // fail here. This is also the tripwire behind skippedNodes: if the
  // fail-closed partial-coverage throw were removed, the wb=0 grid in
  // the previous test would return a point with skippedNodes = 6
  // instead of throwing.
  const restoreIterations = early.__setFixedPointMaxIterationsForTests(0);
  try {
    assert.throws(
      () => early.exchangeDistancePriorPredictions(0.01, 0.315, 0.674, 0.02237),
      (err) => err instanceof early.ExchangeNonConvergenceError,
    );
    assert.throws(
      () => cmb.exchangeJointProfileAtNu(0.01, {
        omMin: 0.30, omMax: 0.32, omSteps: 1,
        hMin: 0.67, hMax: 0.67, hSteps: 1,
        wbMin: 0.0223, wbMax: 0.0223, wbSteps: 1,
      }),
      (err) => err instanceof early.ExchangeNonConvergenceError && !/partial-coverage/.test(err.message),
    );
  } finally {
    restoreIterations();
  }
  // The restore cleared the override exactly (null, not numeric 100):
  // ordinary convergence works again immediately after.
  assert.ok(Number.isFinite(early.exchangeDistancePriorPredictions(0.01, 0.315, 0.674, 0.02237).zStar));
});
test("Union3 data encode the official 22-node binned distances and an SPD covariance", () => {
  assert.equal(sne.UNION3_POINTS.length, 22);
  const cov = sne.UNION3_COVARIANCE;
  assert.equal(cov.length, 22);
  let maxCov = 0;
  for (let i = 0; i < 22; i += 1) {
    assert.equal(cov[i].length, 22);
    for (let j = 0; j < 22; j += 1) {
      maxCov = Math.max(maxCov, Math.abs(cov[i][j]));
      // Symmetry at source precision: upstream transposed entries agree to
      // ~1e-16 absolute (measured max 1.01e-16); assert relative 1e-12.
      assert.ok(
        Math.abs(cov[i][j] - cov[j][i]) <= 1e-12 * (1 + Math.abs(cov[i][j])),
        `covariance asymmetric at ${i},${j}: ${cov[i][j]} vs ${cov[j][i]}`,
      );
    }
  }
  // SPD with content: factor is all-finite and reconstructs C
  // (measured max |L L^T - C| / max|C| ~ 9e-16; assert 1e-12 relative).
  const L = numerics.choleskyDecompose(cov);
  for (let i = 0; i < 22; i += 1) {
    for (let j = 0; j < 22; j += 1) {
      assert.ok(Number.isFinite(L[i][j]), `non-finite Cholesky entry at ${i},${j}`);
      let s = 0;
      for (let k = 0; k < 22; k += 1) s += L[i][k] * L[j][k];
      assert.ok(
        Math.abs(s - cov[i][j]) <= 1e-12 * maxCov,
        `L L^T reconstruction off at ${i},${j}: ${s} vs ${cov[i][j]}`,
      );
    }
  }
  // Spot pins against lcparam_full.txt / mag_covmat.txt (full sha256
  // digests and entry-by-entry re-verification: scripts/verify-union3-data.cjs).
  assert.equal(sne.UNION3_POINTS[0].mu, 36.630361);
  assert.equal(sne.UNION3_POINTS[21].z, 2.26226);
  assert.equal(sne.UNION3_POINTS[21].mu, 45.997159);
  assert.ok(Math.abs(cov[0][0] - 0.0086044441289678) < 1e-15);
});

test("Union3 chi2 matches the cross-implementation prototype and the literature LCDM point", () => {
  // Reference values from the committed cross-implementation prototype
  // (tests/prototypes/proto-union3.py; own Simpson + Cholesky in pure Python).
  const atPlanckOm = sne.sneChi2Profiled(0, 0.315);
  // Full-precision prototype values (proto-union3.expected.txt);
  // band 1e-3 is ~1000x the cross-implementation agreement scale
  // and far below any quoted dChi2 leverage.
  assert.ok(
    Math.abs(atPlanckOm.chi2 - 26.411350194364786) < 1e-3,
    `chi2(0, 0.315) = ${atPlanckOm.chi2}, expected 26.411350194364786 (proto)`,
  );
  // offset = M_B + 5 log10(c/H0) + 25; ~43.08 for UNITY-calibrated mu.
  assert.ok(Math.abs(atPlanckOm.offset - 43.08264511335114) < 1e-3, `offset = ${atPlanckOm.offset}`);
  // Fixed-offset chi2 at the profiled offset must reproduce the profile.
  assert.ok(
    Math.abs(sne.sneChi2AtOffset(0, 0.315, atPlanckOm.offset) - atPlanckOm.chi2) < 1e-9,
  );

  // Union3 LCDM best fit (Rubin et al. 2023: Om ~ 0.356). The scan returns
  // a grid node (spacing 0.005); refine parabolically through the best node
  // and its neighbours so the quoted Om is a measured minimum, not a node.
  const bestLcdm = sne.sneScanBest({
    nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.20, omMax: 0.45, omSteps: 50,
  });
  // Grid argmin asserted WITHIN ONE GRID SPACING (0.005) of the
  // measured node: an adjacent-node flip (0.355 <-> 0.360) from a
  // benign integrator change is discretization noise, while the
  // refined minimum below is the actual stability claim.
  assert.ok(
    Math.abs(bestLcdm.omega_m0 - 0.355) <= 0.005,
    `grid argmin ${bestLcdm.omega_m0} not within one spacing of 0.355`,
  );
  assert.ok(Math.abs(bestLcdm.chi2 - 23.959) < 0.005, `grid chi2 = ${bestLcdm.chi2}`);
  const h = 0.005;
  const c = bestLcdm.omega_m0;
  const y0 = sne.sneChi2Profiled(0, c - h).chi2;
  const y1 = bestLcdm.chi2;
  const y2 = sne.sneChi2Profiled(0, c + h).chi2;
  const refinedOm = c + (h * (y0 - y2)) / (2 * (y0 - 2 * y1 + y2));
  const refinedChi2 = sne.sneChi2Profiled(0, refinedOm).chi2;
  // Regression pin only: 0.355924 was produced by this implementation.
  // The independent evidence is the published-value assertion below.
  assert.ok(
    Math.abs(refinedOm - 0.355924) < 0.001,
    `refined Union3 LCDM Om = ${refinedOm}, expected ~0.3559`,
  );
  // Independent published cross-check (not derived from our transcription):
  // Rubin et al. (2023) report flat-LCDM Om ~ 0.356 for Union3. A
  // consistently-replicated transcription error in sne.ts/verifier/proto
  // would have to conspire to also land on the published value.
  assert.ok(
    Math.abs(refinedOm - 0.356) < 0.002,
    `refined Om ${refinedOm} vs published Union3 value 0.356`,
  );
  assert.ok(Math.abs(refinedChi2 - 23.958) < 0.005, `refined chi2 = ${refinedChi2}`);
  assert.ok(refinedChi2 <= y1, "refinement must not worsen chi2");
});

test("cross-implementation union3 prototype reproduces its golden output", { timeout: 700000 }, (t) => {
  // The prototype's pinned constants used to be transcribed by hand
  // into the test above; executing it here keeps prototype drift
  // (or a wrong transcript) detectable. Offline fixtures only.
  let stdout;
  const py = resolvePython();
  try {
    assertPythonFloor(py);
    stdout = execFileSync(py, [join(root, "tests/prototypes/proto-union3.py")], {
      encoding: "utf8",
      // 300 s: measured 27.8 s locally, but the gate's 20-minute
      // bound is shared with a ~130 s golden test on slower
      // runners; 120 s left only ~4x headroom and flaked first.
      timeout: 300000,
      killSignal: "SIGKILL",
    });
  } catch (err) {
    if (err && err.code === "ENOENT" && pythonOptOutAllowed(process.env)) {
      t.skip("INDEPENDENT EVIDENCE NOT RUN: python3 unavailable; prototype golden not executed (explicit IC_ALLOW_NO_PYTHON=1)");
      return;
    }
    throw err;
  }
  const expected = readFileSync(join(root, "tests/prototypes/proto-union3.expected.txt"), "utf8");
  const labelled = (text) =>
    text.replace(/\r\n/g, "\n").trim().split("\n").map((line) => ({
      skeleton: line.replace(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g, "#"),
      values: [...line.matchAll(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g)].map((m) => Number(m[0])),
    }));
  const got = labelled(stdout);
  const want = labelled(expected);
  assert.equal(got.length, want.length, "prototype line count changed");
  got.forEach((g, li) => {
    assert.equal(g.skeleton, want[li].skeleton, `line ${li} label changed`);
    assert.equal(g.values.length, want[li].values.length, `line ${li} value count changed`);
    g.values.forEach((v, vi) => {
      assert.ok(Math.abs(v - want[li].values[vi]) <= 1e-6 + 1e-9 * Math.abs(want[li].values[vi]),
        `line ${li} value ${vi}: got ${v}, golden ${want[li].values[vi]}`);
    });
  });
  const exchangeBest = stdout.split("\n").find((line) => line.startsWith("exchange best:"));
  assert.ok(exchangeBest, "prototype exchange-best line missing");
  const bestValues = [...exchangeBest.matchAll(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g)].map((m) => Number(m[0]));
  assert.equal(bestValues.length, 3, `exchange-best values: ${exchangeBest}`);
  assert.ok(
    bestValues[1] > -0.10 && bestValues[1] < 0.30,
    `exchange-best nu=${bestValues[1]} must be interior to the -0.10..+0.30 scan`,
  );
  const sliceChi2 = stdout.split("\n")
    .filter((line) => /^exchange nu=[+-]\d\.\d\d slice best:/.test(line))
    .map((line) => Number(/slice best: \(([^,]+),/.exec(line)[1]));
  assert.equal(sliceChi2.length, 9, "prototype must print all nine exchange slices");
  assert.ok(
    bestValues[0] <= Math.min(...sliceChi2) + 1e-9,
    `exchange-best chi2=${bestValues[0]} is not the global best (slice min ${Math.min(...sliceChi2)})`,
  );
});

test("Union3 exchange slices are pinned across nu (shallow, minimum at +0.20)", () => {
  // The full nine-slice vector behind the PR summary claim, pinned
  // so the headline is reproducible from the suite: slice minima
  // over Om in [0.20, 0.60] (0.005 nodes) at nu = -0.10..+0.30 in
  // 0.05 steps; the minimum slice and its Om node are asserted,
  // not just the chi2 range. The Om range was widened from 0.45:
  // the nu=+0.30 argmin sat ON that bound (clipped; widened it
  // moves to 0.455 / chi2 22.882). Every slice argmin is asserted
  // INTERIOR below. The same nine slices are cross-implemented
  // in proto-union3.py (golden). (One extra parameter; dChi2 ~1.4
  // below LCDM — no evidence, just the degeneracy-breaking shape.)
  const expected = [
    [-0.10, 25.673, 0.325], [-0.05, 24.730, 0.340], [0.00, 23.959, 0.355],
    [0.05, 23.362, 0.370], [0.10, 22.935, 0.390], [0.15, 22.669, 0.405],
    [0.20, 22.578, 0.420], [0.25, 22.648, 0.440], [0.30, 22.882, 0.455],
  ];
  const got = expected.map(([nu]) => sne.sneScanBest({
    nuMin: nu, nuMax: nu, nuSteps: 1, omMin: 0.20, omMax: 0.60, omSteps: 80, variant: "exchange",
  }));
  got.forEach((g, i) => {
    const [nu, chi2, om] = expected[i];
    assert.ok(Math.abs(g.chi2 - chi2) < 0.01, `slice nu=${nu}: chi2 ${g.chi2} vs ${chi2}`);
    assert.ok(Math.abs(g.omega_m0 - om) <= 0.005, `slice nu=${nu}: Om node ${g.omega_m0} vs ${om}`);
    assert.ok(g.omega_m0 > 0.20 && g.omega_m0 < 0.60, `slice nu=${nu}: argmin Om=${g.omega_m0} must be interior`);
  });
  const argmin = got.reduce((bi, g, i) => (g.chi2 < got[bi].chi2 ? i : bi), 0);
  assert.equal(expected[argmin][0], 0.20, `slice argmin at nu=${expected[argmin][0]}`);
});

test("SNe echo the exact background degeneracy for the conserved variant", () => {
  // SNe measure background distances only, so profiled chi2 AND offset are
  // invariant under the twin map (nu, Om) -> (0, Om/(1-nu)). At the
  // three points below the measured differences are exactly 0.0
  // (max |dChi2| = max |dOffset| = 0, 2026-11-09 measurement — the
  // twin evaluation reuses identical floating-point paths), but the
  // assertion threshold is the 1e-10 quadrature floor, NOT 0: an
  // integrator change that introduced a sub-1e-10 deviation should
  // pass, while a broken twin map (deviation >> 1e-10) fails.
  for (const [nu, om] of [[0.05, 0.30], [-0.08, 0.33], [0.1, 0.27]]) {
    const moved = sne.sneChi2Profiled(nu, om);
    const reference = sne.sneChi2Profiled(0, om / (1 - nu));
    assert.ok(
      Math.abs(moved.chi2 - reference.chi2) < 1e-10,
      `chi2(${nu}, ${om}) = ${moved.chi2} vs LCDM twin ${reference.chi2}`,
    );
    assert.ok(Math.abs(moved.offset - reference.offset) < 1e-10);
  }
});

test("SneCompilation rejects non-symmetric covariance", () => {
  const bad = {
    name: "nonsym-test",
    points: [{ z: 0.1, mu: 38 }, { z: 0.5, mu: 42 }],
    covariance: [[0.01, 0.005], [0.001, 0.02]],
  };
  assert.throws(() => sne.sneChi2Profiled(0, 0.3, "conserved", bad), /covariance not symmetric/);
});

test("SNe entry points fail closed on bad parameters and malformed compilations", () => {
  assert.throws(() => sne.sneChi2Profiled(0, 1), /0 < omega_m0 < 1/);
  assert.throws(() => sne.sneChi2Profiled(0, 0), /0 < omega_m0 < 1/);
  assert.throws(() => sne.sneChi2Profiled(0, 1.2), /0 < omega_m0 < 1/);
  assert.throws(() => sne.sneChi2Profiled(Number.NaN, 0.3), /finite nu < 1/);
  // Both variants divide by (1 - nu): nu >= 1 must throw, not NaN through.
  assert.throws(() => sne.sneChi2Profiled(1, 0.3), /nu < 1/);
  assert.throws(() => sne.sneChi2Profiled(1.5, 0.3, "exchange"), /nu < 1/);
  assert.throws(() => sne.sneChi2AtOffset(0, 0.3, Number.NaN), /finite offset/);
  // Physical-range and variant-string validation: |nu| > 0.5 and typo'd
  // variants throw instead of returning NaN / the wrong background.
  // |nu| <= 0.5 binds EXCHANGE only; conserved is algebraic for nu < 1.
  assert.throws(() => sne.sneChi2Profiled(-100, 0.3, "exchange"), /\|nu\| <= 0.5/);
  assert.ok(Number.isFinite(sne.sneChi2Profiled(-2, 0.3, "conserved").chi2));
  assert.throws(() => sne.sneChi2Profiled(0, 0.3, "Exchange"), /variant must be/);
  assert.throws(() => sne.sneChi2Profiled(0, 0.3, "exchange "), /variant must be/);
  // Degenerate axes ignore (do not validate) their step counts, matching
  // baoScanBest: steps 0/5000 on a min === max axis evaluate once.
  const degenerate = sne.sneScanBest({
    nuMin: 0, nuMax: 0, nuSteps: 0, omMin: 0.3, omMax: 0.3, omSteps: 5000,
  });
  assert.ok(Number.isFinite(degenerate.chi2));
  // ...but non-degenerate axes enforce per-axis and product caps.
  assert.throws(
    () => sne.sneScanBest({ nuMin: 0, nuMax: 0.1, nuSteps: 0, omMin: 0.3, omMax: 0.3, omSteps: 1 }),
    /nuSteps must be an integer in \[1, 1000\]/,
  );
  assert.throws(
    () => sne.sneScanBest({ nuMin: 0, nuMax: 0.1, nuSteps: 5000, omMin: 0.3, omMax: 0.3, omSteps: 1 }),
    /nuSteps must be an integer in \[1, 1000\]/,
  );
  assert.throws(
    () => sne.sneScanBest({ nuMin: -0.1, nuMax: 0.1, nuSteps: 200, omMin: 0.2, omMax: 0.45, omSteps: 200, allowLargeScan: true }),
    /20000-cell hard cap/,
  );
  // Two-tier bound: above the 5000-cell default cap an explicit
  // opt-in is required (eager validation — sneScanRows throws at
  // construction, before any cell runs).
  assert.throws(
    () => sne.sneScanRows({ nuMin: -0.1, nuMax: 0.1, nuSteps: 30, omMin: 0.2, omMax: 0.45, omSteps: 200 }),
    /5000-cell default cap/,
  );
  const rows = sne.sneScanRows({ nuMin: -0.1, nuMax: 0.1, nuSteps: 30, omMin: 0.2, omMax: 0.45, omSteps: 200, allowLargeScan: true });
  assert.ok(Number.isFinite(rows.next().value.chi2), "opt-in large scan must construct and yield");
  assert.throws(
    () => sne.sneScanBest({ nuMin: Number.NaN, nuMax: 0, nuSteps: 1, omMin: 0.3, omMax: 0.3, omSteps: 1 }),
    /bounds must be finite/,
  );
  const malformed = {
    name: "malformed-test",
    points: [{ z: 0.1, mu: 38 }, { z: 0.5, mu: 42 }],
    covariance: [[0.01, 0], [0]], // ragged: not 2x2
  };
  assert.throws(() => sne.sneChi2Profiled(0, 0.3, "conserved", malformed), /covariance must be 2x2/);
  // Validation ORDER: shape and finiteness are checked before symmetry,
  // so a ragged matrix names its shape error (never a raw TypeError)
  // and a NaN entry is caught instead of slipping the symmetry compare.
  const shortRows = {
    name: "short-rows-test",
    points: [{ z: 0.1, mu: 38 }, { z: 0.5, mu: 42 }],
    covariance: [[0.01, 0.001]], // one row for two points
  };
  assert.throws(
    () => sne.sneChi2Profiled(0, 0.3, "conserved", shortRows),
    (err) => err instanceof RangeError && /covariance must be 2x2/.test(err.message),
  );
  const nanCov = {
    name: "nan-test",
    points: [{ z: 0.1, mu: 38 }, { z: 0.5, mu: 42 }],
    covariance: [[0.01, Number.NaN], [Number.NaN, 0.02]],
  };
  assert.throws(() => sne.sneChi2Profiled(0, 0.3, "conserved", nanCov), /covariance entry \[0\]\[1\] is not finite/);
  // Direct unit-prediction calls validate the whole compilation,
  // covariance included, before producing otherwise-plausible q values.
  assert.throws(
    () => sne.sneUnitPredictions(0, 0.3, "conserved", shortRows),
    (err) => err instanceof RangeError && /covariance must be 2x2/.test(err.message),
  );
  assert.throws(
    () => sne.sneUnitPredictions(0, 0.3, "conserved", nanCov),
    /covariance entry \[0\]\[1\] is not finite/,
  );
  // Direct unit-prediction calls validate points too (no -Infinity from z=0).
  const badPoints = {
    name: "bad-points-test",
    points: [{ z: 0, mu: 38 }],
    covariance: [[0.01]],
  };
  assert.throws(() => sne.sneUnitPredictions(0, 0.3, "conserved", badPoints), /0 < z <= 1e3/);
});

test("sneScanRows yields per-nu bests whose minimum is sneScanBest; BAO+SNe combine", () => {
  const opts = { nuMin: -0.05, nuMax: 0.05, nuSteps: 4, omMin: 0.25, omMax: 0.4, omSteps: 10, variant: "exchange" };
  const rows = [...sne.sneScanRows(opts)];
  assert.equal(rows.length, 5, "one yielded best per nu slice");
  rows.forEach((r, i) => assert.ok(Math.abs(r.nu - [-0.05, -0.025, 0, 0.025, 0.05][i]) < 1e-12, `row ${i} nu=${r.nu}`));
  assert.equal(rows[rows.length - 1].nu, 0.05, "last node is exactly the validated endpoint");
  const best = sne.sneScanBest(opts);
  const rowMin = rows.reduce((a2, b2) => (b2.chi2 < a2.chi2 ? b2 : a2));
  assert.equal(rowMin.chi2, best.chi2);
  assert.equal(rowMin.nu, best.nu);
  assert.equal(rowMin.omega_m0, best.omega_m0);
  // Eager validation: bad opts throw before any iteration.
  assert.throws(() => sne.sneScanRows({ ...opts, nuSteps: 0 }), /nuSteps must be/);
  // Integration point: the SNe block composes with the BAO block as a
  // plain chi2 sum at shared (nu, Om) — the shape a joint profiler
  // consumes (exercised by the #2391 guards at the top of the stack).
  const joint = (nu, om) =>
    bao.baoChi2Profiled(nu, om, "conserved").chi2 + sne.sneChi2Profiled(nu, om, "conserved").chi2;
  const baoAtBest = bao.baoChi2Profiled(best.nu, best.omega_m0, "conserved").chi2;
  const sneAtBest = sne.sneChi2Profiled(best.nu, best.omega_m0, "conserved").chi2;
  const atBest = joint(best.nu, best.omega_m0);
  assert.ok(Number.isFinite(atBest));
  assert.ok(
    Math.abs(atBest - (baoAtBest + sneAtBest)) <= 1e-9,
    `joint chi2 ${atBest} != BAO ${baoAtBest} + SNe ${sneAtBest} at the same point`,
  );
  assert.ok(atBest >= baoAtBest && atBest >= sneAtBest, "joint chi2 must be at least either block");
});

test("Union3 digests come from the shared UNION3_UPSTREAM constants", () => {
  // Single source of truth: sne.ts exports UNION3_UPSTREAM; this test holds
  // the literals independently, the verifier script imports the constants
  // from the built module, and the python prototype carries its own map.
  const { readFileSync } = require("node:fs");
  const pin = sne.UNION3_UPSTREAM;
  assert.equal(pin.commit, "61d96434cafc2770928322c38e5a750e686368ae");
  assert.equal(pin.lcparamSha256, "a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7");
  assert.equal(pin.covmatSha256, "64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146");
  // Parse the prototype's structured SHA256 map (not a substring grep):
  // reformatting the python file must not break this test.
  const proto = readFileSync(join(root, "tests/prototypes/proto-union3.py"), "utf8");
  const protoMap = {};
  for (const m of proto.matchAll(/"([^"]+\.txt)"\s*:\s*"([0-9a-f]{64})"/g)) protoMap[m[1]] = m[2];
  assert.equal(protoMap[pin.lcparamFile], pin.lcparamSha256, "proto lcparam digest drift");
  assert.equal(protoMap[pin.covmatFile], pin.covmatSha256, "proto covmat digest drift");
  // The standalone verifier runs as its own CI step (`npm run
  // verify:union3`); do not spawn its nested tsc build from this unit
  // test. Entry-by-entry fixture equality is asserted independently
  // in the next test using this suite's already-built module.
});

test("embedded Union3 tables match the committed upstream fixtures entry by entry (offline)", () => {
  // The fixtures are the upstream files at the pinned commit, committed so
  // this comparison runs in CI without network. Their digests must equal
  // UNION3_UPSTREAM (proves fixture==upstream at capture; refresh with
  // `node scripts/verify-union3-data.cjs --online`), and every embedded
  // entry must equal the parsed fixture entry exactly.
  const { readFileSync } = require("node:fs");
  const { createHash } = require("node:crypto");
  const pin = sne.UNION3_UPSTREAM;
  const files = [
    ["union3_lcparam_full.txt", pin.lcparamSha256],
    ["union3_mag_covmat.txt", pin.covmatSha256],
  ];
  const texts = {};
  for (const [name, digest] of files) {
    const buf = readFileSync(join(root, "tests", "fixtures", name));
    assert.equal(createHash("sha256").update(buf).digest("hex"), digest, `${name} digest drifted`);
    texts[name] = buf.toString("utf8");
  }
  const { parseLcparam, parseCovmat } = require(join(root, "scripts", "union3-parse.cjs"));
  const points = parseLcparam(texts["union3_lcparam_full.txt"]);
  assert.equal(points.length, sne.UNION3_POINTS.length);
  points.forEach((p, i) => {
    assert.equal(sne.UNION3_POINTS[i].z, p.z, `z[${i}]`);
    assert.equal(sne.UNION3_POINTS[i].mu, p.mu, `mu[${i}]`);
  });
  const cov = parseCovmat(texts["union3_mag_covmat.txt"]);
  const n = cov.length;
  assert.equal(n, sne.UNION3_POINTS.length);
  cov.flat().forEach((v, k) => {
    assert.equal(sne.UNION3_COVARIANCE[Math.floor(k / n)][k % n], v, `cov[${Math.floor(k / n)}][${k % n}]`);
  });
});

test("embedded Union3 tables match their canonical serialization hash (offline guard)", () => {
  // CI-checkable integrity guard for all 22 + 484 entries without network.
  // NOTE: this hash is computed from the embedded data itself — it catches
  // accidental edits, not a consistently-replicated transcription error.
  // Upstream equality rests on scripts/verify-union3-data.cjs (network,
  // recorded run in its header) plus the published-Om cross-check above.
  const { createHash } = require("node:crypto");
  const canonical =
    JSON.stringify(sne.UNION3_POINTS) + "|" +
    sne.UNION3_COVARIANCE.map((r) => r.join(",")).join(";");
  assert.equal(
    createHash("sha256").update(canonical).digest("hex"),
    sne.UNION3_UPSTREAM.canonicalSha256,
  );
  // ...and the exported constant itself is pinned literally here, so
  // editing the constant to match edited data still fails.
  assert.equal(
    sne.UNION3_UPSTREAM.canonicalSha256,
    "64aefcc4d996c7ad257a25cebc522c4028229038ae4aba66298411abb8bab529",
  );
});

test("SNe chi2 fails closed on non-SPD covariance and never mutates caller state", () => {
  const singular = {
    name: "singular-test",
    points: [{ z: 0.1, mu: 38 }, { z: 0.5, mu: 42 }],
    covariance: [[1, 1], [1, 1]], // rank 1: not positive definite
  };
  assert.throws(() => sne.sneChi2Profiled(0, 0.3, "conserved", singular), /not SPD|non-positive pivot/);
  // Snapshot semantics: the caller's object is neither frozen nor mutated.
  const caller = {
    name: "caller-owned",
    points: [{ z: 0.1, mu: 38.0 }, { z: 0.5, mu: 42.1 }, { z: 1.0, mu: 44.2 }],
    covariance: [[0.01, 0, 0], [0, 0.04, 0], [0, 0, 0.01]],
  };
  const before = sne.sneChi2Profiled(0, 0.3, "conserved", caller).chi2;
  assert.ok(!Object.isFrozen(caller) && !Object.isFrozen(caller.points[0]));
  caller.points[0].mu = 99; // caller mutation after first use...
  const after = sne.sneChi2Profiled(0, 0.3, "conserved", caller).chi2;
  assert.equal(after, before, "post-first-use mutation must not affect results (snapshot)");
});

test("sneScanBest probes both bounds on a non-degenerate nu axis", () => {
  // nuSteps are intervals: [-0.05, +0.10] with 3 steps probes exactly
  // {-0.05, 0, +0.05, +0.10}; the argmin must equal the best slice value.
  const scan = sne.sneScanBest({
    nuMin: -0.05, nuMax: 0.10, nuSteps: 3,
    omMin: 0.30, omMax: 0.40, omSteps: 4,
    variant: "exchange",
  });
  const nodes = [-0.05, 0, 0.05, 0.10];
  assert.ok(
    nodes.some((n) => Math.abs(scan.nu - n) < 1e-12),
    `best nu ${scan.nu} is not a grid node`,
  );
  let sliceBest = Infinity;
  for (const nu of nodes) {
    const slice = sne.sneScanBest({
      nuMin: nu, nuMax: nu, nuSteps: 1,
      omMin: 0.30, omMax: 0.40, omSteps: 4,
      variant: "exchange",
    });
    sliceBest = Math.min(sliceBest, slice.chi2);
  }
  assert.ok(
    Math.abs(scan.chi2 - sliceBest) < 1e-9,
    `2D scan best ${scan.chi2} vs per-node slices ${sliceBest}`,
  );
});

test("compilation-generic path: synthetic compilation matches hand-computed profile", () => {
  // Diagonal covariance, weights w = 1/sigma^2: the analytic profile is
  // offset_hat = sum w (mu - q) / sum w, chi2 = sum w (mu - q - offset)^2.
  // q itself comes from sneUnitPredictions (validated against Union3 and
  // the prototype elsewhere); this test pins the generic profiling algebra,
  // dimension handling, and per-compilation Cholesky caching.
  const synth = {
    name: "synthetic-3pt",
    points: [
      { z: 0.1, mu: 38.0 },
      { z: 0.5, mu: 42.0 },
      { z: 1.0, mu: 44.0 },
    ],
    covariance: [
      [0.01, 0, 0],
      [0, 0.04, 0],
      [0, 0, 0.01],
    ],
  };
  const weights = [100, 25, 100];
  const q = sne.sneUnitPredictions(0, 0.3, "conserved", synth);
  const r0 = synth.points.map((p, i) => p.mu - q[i]);
  const expectedOffset =
    r0.reduce((s, r, i) => s + weights[i] * r, 0) / weights.reduce((s, w) => s + w, 0);
  const expectedChi2 = r0.reduce((s, r, i) => s + weights[i] * (r - expectedOffset) ** 2, 0);
  const prof = sne.sneChi2Profiled(0, 0.3, "conserved", synth);
  assert.ok(Math.abs(prof.offset - expectedOffset) < 1e-12, `offset ${prof.offset} vs ${expectedOffset}`);
  assert.ok(Math.abs(prof.chi2 - expectedChi2) < 1e-10, `chi2 ${prof.chi2} vs ${expectedChi2}`);
  assert.ok(
    Math.abs(sne.sneChi2AtOffset(0, 0.3, prof.offset, "conserved", synth) - prof.chi2) < 1e-10,
  );
  // Embedded tables are frozen against cache poisoning.
  assert.ok(Object.isFrozen(sne.UNION3_POINTS) && Object.isFrozen(sne.UNION3_COVARIANCE[0]));
});

test("exchange variant: Union3 profile is shape-sensitive but shallow", () => {
  // Prototype: slice bests nu=-0.05 -> 24.73, 0 -> 23.96, +0.10 -> 22.93.
  // Unlike the conserved variant the profile is not flat, but SNe alone
  // give only ~1-2 chi2 units of leverage: Om absorbs most of the shape.
  const slice = (nu) => sne.sneScanBest({
    nuMin: nu, nuMax: nu, nuSteps: 1, omMin: 0.20, omMax: 0.45, omSteps: 50,
    variant: "exchange",
  });
  const atZero = slice(0);
  const atPlus = slice(0.10);
  const atMinus = slice(-0.05);
  assert.ok(Math.abs(atZero.chi2 - 23.96) < 0.05, `exchange slice(0) = ${atZero.chi2}`);
  assert.ok(
    atZero.chi2 - atPlus.chi2 > 0.5,
    `exchange slice(+0.10) must improve on nu=0 (dChi2 = ${atZero.chi2 - atPlus.chi2})`,
  );
  assert.ok(
    atMinus.chi2 - atZero.chi2 > 0.3,
    `exchange slice(-0.05) must worsen vs nu=0 (dChi2 = ${atMinus.chi2 - atZero.chi2})`,
  );
  assert.ok(
    atZero.chi2 - atPlus.chi2 < 3,
    "SNe-only exchange leverage must stay shallow (no standalone nu detection)",
  );
});

// Shared whitepaper-guard helpers (one definition for all four guard
// tests below, so note loading, normalization, and section
// boundaries cannot drift per test).
const wpRead = (rel) => readFileSync(join(root, rel), "utf8");
const wpNote = () => wpRead("whitepaper/reproduction-note.md");
const wpNorm = (s) => s.replace(/\s+/g, " ").trim();
const wpSectionOf = (text, level, prefix) => {
  const marker = `${"#".repeat(level)} `;
  const hits = text
    .split(new RegExp(`^${marker.replace(/#/g, "\\#")}`, "m"))
    .filter((part) => part.startsWith(prefix) && /[.\s]/.test(part[prefix.length] ?? ""));
  assert.equal(hits.length, 1, `note ${marker.trim()} section ${prefix}: expected exactly one boundary-matched heading, found ${hits.length}`);
  return hits[0];
};

test("whitepaper section 4 digests match the independently recorded digests per source", () => {
  // Per-source exact pins. This test holds the full 64-hex literals
  // independently; the note must quote both pairs in full (section 4),
  // and each code header must pin its own source's FULL digest on a
  // labelled line. What makes the literals UPSTREAM digests (rather
  // than hashes of whatever bytes are committed) is the recorded
  // `verify:desi --online` / `verify:union3 --online` runs in
  // whitepaper/online-verification-2026-11-10.md (dated commands,
  // upstream commits, stdout, and exit codes), which byte-compare
  // fresh downloads from the pinned upstream commits
  // against these fixtures; this guard's job is narrower — note,
  // headers, manifest and fixtures must all name the SAME value, so
  // any single-point edit or fixture regeneration fails here even
  // though upstream equality itself is proven by the online runs.
  const EXPECTED = {
    desiMean: "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585",
    desiCov: "252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509",
    union3Lcparam: "a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7",
    union3Covmat: "64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146",
  };
  // Tie the literals to every recorded source (no copy can drift
  // silently): Union3 against sne.UNION3_UPSTREAM; DESI against the
  // retrieval-time manifest AND the fixture bytes. Rewriting a
  // fixture alone fails the manifest tie; rewriting both fails the
  // literal above and the recorded online verification.
  assert.equal(EXPECTED.union3Lcparam, sne.UNION3_UPSTREAM.lcparamSha256);
  assert.equal(EXPECTED.union3Covmat, sne.UNION3_UPSTREAM.covmatSha256);
  const { createHash } = require("node:crypto");
  const sha = (rel) => createHash("sha256").update(readFileSync(join(root, rel))).digest("hex");
  assert.equal(EXPECTED.desiMean, sha("tests/fixtures/desi_gaussian_bao_ALL_GCcomb_mean.txt"));
  assert.equal(EXPECTED.desiCov, sha("tests/fixtures/desi_gaussian_bao_ALL_GCcomb_cov.txt"));
  const manifest = JSON.parse(readFileSync(join(root, "tests/fixtures/desi-manifest.json"), "utf8"));
  const manifestDigests = JSON.stringify(manifest);
  assert.ok(manifestDigests.includes(EXPECTED.desiMean), "desi-manifest.json does not record the mean digest");
  assert.ok(manifestDigests.includes(EXPECTED.desiCov), "desi-manifest.json does not record the cov digest");
  const note = wpNote();
  // Scan ONLY the section-4 block (from its heading to the next
  // same-level heading): a hex-looking string elsewhere in the note is
  // not a digest claim. Boundary-anchored so a longer hex run cannot
  // masquerade as a digest; offenders are named in the message.
  const sec4 = wpSectionOf(note, 2, "4");
  const noteDigests = new Set(sec4.match(/\b[0-9a-f]{64}\b/g) ?? []);
  const quotedExpected = [EXPECTED.desiMean, EXPECTED.desiCov, EXPECTED.union3Lcparam, EXPECTED.union3Covmat];
  const unexpected = [...noteDigests].filter((d) => !quotedExpected.includes(d));
  const missing = quotedExpected.filter((d) => !noteDigests.has(d));
  assert.ok(
    unexpected.length === 0 && missing.length === 0,
    `section 4 must quote exactly the DESI + Union3 digest pairs (unexpected: ${unexpected.join(", ") || "none"}; missing: ${missing.join(", ") || "none"})`,
  );
  // Each header pin must sit on its own labelled line (a swapped pair or
  // a pin duplicated for the wrong file fails), exactly once per file.
  const pinOnLine = (text, pattern, expected, rel) => {
    const m = [...text.matchAll(pattern)];
    assert.ok(m.length >= 1, `${rel}: expected at least one labelled pin matching ${pattern}, found 0`);
    for (const hit of m) {
      assert.equal(hit[1], expected, `${rel}: matched digest ${hit[1]} != expected digest ${expected} (swapped?)`);
    }
  };
  // Headers on the unified stack carry FULL digests, with the label and
  // digest wrapped across comment lines; normalize comment whitespace
  // before matching so the labelled-pin check is wrap-insensitive.
  // The join loop runs to a fixed point (bounded at 64 passes so a
  // pathological file cannot spin), so arbitrarily deep wrapping of a
  // 64-hex digest across comment lines still rejoins.
  const flat = (text) => {
    let out = text;
    for (let i = 0; i < 64; i++) {
      const next = out.replace(/([0-9a-f]{8,})[ \t]*\n[ \t]*(?:\/\/|\*)[ \t]*([0-9a-f])/g, "$1$2");
      if (next === out) break;
      out = next;
    }
    return out.replace(/[ \t]*\n[ \t]*(?:\/\/|\*)[ \t]*/g, " ");
  };
  // Whole-file flatten (not a fixed 120-line prefix): header
  // refactors that push a pin past any fixed window must not make
  // it invisible to this guard. pinOnLine asserts each pin is
  // found exactly once, so "not found" fails named, not silently.
  const headerOf = (rel) => flat(wpRead(rel));
  const baoHeader = headerOf("src/lib/physics/bao.ts");
  const sneHeader = headerOf("src/lib/physics/sne.ts");
  pinOnLine(baoHeader, /desi_gaussian_bao_ALL_GCcomb_mean\.txt = ([0-9a-f]{64})/g, EXPECTED.desiMean, "bao.ts");
  pinOnLine(baoHeader, /desi_gaussian_bao_ALL_GCcomb_cov\.txt = ([0-9a-f]{64})/g, EXPECTED.desiCov, "bao.ts");
  pinOnLine(sneHeader, /lcparam_full\.txt sha256 ([0-9a-f]{64})/g, EXPECTED.union3Lcparam, "sne.ts");
  pinOnLine(sneHeader, /mag_covmat\.txt sha256 ([0-9a-f]{64})/g, EXPECTED.union3Covmat, "sne.ts");
  // Pin-set completeness: cmb.ts/fsigma8.ts currently carry no data-file
  // digests; if one is ever added there, extend this guard deliberately.
  for (const rel of ["src/lib/physics/cmb.ts", "src/lib/physics/fsigma8.ts"]) {
    const found = wpRead(rel).match(/\b[0-9a-f]{64}\b/g) ?? [];
    for (const d of found) {
      assert.ok(quotedExpected.includes(d), `${rel} carries unregistered digest ${d.slice(0, 12)}…; extend the guard deliberately`);
    }
  }
});

test("whitepaper quoted regression case names exist in the suite", () => {
  // Mirror of the digest guard for prose: every regression case name the
  // note quotes must be an ACTUAL test title in this suite. Titles are
  // extracted with /^test\("([^"]+)"/gm into a Set and membership is
  // exact — string literals inside this test cannot satisfy it (only
  // /^test(...)/ declarations are indexed), and a prefix of an
  // unrelated title does not pass.
  const note = wpNote();
  const suite = wpRead("tests/physics-regression.test.cjs");
  const titles = new Set(
    [...suite.matchAll(/^\s*test(?:\.\w+)?\((['"`])([\s\S]*?)\1/gm)].map((m) => m[2].replace(/\s+/g, " ").trim()),
  );
  assert.ok(titles.size >= 50, `title extractor indexed only ${titles.size} titles (grammar: test("...") declarations)`);
  // Bounded captures (no newline, <= 160 chars): an unbalanced quote
  // in prose must not swallow a long span into a bogus "case name".
  const quoted = new Set([...note.matchAll(/cases?\s+"([^"\n]{1,160})"/g)].map((m) => wpNorm(m[1])));
  // Paired citations: cases "A" and "B" — capture B as well (the pair
  // may wrap across lines between the two quoted names, but each name
  // itself stays on one line, as written in the note).
  for (const m of note.matchAll(/cases\s+"([^"\n]{1,160})"\s+and\s+"([^"\n]{1,160})"/gs)) quoted.add(wpNorm(m[2]));
  assert.ok(quoted.size >= 4, `expected >=4 quoted case names, found ${quoted.size}`);
  // Explicit load-bearing citations: every case name the note's
  // argument leans on is REQUIRED to be quoted (phrase-inference
  // above could silently lose one on a prose rewording; this list
  // cannot). Extend deliberately when the note cites a new case.
  const REQUIRED_QUOTED = [
    "background degeneracy: BAO chi2 invariant under the (nu,Om)->(0,Om/(1-nu)) twin map",
    "SNe echo the exact background degeneracy for the conserved variant",
    "joint BAO+CMB breaks the background degeneracy on nu",
    "CMB-anchored growth at equal amplitude: no amplitude teeth remain",
    "growth under the twin map at equal primordial amplitude: D1 ratio is aStart-invariant",
  ];
  for (const name of REQUIRED_QUOTED) {
    assert.ok(quoted.has(name), `note no longer quotes load-bearing case "${name}"`);
    assert.ok(titles.has(name), `required case "${name}" missing from suite`);
  }
  for (const name of quoted) {
    assert.ok(
      titles.has(name),
      `quoted case "${name}" is not an exact test title in the suite (renamed or deleted?)`,
    );
  }
});


test("whitepaper sections 6.1/6.2/4 numbers match live-computed values", () => {
  // 6.1 has no golden file; instead its quoted numbers are tied here
  // to live computations (the same quantities other tests pin), so
  // prose drift fails the suite.
  // RUNTIME BUDGET (deliberate, founder policy: oracles stay in the
  // default suite): this guard live-recomputes ~10 joint profiles,
  // a 250-step BAO scan and nine 250-step SNe slices — measured
  // measured 11.9 s in isolation (2026-11-10, a GAL Runtime workstation)
  // under the suite command; the golden transcript tests remain the dominant suite cost.
  // A slow-lane split would let exactly the drifts this guard
  // exists to catch merge unseen, so it stays in-suite under the
  // gate job's 20-minute bound.
  const note = wpNote();
  // Section-scoped text: literals must match inside their OWN
  // section, not anywhere in the note.
  const sec61 = wpSectionOf(note, 3, "6.1");
  const sec62 = wpSectionOf(note, 3, "6.2");
  const sec63 = wpSectionOf(note, 3, "6.3");
  // Tolerant numeric claim matcher: extract the number following a
  // claim-shaped pattern and compare VALUES (copyedits to spacing
  // or wording around the number do not break the guard; a changed
  // number does).
  const claimNum = (text, re, label) => {
    const m = re.exec(text);
    assert.ok(m, `note claim not found: ${label}`);
    return Number(m[1]);
  };
  // BAO LCDM reference fit.
  const baoBest = bao.baoScanBest({ nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.2, omMax: 0.45, omSteps: 250 });
  assert.ok(Number.isFinite(baoBest.chi2), "single-nu scan must return a finite chi2");
  assert.ok(Math.abs(baoBest.omega_m0 - 0.297) < 0.002 && Math.abs(baoBest.chi2 - 10.27) < 0.01,
    `BAO LCDM (${baoBest.omega_m0}, ${baoBest.chi2}) vs note (0.297, 10.27)`);
  // Joint BAO+CMB profile (refined minima): ONE scan, argmin and
  // costs asserted from it — the minimum location is established
  // over the scanned set, not inferred from two point comparisons.
  const grid = { omMin: 0.27, omMax: 0.34, omSteps: 14, hMin: 0.64, hMax: 0.72, hSteps: 8, wbMin: 0.0214, wbMax: 0.0234, wbSteps: 4 };
  const scanNus = [-0.04, -0.02, -0.01, 0, 0.02, 0.04];
  const scan = scanNus.map((nu) => ({ nu, chi2: cmb.jointProfileAtNu(nu, grid).chi2 }));
  const at = (nu) => scan.find((r) => r.nu === nu).chi2;
  const j0 = at(0);
  const d02 = at(0.02) - j0;
  const d04 = at(0.04) - j0;
  const scanMin = scan.reduce((b, r) => (r.chi2 < b.chi2 ? r : b), scan[0]);
  // Flat bottom: measured refined values are 10.43 @ -0.01,
  // 12.14 @ -0.02 — the argmin over the scanned set must land in
  // [-0.02, -0.01] (the note's stated range), with the bottom
  // value in the measured band (ONE pair of constants, used by
  // both the predicate and its message).
  const FLAT_BOT_LO = 10.35;
  const FLAT_BOT_HI = 12.20;
  assert.ok(scanMin.nu === -0.02 || scanMin.nu === -0.01, `joint argmin at nu=${scanMin.nu} (note: -0.02..-0.01)`);
  assert.ok(scanMin.chi2 > FLAT_BOT_LO && scanMin.chi2 < FLAT_BOT_HI,
    `refined joint min ${scanMin.chi2} outside measured band (${FLAT_BOT_LO}, ${FLAT_BOT_HI})`);
  // The note's two-sided rise at |nu| = 0.04, live-tied (refined
  // values on THIS JOINT_GRID-equivalent grid; dChi2 vs the flat
  // bottom, and chi2(0) tied to the note's 14.97 literal):
  assert.ok(at(-0.04) - scanMin.chi2 > 10, `joint dChi2(-0.04 vs min)=${at(-0.04) - scanMin.chi2} (note: >10 rise)`);
  assert.ok(Math.abs(claimNum(sec61, /`χ²\(ν = 0\) = ([0-9.]+)`/, "6.1 chi2(0)") - j0) < 0.05,
    `note chi2(0) vs live refined ${j0}`);
  assert.ok(j0 - scanMin.chi2 < 5, `chi2(0)-min = ${j0 - scanMin.chi2} must stay inside systematics (< 5)`);
  assert.ok(Math.abs(d02 - 28) < 2, `joint dChi2(+0.02)=${d02} vs note ~+28`);
  assert.ok(
    Math.abs(claimNum(sec61, /Δχ² ≈ \+(\d+(?:\.\d+)?)` relative/, "6.1 +0.02 cost") - d02) < 2,
    "note 6.1 +0.02 cost number drifted from live value",
  );
  // Anchored-growth cost at nu=+0.05 under EQUAL PRIMORDIAL
  // AMPLITUDE (note: ~+0.8; the ~+25 figure of the old
  // D(aStart)=aStart convention is retracted in the note and
  // must not reappear as a live claim):
  const anchoredDelta = fsigma8.fsigma8Chi2Anchored(0.05, 0.3).chi2 - fsigma8.fsigma8Chi2Anchored(0, 0.3).chi2;
  assert.ok(Math.abs(anchoredDelta - 0.785) <= 0.15, `anchored growth dChi2 ${anchoredDelta} vs 0.785`);
  const anchoredDeltaNeg = fsigma8.fsigma8Chi2Anchored(-0.05, 0.3).chi2 - fsigma8.fsigma8Chi2Anchored(0, 0.3).chi2;
  assert.ok(anchoredDeltaNeg > 0 && anchoredDeltaNeg < 1, `anchored growth dChi2(-0.05) = ${anchoredDeltaNeg} (sub-unity both signs)`);
  // The note's own number compared against the LIVE value (not a
  // re-hardcoded centre), at the tighter 0.15 band:
  assert.ok(Math.abs(claimNum(sec61, /costing only\s+`Δχ² ≈ \+([0-9.]+)`/, "anchored growth cost") - anchoredDelta) < 0.15,
    "note anchored-growth number drifted from the live value");
  // Section 6.2 numbers, recomputed live:
  // Exclusions: library default (exchange has no twin exclusion,
  // so a correct scan excludes nothing — asserted, no opt-out).
  // Tie: the exchange BAO profile is genuinely flat near its
  // minimum at this resolution. The measured slices within the
  // default 0.05 chi2 tie tolerance are nu = +0.015, +0.020 and
  // +0.025, so the guard asserts membership in that documented
  // tie window and chi2 -- never a unique best-fit nu.
  const baoEx = bao.baoScanBest({ nuMin: -0.1, nuMax: 0.1, nuSteps: 40, omMin: 0.15, omMax: 0.5, omSteps: 350, variant: "exchange", allowTiedArgmin: true });
  assert.equal(baoEx.excludedCells, 0, `exchange scan excluded ${baoEx.excludedCells} cells unexpectedly`);
  assert.equal(baoEx.argminIsTie, true, "exchange scan tie must be reported (flat profile), not hidden");
  assert.ok(Math.abs(baoEx.chi2 - 9.71) < 0.05, `BAO exchange chi2=${baoEx.chi2} vs note 9.71`);
  assert.ok(
    baoEx.nu >= 0.015 - 1e-12 && baoEx.nu <= 0.025 + 1e-12,
    `BAO exchange returned nu=${baoEx.nu} outside the documented tie window [+0.015, +0.025]`,
  );
  assert.ok(
    /tie window\s+`ν ∈ \[\+0\.015, \+0\.025]`/.test(sec62),
    "note 6.2 must document the BAO tie window instead of a unique best-fit nu",
  );
  // Section 6.2 slice literals DERIVED from the live values (no
  // second derivation): the note must quote each live slice
  // chi2 at 2 dp (token-bounded), and each live value must sit in
  // the shallow band the note describes.
  // PINNED reference table (values from the #2390 nine-slice test at
  // this stack level): live-vs-pinned — a real drift requires a
  // deliberate hand-edit here, which is the point of a pin.
  const expectedUnion3Slices = [
    [-0.10, 25.673], [-0.05, 24.730], [0.00, 23.959],
    [0.05, 23.362], [0.10, 22.935], [0.15, 22.669],
    [0.20, 22.578], [0.25, 22.648], [0.30, 22.882],
  ];
  const liveUnion3Slices = expectedUnion3Slices.map(([nu]) => {
    const s = sne.sneScanBest({ nuMin: nu, nuMax: nu, nuSteps: 1, omMin: 0.1, omMax: 0.6, omSteps: 250, variant: "exchange" });
    return { nu, chi2: s.chi2 };
  });
  liveUnion3Slices.forEach((s, i) => {
    const [nu, expectedChi2] = expectedUnion3Slices[i];
    assert.ok(s.chi2 > 20 && s.chi2 < 27, `Union3 slice nu=${nu}: ${s.chi2} outside the shallow band`);
    assert.ok(
      Math.abs(s.chi2 - expectedChi2) < 0.01,
      `Union3 slice nu=${nu}: live chi2 ${s.chi2} vs pinned ${expectedChi2}`,
    );
    const step = 0.01;
    const cands = [s.chi2 - step / 2, s.chi2, s.chi2 + step / 2].map((v) => v.toFixed(2));
    const hasLit = [...new Set(cands)].some((lit) => new RegExp(`(?<![\\d.])${lit.replace(".", "\\.")}(?![\\d])`).test(sec62));
    assert.ok(hasLit, `note 6.2 missing live Union3 slice literal for nu=${nu} (live ${s.chi2}, accepted ${[...new Set(cands)].join("/")})`);
  });
  const union3Argmin = liveUnion3Slices.reduce((best, s) => (s.chi2 < best.chi2 ? s : best), liveUnion3Slices[0]);
  assert.equal(union3Argmin.nu, 0.20, `Union3 live minimum moved to nu=${union3Argmin.nu}`);
  const union3At = (nu) => liveUnion3Slices.find((s) => s.nu === nu).chi2;
  assert.ok(
    union3At(0.20) < union3At(0.15) && union3At(0.20) < union3At(0.25) && union3At(0.25) < union3At(0.30),
    "Union3 ordering around +0.20 changed (0.20 must be minimum; +0.25 below +0.30)",
  );
  // Section 4 sound horizons at Planck parameters:
  const predP = early.distancePriorPredictions(0, 0.3153, 0.6736, 0.02237);
  assert.ok(Math.abs(predP.rsStarMpc - 144.42) < 0.05, `rs* ${predP.rsStarMpc} vs note 144.42`);
  assert.ok(Math.abs(predP.rdMpc - 147.05) < 0.05, `rd ${predP.rdMpc} vs note 147.05`);
  // Section 6.3 method systematics: ratio-anchored vs EH98-fit-at-
  // effective-densities r_s* at nu=+-0.01 (note: 154.56/153.83, 133.67/134.72):
  const wmP = 0.3153 * 0.6736 ** 2;
  for (const [nu, anchored, alt] of [[0.01, 154.56, 153.83], [-0.01, 133.67, 134.72]]) {
    const exP = early.exchangeDistancePriorPredictions(nu, 0.3153, 0.6736, 0.02237);
    const zsEx = early.zStarExchange(wmP, 0.02237, nu);
    const f = Math.pow(1 + zsEx, -3 * nu);
    const altRs = early.soundHorizonStarFitMpc(wmP * f, 0.02237 * f, nu);
    // Audit the actual composition. The note's alternative is the
    // EH98 fit at explicit effective densities
    // omega_eff = omega*(1+z*)^{-3nu}/(1-nu). Passing those
    // densities with nu=0 disables the fit's internal /(1-nu)
    // rescaling, so agreement proves -- not restates -- the
    // density arguments the nu != 0 call used.
    const wmEff = (wmP * f) / (1 - nu);
    const wbEff = (0.02237 * f) / (1 - nu);
    const altRsAtEffectiveDensities = early.soundHorizonStarFitMpc(wmEff, wbEff, 0);
    assert.ok(
      Math.abs(altRs - altRsAtEffectiveDensities) < 1e-9,
      `EH98 alternative ${altRs} vs explicit-effective-densities ${altRsAtEffectiveDensities} (wmEff=${wmEff}, wbEff=${wbEff})`,
    );
    assert.ok(Math.abs(exP.rsStarMpc - anchored) < 0.05, `anchored rs*(${nu}) ${exP.rsStarMpc} vs note ${anchored}`);
    assert.ok(Math.abs(altRs - alt) < 0.05, `EH98-eff rs*(${nu}) ${altRs} vs note ${alt}`);
    // Literals from the pinned centres (rounded once), as above.
    assert.ok(sec63.includes(anchored.toFixed(2)), `note 6.3 missing anchored rs* literal ${anchored.toFixed(2)}`);
    assert.ok(sec63.includes(alt.toFixed(2)), `note 6.3 missing EH98-eff rs* literal ${alt.toFixed(2)}`);
    // The note's derived percentage difference, recomputed live:
    const pct = Math.abs((exP.rsStarMpc / altRs - 1) * 100).toFixed(2);
    assert.ok(sec63.includes(`${pct}%`), `note 6.3 missing derived rs* percentage ${pct}% at nu=${nu}`);
  }
  assert.ok(d04 > claimNum(sec61, /more than `\+(\d+)`/, "6.1 +0.04 cost floor"), `joint dChi2(+0.04)=${d04} vs note floor`);
  // Anchored-growth amplitude chain quoted in the note.
  const moved = growth.solveGrowth({ nu: 0.05, omega_m0: 0.3, omega_lambda0: 0.7 });
  const twin = growth.solveGrowth({ nu: 0, omega_m0: 0.3 / 0.95, omega_lambda0: 1 - 0.3 / 0.95 });
  const ratio = moved.D1 / twin.D1;
  assert.ok(Math.abs(ratio - 1.00706) < 5e-4, `D1 ratio ${ratio} vs note 1.00706`);
  assert.ok(Math.abs(moved.D1 - 0.79383) < 5e-4, `D1(0.05,0.3)=${moved.D1} vs note 0.79383`);
  assert.ok(Math.abs(twin.D1 - 0.78827) < 5e-4, `D1_twin=${twin.D1} vs note 0.78827`);
  // Anchored sigma8 chain: anchor at the twin density x ratio.
  const chainSigma8 = fsigma8.planckSigma8AnchorFor(0.3 / 0.95) * ratio;
  assert.ok(Math.abs(chainSigma8 - 0.81619) < 0.002, `anchored sigma8 chain ${chainSigma8} vs 0.81619`);
  for (const lit of ["1.00706", "0.816"]) {
    assert.ok(sec61.includes(lit), `note 6.1 missing literal ${lit}`);
  }
  // Every number asserted above must ALSO be quoted in the note, with
  // the literal string derived from the live-computed value (not a
  // second derivation): a value that lives only in this test
  // cannot catch note drift.
  const mustQuote = (text, claimPattern, value, dp, label) => {
    // Windowed claim match: `claimPattern` anchors capture 1 at
    // the prose that makes this specific claim, so another equal
    // literal elsewhere in the section cannot satisfy it.
    // Rounding is exact: the captured literal must be the live
    // value's nearest dp rounding. An adjacent literal is allowed
    // only if the value is within 1e-9 of the dp rounding
    // boundary, where the nearest side is representation-sensitive.
    const m = claimPattern.exec(text);
    assert.ok(m, `note claim not found for ${label}: ${claimPattern}`);
    const step = 10 ** -dp;
    const scaled = value / step;
    const boundaryDistance = Math.abs(scaled - Math.floor(scaled) - 0.5) * step;
    const cands = boundaryDistance <= 1e-9
      ? [...new Set([value - step / 2, value, value + step / 2].map((v) => v.toFixed(dp)))]
      : [value.toFixed(dp)];
    assert.ok(
      cands.includes(m[1]),
      `note ${label} literal ${m[1]} != live ${value} (accepted ${cands.join("/")})`,
    );
  };
  mustQuote(sec61, /BAO: best `Ω_m = ([0-9.]+)`/, baoBest.omega_m0, 3, "BAO LCDM Om");
  mustQuote(sec61, /BAO: best `Ω_m = [0-9.]+`, `χ² = ([0-9.]+)`/, baoBest.chi2, 2, "BAO LCDM chi2");
  mustQuote(sec62, /with `χ²_min = ([0-9.]+)`/, baoEx.chi2, 2, "BAO exchange chi2");
  const sec4Text = wpSectionOf(note, 2, "4");
  mustQuote(sec4Text, /as ([0-9.]+) \/ [0-9.]+ Mpc/, predP.rsStarMpc, 2, "rs* at Planck");
  mustQuote(sec4Text, /as [0-9.]+ \/ ([0-9.]+) Mpc/, predP.rdMpc, 2, "rd at Planck");
  mustQuote(sec61, /ratio of ([0-9.]+)/, ratio, 5, "D1 ratio");
  mustQuote(sec61, /`D1\(ν=\+0\.05, Ω_m=0\.30\) = ([0-9.]+)`/, moved.D1, 5, "D1 model");
  mustQuote(sec61, /`D1_twin\(0, 0\.3158\) = ([0-9.]+)`/, twin.D1, 5, "D1 twin");
});

test("whitepaper section 6.3 numbers match the committed profile golden", () => {
  // The transcript in scripts/exchange-joint-profile.expected.txt is
  // the single source of truth (itself enforced against the profiler
  // by #2389's golden test). The note's pasted transcript must match
  // it line-skeleton-exact with numeric fields within 1e-9 relative:
  // low-order digits of the JSON/table move when parent numerics
  // change, so byte-verbatim would flake without any science drift.
  // (Generating environment: a GAL Runtime workstation, Node v24.21.0 — the
  // runtime record in README/note §6.3.)
  const note = wpNote();
  const golden = wpRead("scripts/exchange-joint-profile.expected.txt").trimEnd();
  {
    const labelled = (text) => text.trimEnd().split("\n").map((line) => ({
      skeleton: line.replace(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/gi, "#"),
      values: [...line.matchAll(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/gi)].map((m) => Number(m[0])),
    }));
    const gLines = labelled(golden);
    const nLines = labelled(note);
    const start = nLines.findIndex((l) => l.skeleton === gLines[0].skeleton);
    assert.ok(start >= 0, "note transcript first line not found");
    gLines.forEach((g, li) => {
      const nl = nLines[start + li];
      assert.ok(nl && nl.skeleton === g.skeleton, `note transcript line ${li} skeleton drifted from golden`);
      assert.equal(nl.values.length, g.values.length, `note transcript line ${li} value count drifted`);
      nl.values.forEach((v, vi) => {
        assert.ok(
          Math.abs(v - g.values[vi]) <= 1e-12 + 1e-9 * Math.abs(g.values[vi]),
          `note transcript line ${li} value ${vi}: ${v} vs golden ${g.values[vi]} (1e-9 rel)`,
        );
      });
    });
  }
  const rows = [...golden.matchAll(/^\s*(-?\d+\.\d{4})\s+(\d+\.\d+)\s+(\d+\.\d+)/gm)]
    .map((m) => ({ nu: Number(m[1]), chi2: Number(m[2]), dChi2: Number(m[3]) }));
  // Named failure, not an opaque Math.min(Infinity)/undefined crash,
  // if the golden's table format ever stops matching the row regex.
  assert.equal(rows.length, 19, `golden row regex matched ${rows.length} rows in scripts/exchange-joint-profile.expected.txt (expected 19; table format changed?)`);
  const minChi2 = Math.min(...rows.map((r) => r.chi2));
  const argmin = rows.find((r) => r.chi2 === minChi2);
  assert.ok(argmin, "golden argmin row not found in scripts/exchange-joint-profile.expected.txt");
  const zeroRow = rows.find((r) => r.nu === 0);
  assert.ok(zeroRow, "golden nu=0 row not found in scripts/exchange-joint-profile.expected.txt");
  const dAt0 = zeroRow.dChi2;
  const boundMatch = /outer \|nu\| edge ([0-9.]+e-3)/.exec(golden);
  assert.ok(boundMatch, "golden bound line missing");
  const bound = Number(boundMatch[1]);
  assert.ok(note.includes(`χ² = ${minChi2.toFixed(2)}`), "note min chi2 != golden");
  assert.ok(note.includes(`Δχ²(ν = 0) = ${dAt0.toFixed(2)}`), "note dChi2(0) != golden");
  // Structured payload parsed ONCE, shape-guarded, and used as the
  // single derivation source for every bound/interval literal below
  // (no second hard-coded copy in this test).
  const jsonMatch = /^JSON (\{.+\})$/m.exec(golden);
  assert.ok(jsonMatch, "golden must carry a JSON summary line");
  let js = null;
  try { js = JSON.parse(jsonMatch[1]); } catch { /* shape assert below names it */ }
  assert.ok(
    js && Array.isArray(js.region4) && js.region4.length === 2
      && Array.isArray(js.regions4) && js.regions4.length >= 1
      && JSON.stringify(js.regions4[0]) === JSON.stringify(js.region4)
      && Array.isArray(js.recordedHistoricalEdges) && js.recordedHistoricalEdges.length === 3
      && Number.isFinite(js.boundEdge) && Number.isFinite(js.minChi2),
    "golden JSON summary malformed (region4/regions4/recordedHistoricalEdges/boundEdge/minChi2)",
  );
  assert.ok(Math.abs(bound - js.boundEdge) < 5e-6, `golden bound ${bound} != JSON boundEdge ${js.boundEdge}`);
  // Headline interval derived from the payload with genuinely
  // OUTWARD 1-decimal rounding in each edge's natural unit:
  // floor the low edge and ceil the high edge (toFixed would round
  // 2.334 to 2.3, understating the interval).
  const outward1 = (v, dir) => (dir < 0 ? Math.floor(v * 10) / 10 : Math.ceil(v * 10) / 10).toFixed(1);
  const headLo = outward1(js.region4[0] / 1e-4, -1);
  const headHi = outward1(js.region4[1] / 1e-3, 1);
  assert.ok(note.includes(`ν ∈ [${headLo}×10⁻⁴, ${headHi}×10⁻³]`),
    `note headline interval != JSON-derived outward [${headLo}×10⁻⁴, ${headHi}×10⁻³]`);
  const forbiddenFraming = [/ν\s*≲/, /(?<!not an? )\bupper\s+limit\b/i, /\bnu\s*(?:<~|<=|≤)/i, /positive-only/i];
  for (const pattern of forbiddenFraming) {
    assert.ok(!pattern.test(note), `note contains one-sided framing ${pattern}`);
    assert.ok(!pattern.test(golden), `golden transcript contains one-sided framing ${pattern}`);
  }
  assert.ok(Math.abs(argmin.nu - 0.0015) < 1e-12, `golden argmin moved: ${argmin.nu}`);
  // Every derived prose number in 6.3 must match the golden rows:
  const dAt = (nu) => {
    const row = rows.find((r) => Math.abs(r.nu - nu) < 1e-12);
    assert.ok(row, `golden row nu=${nu} not found in scripts/exchange-joint-profile.expected.txt (table format changed?)`);
    return row.dChi2;
  };
  for (const [nu, lit, ctx] of [
    [0.005, "+22", "`+22` at `ν = +0.005`"],
    [0.01, "+146", "`+146` at `+0.01`"],
    [-0.005, "+75", "`+75` at `−0.005`"],
    [-0.01, "+199", "`+199` at `−0.01`"],
  ]) {
    assert.ok(Math.abs(dAt(nu) - Number(lit)) < 0.5, `golden dChi2(${nu})=${dAt(nu)} vs prose ${lit}`);
    assert.ok(note.includes(ctx), `note missing contextual dChi2 pin ${ctx}`);
  }
  const fit = /parabolic fit \((\d+) pts[^)]*\): vertex nu = ([0-9.]+e-3), sigma_nu = ([0-9.]+e-4)/.exec(golden);
  assert.ok(fit, "golden fit line missing");
  assert.ok(note.includes("ν ≈ +1.22×10⁻³") && Math.abs(Number(fit[2]) - 1.22e-3) < 5e-6, "vertex literal drift");
  // Sigma literal derives from the golden fit line to ONE decimal in
  // units of 1e-4 (the note quotes σ_ν ≈ 6.1×10⁻⁴), not a second
  // hard-coded centre in this test.
  const sigmaLit = (Number(fit[3]) / 1e-4).toFixed(1);
  assert.ok(note.includes(`σ_ν ≈ ${sigmaLit}×10⁻⁴`), `note sigma literal != golden-derived ${sigmaLit}×10⁻⁴`);
  // Unit-aware region parse: either edge may print in e-3 or e-4 (or
  // another exponent); convert both to units of 1e-3 explicitly and
  // require exactly one bracketed region on the line.
  const regionLine = golden.split("\n").filter((l) => l.startsWith("dChi2<=1 regions:"));
  assert.equal(regionLine.length, 1, "golden must carry exactly one dChi2<=1 regions line");
  const region = /\[([0-9]+(?:\.[0-9]+)?)e(-?\d+), ([0-9]+(?:\.[0-9]+)?)e(-?\d+)\]/.exec(regionLine[0]);
  assert.ok(region, "golden dChi2<=1 region missing");
  const toE3 = (mantissa, exp) => (Number(mantissa) * 10 ** (Number(exp) + 3)).toFixed(2);
  const lo = toE3(region[1], region[2]);
  const hi = toE3(region[3], region[4]);
  assert.ok(note.includes(`[${lo}, ${hi}]×10⁻³`), `note region != golden [${lo}, ${hi}]×10⁻³`);
  // The golden's structured JSON summary (parsed above) must agree
  // with the row parse (single transcript, two encodings).
  assert.ok(Math.abs(js.minChi2 - minChi2) <= 1.01e-6 && Math.abs(js.boundEdge - bound) <= 1e-6,
    "golden JSON summary disagrees with its own table/bound line");
  // Region endpoints and the quoted range are DERIVED from the JSON
  // payload, not hard-coded: lower edge in units of 1e-4 (2 dp),
  // upper in 1e-3 (2 dp); the range rounds the spread OUTWARD to
  // one decimal in 1e-3 (floor the low end, ceil the high end).
  const lo4 = (js.region4[0] / 1e-4).toFixed(2);
  const hi3 = (js.region4[1] / 1e-3).toFixed(2);
  assert.ok(note.includes(`[${lo4}×10⁻⁴, ${hi3}×10⁻³]`),
    `note region != JSON-derived [${lo4}×10⁻⁴, ${hi3}×10⁻³]`);
  // Recorded historical edges appear in the note verbatim (each
  // value at 2 dp in 1e-3 units), as provenance — no spread is
  // derived from them anywhere.
  for (const e of js.recordedHistoricalEdges) {
    assert.ok(note.includes(`${(e / 1e-3).toFixed(2)}`), `note missing recorded historical edge ${(e / 1e-3).toFixed(2)}×10⁻³`);
  }
  // Prose fit-row list must have the same N as the transcript's (N pts):
  const proseFit = /parabolic fit uses the (\d+) rows[^:]*: `ν = ([^`]+)`/.exec(note);
  assert.ok(proseFit, "note fit-row prose missing");
  assert.equal(Number(proseFit[1]), Number(fit[1]), "prose row count != transcript pts");
  assert.equal(proseFit[2].split(",").length, Number(fit[1]), "prose row list length != transcript pts");
});

test("profileDelta enforces like-for-like evaluated ranges", () => {
  const grid = {
    omMin: 0.3, omMax: 0.6, omSteps: 3,
    hMin: 0.64, hMax: 0.72, hSteps: 2,
    wbMin: 0.0214, wbMax: 0.0234, wbSteps: 2,
  };
  const full = fsigma8.jointAllProfileAtNu(0, grid, "anchored");
  const full2 = fsigma8.jointAllProfileAtNu(0.02, grid, "anchored");
  assert.equal(fsigma8.profileDelta(full, full2), full.chi2 - full2.chi2);
  // The allowSkips point at nu=0.5 evaluated only {0.3, 0.4}:
  // a delta against a full-range point must refuse by name.
  const partial = fsigma8.jointAllProfileAtNu(0.5, grid, "anchored", { allowSkips: true });
  assert.throws(() => fsigma8.profileDelta(partial, full), /not like-for-like/);
});

test("anchored exchange at Om > 1-nu evaluates: the twin precheck is variant-aware", () => {
  // Exchange has no LCDM twin: its reference density is Om
  // itself, so Om=0.8 at nu=0.3 (where a conserved twin would
  // sit at 0.8/0.7 > 1) must EVALUATE, while the conserved call
  // at the same point is a domain exclusion. Measured at this
  // level: chi2 15.35, sigma8 0.8658 (illustrative yardstick).
  const ex = fsigma8.fsigma8Chi2Anchored(0.3, 0.8, 0.81, "exchange");
  assert.ok(Number.isFinite(ex.chi2) && Math.abs(ex.chi2 - 15.35) < 0.05, `exchange chi2 ${ex.chi2}`);
  assert.ok(Math.abs(ex.sigma8 - 0.8658) < 0.002, `exchange sigma8 ${ex.sigma8}`);
  assert.throws(
    () => fsigma8.fsigma8Chi2Anchored(0.3, 0.8, 0.81, "conserved"),
    (e) => e instanceof growth.GrowthOutOfDomainError && /twin density/.test(e.message),
  );
  // Missing/invalid anchor arguments are caller errors (plain
  // RangeError), never the skippable domain class:
  assert.throws(
    () => fsigma8.fsigma8Chi2Anchored(0.01, 0.3, undefined, "exchange"),
    (e) => e instanceof RangeError && !(e instanceof growth.GrowthDomainError),
  );
  assert.throws(
    () => fsigma8.fsigma8Chi2Anchored(0, 0.3, Number.NaN),
    (e) => e instanceof RangeError && !(e instanceof growth.GrowthDomainError),
  );
});

test("solveGrowth flatness default is pinned for the conserved variant", () => {
  // Documented behaviour change (#2388): omega_m0 alone resolves
  // to the FLAT pair (1 - omega_m0), not the fiducial Lambda.
  const flat = growth.solveGrowth({ nu: 0.05, omega_m0: 0.3 });
  const explicit = growth.solveGrowth({ nu: 0.05, omega_m0: 0.3, omega_lambda0: 0.7 });
  const fiducialLambda = growth.solveGrowth({ nu: 0.05, omega_m0: 0.3, omega_lambda0: 0.685 });
  assert.equal(flat.D1, explicit.D1);
  assert.ok(flat.D1 !== fiducialLambda.D1, "flat default must not silently pair with the fiducial Lambda");
  // Neither density supplied: fiducial pair, unchanged.
  const fid = growth.solveGrowth({ nu: 0.05 });
  const fidExplicit = growth.solveGrowth({ nu: 0.05, omega_m0: 0.315, omega_lambda0: 0.685 });
  assert.equal(fid.D1, fidExplicit.D1);
});

test("exchange domain predicate and throwing path classify identically (sampled)", () => {
  // backgroundDomainIssue carries an explicit exchange E^2 term;
  // the sampling predicate built on it must agree with the
  // wrapper's actual behaviour at every sampled point.
  for (const nu of [-300, -0.4, -0.05, 0, 0.05, 0.3, 0.9, 1.2]) {
    for (const om of [0.05, 0.3, 0.6, 0.95]) {
      const rejected = bao.baoDomainRejected(nu, om, "exchange");
      const r = bao.baoChi2ProfiledOrInfinity(nu, om, "exchange");
      if (rejected) {
        assert.equal(r.chi2, Infinity, `nu=${nu} om=${om}: predicate rejected but chi2=${r.chi2}`);
      } else {
        assert.ok(Number.isFinite(r.chi2), `nu=${nu} om=${om}: predicate accepted but chi2=${r.chi2}`);
      }
    }
  }
  // allowTwinRegion is boolean-typed: a truthy string refuses.
  assert.throws(() => bao.baoUnitPredictions(0, 0.3, "conserved", "yes"), /allowTwinRegion must be a boolean/);
  assert.throws(
    () => bao.baoScanBest({ nuMin: 0, nuMax: 0, nuSteps: 1, omMin: 0.3, omMax: 0.3, omSteps: 1, allowTwinRegion: "yes" }),
    /opts\.allowTwinRegion must be a boolean/,
  );
  // Twin-region truncation is opt-in at the sampling wrapper:
  // default sentinel, explicit opt-in evaluates, string refuses.
  assert.equal(bao.baoChi2ProfiledOrInfinity(0.5, 0.6, "conserved").chi2, Infinity);
  assert.ok(Number.isFinite(bao.baoChi2ProfiledOrInfinity(0.5, 0.6, "conserved", true).chi2));
  assert.throws(() => bao.baoChi2ProfiledOrInfinity(0.5, 0.6, "conserved", "yes"), /allowTwinRegion must be a boolean/);
});

test("conserved polish at nu=0 reproduces the changelog's 152-evaluation measurement", () => {
  // The round-6 changelog entry quotes chi2 14.964960451088 with
  // an identical 152 polish evaluations on the standard profile
  // at nu=0 — pinned here so the quoted measurement is
  // reproducible from the tree, not just narrated.
  const pt = cmb.jointProfileAtNu(0, JOINT_GRID);
  assert.ok(Math.abs(pt.chi2 - 14.964960451088) < 1e-9, `chi2 ${pt.chi2}`);
  assert.equal(pt.refinement.evals, 152);
  assert.equal(pt.refinement.converged, true);
});

test("union3 parser fails closed on every documented drift branch", () => {
  const { parseLcparam, parseCovmat } = require(join(root, "scripts/union3-parse.cjs"));
  const header = "#name zcmb zhel dz mb dmb x1 dx1 color dcolor 3rdvar d3rdvar cov_m_s cov_m_c cov_s_c set ra dec biascor";
  const row = "SN1 0.5 0.5 0.001 20.0 0.1 0 0 0 0 0 0 0 0 0 1 10 20";
  assert.equal(parseLcparam(`${header}\n${row}\n`).length, 1);
  // Missing #-header:
  assert.throws(() => parseLcparam(`${row}\n`), /missing #-header/);
  // Column drift at the read fields (zcmb/mb swapped out):
  assert.throws(
    () => parseLcparam(`${header.replace("zcmb", "zXXX")}\n${row}\n`),
    /expected zcmb at field 1 and mb at field 4/,
  );
  // Trailing column is not the known dropped biascor:
  assert.throws(
    () => parseLcparam(`${header.replace("biascor", "other")}\n${row}\n`),
    /unexpected last header field/,
  );
  // Row arity drift (one extra field):
  assert.throws(() => parseLcparam(`${header}\n${row} 99\n`), /has 19 fields, expected 18/);
  // Non-finite z/mu:
  assert.throws(
    () => parseLcparam(`${header}\n${row.replace("0.5 0.5", "NaN 0.5")}\n`),
    /non-finite z\/mu/,
  );
  // Covmat: bad N, wrong token count, non-finite entry.
  assert.throws(() => parseCovmat("x 1 2 3"), /first token must be a positive integer/);
  assert.throws(() => parseCovmat("2 1 2 3"), /expected 1 \+ 2\^2 = 5 tokens, got 4/);
  assert.throws(() => parseCovmat("2 1 2 3 NaN"), /non-finite entry/);
  assert.deepEqual(parseCovmat("2 1 2 3 4"), [[1, 2], [3, 4]]);
});

test("shared physics build stamp refuses stale or partial builds", () => {
  const { assertFreshBuild, PHYSICS_ENTRY_POINTS } = require(join(root, "scripts/build-physics.cjs"));
  const { writeFileSync, mkdirSync } = require("node:fs");
  const tmp = mkdtempSync(join(tmpdir(), "ic-stale-build-"));
  try {
    // No stamp at all:
    assert.throws(() => assertFreshBuild(root, tmp), /no ic-build-stamp\.json/);
    // Stamp present but a compiled entry missing:
    writeFileSync(join(tmp, "ic-build-stamp.json"), JSON.stringify({ entries: PHYSICS_ENTRY_POINTS, sourceMtimes: {} }));
    assert.throws(() => assertFreshBuild(root, tmp), /missing .*\.js/);
    // Entries present but stamp mtimes ancient => STALE:
    for (const rel of PHYSICS_ENTRY_POINTS) {
      const jsRel = rel.replace(/^src\/lib\//, "").replace(/\.ts$/, ".js");
      mkdirSync(join(tmp, jsRel, ".."), { recursive: true });
      writeFileSync(join(tmp, jsRel), "// stub\n");
    }
    assert.throws(() => assertFreshBuild(root, tmp), /STALE/);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("jointProfileAtNu deadline: no monotonic clock fails closed; expiry fires in-scan", () => {
  const grid = JOINT_GRID;
  const savedPerf = globalThis.performance;
  try {
    Object.defineProperty(globalThis, "performance", { value: undefined, configurable: true });
    assert.throws(
      () => cmb.jointProfileAtNu(0, grid, { deadlineMs: 1000 }),
      /requires a monotonic clock/,
    );
    // No deadline requested: the missing clock is irrelevant.
    assert.ok(Number.isFinite(cmb.jointProfileAtNu(0, grid).chi2));
  } finally {
    Object.defineProperty(globalThis, "performance", { value: savedPerf, configurable: true });
  }
  // A deadline that expires immediately aborts the scan by name:
  assert.throws(() => cmb.jointProfileAtNu(0, grid, { deadlineMs: 1e-9 }), /deadline of .* ms exceeded/);
});

test("chiStar/lA at nu != 0 match an independent quadrature oracle", () => {
  // distancePriorPredictions integrates 1/E(z) to z* (rescaled
  // fit) with adaptiveSimpson over early.ts's extendedEz. Here
  // E(z) and the integral are re-derived independently (own
  // closed form incl. radiation, 200k-step trapezoid in z), so
  // the paired fit/integral construction is cross-checked OFF
  // LCDM, not only at nu=0. z* and rs* themselves are fit
  // outputs pinned elsewhere; this oracle validates the
  // INTEGRAL and the R/lA assembly from them.
  const trap = (f, a, b, n) => {
    let sm = 0.5 * (f(a) + f(b));
    for (let i = 1; i < n; i++) sm += f(a + ((b - a) * i) / n);
    return (sm * (b - a)) / n;
  };
  for (const nu of [0.04, -0.03]) {
    const om = 0.315, h = 0.674, wb = 0.02237;
    const pred = early.distancePriorPredictions(nu, om, h, wb);
    const omegaR = 2.469e-5 * (1 + 0.2271 * 3.046) / (h * h);
    const ol = 1 - om - omegaR;
    const e2 = (z) => (omegaR * (1 + z) ** 4 + om * (1 + z) ** 3 + ol - nu) / (1 - nu);
    const chiTrap = trap((z) => 1 / Math.sqrt(e2(z)), 0, pred.zStar, 200000);
    const rTrap = Math.sqrt(om) * chiTrap;
    assert.ok(Math.abs(rTrap / pred.R - 1) < 1e-6, `nu=${nu}: R trap ${rTrap} vs pred ${pred.R}`);
    const lATrap = (Math.PI * chiTrap * (299792.458 / (100 * h))) / pred.rsStarMpc;
    assert.ok(Math.abs(lATrap / pred.lA - 1) < 1e-6, `nu=${nu}: lA trap ${lATrap} vs pred ${pred.lA}`);
  }
});
