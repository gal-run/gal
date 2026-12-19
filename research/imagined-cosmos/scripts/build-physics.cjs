#!/usr/bin/env node
/* eslint-disable @typescript-eslint/no-require-imports -- standalone build script. */
// ONE physics compile for every consumer (root gate job, nested
// ci.yml, fixture verifiers, regression suite, bench, profile
// script): the entry-point list and tsc invocation live HERE so
// adding/renaming a physics module is a one-place edit and the
// five call sites cannot drift apart.
//
// CLI:  node scripts/build-physics.cjs <outDir>
// API:  compilePhysics(root, outDir)  — compile + write stamp
//       assertFreshBuild(root, dir)   — throw when a shared
//       build (IC_PHYSICS_BUILD_DIR) is missing or STALE: the
//       stamp records each entry source's mtime at compile time,
//       and any source newer than its stamp fails loudly instead
//       of silently testing yesterday's JS.
"use strict";

const { execFileSync } = require("node:child_process");
const { existsSync, readFileSync, statSync, writeFileSync } = require("node:fs");
const { join } = require("node:path");

const PHYSICS_ENTRY_POINTS = [
  "src/lib/physics/data.ts",
  "src/lib/physics/numerics.ts",
  "src/lib/physics/growth.ts",
  "src/lib/physics/bao.ts",
  "src/lib/physics/sne.ts",
  "src/lib/physics/early.ts",
  "src/lib/physics/cmb.ts",
  "src/lib/physics/fsigma8.ts",
  "src/lib/physics/theory.ts",
  "src/lib/physics/likelihood.ts",
  "src/lib/physics/optimizer.ts",
  "src/lib/physics/fit-report.ts",
  "src/lib/solver/loop-state.ts",
];

const STAMP_NAME = "ic-build-stamp.json";

function sourceMtimes(root) {
  const out = {};
  for (const rel of PHYSICS_ENTRY_POINTS) {
    out[rel] = statSync(join(root, rel)).mtimeMs;
  }
  return out;
}

function compilePhysics(root, outDir) {
  // Compiler JS entry via this very node (no .bin shim: on Windows
  // that shim is tsc.cmd, not execFileSync-able without a shell).
  execFileSync(
    process.execPath,
    [
      require.resolve("typescript/bin/tsc", { paths: [root] }),
      ...PHYSICS_ENTRY_POINTS,
      "--outDir", outDir,
      "--rootDir", "src/lib",
      "--module", "commonjs",
      "--target", "es2020",
      "--moduleResolution", "node",
      "--skipLibCheck",
    ],
    { cwd: root, stdio: "pipe" },
  );
  writeFileSync(
    join(outDir, STAMP_NAME),
    JSON.stringify({ entries: PHYSICS_ENTRY_POINTS, sourceMtimes: sourceMtimes(root) }, null, 2),
  );
}

function assertFreshBuild(root, buildDir) {
  const stampPath = join(buildDir, STAMP_NAME);
  if (!existsSync(stampPath)) {
    throw new Error(
      `shared physics build at ${buildDir} has no ${STAMP_NAME} — not produced by scripts/build-physics.cjs; refusing to test an unverifiable build`,
    );
  }
  const stamp = JSON.parse(readFileSync(stampPath, "utf8"));
  const now = sourceMtimes(root);
  for (const rel of PHYSICS_ENTRY_POINTS) {
    const jsRel = rel.replace(/^src\/lib\//, "").replace(/\.ts$/, ".js");
    if (!existsSync(join(buildDir, jsRel))) {
      throw new Error(`shared physics build at ${buildDir} is missing ${jsRel}; refusing to test a partial build`);
    }
    if (stamp.sourceMtimes[rel] !== now[rel]) {
      throw new Error(
        `shared physics build at ${buildDir} is STALE: ${rel} changed since the compile (stamp ${stamp.sourceMtimes[rel]} != current ${now[rel]}); recompile via scripts/build-physics.cjs`,
      );
    }
  }
}

module.exports = { PHYSICS_ENTRY_POINTS, compilePhysics, assertFreshBuild };

if (require.main === module) {
  const outDir = process.argv[2];
  if (!outDir) {
    console.error("usage: node scripts/build-physics.cjs <outDir>");
    process.exit(2);
  }
  const { resolve } = require("node:path");
  compilePhysics(resolve(__dirname, ".."), outDir);
}
