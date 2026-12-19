#!/usr/bin/env node
// Imagined Cosmos claim-manifest CLI (zero dependencies, Node >= 20).
//
//   claims.mjs validate [--root DIR]            canonical files match CANONICAL.sha256; manifest is well-formed; every
//                                                challenge theorem is covered by a claim and every claim names a real one
//   claims.mjs freeze   [--root DIR]            (maintainer) rewrite claims/CANONICAL.sha256 from the canonical file list
//   claims.mjs show     [--claim ID]            print the manifest (or one claim)
//   claims.mjs terminology                     print the research and verification glossary as JSON
//   claims.mjs run      [--claim ID]... [--group G] [--kind K] [--out DIR] [--data-root DIR] [--continue]
//                                                run each selected claim's adapters, write one verdict file per claim
//   claims.mjs report   [--out DIR]             merge the per-claim verdicts into verdicts.json and VERDICTS.md
//
// The canonical claims, tolerances, challenge statements and existing evals are fixed (hashed) independently of the
// candidate proofs and the adapters. `run` refuses to start unless `validate` passes, so a candidate cannot change what
// is being asked. Per claim there are two verdicts: `proof` (Lean Comparator + independent kernels) and `data` (replay
// of real published inputs). A claim whose result differs from its `expect` is recorded with its true status
// (fail, unreproduced, pending, error, not-run); nothing is dropped.

import { spawnSync } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { hostname } from "node:os";

const HERE = dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const cmd = argv.shift();

function opts(args) {
  const o = { claim: [], rest: [] };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--claim") o.claim.push(args[++i]);
    else if (a === "--continue") o.continue = true;
    else if (a.startsWith("--")) o[a.slice(2)] = args[++i];
    else o.rest.push(a);
  }
  return o;
}
const o = opts(argv);
const ROOT = resolve(o.root ?? join(HERE, ".."));
const REPO = resolve(ROOT, "..");
const sha256 = (p) => createHash("sha256").update(readFileSync(p)).digest("hex");
const readJson = (p) => JSON.parse(readFileSync(p, "utf8"));
const terminology = () => readJson(join(HERE, "..", "..", "data", "research-terminology.json"));

// ---- canonical file set -------------------------------------------------------------------------------------------
// Everything that defines WHAT is asked. Candidate proofs (lean/Solution*.lean, lean/Negative/*.lean except the
// paired challenges) and adapters are deliberately not in this list. Generated artifacts are not in this list
// either: lean/lake-manifest.json is written by `lake update`, so pinning it would make every claim run after
// the first lake step refuse to start.
function walk(dir, pred, out = []) {
  if (!existsSync(dir)) return out;
  for (const e of readdirSync(dir)) {
    const p = join(dir, e);
    if (statSync(p).isDirectory()) walk(p, pred, out);
    else if (pred(p)) out.push(p);
  }
  return out;
}
function canonicalFiles() {
  const v = ROOT;
  const list = [
    join(v, "claims", "claims.json"),
    join(v, "claims", "tolerances.json"),
    join(v, "PINS.json"),
    ...walk(join(v, "lean"), (p) => dirname(p) === join(v, "lean") && /^Challenge[^/]*\.lean$/.test(p.split("/").pop())),
    join(v, "lean", "lakefile.toml"),
    join(v, "lean", "lean-toolchain"),
    join(v, "python", "requirements.in"),
    join(v, "python", "requirements.lock"),
    ...walk(join(v, "lean", "Negative"), (p) => /Challenge[^/]*\.lean$/.test(p)),
    ...walk(join(v, "lean"), (p) => /comparator[^/]*\.json$/.test(p) && !p.includes("/.lake/")),
    ...walk(join(v, "lean", "controls"), (p) => p.endsWith(".json")),
    join(REPO, "eval", "eval.mjs"),
    join(REPO, "eval", "eval-exact.mjs"),
    join(REPO, "scripts", "class-g-scale.patch"),
    join(REPO, "data", "dr2-exact", "manifest.json"),
    join(REPO, "whitepaper", "prereg-euclid-dr1-v0-20261117.md"),
    join(REPO, "prereg", "euclid-dr1-v0.stamp.md"),
    join(REPO, "prereg", "allowed_signers"),
  ];
  return [...new Set(list)].filter((p) => existsSync(p)).sort();
}
const canonLine = (p) => `${sha256(p)}  ${relative(ROOT, p)}`;

function loadManifest() {
  return {
    claims: readJson(join(ROOT, "claims", "claims.json")),
    tol: readJson(join(ROOT, "claims", "tolerances.json")),
  };
}

// ---- validate -----------------------------------------------------------------------------------------------------
function validate() {
  const problems = [];
  const canonPath = join(ROOT, "claims", "CANONICAL.sha256");
  if (!existsSync(canonPath)) problems.push("claims/CANONICAL.sha256 is missing (run `freeze` once, in the commit that fixes the claims)");
  else {
    const pinned = new Map();
    for (const l of readFileSync(canonPath, "utf8").split("\n")) {
      const m = /^([0-9a-f]{64}) {2}(.+)$/.exec(l);
      if (m) pinned.set(m[2], m[1]);
    }
    const current = new Map(canonicalFiles().map((p) => [relative(ROOT, p), sha256(p)]));
    for (const [f, h] of pinned) {
      if (!current.has(f)) problems.push(`canonical file missing: ${f}`);
      else if (current.get(f) !== h) problems.push(`canonical hash mismatch: ${f} (pinned ${h.slice(0, 12)}, now ${current.get(f).slice(0, 12)})`);
    }
    for (const f of current.keys()) if (!pinned.has(f)) problems.push(`canonical file not pinned: ${f}`);
  }
  let manifest;
  try {
    manifest = loadManifest();
  } catch (e) {
    problems.push(`cannot read manifest: ${e.message}`);
  }
  if (manifest) {
    const { claims } = manifest;
    const ids = new Set();
    const adapterDir = join(ROOT, "adapters");
    for (const c of claims.claims) {
      if (ids.has(c.id)) problems.push(`duplicate claim id ${c.id}`);
      ids.add(c.id);
      if (!["proof", "data", "control"].includes(c.kind)) problems.push(`${c.id}: bad kind ${c.kind}`);
      if (!c.adapters?.length) problems.push(`${c.id}: no adapter`);
      if (!c.expect || (!c.expect.proof && !c.expect.data)) problems.push(`${c.id}: no expectation`);
      for (const a of c.adapters ?? []) {
        if (!existsSync(join(adapterDir, `${a.adapter}.py`))) problems.push(`${c.id}: adapter ${a.adapter}.py missing`);
      }
    }
    for (const r of claims.requirements) {
      const ref = r.status_from?.claim;
      if (ref && !ids.has(ref)) problems.push(`requirement ${r.id}: unknown claim ${ref}`);
      if (!ref && !r.status) problems.push(`requirement ${r.id}: neither status nor status_from`);
    }
    // theorem coverage: every theorem in a canonical challenge is claimed, and every claimed theorem exists
    const named = new Set();
    for (const c of claims.claims) for (const a of c.adapters) if (a.spec?.theorem) named.add(a.spec.theorem);
    const inChallenge = new Set();
    for (const file of readdirSync(join(ROOT, "lean")).filter((f) => /^Challenge[^/]*\.lean$/.test(f))) {
      const text = readFileSync(join(ROOT, "lean", file), "utf8");
      const ns = /^namespace\s+([\w.]+)/m.exec(text)?.[1];
      for (const m of text.matchAll(/^theorem\s+(\w+)/gm)) inChallenge.add(ns ? `${ns}.${m[1]}` : m[1]);
    }
    for (const t of inChallenge) if (!named.has(t)) problems.push(`challenge theorem has no claim: ${t}`);
    for (const t of named) if (!inChallenge.has(t)) problems.push(`claim names a theorem not in a challenge: ${t}`);
    // every comparator config permits exactly the three standard axioms
    for (const p of walk(join(ROOT, "lean"), (q) => /comparator[^/]*\.json$|controls\/.*\.json$/.test(q) && !q.includes("/.lake/"))) {
      const cfg = readJson(p);
      const ax = [...(cfg.permitted_axioms ?? [])].sort().join(",");
      if (ax !== "Classical.choice,Quot.sound,propext") problems.push(`${relative(ROOT, p)}: permitted_axioms is not exactly the three standard axioms`);
    }
  }
  return problems;
}

// ---- run ----------------------------------------------------------------------------------------------------------
const DEFAULT_TIMEOUT_S = { lean_comparator: 3600, node_eval: 900, inputs_pinned: 300, fixtures_regen: 1800, independent_replay: 1800, class_hyrec: 5400, planck_profile: 21600, euclid_stamp: 600, scorecard_six: 120, cc_numeric: 300, canonical_tamper: 300 };

function judge(claim, merged) {
  // returns status: pass | fail | unreproduced | pending | not-run | error
  const e = claim.expect;
  const notes = [];
  for (const k of ["proof", "data"]) {
    if (!e[k]) continue;
    const got = merged[k];
    if (got === undefined || got === null || got === "not-run") return { status: "not-run", notes };
    if (got === "error") return { status: "error", notes };
    if (got === "pending") return { status: "pending", notes };
    if (got === "unreproduced" && e[k] === "reproduced") return { status: "unreproduced", notes };
    if (got !== e[k]) { notes.push(`${k}: got ${got}, expected ${e[k]}`); return { status: "fail", notes }; }
    if (e.reason && k === "proof" && e[k] === "rejected") {
      if (merged.reason !== e.reason) { notes.push(`rejected for reason '${merged.reason}', expected '${e.reason}' (rejection not attributable to the intended cause)`); return { status: "fail", notes }; }
    }
  }
  return { status: "pass", notes };
}

function runClaim(claim, outDir, dataRoot) {
  const started = new Date().toISOString();
  const merged = {};
  const evidence = [];
  const versions = {};
  const inputs = {};
  const runs = [];
  for (const [i, a] of claim.adapters.entries()) {
    const nonce = randomBytes(12).toString("hex");
    const spec = { ...a.spec, claim: claim.id, expect: claim.expect, _nonce: nonce };
    const specFile = join(outDir, "specs", `${claim.id}.${i}.spec.json`);
    const outFile = join(outDir, "adapter-out", `${claim.id}.${i}.json`);
    mkdirSync(dirname(specFile), { recursive: true });
    mkdirSync(dirname(outFile), { recursive: true });
    writeFileSync(specFile, JSON.stringify(spec, null, 1));
    rmSync(outFile, { force: true }); // a result left by an earlier run must never be read as this run's
    const py = process.env.IC_PYTHON || "python3";
    const t0 = Date.now();
    const timeout = (spec.timeout_s ?? DEFAULT_TIMEOUT_S[a.adapter] ?? 1800) * 1000;
    const r = spawnSync(py, [join(ROOT, "adapters", `${a.adapter}.py`), "--claim", claim.id, "--spec", specFile, "--out", outFile, "--root", ROOT, ...(dataRoot ? ["--data-root", dataRoot] : [])], { encoding: "utf8", timeout, maxBuffer: 1 << 28, env: process.env });
    let res = null;
    if (existsSync(outFile)) { try { res = readJson(outFile); } catch { /* fallthrough */ } }
    const timedOut = r.error?.code === "ETIMEDOUT" || r.signal === "SIGTERM";
    if (res && res._nonce !== nonce) res = null; // not written by THIS run
    if (!res) {
      const bad = timedOut ? "unreproduced" : "error";
      res = { proof: claim.expect.proof ? bad : null, data: claim.expect.data ? bad : null, evidence: { summary: timedOut ? "adapter timed out" : `adapter produced no valid result (exit ${r.status}${r.error ? ", " + r.error.message : ""})`, stderr_tail: (r.stderr || "").slice(-1500), exit: r.status, timedOut } };
    }
    runs.push({ adapter: a.adapter, exit: r.status, seconds: Math.round((Date.now() - t0) / 100) / 10, timedOut });
    for (const k of ["proof", "data"]) if (res[k] !== undefined && res[k] !== null) merged[k] = res[k];
    if (res.reason) merged.reason = res.reason;
    evidence.push(res.evidence ?? {});
    Object.assign(versions, res.versions ?? {});
    Object.assign(inputs, res.inputs ?? {});
  }
  const j = judge(claim, merged);
  const adapterHashes = Object.fromEntries([...new Set(claim.adapters.map((a) => a.adapter))].map((n) => [n, sha256(join(ROOT, "adapters", `${n}.py`))]));
  return { id: claim.id, kind: claim.kind, title: claim.title, claims_sha256: sha256(join(ROOT, "claims", "claims.json")), adapter_sha256: adapterHashes, source_sha256: sourceHashes(claim), status: j.status, notes: j.notes, proof: merged.proof ?? "n/a", data: merged.data ?? "n/a", reason: merged.reason, expect: claim.expect, evidence, versions, inputs, adapters: runs, started, finished: new Date().toISOString(), host: hostname() };
}

// Every non-canonical source that can change what a verdict means: the adapters themselves, their shared
// helper, and (for Lean claims) the comparator config plus the challenge/solution modules it names. Canonical
// files are already pinned by CANONICAL.sha256 and claims_sha256; these are the candidate-side identities a
// later edit must not be able to hide behind an old verdict.
function sourceHashes(claim) {
  const files = new Set();
  for (const a of claim.adapters) {
    files.add(join("adapters", `${a.adapter}.py`));
    const cfg = a.spec?.config;
    if (cfg) {
      files.add(cfg);
      try {
        const c = readJson(join(ROOT, cfg));
        for (const m of [c.challenge_module, c.solution_module]) if (m) files.add(join("lean", m.replaceAll(".", "/") + ".lean"));
      } catch { /* a missing/unreadable config is recorded by its absence below */ }
    }
  }
  if (existsSync(join(ROOT, "adapters", "_common.py"))) files.add(join("adapters", "_common.py"));
  const out = {};
  for (const f of [...files].sort()) out[f] = existsSync(join(ROOT, f)) ? sha256(join(ROOT, f)) : null;
  return out;
}

function staleReasons(v, claim) {
  const why = [];
  for (const [name, h] of Object.entries(v.adapter_sha256 ?? {})) {
    const p = join(ROOT, "adapters", `${name}.py`);
    const cur = existsSync(p) ? sha256(p) : null;
    if (!cur || !cur.startsWith(h)) why.push(`adapter ${name} changed since the verdict was produced; rerun`);
  }
  if (!v.source_sha256) { why.push("verdict predates source binding (no source_sha256); rerun"); return why; }
  const cur = sourceHashes(claim);
  for (const f of new Set([...Object.keys(v.source_sha256), ...Object.keys(cur)])) {
    if (v.source_sha256[f] !== cur[f]) why.push(`source ${f} changed since the verdict was produced; rerun`);
  }
  return why;
}

function select(manifest) {
  const known = new Set(manifest.claims.claims.map((c) => c.id));
  const unknown = o.claim.filter((id) => !known.has(id));
  if (unknown.length) {
    console.error(`unknown claim id(s): ${unknown.join(", ")} (refusing to run a partial selection)`);
    process.exit(64);
  }
  let cs = manifest.claims.claims;
  if (o.claim.length) cs = cs.filter((c) => o.claim.includes(c.id));
  if (o.group) cs = cs.filter((c) => c.group === o.group);
  if (o.kind) cs = cs.filter((c) => c.kind === o.kind);
  if (!cs.length) {
    console.error("no claims selected: nothing was checked (unknown --group/--kind, or an empty selection); refusing to report success");
    process.exit(64);
  }
  return cs;
}

function report(outDir, manifest) {
  const dir = join(outDir, "claims");
  const have = new Map();
  if (existsSync(dir)) for (const f of readdirSync(dir)) if (f.endsWith(".json")) { const v = readJson(join(dir, f)); have.set(v.id, v); }
  const cur = sha256(join(ROOT, "claims", "claims.json"));
  const rows = manifest.claims.claims.map((c) => {
    const v = have.get(c.id);
    if (!v) return { id: c.id, kind: c.kind, title: c.title, status: "not-run", proof: "n/a", data: "n/a", expect: c.expect };
    if (v.claims_sha256 !== cur) return { ...v, status: "stale", notes: [...(v.notes ?? []), "verdict was produced against a different claims.json; rerun"] };
    const why = staleReasons(v, c);
    if (why.length) return { ...v, status: "stale", notes: [...(v.notes ?? []), ...why] };
    return v;
  });
  const byId = new Map(rows.map((r) => [r.id, r]));
  const reqs = manifest.claims.requirements.map((r) => {
    if (r.status) return { id: r.id, text: r.text, status: r.status, note: r.note };
    const src = byId.get(r.status_from.claim);
    return { id: r.id, text: r.text, status: src?.status === "pass" ? r.status_from.if_ok : `undetermined (${r.status_from.claim} is ${src?.status ?? "not-run"})`, note: r.note, from: r.status_from.claim };
  });
  const counts = {};
  for (const r of rows) counts[r.status] = (counts[r.status] ?? 0) + 1;
  const out = { schema: "imagined-cosmos/verdicts/v1", generated: new Date().toISOString(), claims_sha256: sha256(join(ROOT, "claims", "claims.json")), counts, claims: rows, requirements: reqs };
  writeFileSync(join(outDir, "verdicts.json"), JSON.stringify(out, null, 1) + "\n");
  const esc = (s) => String(s ?? "").replace(/\|/g, "\\|").replace(/\n/g, " ");
  const ev = (r) => {
    const e = (r.evidence ?? []).find((x) => x && x.summary);
    return e ? e.summary : (r.notes ?? []).join("; ");
  };
  const verificationKinds = terminology().verification;
  const kindLegend = Object.values(verificationKinds)
    .map(({ label, definition }) => `- **${label}**. ${definition}`)
    .join("\n");
  let md = `# Verdicts\n\nGenerated ${out.generated} from claims.json sha256 \`${out.claims_sha256.slice(0, 16)}\`. Counts: ${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(", ")}.\n\n${kindLegend}\n\n| Claim | Verification kind | Proof verdict | Data verdict | Status | Evidence |\n|---|---|---|---|---|---|\n`;
  for (const r of rows) md += `| ${r.id} | ${verificationKinds[r.kind]?.label ?? r.kind} | ${r.proof} | ${r.data} | **${r.status}** | ${esc(ev(r)).slice(0, 220)} |\n`;
  md += `\n## Requirements of the cosmological-constant challenge\n\n| Requirement | Status | Note |\n|---|---|---|\n`;
  for (const r of reqs) md += `| ${r.id}: ${esc(r.text)} | **${r.status}** | ${esc(r.note)} |\n`;
  const notable = rows.filter((r) => !["pass"].includes(r.status));
  md += `\n## Retained: everything that is not a plain pass\n\n`;
  md += notable.length ? notable.map((r) => `- **${r.id}** (${r.status}): ${esc(r.title)}${r.notes?.length ? " — " + esc(r.notes.join("; ")) : ""}`).join("\n") : "- none";
  md += "\n";
  writeFileSync(join(outDir, "VERDICTS.md"), md);
  return out;
}

// ---- dispatch -----------------------------------------------------------------------------------------------------
if (cmd === "validate") {
  const p = validate();
  if (p.length) { console.error(`INVALID (${p.length}):\n- ` + p.join("\n- ")); process.exit(1); }
  console.log(`valid: ${canonicalFiles().length} canonical files match CANONICAL.sha256; manifest well-formed`);
} else if (cmd === "freeze") {
  const lines = canonicalFiles().map(canonLine).join("\n") + "\n";
  writeFileSync(join(ROOT, "claims", "CANONICAL.sha256"), lines);
  console.log(`froze ${canonicalFiles().length} canonical files`);
} else if (cmd === "show") {
  const { claims } = loadManifest();
  const cs = o.claim.length ? claims.claims.filter((c) => o.claim.includes(c.id)) : claims.claims;
  for (const c of cs) console.log(`${c.id.padEnd(28)} ${c.kind.padEnd(8)} ${JSON.stringify(c.expect)}  ${c.title}`);
  if (!o.claim.length) console.log(`\n${cs.length} claims, ${claims.requirements.length} requirements`);
} else if (cmd === "terminology") {
  console.log(JSON.stringify(terminology(), null, 2));
} else if (cmd === "run") {
  const p = validate();
  if (p.length) { console.error(`refusing to run: canonical files changed or manifest invalid:\n- ` + p.join("\n- ")); process.exit(1); }
  const manifest = loadManifest();
  const outDir = resolve(o.out ?? join(ROOT, "results"));
  mkdirSync(join(outDir, "claims"), { recursive: true });
  const cs = select(manifest);
  let bad = 0, soft = 0;
  for (const c of cs) {
    const v = runClaim(c, outDir, o["data-root"] ?? process.env.IC_DATA_ROOT);
    writeFileSync(join(outDir, "claims", `${c.id}.json`), JSON.stringify(v, null, 1) + "\n");
    console.log(`${v.status.toUpperCase().padEnd(12)} ${c.id.padEnd(28)} proof=${v.proof} data=${v.data}${v.notes.length ? "  [" + v.notes.join("; ") + "]" : ""}`);
    if (v.status === "pass") continue;
    if (["unreproduced", "pending", "not-run"].includes(v.status)) soft++;
    else bad++;
    if (!o.continue && bad) break;
  }
  report(outDir, manifest);
  process.exit(bad ? 1 : soft ? 2 : 0);
} else if (cmd === "report") {
  const manifest = loadManifest();
  const outDir = resolve(o.out ?? join(ROOT, "results"));
  const r = report(outDir, manifest);
  console.log(JSON.stringify(r.counts));
  const bad = ["fail", "error", "stale"].reduce((n, k) => n + (r.counts[k] ?? 0), 0);
  const soft = ["unreproduced", "pending", "not-run"].reduce((n, k) => n + (r.counts[k] ?? 0), 0);
  process.exit(bad ? 1 : soft ? 2 : 0);
} else {
  console.error("usage: claims.mjs validate|freeze|show|terminology|run|report [options]  (see the header of this file)");
  process.exit(64);
}
