// Fail-closed tests for the claim-manifest CLI (node --test verification/tests). Each fix has an ACCEPTANCE control: the valid
// case passes first, so a later "not pass" is caused by the defect being exercised and not by a broken environment.
// Cases that need the real raw inputs are skipped (reported as skipped, never as passed) unless IC_DATA_ROOT is set.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const CLI = resolve(HERE, "..", "bin", "claims.mjs");
const run = (args, env = {}) => spawnSync("node", [CLI, ...args], { encoding: "utf8", env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1", ...env } });
const verdict = (out, id) => JSON.parse(readFileSync(join(out, "claims", `${id}.json`), "utf8"));

test("the canonical set validates (acceptance control for everything below)", () => {
  const r = run(["validate"]);
  assert.equal(r.status, 0, r.stderr);
});

test("validate still passes after lake update generates lean/lake-manifest.json", () => {
  const p = resolve(HERE, "..", "lean", "lake-manifest.json");
  const had = existsSync(p);
  const orig = had ? readFileSync(p, "utf8") : null;
  try {
    writeFileSync(p, "{}\n");
    const r = run(["validate"]);
    assert.equal(r.status, 0, r.stderr);
  } finally { if (had) writeFileSync(p, orig); else rmSync(p, { force: true }); }
});

test("an unknown claim id is refused, not reported as success", () => {
  const r = run(["run", "--claim", "NO-SUCH-CLAIM", "--out", mkdtempSync(join(tmpdir(), "ic-t-"))]);
  assert.equal(r.status, 64);
  assert.match(r.stderr, /unknown claim id/);
});

test("a partial selection (one real id, one unknown) is refused", () => {
  const r = run(["run", "--claim", "D-SCORECARD-SIX", "--claim", "NO-SUCH-CLAIM", "--out", mkdtempSync(join(tmpdir(), "ic-t-"))]);
  assert.equal(r.status, 64);
});

test("an empty selection checks nothing and exits non-zero", () => {
  const r = run(["run", "--group", "no-such-group", "--out", mkdtempSync(join(tmpdir(), "ic-t-"))]);
  assert.equal(r.status, 64);
  assert.match(r.stderr, /no claims selected/);
});

test("a stale adapter result in a reused output directory is never read as a pass", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const first = run(["run", "--claim", "D-SCORECARD-SIX", "--out", out]); // acceptance control: valid interpreter passes
  assert.equal(first.status, 0, first.stdout + first.stderr);
  assert.equal(verdict(out, "D-SCORECARD-SIX").status, "pass");
  const second = run(["run", "--claim", "D-SCORECARD-SIX", "--out", out], { IC_PYTHON: "/nonexistent/python" });
  assert.notEqual(second.status, 0);
  assert.equal(verdict(out, "D-SCORECARD-SIX").status, "error");
});

test("a result without this run's nonce is rejected", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  // a fake interpreter that writes a plausible PASS-shaped result WITHOUT the nonce
  const fake = join(out, "fake-python.sh");
  writeFileSync(fake, '#!/bin/sh\nwhile [ $# -gt 0 ]; do case "$1" in --out) o="$2";; esac; shift; done\nmkdir -p "$(dirname "$o")"; echo \'{"data":"reproduced","evidence":{"summary":"forged"}}\' > "$o"\n', { mode: 0o755 });
  const r = run(["run", "--claim", "D-SCORECARD-SIX", "--out", out], { IC_PYTHON: fake });
  assert.notEqual(r.status, 0);
  assert.equal(verdict(out, "D-SCORECARD-SIX").status, "error");
});

test("a verdict produced against a different claims.json is reported stale", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  run(["run", "--claim", "D-SCORECARD-SIX", "--out", out]);
  const p = join(out, "claims", "D-SCORECARD-SIX.json");
  const v = JSON.parse(readFileSync(p, "utf8"));
  v.claims_sha256 = "0".repeat(64);
  writeFileSync(p, JSON.stringify(v));
  run(["report", "--out", out]);
  const rep = JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8"));
  assert.equal(rep.claims.find((c) => c.id === "D-SCORECARD-SIX").status, "stale");
});

test("tampering with a canonical claim, tolerance or challenge is rejected, the unmodified copy accepted (N-CHANGED-CLAIM)", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const r = run(["run", "--claim", "N-CHANGED-CLAIM", "--out", out]);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  const cases = verdict(out, "N-CHANGED-CLAIM").evidence[0].cases;
  assert.equal(cases.unmodified, "accepted");
  for (const k of Object.keys(cases).filter((k) => k !== "unmodified")) assert.match(cases[k], /rejected \(canonical hash mismatch\)/);
});

const DATA = process.env.IC_DATA_ROOT;
test("input controls on a data root that is not valid are an ERROR, not a rejection", { skip: DATA ? false : "set IC_DATA_ROOT to the raw-input directory" }, () => {
  const empty = mkdtempSync(join(tmpdir(), "ic-empty-"));
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const r = run(["run", "--claim", "N-MISSING-INPUT", "--claim", "N-CHANGED-INPUT", "--continue", "--out", out, "--data-root", empty]);
  assert.notEqual(r.status, 0);
  for (const id of ["N-MISSING-INPUT", "N-CHANGED-INPUT"]) {
    assert.equal(verdict(out, id).status, "error");
    assert.equal(verdict(out, id).data, "error");
  }
});

test("input controls with an absent directory or an omitted data root are an ERROR, not a rejection", () => {
  for (const [label, args, env] of [
    ["nonexistent directory", ["--data-root", join(tmpdir(), "ic-no-such-dir-" + process.pid)], {}],
    ["a file, not a directory", ["--data-root", CLI], {}],
    ["omitted (flag and IC_DATA_ROOT both absent)", [], { IC_DATA_ROOT: "" }],
  ]) {
    const out = mkdtempSync(join(tmpdir(), "ic-t-"));
    const r = run(["run", "--claim", "N-MISSING-INPUT", "--claim", "N-CHANGED-INPUT", "--continue", "--out", out, ...args], env);
    assert.notEqual(r.status, 0, label);
    for (const id of ["N-MISSING-INPUT", "N-CHANGED-INPUT"]) {
      assert.equal(verdict(out, id).status, "error", `${label}: ${id}`);
      assert.equal(verdict(out, id).data, "error", `${label}: ${id}`);
    }
  }
});

test("the claim itself (not a control) on an absent data root is rejected-input and fails, never passes", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const r = run(["run", "--claim", "D-INPUTS-PINNED", "--out", out, "--data-root", join(tmpdir(), "ic-no-such-dir-" + process.pid)]);
  assert.notEqual(r.status, 0);
  assert.equal(verdict(out, "D-INPUTS-PINNED").data, "rejected-input");
  assert.equal(verdict(out, "D-INPUTS-PINNED").status, "fail");
});

test("report marks a verdict stale when its adapter changed after the run, and passes it again when restored", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const first = run(["run", "--claim", "D-SCORECARD-SIX", "--out", out]); // acceptance control
  assert.equal(first.status, 0, first.stdout + first.stderr);
  const clean = run(["report", "--out", out]);
  assert.equal(JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8")).claims.find((c) => c.id === "D-SCORECARD-SIX").status, "pass");
  assert.equal(clean.status, 2); // the other claims are not-run: soft, never success
  const adapter = resolve(HERE, "..", "adapters", "scorecard_six.py");
  const orig = readFileSync(adapter, "utf8");
  try {
    writeFileSync(adapter, orig + "\n# provenance regression: behavior change after the verdict\n");
    const changed = run(["report", "--out", out]);
    assert.equal(changed.status, 1);
    assert.equal(JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8")).claims.find((c) => c.id === "D-SCORECARD-SIX").status, "stale");
  } finally { writeFileSync(adapter, orig); }
  run(["report", "--out", out]);
  assert.equal(JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8")).claims.find((c) => c.id === "D-SCORECARD-SIX").status, "pass");
});

test("report marks a verdict stale when its candidate Lean proof changed after the run", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  run(["run", "--claim", "P-WA-SIGN", "--out", out]); // no lake on this host: the verdict is an error, but it is still source-bound
  const v = verdict(out, "P-WA-SIGN");
  assert.ok(v.source_sha256["lean/Solution.lean"], "verdict records the candidate proof identity");
  assert.ok(v.source_sha256["lean/Challenge.lean"], "verdict records the challenge identity");
  const sol = resolve(HERE, "..", "lean", "Solution.lean");
  const orig = readFileSync(sol, "utf8");
  try {
    writeFileSync(sol, orig + "\n-- provenance regression: candidate proof edited after the verdict\n");
    run(["report", "--out", out]);
    assert.equal(JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8")).claims.find((c) => c.id === "P-WA-SIGN").status, "stale");
  } finally { writeFileSync(sol, orig); }
});

test("a verdict without source binding is stale, never a pass", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const first = run(["run", "--claim", "D-SCORECARD-SIX", "--out", out]);
  assert.equal(first.status, 0, first.stdout + first.stderr);
  const p = join(out, "claims", "D-SCORECARD-SIX.json");
  const v = JSON.parse(readFileSync(p, "utf8"));
  delete v.source_sha256;
  writeFileSync(p, JSON.stringify(v));
  run(["report", "--out", out]);
  assert.equal(JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8")).claims.find((c) => c.id === "D-SCORECARD-SIX").status, "stale");
});

test("vm-run.sh exits non-zero when every stream fails (absent tools), preserving the failure counts", () => {
  const out = mkdtempSync(join(tmpdir(), "ic-vm-"));
  const vm = resolve(HERE, "..", "vm-run.sh");
  const r = spawnSync("bash", [vm], { encoding: "utf8", env: { ...process.env, IC_OUT: out, IC_LAKE: "/nonexistent/lake", IC_PYTHON: "/nonexistent/python", IC_DATA_ROOT: "/nonexistent/data" } });
  assert.equal(r.status, 1, r.stdout + r.stderr);
  const counts = JSON.parse(readFileSync(join(out, "verdicts.json"), "utf8")).counts;
  assert.equal(counts.error, 17); // streams B (3) + C (14) error with absent tools; stream A never runs a claim
  const total = JSON.parse(readFileSync(resolve(HERE, "..", "claims", "claims.json"), "utf8")).claims.length;
  assert.equal(counts["not-run"], total - 17);
});

test("input controls on a valid data root pass and reject exactly the named mutation", { skip: DATA ? false : "set IC_DATA_ROOT to the raw-input directory" }, () => {
  const out = mkdtempSync(join(tmpdir(), "ic-t-"));
  const r = run(["run", "--claim", "D-INPUTS-PINNED", "--claim", "N-MISSING-INPUT", "--claim", "N-CHANGED-INPUT", "--continue", "--out", out, "--data-root", DATA]);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.equal(verdict(out, "D-INPUTS-PINNED").data, "reproduced"); // acceptance control on the unmutated root
  for (const id of ["N-MISSING-INPUT", "N-CHANGED-INPUT"]) {
    const v = verdict(out, id);
    assert.equal(v.data, "rejected-input");
    assert.equal(v.evidence[0].baseline_ok, true);
  }
});
