/* eslint-disable @typescript-eslint/no-require-imports -- Node's built-in test runner reads CommonJS fixtures. */
const assert = require("node:assert/strict");
const { execFileSync, spawnSync } = require("node:child_process");
const { mkdtempSync, readFileSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { test } = require("node:test");

const root = join(__dirname, "..");
const cli = join(root, "verification/bin/claims.mjs");
const glossary = require("../data/research-terminology.json");
const manifest = require("../verification/claims/claims.json");

test("the command-line glossary matches the shared research terminology", () => {
  const stdout = execFileSync(process.execPath, [cli, "terminology"], { encoding: "utf8" });
  assert.deepEqual(JSON.parse(stdout), glossary);
  assert.notEqual(glossary.concepts.hypothesis.label, glossary.concepts.theorem.label);
  assert.notEqual(glossary.concepts.theorem.label, glossary.concepts.evidence.label);
});

test("the census explicitly labels each approach using the shared terminology", () => {
  const census = readFileSync(join(root, "verification/THEORY-CENSUS.md"), "utf8");
  const rows = [...census.matchAll(/^\| (\d+) \| [^\n|]+\| ([^\n|]+) \|/gm)];
  const approachKinds = ["framework", "family", "model", "mechanism", "formula", "alternative", "measure"];
  const labels = new Set(approachKinds.map((kind) => glossary.concepts[kind].label));
  assert.ok(rows.some(([, id]) => id === "38"));
  for (const [, id, kind] of rows) {
    assert.ok(labels.has(kind), `census row ${id} has invalid approach kind ${kind}`);
  }
});

test("verification reports distinguish proof, data, and control while preserving verdict kinds", (t) => {
  const output = mkdtempSync(join(tmpdir(), "cosmos-terminology-"));
  t.after(() => rmSync(output, { recursive: true }));
  const result = spawnSync(process.execPath, [cli, "report", "--out", output], { encoding: "utf8" });
  assert.equal(result.status, 2, result.stderr);
  const markdown = readFileSync(join(output, "VERDICTS.md"), "utf8");
  const verdicts = JSON.parse(readFileSync(join(output, "verdicts.json"), "utf8"));
  assert.equal(verdicts.counts["not-run"], manifest.claims.length);

  for (const [kind, concept] of Object.entries(glossary.verification)) {
    const claim = manifest.claims.find((item) => item.kind === kind);
    assert.ok(claim, `no canonical claim exercises ${kind}`);
    assert.ok(markdown.includes(`| ${claim.id} | ${concept.label} | n/a | n/a | **not-run** |`));
    assert.equal(verdicts.claims.find((item) => item.id === claim.id).kind, kind);
  }
});
