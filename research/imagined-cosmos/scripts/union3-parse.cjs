#!/usr/bin/env node
// The ONE Union3 fixture parser, shared by scripts/verify-union3-data.cjs
// and tests/physics-regression.test.cjs so a parse fix cannot land in
// one consumer and silently diverge from the other. The Python
// prototype (tests/prototypes/proto-union3.py) deliberately keeps its
// OWN parser: it is the cross-implementation check, and sharing this
// code with it would defeat that purpose.
//
// Format (CobayaSampler/sn_data Union3, pinned commit in sne.ts):
// - lcparam_full.txt: header "#name zcmb zhel dz mb dmb x1 dx1 color
//   dcolor 3rdvar d3rdvar cov_m_s cov_m_c cov_s_c set ra dec biascor"
//   names 19 columns, but every data row carries 18 fields: the
//   trailing `biascor` column is absent from the rows (upstream
//   quirk, verified against the pinned bytes). Field 1 (zcmb) -> z,
//   field 4 (mb) -> mu. Arity is ASSERTED per row so an upstream
//   column change fails loudly instead of shifting the parse.
// - mag_covmat.txt: first token N, then N^2 row-major entries.
"use strict";

function parseLcparam(text) {
  const lines = text.split("\n").filter((l) => l.trim().length > 0);
  const header = lines[0];
  if (!header || !header.startsWith("#")) {
    throw new Error("union3 lcparam: missing #-header line");
  }
  const names = header.slice(1).trim().split(/\s+/);
  // The dropped trailing field is `biascor` (see header note): rows
  // must carry exactly names.length - 1 fields, and the last header
  // name must be the known dropped one — any other arity is drift.
  // The fields actually read must be the named ones: an upstream
  // column drop/shift that preserved total arity would otherwise
  // silently shift z/mu.
  if (names[1] !== "zcmb" || names[4] !== "mb") {
    throw new Error(
      `union3 lcparam: expected zcmb at field 1 and mb at field 4 (got "${names[1]}", "${names[4]}") — upstream column drift?`,
    );
  }
  if (names[names.length - 1] !== "biascor") {
    throw new Error(`union3 lcparam: unexpected last header field "${names[names.length - 1]}" (expected the dropped "biascor")`);
  }
  const expectedFields = names.length - 1;
  const points = [];
  for (const line of lines.slice(1)) {
    if (line.startsWith("#")) continue;
    const f = line.trim().split(/\s+/);
    if (f.length !== expectedFields) {
      throw new Error(
        `union3 lcparam: row "${f[0]}" has ${f.length} fields, expected ${expectedFields} ` +
          `(19 header names minus the absent trailing biascor) — upstream column drift?`,
      );
    }
    const z = Number(f[1]);
    const mu = Number(f[4]);
    if (!Number.isFinite(z) || !Number.isFinite(mu)) {
      throw new Error(`union3 lcparam: non-finite z/mu in row "${f[0]}"`);
    }
    points.push({ name: f[0], z, mu });
  }
  return points;
}

function parseCovmat(text) {
  const vals = text.trim().split(/\s+/).map(Number);
  const n = vals[0];
  if (!Number.isInteger(n) || n <= 0) {
    throw new Error(`union3 covmat: first token must be a positive integer N (got ${vals[0]})`);
  }
  if (vals.length !== 1 + n * n) {
    throw new Error(`union3 covmat: expected 1 + ${n}^2 = ${1 + n * n} tokens, got ${vals.length}`);
  }
  if (!vals.every(Number.isFinite)) {
    throw new Error("union3 covmat: non-finite entry");
  }
  const cov = [];
  for (let i = 0; i < n; i++) cov.push(vals.slice(1 + i * n, 1 + (i + 1) * n));
  return cov;
}

module.exports = { parseLcparam, parseCovmat };
