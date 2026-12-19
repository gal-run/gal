#!/usr/bin/env node
/* eslint-disable @typescript-eslint/no-require-imports -- standalone verification script. */
// Verifies the embedded Union3 tables in src/lib/physics/sne.ts against the
// upstream CobayaSampler/sn_data release, entry by entry:
//   1. builds sne.ts and reads the pinned commit + digests from the
//      exported UNION3_UPSTREAM constants (single source of truth),
//   2. loads Union3/lcparam_full.txt and Union3/mag_covmat.txt — from the
//      committed copies in tests/fixtures/ by default (offline; those
//      files ARE the upstream bytes at the pinned commit, sha256-checked
//      here), or re-downloaded with `--online`,
//   3. parses them and compares all 22 (z, mu) pairs and 484 covariance
//      entries with the compiled TypeScript exports (exact float equality).
// The regression suite performs the same comparison offline against the
// fixtures, so CI covers it; `--online` additionally proves the fixtures
// still equal upstream at the pinned commit. Requires node_modules
// (local tsc); `--online` also requires network + curl.
// Fixtures retrieved 2026-11-08; last recorded run 2026-11-10
// (tests/fixtures/union3-online-verification-2026-11-10.md, BOTH
// modes): sha256 OK; all 22
// points and 484 covariance entries identical (online mode
// byte-compared fresh downloads against the committed fixtures).
// Run from the component root:  node scripts/verify-union3-data.cjs [--online]
const { execFileSync } = require("node:child_process");
const { createHash } = require("node:crypto");
const { mkdtempSync, readFileSync, rmSync, statSync, existsSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { basename, join, resolve } = require("node:path");

const root = resolve(__dirname, "..");
const workDir = mkdtempSync(join(tmpdir(), "ic-union3-verify-"));
try {
  // CI may supply one shared physics build (IC_PHYSICS_BUILD_DIR,
  // compiled once for the verifiers + suite by
  // scripts/build-physics.cjs and stamp-validated here); local
  // runs compile through the same single entry.
  const { compilePhysics, assertFreshBuild } = require(join(root, "scripts/build-physics.cjs"));
  const sharedBuildDir = process.env.IC_PHYSICS_BUILD_DIR;
  const buildDir = sharedBuildDir ?? join(workDir, "build");
  if (sharedBuildDir) assertFreshBuild(root, buildDir);
  else compilePhysics(root, buildDir);
  const sne = require(join(buildDir, "physics", "sne.js"));
  const pin = sne.UNION3_UPSTREAM;
  const BASE = `https://raw.githubusercontent.com/CobayaSampler/sn_data/${pin.commit}/Union3`;
  const EXPECTED_SHA256 = {
    [pin.lcparamFile]: pin.lcparamSha256,
    [pin.covmatFile]: pin.covmatSha256,
  };

  const online = process.argv.includes("--online");
  const fixtureName = {
    [pin.lcparamFile]: "union3_lcparam_full.txt",
    [pin.covmatFile]: "union3_mag_covmat.txt",
  };
  const texts = {};
  for (const [file, digest] of Object.entries(EXPECTED_SHA256)) {
    let buf;
    if (online) {
      if (basename(file) !== file || !["lcparam_full.txt", "mag_covmat.txt"].includes(file)) {
        throw new Error(`unexpected upstream file name from UNION3_UPSTREAM: ${file}`);
      }
      const dest = join(workDir, file);
      // Hardened fetch: https only; curl's --max-filesize is a
      // best-effort cap (it cannot apply to chunked responses without
      // Content-Length), so the downloaded file is ALSO size-checked
      // on disk before it is read. Integrity proper rests on the
      // sha256 below, checked before any parsing.
      // Resolve curl to an ABSOLUTE system path (a PATH-planted
      // curl could otherwise serve bytes that still fail the sha256
      // check below — integrity would hold, but the run would fail
      // confusingly); fail loudly if no system curl exists.
      const curlBin = ["/usr/bin/curl", "/bin/curl", "/usr/local/bin/curl"].find((c) => existsSync(c));
      if (!curlBin) throw new Error("no system curl at /usr/bin/curl, /bin/curl, or /usr/local/bin/curl (required for --online)");
      execFileSync(
        curlBin,
        [
          "-fsSL", "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "3",
          "--max-filesize", "10000000", "--max-time", "60", `${BASE}/${file}`, "-o", dest,
        ],
        { stdio: "pipe" },
      );
      const size = statSync(dest).size;
      if (size > 10_000_000) {
        throw new Error(`FAIL ${file}: downloaded size ${size} exceeds the 10000000-byte cap`);
      }
      buf = readFileSync(dest);
    } else {
      // Same whitelist as the online branch: an unexpected pin name
      // must fail with a named error, not readFileSync(undefined).
      if (basename(file) !== file || !["lcparam_full.txt", "mag_covmat.txt"].includes(file) || fixtureName[file] === undefined) {
        throw new Error(`unexpected upstream file name from UNION3_UPSTREAM: ${file}`);
      }
      buf = readFileSync(join(root, "tests", "fixtures", fixtureName[file]));
    }
    const got = createHash("sha256").update(buf).digest("hex");
    if (got !== digest) {
      throw new Error(`FAIL ${file}: sha256 ${got} != pinned ${digest}`);
    }
    texts[file] = buf.toString("utf8");
    console.log(`OK   ${file}: sha256 matches pinned digest (${online ? "downloaded" : "committed fixture"})`);
  }

  // Shared parser (scripts/union3-parse.cjs) — also used by the
  // regression suite; arity drift (e.g. upstream column changes)
  // fails there, not silently here.
  const { parseLcparam, parseCovmat } = require("./union3-parse.cjs");
  const points = parseLcparam(texts[pin.lcparamFile]);
  const cov = parseCovmat(texts[pin.covmatFile]);
  const n = cov.length;
  const covFlat = cov.flat();
  if (points.length !== n || covFlat.length !== n * n) {
    throw new Error(`FAIL shape: ${points.length} points, cov header ${n}, ${covFlat.length} entries`);
  }

  let mismatches = 0;
  points.forEach((p, i) => {
    const e = sne.UNION3_POINTS[i];
    if (!e || e.z !== p.z || e.mu !== p.mu) {
      console.error(`FAIL point ${i}: upstream (z=${p.z}, mu=${p.mu}) vs embedded ${JSON.stringify(e)}`);
      mismatches++;
    }
  });
  covFlat.forEach((v, k) => {
    const e = sne.UNION3_COVARIANCE[Math.floor(k / n)][k % n];
    if (e !== v) {
      console.error(`FAIL cov[${Math.floor(k / n)}][${k % n}]: upstream ${v} vs embedded ${e}`);
      mismatches++;
    }
  });
  if (mismatches > 0) {
    throw new Error(`FAIL: ${mismatches} mismatched entries`);
  }
  console.log(`OK   all ${points.length} points and ${covFlat.length} covariance entries identical to upstream.`);
} catch (err) {
  console.error(err instanceof Error ? err.message : String(err));
  process.exitCode = 1;
} finally {
  rmSync(workDir, { recursive: true, force: true });
}
