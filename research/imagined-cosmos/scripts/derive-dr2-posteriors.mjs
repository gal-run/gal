#!/usr/bin/env node
// Derive the (w0, wa) posterior moments of the DESI DR2 w0waCDM chains. Zero dependencies.
//
// Input : the folders written by `scripts/fetch-dr2-chains.py` (cobaya chains from the public DESI
//         DR2 Results II supplementary data, Zenodo doi:10.5281/zenodo.16644577, CC BY 4.0).
// Output: data/desi-dr2-chain-moments.json  (committed; read by eval/eval.mjs and the regression test).
//
// This is a REPRODUCTION step. It summarises a published posterior; it measures nothing new.
//
//   moments  : weighted mean, standard deviation and correlation of (w0, wa) after discarding the
//              first 30 % of every chain (getdist's default for cobaya chains). These reproduce the
//              published marginals (arXiv:2503.14738v3 Eqs. 25-28) and the chains' own margestats.
//   gaussian check: the compressed fit treats a skewed posterior as a Gaussian. The chain's own tail mass
//              beyond the Gaussian Mahalanobis radius of the LambdaCDM point and of the best point on the
//              H^2 running-vacuum line, (w0, wa) = (-1 + nu*alpha, 3*nu*alpha) with |nu| <= 0.1, is
//              compared with the Gaussian expectation exp(-chi2/2).
//
// Usage: node scripts/derive-dr2-posteriors.mjs <chains-dir> [--out data/desi-dr2-chain-moments.json]

import { createHash } from "node:crypto";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

const ALPHA = 0.315 / 0.685; // Planck 2018 Omega_m0 / Omega_Lambda0, as in src/lib/physics/data.ts
const NU_MAX = 0.1; // linearised teaching domain, as in src/lib/physics/theory.ts
const BURN_IN = 0.3;

const COMBINATIONS = {
  desi_cmb: "DESI DR2 BAO + CMB",
  desi_cmb_pantheonplus: "DESI DR2 BAO + CMB + Pantheon+",
  desi_cmb_union3: "DESI DR2 BAO + CMB + Union3",
  desi_cmb_desy5: "DESI DR2 BAO + CMB + DES-SN5YR",
};

function loadChain(dir) {
  const files = readdirSync(dir).filter((f) => /^chain\.\d+\.txt$/.test(f)).sort();
  if (files.length === 0) throw new Error(`no chain.N.txt files in ${dir}`);
  const rows = [];
  const meta = [];
  for (const f of files) {
    const text = readFileSync(join(dir, f));
    meta.push({ name: f, bytes: text.length, sha256: createHash("sha256").update(text).digest("hex") });
    const lines = text.toString("utf8").split("\n").filter((l) => l.trim() !== "");
    const header = lines.find((l) => l.startsWith("#")).replace(/^#/, "").trim().split(/\s+/);
    const iw = header.indexOf("weight");
    const i0 = header.indexOf("w");
    const ia = header.indexOf("wa");
    if (iw < 0 || i0 < 0 || ia < 0) throw new Error(`${f}: missing weight/w/wa columns`);
    const body = lines.filter((l) => !l.startsWith("#"));
    for (let k = Math.floor(body.length * BURN_IN); k < body.length; k++) {
      const p = body[k].trim().split(/\s+/);
      rows.push([Number(p[iw]), Number(p[i0]), Number(p[ia])]);
    }
  }
  return { rows, meta };
}

function moments(rows) {
  let W = 0, W2 = 0, m0 = 0, ma = 0;
  for (const [w, x, y] of rows) { W += w; W2 += w * w; m0 += w * x; ma += w * y; }
  m0 /= W; ma /= W;
  let v0 = 0, va = 0, c = 0, w0min = Infinity, w0max = -Infinity, wamin = Infinity, wamax = -Infinity;
  for (const [w, x, y] of rows) {
    v0 += w * (x - m0) ** 2; va += w * (y - ma) ** 2; c += w * (x - m0) * (y - ma);
    w0min = Math.min(w0min, x); w0max = Math.max(w0max, x); wamin = Math.min(wamin, y); wamax = Math.max(wamax, y);
  }
  v0 /= W; va /= W; c /= W;
  return {
    weight_sum: W,
    n_eff: (W * W) / W2,
    w0: { mean: m0, std: Math.sqrt(v0) },
    wa: { mean: ma, std: Math.sqrt(va) },
    rho: c / Math.sqrt(v0 * va),
    cov: [[v0, c], [c, va]],
    range: { w0: [w0min, w0max], wa: [wamin, wamax] },
  };
}

// Gaussian-approximation check. The compressed fit treats the posterior as a Gaussian with these
// moments. Compare the Mahalanobis chi2 the Gaussian assigns to (a) the LambdaCDM point and (b) the best
// point on the H^2 running-vacuum line with the tail mass the chain itself puts beyond the same radius.
// Expected for a Gaussian: exp(-chi2/2) (two degrees of freedom). The chain resolves tail masses only down
// to about 1 / n_eff, which is stored beside them; read small masses with that resolution in mind.
function tailCheck(rows, mom) {
  const [[v0, c], [, va]] = mom.cov;
  const det = v0 * va - c * c;
  const chi2 = (x, y) => {
    const dx = x - mom.w0.mean, dy = y - mom.wa.mean;
    return (va * dx * dx - 2 * c * dx * dy + v0 * dy * dy) / det;
  };
  let lineMin = Infinity, lineNu = 0;
  for (let k = -2000; k <= 2000; k++) {
    const nu = (k / 2000) * NU_MAX;
    const q = chi2(-1 + nu * ALPHA, 3 * nu * ALPHA);
    if (q < lineMin) { lineMin = q; lineNu = nu; }
  }
  const lcdm = chi2(-1, 0);
  const tail = (q) => {
    let m = 0;
    for (const [w, x, y] of rows) if (chi2(x, y) >= q) m += w;
    return m / mom.weight_sum;
  };
  const point = (q) => ({ gaussian_chi2: q, gaussian_tail_mass: Math.exp(-q / 2), chain_tail_mass: tail(q) });
  return {
    note: "tail mass beyond the Gaussian Mahalanobis radius; resolution about 1/n_eff",
    resolution_1_over_n_eff: 1 / mom.n_eff,
    lcdm: point(lcdm),
    rvm_line_min: { ...point(lineMin), nu: lineNu },
  };
}

const argv = process.argv.slice(2);
const outIdx = argv.indexOf("--out");
const out = resolve(outIdx >= 0 ? argv[outIdx + 1] : "data/desi-dr2-chain-moments.json");
const root = argv.find((a, i) => !a.startsWith("--") && argv[i - 1] !== "--out");
if (!root) { console.error("usage: derive-dr2-posteriors.mjs <chains-dir> [--out FILE]"); process.exit(2); }

const result = {
  schema: "desi-dr2-chain-moments/1",
  generated_by: "scripts/derive-dr2-posteriors.mjs",
  status: "reproduction: summary of a published posterior, no new measurement",
  source: {
    paper: "DESI Collaboration, DESI DR2 Results II (arXiv:2503.14738v3; Phys. Rev. D 112, 083515)",
    data: "DESI DR2 Results II: Supplementary data, Zenodo doi:10.5281/zenodo.16644577 (CC BY 4.0), cosmology_chains/cobaya/base_w_wa/",
  },
  method: {
    burn_in_fraction: BURN_IN,
    alpha: ALPHA,
    nu_domain: NU_MAX,
    note: "moments are weighted sample moments of the (w0, wa) chain columns; rho is their correlation",
  },
  combinations: {},
};

for (const [key, label] of Object.entries(COMBINATIONS)) {
  const dir = join(resolve(root), key);
  const { rows, meta } = loadChain(dir);
  const mom = moments(rows);
  const margestats = readFileSync(join(dir, "chain.margestats"), "utf8")
    .split("\n").filter((l) => /^(w|wa)\s/.test(l)).map((l) => l.trim().split(/\s{2,}/).slice(0, 2).join(" | "));
  result.combinations[key] = { label, files: meta, rows_after_burn_in: rows.length, ...mom, margestats, gaussian_check: tailCheck(rows, mom) };
  console.error(`${key}: w0 ${mom.w0.mean.toFixed(4)} +- ${mom.w0.std.toFixed(4)}, wa ${mom.wa.mean.toFixed(4)} +- ${mom.wa.std.toFixed(4)}, rho ${mom.rho.toFixed(4)}`);
}

writeFileSync(out, JSON.stringify(result, null, 2) + "\n");
console.error(`wrote ${out}`);
