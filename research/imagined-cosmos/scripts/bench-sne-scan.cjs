#!/usr/bin/env node
/* eslint-disable @typescript-eslint/no-require-imports -- standalone benchmark script. */
// Reproducible scan-cost measurement for sne.ts: times one 251-cell
// exchange slice (the shape quoted in sne.ts's cost documentation)
// and prints ms/cell. Run from the component root after `npm ci`:
//   node scripts/bench-sne-scan.cjs
const { mkdtempSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join, resolve } = require("node:path");

const root = resolve(__dirname, "..");
let compilePhysics;
try {
  ({ compilePhysics } = require(join(root, "scripts/build-physics.cjs")));
  require.resolve("typescript/bin/tsc", { paths: [root] });
} catch {
  console.error(`Missing typescript under ${root} — run "npm ci" in ${root} first.`);
  process.exit(2);
}
const buildDir = mkdtempSync(join(tmpdir(), "ic-bench-sne-"));
try {
  compilePhysics(root, buildDir);
  const sne = require(join(buildDir, "physics/sne.js"));
  const opts = { nuMin: 0.05, nuMax: 0.05, nuSteps: 1, omMin: 0.20, omMax: 0.45, omSteps: 250, variant: "exchange" };
  sne.sneScanBest(opts); // warmup (compilation factorization + JIT)
  const t0 = performance.now();
  const best = sne.sneScanBest(opts);
  const ms = performance.now() - t0;
  // Derived from opts (degenerate axes count once), never hardcoded.
  const cells =
    (opts.nuMin === opts.nuMax ? 1 : opts.nuSteps + 1) *
    (opts.omMin === opts.omMax ? 1 : opts.omSteps + 1);
  console.log(`exchange slice: ${cells} cells in ${ms.toFixed(1)} ms (${(ms / cells).toFixed(3)} ms/cell); best chi2=${best.chi2.toFixed(4)} at Om=${best.omega_m0}`);
} finally {
  rmSync(buildDir, { recursive: true, force: true });
}
