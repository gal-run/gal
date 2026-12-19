#!/usr/bin/env node
/* eslint-disable @typescript-eslint/no-require-imports -- standalone provenance script. */
// Offline-first DESI DR2 provenance verifier (mirror of verify-union3-data).
// Default (also --offline): sha256 the committed fixtures in tests/fixtures
// and compare against the pinned digests below. (The elementwise
// fixture-vs-bao.ts-constant comparison lives in the regression tests,
// not here.) Fails closed on divergence.
// --online: MANUAL-ONLY provenance check (never run by CI or the
// test suite): fetch both files from CobayaSampler/bao_data at the
// pinned commit and compare bytes with the fixtures (exit 0 pass /
// 1 fail / 75 temporarily throttled or server error — retry later /
// 77 network unavailable). Last measured manual run:
// 2026-11-10, exit 0 (tests/fixtures/desi-online-verification-2026-11-10.md).
// CI evidence is the offline digest path above
// plus the in-suite fixture-vs-constant comparison.
"use strict";
const { createHash } = require("node:crypto");
const { readFileSync, existsSync } = require("node:fs");
const path = require("node:path");

// Digests single-sourced from tests/fixtures/desi-manifest.json
// (consumed by this verifier and the regression tests; bao.ts header
// pins are equality-guarded against it in the whitepaper tests).
let MANIFEST;
try {
  MANIFEST = JSON.parse(readFileSync(path.join(__dirname, "../tests/fixtures/desi-manifest.json"), "utf8"));
} catch (e) {
  // Cannot-check (missing/corrupt manifest) is NOT a byte
  // divergence: exit 76 (unclassified), keeping 1 for genuine
  // digest mismatches only.
  console.error(`cannot read desi-manifest.json (${e.message}) — provenance uncheckable, not diverged`);
  process.exit(76);
}
const DESI_UPSTREAM = {
  commit: MANIFEST.commit,
  mean: { file: "desi_gaussian_bao_ALL_GCcomb_mean.txt", sha256: MANIFEST.files["desi_gaussian_bao_ALL_GCcomb_mean.txt"] },
  cov: { file: "desi_gaussian_bao_ALL_GCcomb_cov.txt", sha256: MANIFEST.files["desi_gaussian_bao_ALL_GCcomb_cov.txt"] },
};
const RAW_BASE = `https://raw.githubusercontent.com/CobayaSampler/bao_data/${DESI_UPSTREAM.commit}/desi_bao_dr2`;
const root = path.join(__dirname, "..");
const sha256 = (buf) => createHash("sha256").update(buf).digest("hex");

function loadFixture(key) {
  const p = path.join(root, "tests/fixtures", DESI_UPSTREAM[key].file);
  if (!existsSync(p)) throw new Error(`missing fixture ${p}`);
  return readFileSync(p);
}

const NETWORK_CODES = new Set([
  "ENOTFOUND", "ETIMEDOUT", "ECONNRESET", "ECONNREFUSED", "EAI_AGAIN",
  "ENETUNREACH", "EHOSTUNREACH", "UND_ERR_CONNECT_TIMEOUT", "UND_ERR_SOCKET",
]);

function classifyFetchError(e) {
  // Divergence requires a real 3-digit HTTP status: a malformed
  // status line ("HTTP banana") is unclassified, not evidence the
  // upstream bytes diverged.
  const http = /^HTTP (\d{3})\b/.exec(e.message);
  if (http && (http[1] === "429" || http[1].startsWith("5"))) return "throttled";
  // 3xx reaching us means a redirect was not followed — transport
  // weirdness, not evidence about upstream bytes: unclassified.
  if (http && http[1].startsWith("3")) return "unknown";
  if (http || /exceeds .* bytes/.test(e.message)) return "divergence";
  // An AbortSignal timeout (including a stalled body read) is
  // transient/retryable, like 429/5xx — not a dead network.
  if (e.name === "TimeoutError") return "throttled";
  const code = e.cause?.code ?? e.cause?.name ?? e.code ?? "";
  if (NETWORK_CODES.has(code)) return "network";
  // Node fetch surfaces network failures as TypeError("fetch failed").
  if (e.name === "TypeError" && /fetch failed/i.test(e.message)) return "network";
  return "unknown";
}

async function main() {
  const online = process.argv.includes("--online");
  // Loop 1: offline digest verification for BOTH fixtures, always
  // complete before any network exit path can run.
  const bufs = {};
  for (const key of ["mean", "cov"]) {
    const buf = loadFixture(key);
    bufs[key] = buf;
    const digest = sha256(buf);
    if (digest !== DESI_UPSTREAM[key].sha256) {
      console.error(`FAIL ${key}: fixture sha256 ${digest} != pinned ${DESI_UPSTREAM[key].sha256}`);
      process.exit(1);
    }
    console.log(`OK ${key} fixture sha256 ${digest.slice(0, 12)}…`);
  }
  // Loop 2 (online only): upstream byte comparison.
  if (online) {
    for (const key of ["mean", "cov"]) {
      const buf = bufs[key];
      let upstream;
      try {
        const res = await fetch(`${RAW_BASE}/${DESI_UPSTREAM[key].file}`, {
          signal: AbortSignal.timeout(60000),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const CAP = 5 * 1024 * 1024;
        const chunks = [];
        let total = 0;
        for await (const chunk of res.body) {
          total += chunk.length;
          if (total > CAP) throw new Error(`upstream body exceeds ${CAP} bytes`);
          chunks.push(chunk);
        }
        upstream = Buffer.concat(chunks);
      } catch (e) {
        const cls = classifyFetchError(e);
        if (cls === "divergence") {
          console.error(`FAIL ${key}: ${e.message}`);
          process.exit(1);
        }
        if (cls === "throttled") {
          console.error(`temporarily throttled or upstream server error (${e.message}); offline pins already verified — retry later`);
          process.exit(75);
        }
        if (cls === "network") {
          console.error(`network unavailable (${e.message}); offline pins already verified`);
          process.exit(77);
        }
        // "unknown" (TLS failure, malformed status, unfollowed
        // 3xx): NOT evidence of divergence — distinct exit code
        // 76 so operators/CI can tell "could not check" (76/77/
        // 75, retryable) from "bytes differ" (1, fatal).
        console.error(`unclassified fetch failure (${e.message}); offline pins already verified — not a divergence`);
        process.exit(76);
      }
      if (!upstream.equals(buf)) {
        console.error(`FAIL ${key}: fixture bytes differ from upstream@${DESI_UPSTREAM.commit.slice(0, 8)}`);
        process.exit(1);
      }
      console.log(`OK ${key} fixture byte-identical to upstream@${DESI_UPSTREAM.commit.slice(0, 8)}`);
    }
  }
  console.log(online ? "DESI provenance verified (offline pins + upstream bytes)" : "DESI provenance verified (offline pins)");
}

if (require.main === module) {
  main().catch((e) => {
    console.error(`FAIL: ${e.message}`);
    process.exit(1);
  });
}
module.exports = { classifyFetchError, DESI_UPSTREAM };
