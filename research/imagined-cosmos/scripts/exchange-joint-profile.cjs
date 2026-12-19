#!/usr/bin/env node
/* eslint-disable @typescript-eslint/no-require-imports -- standalone readback script. */
// Readback: exchange-variant joint BAO+CMB profile in nu, with a two-stage
// (coarse + locally refined) grid, and a parabolic dChi2(nu) fit near the
// minimum. This is the artifact that regenerates the profiled dChi2 values
// quoted for the exchange recombination sector (early.ts/cmb.ts); the
// regression tests pin a subset of its output.
//
// Run from the component root:  node scripts/exchange-joint-profile.cjs
// Measured values are NOT restated here (they drift when grids change):
// the regression suite pins them (tests/physics-regression.test.cjs,
// "joint BAO+CMB constrains exchange nu at the few-permille level") and
// this script regenerates the full table. Vertex/sigma are FORMAL grid statistics: the nu scan
// spacing near the minimum is 5e-4 and the refined nuisance steps are
// 0.002/0.004/0.00015 (Om/h/om_b), so the vertex carries a ~+-2.5e-4
// resolution floor and sigma_nu is ~1.2 scan samples wide (cmb.ts,
// "discretization floor"). The defensible statement is the
// dChi2<=4 edge bound derived and printed below. The asymmetry is physical: the early-density factor
// (1+z*)^{-3nu} ~ exp(-21 nu) is multiplicative (see early.ts header).
const { mkdtempSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join, resolve } = require("node:path");
const { levelRegions, singleRegionBound } = require("./profile-regions.cjs");

const root = resolve(__dirname, "..");
try {
  require.resolve("typescript/bin/tsc", { paths: [root] });
} catch {
  console.error(`Missing typescript under ${root} — run "npm ci" in ${root} first.`);
  process.exit(2);
}
const buildDir = mkdtempSync(join(tmpdir(), "ic-exchange-profile-"));
try {
  // Shared single compile (scripts/build-physics.cjs): same flags
  // as every other consumer; cmb.js comes from the entry list.
  require(join(root, "scripts/build-physics.cjs")).compilePhysics(root, buildDir);
  const cmb = require(join(buildDir, "physics", "cmb.js"));

  // Single shared definition with the regression tests (cmb.ts).
  const coarse = cmb.EXCHANGE_PROFILE_COARSE;
  // Shared with the regression tests (cmb.ts) so quoted == pinned values.
  const refinedProfile = (nu) => cmb.exchangeJointProfileRefined(nu, coarse);

  const nus = [-0.01, -0.005, -0.004, -0.003, -0.0025, -0.002, -0.0015, -0.001, -0.0005, 0,
    0.0005, 0.001, 0.0015, 0.002, 0.0025, 0.003, 0.004, 0.005, 0.01];
  const rows = nus.map((nu) => ({ nu, ...refinedProfile(nu) }));
  const min = Math.min(...rows.map((r) => r.chi2));
  console.log("nu         chi2      dChi2     Om      h       wb");
  for (const r of rows) {
    console.log(
      `${r.nu.toFixed(4).padStart(7)}  ${r.chi2.toFixed(6).padStart(12)}  ${(r.chi2 - min).toFixed(6).padStart(12)}  ` +
      `${r.omega_m0.toFixed(3)}   ${r.h.toFixed(3)}   ${r.omega_b_h2.toFixed(5)}`,
    );
  }

  // Parabolic fit dChi2 = a x^2 + b x + c on the MONOTONE BRACKET
  // around the minimum (contiguous points with dChi2 < 12 that rise
  // monotonically away from the argmin), in the centered/scaled
  // coordinate x = (nu - nuC) / 1e-3. The bracket excludes the
  // residual non-monotone bump (nu=+0.0025 vs +0.0030, ~0.6 units) so
  // it cannot bias the vertex; centered coordinates keep the normal
  // equations conditioned (raw nu^4 ~ 1e-12 would swamp O(1) terms).
  const iMin = rows.findIndex((r) => r.chi2 === min);
  let iLo = iMin;
  while (iLo > 0 && rows[iLo - 1].chi2 >= rows[iLo].chi2 && rows[iLo - 1].chi2 - min < 12) iLo--;
  let iHi = iMin;
  while (iHi < rows.length - 1 && rows[iHi + 1].chi2 >= rows[iHi].chi2 && rows[iHi + 1].chi2 - min < 12) iHi++;
  const rawPts = rows.slice(iLo, iHi + 1).map((r) => [r.nu, r.chi2 - min]);
  const nuC = rawPts.reduce((s, p) => s + p[0], 0) / rawPts.length;
  const pts = rawPts.map(([nu, y]) => [(nu - nuC) / 1e-3, y]);
  const n = pts.length;
  const sx = pts.reduce((s, p) => s + p[0], 0);
  const sx2 = pts.reduce((s, p) => s + p[0] ** 2, 0);
  const sx3 = pts.reduce((s, p) => s + p[0] ** 3, 0);
  const sx4 = pts.reduce((s, p) => s + p[0] ** 4, 0);
  const sy = pts.reduce((s, p) => s + p[1], 0);
  const sxy = pts.reduce((s, p) => s + p[0] * p[1], 0);
  const sx2y = pts.reduce((s, p) => s + p[0] ** 2 * p[1], 0);
  // Solve the 3x3 normal equations by Cramer's rule.
  const M = [[sx4, sx3, sx2], [sx3, sx2, sx], [sx2, sx, n]];
  const v = [sx2y, sxy, sy];
  const det3 = (m) =>
    m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) -
    m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) +
    m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
  const D = det3(M);
  if (!(Math.abs(D) > 0) || !Number.isFinite(D)) {
    console.error("parabolic fit degenerate (singular normal equations); aborting rather than printing NaN");
    throw Object.assign(new Error("profile abort"), { exitCode: 3 });
  }
  const coef = [0, 1, 2].map((k) => det3(M.map((row, i) => row.map((x, j) => (j === k ? v[i] : x)))) / D);
  const [a, b] = coef;
  if (!(a > 0) || !Number.isFinite(a) || !Number.isFinite(b)) {
    console.error(`parabolic fit degenerate (a=${a}, b=${b}); aborting rather than printing NaN`);
    throw Object.assign(new Error("profile abort"), { exitCode: 3 });
  }
  const nuVertex = nuC + 1e-3 * (-b / (2 * a));
  const sigmaNu = 1e-3 / Math.sqrt(a);
  console.log(`\nparabolic fit (${n} pts, formal fit statistic — not a likelihood width): vertex nu = ${nuVertex.toExponential(2)}, sigma_nu = ${sigmaNu.toExponential(2)}`);

  // Asymmetric level sets: the profile is visibly non-Gaussian (edge
  // dChi2 much larger at nu = -0.01 than at +0.01; values in the golden,
  // not restated here) AND non-monotone near the minimum (nuisance-grid
  // quantization). Report EVERY maximal dChi2 <= level region of the
  // scan (edges linearly interpolated), not a single assumed interval,
  // alongside the parabolic sigma. Regions must be BRACKETED: if either
  // scan endpoint is already below the level the bound is not measured,
  // so fail loudly instead of printing the endpoint as a region edge.
  const dchi2 = rows.map((r) => [r.nu, r.chi2 - min]);
  for (const level of [1, 4]) {
    if (dchi2[0][1] <= level || dchi2[dchi2.length - 1][1] <= level) {
      console.error(`dChi2=${level} region touches a scan endpoint; widen the nu scan`);
      throw Object.assign(new Error("profile abort"), { exitCode: 4 });
    }
  }
  // levelRegions: shared pure helper (scripts/profile-regions.cjs),
  // unit-exercised on synthetic disjoint profiles by the suite.
  for (const level of [1, 4]) {
    const regions = levelRegions(dchi2, level);
    if (regions.length === 0 || regions.some(([a, b]) => !Number.isFinite(a) || !Number.isFinite(b))) {
      console.error(`no dChi2=${level} region bracketed by the scan; widen the nu scan`);
      throw Object.assign(new Error("profile abort"), { exitCode: 4 });
    }
    const text = regions.map(([a, b]) => `[${a.toExponential(2)}, ${b.toExponential(2)}]`).join(" U ");
    // The <=1 set sits below the measured profile noise (~0.6 units):
    // printed for completeness, not as a confidence interval.
    console.log(`dChi2<=${level} regions: nu in ${text}${level === 1 ? " (below profile noise; indicative only)" : ""}`);
  }
  // Derived, not hard-coded (GAL round-9): the outer edge of the
  // dChi2<=4 regions computed above.
  // Recorded pre-current-grid edges: provenance only, never
  // recomputed or derived from (full note at the print site).
  const RECORDED_HISTORICAL_EDGES = [3.08e-3, 2.24e-3, 2.19e-3];
  const regions4 = levelRegions(dchi2, 4);
  const bound = singleRegionBound(regions4);
  const d0 = rows.find((r) => r.nu === 0).chi2 - min;
  if (bound === null) {
    // A disjoint level set is a legitimate profile shape, not a
    // numerical failure: report every region, quote NO single-
    // interval bound, and exit 0. Non-zero exits stay reserved
    // for genuine failures (unbracketed scan, degenerate fit).
    console.log(`=> dChi2<=4 set is ${regions4.length} disjoint regions (printed above); no single interval is quoted.`);
    console.log(`JSON ${JSON.stringify({
      minChi2: min,
      argminNu: rows[iMin].nu,
      dChi2AtZero: d0,
      vertexNu: nuVertex,
      sigmaNu,
      region4: null,
      regions4,
      boundEdge: null,
      recordedHistoricalEdges: RECORDED_HISTORICAL_EDGES,
    })}`);
    return;
  }
  // bound !== null above <=> exactly ONE region (singleRegionBound),
  // so regions4[0] below is the whole set, not a selected piece.
  console.log(
    d0 > 4
      ? `=> the dChi2<=4 set is the two-sided interval [${regions4[0][0].toExponential(3)}, ${regions4[0][1].toExponential(3)}] on THIS grid and excludes nu=0 (dChi2=${d0.toFixed(2)}); outer |nu| edge ${bound.toExponential(3)} ` +
          `is that interval's endpoint — not a detection, because the offset is of the order of the ~1e-3 baseline systematic (cmb.ts). ` +
          `Across-grid stability of dChi2(0) is UNRECORDED (see below), so quote the interval and its grid limitation, not the exclusion as evidence.`
      : `=> nu=0 lies INSIDE the dChi2<=4 set (dChi2=${d0.toFixed(2)}); region [${regions4[0][0].toExponential(3)}, ${regions4[0][1].toExponential(3)}] (two-sided, grid-limited).`,
  );
  // Recorded history (ASSUMPTIONS, not measurements by this run):
  // the dChi2<=4 outer edge on the successive pre-current
  // development grids was 3.08e-3 (original coarse grid), 2.24e-3
  // (first refinement), 2.19e-3 (widened h/wb ranges). Those grid
  // specs are not in this tree, so this run CANNOT recompute them
  // and derives NOTHING from the list: no spread, no variance
  // claim, no bound. It is printed verbatim as provenance (and
  // pinned by the golden compare) so readers can see the edge is
  // grid-sensitive at the ~30% level. dChi2(0) was not recorded
  // on those grids, so the exclusion above has no across-grid
  // stability record.
  console.log(
    `   margin over threshold (this grid): dChi2(0)-4 = ${(d0 - 4).toFixed(2)} vs profile quantization ~0.6 chi2 units. ` +
      `Recorded historical edges (not recomputed): ${RECORDED_HISTORICAL_EDGES.map((e) => e.toExponential(2)).join(", ")}. ` +
      `Quote THIS grid's interval [${regions4[0][0].toExponential(3)}, ${regions4[0][1].toExponential(3)}]; it is grid-limited.`,
  );
  // Machine-readable summary (structured source for test assertions;
  // the prose above is for humans and must agree with these fields).
  console.log(`JSON ${JSON.stringify({
    minChi2: min,
    argminNu: rows[iMin].nu,
    dChi2AtZero: d0,
    vertexNu: nuVertex,
    sigmaNu,
    region4: regions4[0],
    regions4,
    boundEdge: bound,
    recordedHistoricalEdges: RECORDED_HISTORICAL_EDGES,
  })}`);
} catch (err) {
  // execFileSync errors carry `status` (not `exitCode`): map a failed
  // child compile to its real exit code instead of crashing through.
  const code = err && (typeof err.status === "number" ? err.status : err.exitCode);
  if (typeof code === "number" && code !== 0) process.exitCode = code;
  else throw err;
} finally {
  rmSync(buildDir, { recursive: true, force: true });
}
