#!/usr/bin/env node
// Exact-background fit eval (a separate harness; eval/eval.mjs checks 1-6 are untouched).
//
// Question: does fitting the EXACT running-vacuum background (the H^2 line of theory.ts, extended to the
// early universe) directly to DESI DR2 BAO + a compressed CMB prior + a supernova sample, with no (w0, wa)
// step, change the conclusion of the CPL-route note (whitepaper/dr2-update-20261117.md)? The answer is in
// whitepaper/dr2-exact-fit-20261117.md. Label: reproduction of a known degeneracy; see the note for the
// prior-art search and the "candidate new, needs independent re-implementation" qualifier for the DR2 numbers.
//
// The checks assert:
//   1. Data integrity: fixtures match their SHA-256 manifest; BAO means equal Table IV of arXiv:2503.14738v3;
//      the CMB prior equals the paper's rounded Eqs. 35-36; the supernova compression error is < 1e-3.
//   2. Algebra: (1 - nu) S(a; nu, h) = S(a; 0, h sqrt(1-nu)) exactly, so with the CMB prior applied to the
//      model's own densities and no change of the recombination epochs, chi2 is invariant under
//      (nu, h) -> (0, h sqrt(1-nu)): the nu profile is flat to numerical precision.
//   3. Validation against DESI's own CAMB-based best-fit files (Zenodo 16644577, iminuit/{base,base_w_wa}/
//      *CMB-compressed*): r_drag to 20 ppm, LambdaCDM chi2 to 0.15, w0wa - LambdaCDM Delta-chi2 to 0.1,
//      best-fit H0, w0, wa to 0.02 km/s/Mpc, 0.01, 0.02.
//   4. TypeScript engine (compressed supernovae) = independent Python reference (full 1701 / 1829-supernova
//      samples), pinned in data/dr2-exact/python-reference.json.
//   5. The conclusion: no treatment of nu lets the H^2 line reach the w0waCDM improvement on the supernova
//      combinations, and the exact BAO + supernova likelihood does not see nu at all.

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const dir = join(root, "data", "dr2-exact");
const build = mkdtempSync(join(tmpdir(), "imagined-cosmos-exact-"));
let failures = 0;
function check(name, cond, detail) {
  const ok = !!cond;
  if (!ok) failures++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`);
}

try {
  execFileSync(
    join(root, "node_modules", ".bin", "tsc"),
    ["src/lib/physics/exact-background.ts", "src/lib/physics/exact-fit.ts", "src/lib/physics/theory.ts", "src/lib/physics/data.ts", "--outDir", build, "--rootDir", "src/lib", "--module", "commonjs", "--target", "es2020", "--moduleResolution", "node", "--skipLibCheck", "--strict"],
    { cwd: root, stdio: "pipe" },
  );
  const require = createRequire(import.meta.url);
  const bg = require(join(build, "physics", "exact-background.js"));
  const fit = require(join(build, "physics", "exact-fit.js"));
  const theory = require(join(build, "physics", "theory.js"));
  const J = (f) => JSON.parse(readFileSync(join(dir, f), "utf8"));
  const bao = J("bao.json");
  const cmb = J("cmb-prior.json");
  const manifest = J("manifest.json");
  const ref = J("python-reference.json");
  const sns = { desi_cmb: null, desi_cmb_pantheonplus: J("sn-pantheonplus.json"), desi_cmb_union3: J("sn-union3.json"), desi_cmb_desy5: J("sn-desy5.json") };
  const keys = Object.keys(sns);
  const snData = (s) => s && { name: s.name, knotsZ: s.knotsZ, c: s.c, b: s.b, M: s.M };
  const lik = (key, setup) => fit.prepareLikelihood({ bao, cmb: { mean: cmb.mean, cov: cmb.cov }, sn: snData(sns[key]) }, setup);

  console.log("Imagined Cosmos — exact-background fit eval\n");

  // ---- 1. data integrity ---------------------------------------------------------------------------
  const sha = (f) => createHash("sha256").update(readFileSync(join(dir, f))).digest("hex");
  check("fixtures match the SHA-256 manifest", Object.entries(manifest.fixtures).every(([f, h]) => sha(f) === h), `${Object.keys(manifest.fixtures).length} files`);
  const TABLE4 = [ // arXiv:2503.14738v3 Table IV, central values
    [0.295, "DV_over_rs", 7.942], [0.51, "DM_over_rs", 13.588], [0.51, "DH_over_rs", 21.863], [0.706, "DM_over_rs", 17.351],
    [0.706, "DH_over_rs", 19.455], [0.934, "DM_over_rs", 21.576], [0.934, "DH_over_rs", 17.641], [1.321, "DM_over_rs", 27.601],
    [1.321, "DH_over_rs", 14.176], [1.484, "DM_over_rs", 30.512], [1.484, "DH_over_rs", 12.817], [2.33, "DH_over_rs", 8.632], [2.33, "DM_over_rs", 38.988],
  ];
  const maxDev = Math.max(...TABLE4.map(([z, k, v]) => {
    const i = bao.z.findIndex((zz, j) => Math.abs(zz - z) < 1e-9 && bao.kind[j] === k);
    return i < 0 ? Infinity : Math.abs(bao.value[i] - v);
  }));
  check("the 13 BAO values equal Table IV of arXiv:2503.14738v3 to its 3 printed decimals (1.5e-3)", maxDev < 1.5e-3, `max |dev| = ${maxDev.toExponential(2)}`);
  const pm = cmb.paper_rounded;
  check("the unrounded CMB prior equals the paper's rounded Eqs. 35-36", cmb.mean.every((m, i) => Math.abs(m - pm.mean[i]) < 6e-6) && cmb.cov.every((row, i) => row.every((v, j) => Math.abs(v / (pm.cov_times_1e9[i][j] * 1e-9) - 1) < 2e-3)), `theta_* mean ${cmb.mean[0]} vs ${pm.mean[0]} (the paper rounds it by up to 2 sigma)`);
  const worst = Math.max(...keys.filter((k) => sns[k]).map((k) => sns[k].compression_check.max_abs_dchi2_vs_full_over_6_models));
  check("supernova compression error against the full likelihood < 1e-3 in chi2 (6 models, incl. nu = 0.3, h = 0.9)", worst < 1e-3, `worst = ${worst.toExponential(2)}`);

  // ---- 2. algebra -------------------------------------------------------------------------------------
  let algebraErr = 0;
  for (const nu of [-0.2, -0.05, 0.03, 0.2, 0.44]) for (const a of [1, 0.7, 0.3, 1 / 3, 1e-2, 1e-3, 1e-5]) {
    const p = { nu, omegaB: 0.0224, omegaC: 0.1174, h: 0.68, model: "rvm" };
    const q = { ...p, nu: 0, h: p.h * Math.sqrt(1 - nu) };
    algebraErr = Math.max(algebraErr, Math.abs(((1 - nu) * bg.hubbleSquared100(a, p)) / bg.hubbleSquared100(a, q) - 1));
  }
  check("(1 - nu) S(a; nu, h) = S(a; 0, h sqrt(1 - nu)) exactly (nu in [-0.2, 0.44], a in [1e-5, 1])", algebraErr < 1e-12, `max rel err ${algebraErr.toExponential(2)}`);
  const flat = [];
  for (const key of keys) {
    const l = lik(key, { variant: "A", matchH: false });
    for (const nu of [-0.1, 0.05, 0.3]) {
      const a = l.parts({ nu, omegaB: 0.02237, omegaC: 0.1179, h: 0.6815, model: "rvm" }).total;
      const b = l.parts({ nu: 0, omegaB: 0.02237, omegaC: 0.1179, h: 0.6815 * Math.sqrt(1 - nu), model: "rvm" }).total;
      flat.push(Math.abs(a - b));
    }
  }
  check("chi2(nu, h) = chi2(0, h sqrt(1-nu)) for BAO + CMB prior + SN with unmatched recombination (all 4 combinations)", Math.max(...flat) < 1e-7, `max |dchi2| = ${Math.max(...flat).toExponential(2)}`);
  // the model the code already has (theory.ts, matter + vacuum only): E(z; nu, Om) is exactly LambdaCDM's at Om/(1-nu)
  let twinErr = 0;
  for (const nu of [-0.3, -0.05, 0.02, 0.1, 0.44]) for (const z of [0, 0.1, 0.5, 1, 2.33, 10, 1089]) {
    const om = 0.315;
    const e = theory.computePredictions({ nu, omega_m0: om, omega_lambda0: 1 - om }).Ez(z);
    const omTwin = om / (1 - nu);
    twinErr = Math.max(twinErr, Math.abs(e / Math.sqrt(omTwin * (1 + z) ** 3 + 1 - omTwin) - 1));
  }
  check("theory.ts: E(z; nu, Om) equals LambdaCDM's E(z; 0, Om/(1-nu)) at machine precision (nu in [-0.3, 0.44], z up to 1089)", twinErr < 1e-13, `max rel err ${twinErr.toExponential(2)}`);

  // ---- 3. validation against DESI's own CAMB-based best fits ---------------------------------------------
  // data/dr2-exact/desi-bestfits.json, written by scripts/calibrate-early-sector.py from Zenodo 16644577,
  // iminuit/base{,_w_wa}/desi-bao-all[_<SN>]_CMB-compressed-theta-ombh2-ombch2/bestfit.minimum.txt
  const best = J("desi-bestfits.json");
  const DESI_MAP = Object.fromEntries(keys.map((k) => {
    const l = best.best_fits[`lcdm:${k}`];
    const c = best.best_fits[`cpl:${k}`];
    return [k, { lcdm: { chi2: l.chi2, bao: l.chi2_bao, cmb: l.chi2_cmb, sn: l.chi2_sn, h: l.h, ob: l.omega_b, oc: l.omega_c, rd: l.rdrag }, cpl: { chi2: c.chi2, w0: c.w0, wa: c.wa } }];
  }));
  const zr = best.z_drag_regression;
  const zc = bg.Z_DRAG_REF;
  check("the z_drag constants in the code are the regression on DESI's chain, and KAPPA_Z_STAR lies inside the range inferred from DESI's 8 best fits",
    Math.abs(zc.z / zr.z - 1) < 1e-8 && Math.abs(zc.omegaB / zr.omega_b - 1) < 1e-8 && Math.abs(zc.aB - zr.a_b) < 1e-8 && Math.abs(zc.aC - zr.a_c) < 1e-8 && bg.KAPPA_Z_STAR >= best.kappa_z_star.min - 1e-5 && bg.KAPPA_Z_STAR <= best.kappa_z_star.max + 1e-5,
    `kappa_z* inferred ${best.kappa_z_star.min.toFixed(5)}-${best.kappa_z_star.max.toFixed(5)}, adopted ${bg.KAPPA_Z_STAR}; z_drag rms ${zr.rms_ppm.toFixed(2)} ppm over ${zr.rows} rows`);
  check("this code's sound-horizon integral at CAMB's own z_drag reproduces CAMB's rdrag to 2 ppm over 300 chain points", Math.abs(best.r_drag_check_at_camb_zdrag.mean - 1) < 2e-6 && best.r_drag_check_at_camb_zdrag.std < 1e-6, `ratio ${best.r_drag_check_at_camb_zdrag.mean.toFixed(7)} +- ${best.r_drag_check_at_camb_zdrag.std.toExponential(1)}`);
  let rdWorst = 0;
  let snWorst = 0;
  let baoWorst = 0;
  for (const key of keys) {
    const m = DESI_MAP[key].lcdm;
    const p = { nu: 0, omegaB: m.ob, omegaC: m.oc, h: m.h, model: "rvm" };
    rdWorst = Math.max(rdWorst, Math.abs(bg.earlySector(p).rDrag / m.rd - 1));
    const l = lik(key, { variant: "A", matchH: true });
    const pt = l.parts(p);
    // chi2_BAO with DESI's own r_drag tests D_M, D_H, D_V and the covariance independently of r_d
    if (sns[key]) snWorst = Math.max(snWorst, Math.abs(pt.sn - m.sn));
    baoWorst = Math.max(baoWorst, Math.abs(pt.bao - m.bao));
  }
  check("r_drag at DESI's best-fit LCDM parameters agrees with CAMB's rdrag to 20 ppm (all 4 combinations)", rdWorst < 2e-5, `worst ${(rdWorst * 1e6).toFixed(1)} ppm`);
  check("supernova chi2 at DESI's best-fit parameters equals DESI's (Pantheon+, Union3, DES-SN5YR) to 0.01", snWorst < 0.01, `worst ${snWorst.toFixed(4)}`);
  check("BAO chi2 at DESI's best-fit LCDM parameters equals DESI's to 0.15 (it uses our r_d, so this also tests the early sector)", baoWorst < 0.15, `worst ${baoWorst.toFixed(3)}`);

  const reports = {};
  for (const key of keys) {
    reports[key] = { A: fit.nuReport(lik(key, { variant: "A", matchH: true })), B: fit.nuReport(lik(key, { variant: "B", matchH: true })), Au: fit.nuReport(lik(key, { variant: "A", matchH: false })) };
  }
  const lcdmDev = keys.map((k) => reports[k].A.lcdm.chi2 - DESI_MAP[k].lcdm.chi2);
  check("our LambdaCDM chi2_min equals DESI's CAMB-based best fit to 0.15 (all 4 combinations)", lcdmDev.every((d) => Math.abs(d) < 0.15), keys.map((k, i) => `${k}: ${lcdmDev[i].toFixed(3)}`).join("; "));
  const dDev = keys.map((k) => reports[k].A.lcdm.chi2 - reports[k].A.cpl.chi2 - (DESI_MAP[k].lcdm.chi2 - DESI_MAP[k].cpl.chi2));
  check("our w0wa - LambdaCDM Delta-chi2 equals DESI's best-fit Delta-chi2 (compressed CMB) to 0.1", dDev.every((d) => Math.abs(d) < 0.1), keys.map((k) => `${k}: ${(reports[k].A.lcdm.chi2 - reports[k].A.cpl.chi2).toFixed(3)} vs ${(DESI_MAP[k].lcdm.chi2 - DESI_MAP[k].cpl.chi2).toFixed(3)}`).join("; "));
  const hDev = keys.map((k) => Math.abs(reports[k].A.lcdm.params.h - DESI_MAP[k].lcdm.h) * 100);
  check("our LambdaCDM best-fit H0 equals DESI's to 0.02 km/s/Mpc", hDev.every((d) => d < 0.02), hDev.map((d) => d.toFixed(4)).join(", "));
  const wDev = keys.map((k) => [Math.abs(reports[k].A.cpl.params.w0 - DESI_MAP[k].cpl.w0), Math.abs(reports[k].A.cpl.params.wa - DESI_MAP[k].cpl.wa)]);
  check("our w0wa best-fit (w0, wa) equals DESI's to 0.01 and 0.02", wDev.every(([a, b]) => a < 0.01 && b < 0.02), wDev.map(([a, b]) => `${a.toFixed(4)}/${b.toFixed(4)}`).join(", "));

  // ---- 4. TypeScript (compressed SN) = Python (full SN) ------------------------------------------------------
  let dTs = 0;
  let nuTs = 0;
  let profTs = 0;
  for (const key of keys) {
    for (const [tag, pyTag] of [["A", "A"], ["B", "B"], ["Au", "A_nomatch"]]) {
      const t = reports[key][tag];
      const p = ref.combinations[key][pyTag];
      dTs = Math.max(dTs, Math.abs(t.lcdm.chi2 - p.lcdm.chi2), Math.abs(t.cpl.chi2 - p.cpl.chi2), Math.abs(t.rvmDomain.chi2 - p.rvm_domain.chi2));
      if (tag === "B") nuTs = Math.max(nuTs, Math.abs(t.rvmDomain.params.nu - p.rvm_domain.nu));
      t.profile.forEach((pt, i) => (profTs = Math.max(profTs, Math.abs(pt.dchi2 - p.profile[i].dchi2))));
    }
  }
  check("TypeScript (compressed supernovae) and Python (full samples) agree on LambdaCDM, w0wa and RVM chi2_min to 2e-3", dTs < 2e-3, `max |dchi2| = ${dTs.toExponential(2)}`);
  check("... on the nu profile (9 grid points x 4 combinations x 3 treatments) to 2e-3", profTs < 2e-3, `max = ${profTs.toExponential(2)}`);
  check("... and on the best-fit nu of treatment B to 2e-4", nuTs < 2e-4, `max |dnu| = ${nuTs.toExponential(2)}`);

  // ---- 5. the conclusion -----------------------------------------------------------------------------------------
  const flatProf = keys.map((k) => Math.max(...reports[k].Au.profile.map((p) => Math.abs(p.dchi2))));
  check("unmatched treatment: the nu profile on [-0.1, 0.1] is flat (|Delta chi2| < 1e-3), nu is degenerate with H0", flatProf.every((f) => f < 1e-3), flatProf.map((f) => f.toExponential(1)).join(", "));
  const dA = keys.map((k) => reports[k].A.lcdm.chi2 - reports[k].A.rvmDomain.chi2);
  const dB = keys.map((k) => reports[k].B.lcdm.chi2 - reports[k].B.rvmDomain.chi2);
  const dW = keys.map((k) => reports[k].A.lcdm.chi2 - reports[k].A.cpl.chi2);
  check("treatment A (matched recombination): Delta-chi2(LambdaCDM -> RVM) inside |nu| <= 0.1 is at most 1.5, with the minimum on the domain edge", dA.every((d) => d > 0 && d < 1.5) && keys.every((k) => reports[k].A.rvmDomain.atBoundary), dA.map((d) => d.toFixed(2)).join(", "));
  check("treatment B (CMB sees gravitating density): Delta-chi2 is 3-5 at nu* in (0.015, 0.03), inside the domain", dB.every((d) => d > 3 && d < 5) && keys.every((k) => reports[k].B.rvmDomain.params.nu > 0.015 && reports[k].B.rvmDomain.params.nu < 0.03 && !reports[k].B.rvmDomain.atBoundary), keys.map((k, i) => `${k}: nu*=${reports[k].B.rvmDomain.params.nu.toFixed(4)} dchi2=${dB[i].toFixed(2)}`).join("; "));
  check("w0waCDM improves the same fit by 7.5-18 on every combination (the DESI DR2 signal)", dW.every((d) => d > 7.4 && d < 18.1), dW.map((d) => d.toFixed(2)).join(", "));
  const snKeys = keys.filter((k) => sns[k]);
  check("the RVM (either treatment) reaches less than 65% of the w0wa improvement on every combination, and less than 55% with a supernova sample", keys.every((_k, i) => Math.max(dA[i], dB[i]) < 0.65 * dW[i]) && snKeys.every((k) => { const i = keys.indexOf(k); return Math.max(dA[i], dB[i]) < 0.55 * dW[i]; }), keys.map((k, i) => `${(Math.max(dA[i], dB[i]) / dW[i]).toFixed(2)}`).join(", "));
  const unrestrictedH = keys.map((k) => reports[k].A.rvmUnrestricted.params.h);
  check("treatment A unrestricted: the global minimum runs to nu ~ 0.43-0.44, H0 > 90 km/s/Mpc, outside any perturbative or physical domain", keys.every((k) => reports[k].A.rvmUnrestricted.params.nu > 0.4 && reports[k].A.rvmUnrestricted.params.nu < 0.46) && unrestrictedH.every((h) => h > 0.9), keys.map((k) => `nu*=${reports[k].A.rvmUnrestricted.params.nu.toFixed(3)} H0=${(100 * reports[k].A.rvmUnrestricted.params.h).toFixed(1)}`).join("; "));
  const G = (nu) => 1 / (1 - nu);
  check("treatment B's best-fit nu corresponds to G_eff/G - 1 of 2.0-2.5 per cent during the radiation and matter eras", keys.every((k) => { const g = G(reports[k].B.rvmDomain.params.nu) - 1; return g > 0.018 && g < 0.026; }), keys.map((k) => `${(100 * (G(reports[k].B.rvmDomain.params.nu) - 1)).toFixed(2)}%`).join(", "));

  // ---- 6. DES-Dovekie, the recalibrated DES sample (not in DESI DR2, so no DESI best fit to compare with) ----------
  const DOV = "desi_cmb_desdovekie";
  const dov = J("sn-desdovekie.json");
  sns[DOV] = dov;
  const rd = { A: fit.nuReport(lik(DOV, { variant: "A", matchH: true })), B: fit.nuReport(lik(DOV, { variant: "B", matchH: true })) };
  const pyDov = ref.combinations[DOV];
  const dovDiff = Math.max(Math.abs(rd.A.lcdm.chi2 - pyDov.A.lcdm.chi2), Math.abs(rd.A.cpl.chi2 - pyDov.A.cpl.chi2), Math.abs(rd.B.rvmDomain.chi2 - pyDov.B.rvm_domain.chi2));
  check("DES-Dovekie: supernova compression error < 1e-3 in chi2, and TypeScript = Python (full 1820 supernovae) to 2e-3", dov.compression_check.max_abs_dchi2_vs_full_over_6_models < 1e-3 && dovDiff < 2e-3, `compression ${dov.compression_check.max_abs_dchi2_vs_full_over_6_models.toExponential(1)}, TS vs Python ${dovDiff.toExponential(1)}`);
  const wDov = rd.A.lcdm.chi2 - rd.A.cpl.chi2;
  const wPP = reports.desi_cmb_pantheonplus.A.lcdm.chi2 - reports.desi_cmb_pantheonplus.A.cpl.chi2;
  const wD5 = reports.desi_cmb_desy5.A.lcdm.chi2 - reports.desi_cmb_desy5.A.cpl.chi2;
  check("DES-Dovekie: the w0wa preference lies between Pantheon+ and the original DES-SN5YR, as the recalibration papers report (arXiv:2512.20616 footnote 2)", wDov > wPP && wDov < wD5, `Pantheon+ ${wPP.toFixed(2)} < Dovekie ${wDov.toFixed(2)} < DES-SN5YR ${wD5.toFixed(2)}`);
  const dovA = rd.A.lcdm.chi2 - rd.A.rvmDomain.chi2;
  const dovB = rd.B.lcdm.chi2 - rd.B.rvmDomain.chi2;
  check("DES-Dovekie: the conclusion is unchanged (A: Delta-chi2 <= 1.5 at the edge; B: nu* in (0.015, 0.03), Delta-chi2 3-5, under 55% of the w0wa gain)", dovA > 0 && dovA < 1.5 && rd.A.rvmDomain.atBoundary && rd.B.rvmDomain.params.nu > 0.015 && rd.B.rvmDomain.params.nu < 0.03 && dovB > 3 && dovB < 5 && Math.max(dovA, dovB) < 0.55 * wDov, `A ${dovA.toFixed(2)}, B nu*=${rd.B.rvmDomain.params.nu.toFixed(4)} [${rd.B.interval.lo.toFixed(4)}, ${rd.B.interval.hi.toFixed(4)}] ${dovB.toFixed(2)}, w0wa ${wDov.toFixed(2)}`);

  // ---- 7. second Boltzmann code (scripts/boltzmann-crosscheck.py, data/dr2-exact/boltzmann-crosscheck.json) ----------
  const bc = J("boltzmann-crosscheck.json");
  const S1 = bc.part1_summary;
  check("CLASS (HyRec) and CAMB agree on z_*, z_drag, r_drag and theta_* to 5e-5 at 12 points around DESI's LambdaCDM posterior", ["z_star", "z_drag", "r_drag", "theta_star"].every((q) => S1.class_over_camb[q].max_abs < 5e-5), ["z_star", "z_drag", "r_drag", "theta_star"].map((q) => `${q} ${S1.class_over_camb[q].max_abs.toExponential(1)}`).join(", "));
  check("this code's early sector agrees with CAMB and CLASS: r_drag to 3e-5, theta_* to 1e-4 (0.4 sigma of DESI's prior), z_drag to 5e-5, z_* to 2e-4", [S1.this_over_camb, S1.this_over_class].every((x) => x.r_drag.max_abs < 3e-5 && x.theta_star.max_abs < 1e-4 && x.z_drag.max_abs < 5e-5 && x.z_star.max_abs < 2e-4), `vs CAMB: r_d ${S1.this_over_camb.r_drag.max_abs.toExponential(1)}, theta_* ${S1.this_over_camb.theta_star.max_abs.toExponential(1)}, z_* ${S1.this_over_camb.z_star.max_abs.toExponential(1)}; vs CLASS: theta_* ${S1.this_over_class.theta_star.max_abs.toExponential(1)}`);
  const P2 = bc.part2_g_scale;
  check("matched early sector = CLASS with G_eff = G/(1-nu) (full recombination and perturbation-ready code): theta_* response within 1.5e-4 and r_drag response within 5e-4 for nu in {-0.02, 0.02, 0.05, 0.1}", P2.every((r) => Math.abs(r.this_nu_over_class_nu.theta_star) < 1.5e-4 && Math.abs(r.this_nu_over_class_nu.r_drag) < 5e-4), P2.map((r) => `nu=${r.nu}: ${r.this_nu_over_class_nu.theta_star.toExponential(1)} / ${r.this_nu_over_class_nu.r_drag.toExponential(1)}`).join("; "));
  check("... and the drag and recombination epochs respond to the expansion rate in CLASS within 25 % of the response assumed here (the thermodynamic response that drives treatment A)", P2.every((r) => Math.abs(r.this_nu_over_this_0.z_drag / r.class_nu_over_class_0.z_drag - 1) < 0.25 && Math.abs(r.this_nu_over_this_0.z_star / r.class_nu_over_class_0.z_star - 1) < 0.25), P2.map((r) => `nu=${r.nu}: z_d ${(r.this_nu_over_this_0.z_drag / r.class_nu_over_class_0.z_drag).toFixed(2)}, z_* ${(r.this_nu_over_this_0.z_star / r.class_nu_over_class_0.z_star).toFixed(2)}`).join("; "));

  // ---- 8. treatment B against the full Planck PR4 CamSpec likelihood (scripts/planck-geff-profile.py, CLASS with G_scale) ----
  // Pinned results of BOBYQA best fits (no chain) of Planck PR4 CamSpec TTTEEE + native low-l TT and EE + Planck PR3 lensing + DESI DR2 BAO;
  // the supernova pair adds Pantheon+. Cobaya, CLASS and the Planck data are not run here; the numbers come from data/dr2-exact/planck-geff-profile.json.
  const pl = J("planck-geff-profile.json");
  const plAt = (nu) => pl.points.find((p) => Math.abs(p.nu - nu) < 1e-9);
  const p0 = plAt(0);
  const dm = (nu) => plAt(nu).delta_m2logpost;
  const desiFull = { H0: 68.218599, ombh2: 0.022306758, omch2: 0.11746603, camspec: 10547.629 };
  check("full CMB: our nu = 0 best fit (CLASS, native likelihoods) reproduces DESI's CAMB best fit: H0 to 0.1, omega_b to 3e-5, omega_c to 2e-4, CamSpec chi2 to 1",
    Math.abs(p0.params.H0 - desiFull.H0) < 0.1 && Math.abs(p0.params.ombh2 - desiFull.ombh2) < 3e-5 && Math.abs(p0.params.omch2 - desiFull.omch2) < 2e-4 && Math.abs(p0.chi2["planck_NPIPE_highl_CamSpec.TTTEEE"] - desiFull.camspec) < 1,
    `H0 ${p0.params.H0.toFixed(3)} (${desiFull.H0}), omega_b ${p0.params.ombh2.toFixed(6)} (${desiFull.ombh2}), omega_c ${p0.params.omch2.toFixed(5)} (${desiFull.omch2}), CamSpec ${p0.chi2["planck_NPIPE_highl_CamSpec.TTTEEE"].toFixed(2)} (${desiFull.camspec})`);
  const cmpB = reports.desi_cmb.B.profile;
  const compressedAt = (nu) => cmpB.find((q) => Math.abs(q.nu - nu) < 1e-9).dchi2;
  check("full CMB: treatment B's compressed-prior improvement does not survive: at nu = 0.02 the compressed profile gains >= 4 and the full-likelihood profile gains less than 1.5 (best of the fits)",
    compressedAt(0.02) < -4 && dm(0.02) > -1.5,
    `compressed ${compressedAt(0.02).toFixed(2)}, full ${dm(0.02).toFixed(2)}`);
  const q = pl.quadratic_fit;
  const flatBand = [0.01, 0.02, 0.03, 0.05].map(dm);
  check("full CMB + BAO: the profile is flat on 0 <= nu <= 0.05 (every Delta between -2.5 and +0.5, best around -1 to -2), rises at nu = -0.03 (>= +3), so nu is consistent with 0 at about 1 sigma and G_eff/G - 1 is within about -3 % to +8 % at 2 sigma",
    flatBand.every((v) => v > -2.5 && v < 0.5) && dm(-0.03) > 3 && dm(0.1) > 5,
    `Delta(-0.03) ${dm(-0.03).toFixed(2)}, ${[0.01, 0.02, 0.03, 0.05].map((n, i) => `Delta(${n}) ${flatBand[i].toFixed(2)}`).join(", ")}, Delta(0.10) ${dm(0.1).toFixed(2)}; quadratic vertex ${q.vertex.toFixed(3)}, half-width ${q.nu_at_delta_1.toFixed(3)}`);
  check("full CMB: the H0 direction is not free: nu = 0.10 (H0 about 72) costs more than 5 in -2 ln post, while nu = 0.05 (H0 about 70) is free", plAt(0.1) && dm(0.1) > 5 && plAt(0.05).params.H0 > 69.9 && plAt(0.05).params.H0 < 70.4, `H0 ${plAt(0.05).params.H0.toFixed(2)} at nu 0.05 (Delta ${dm(0.05).toFixed(2)}), ${plAt(0.1).params.H0.toFixed(2)} at nu 0.10 (Delta ${dm(0.1).toFixed(2)})`);
  // every point is the best of 2-4 BOBYQA passes (each a warm restart with a smaller step); the last pass of every point with |nu| <= 0.03 moved by < 0.3
  const lastMoves = pl.points.filter((p) => Math.abs(p.nu) <= 0.03 + 1e-12 && Object.keys(p.passes).length >= 2).map((p) => { const v = Object.values(p.passes); return Math.abs(v[v.length - 1] - v[v.length - 2]); });
  check("full CMB: the fits are converged where it matters: the last BOBYQA pass of every point with |nu| <= 0.03 moved -2 ln post by less than 0.3 (points above 0.03 were still falling: they are upper bounds on the profile)", lastMoves.length >= 4 && lastMoves.every((m) => m < 0.3), lastMoves.map((m) => m.toFixed(2)).join(", "));
  const pp = pl.extra.pantheonplus.points;
  const ppAt = (nu) => pp.find((p) => Math.abs(p.nu - nu) < 1e-9);
  check("full CMB + BAO + Pantheon+: nu = 0.02 gains less than 1.5 as well (the supernovae carry no information on nu)", ppAt(0.02) && ppAt(0.02).delta_m2logpost > -1.5, ppAt(0.02) ? `Delta(0.02) = ${ppAt(0.02).delta_m2logpost.toFixed(2)}` : "missing");
  const s8 = J("planck-geff-s8.json");
  const s8At = (nu) => s8.find((o) => Math.abs(o.nu - nu) < 1e-9);
  check("full CMB: the S8 a LambdaCDM lensing analysis would infer rises with nu (+0.001 to +0.012 for nu = 0.02 and 0.05), so the early-gravity rescale does not help S8", s8At(0.02).S8_gravitating - s8At(0).S8_gravitating > 0.001 && s8At(0.05).S8_gravitating - s8At(0).S8_gravitating < 0.012 && s8At(0.05).S8_gravitating > s8At(0.02).S8_gravitating, `S8 ${s8At(0).S8_gravitating.toFixed(4)} (nu 0), ${s8At(0.02).S8_gravitating.toFixed(4)} (0.02), ${s8At(0.05).S8_gravitating.toFixed(4)} (0.05)`);

  console.log("\nTable (this fit; BAO + compressed CMB + SN; nu in [-0.1, 0.1]):");
  console.log("combination              LCDM chi2   w0wa dchi2 | A: nu*  dchi2 | A free: nu*  dchi2  H0 | B: nu* [dchi2=1]       dchi2");
  for (const k of keys) {
    const r = reports[k];
    const iv = (x) => (x == null ? "  -  " : x.toFixed(3));
    console.log(`${k.padEnd(24)} ${r.A.lcdm.chi2.toFixed(3).padStart(9)} ${(r.A.lcdm.chi2 - r.A.cpl.chi2).toFixed(3).padStart(11)} | ${r.A.rvmDomain.params.nu.toFixed(3).padStart(5)} ${(r.A.lcdm.chi2 - r.A.rvmDomain.chi2).toFixed(2).padStart(5)} | ${r.A.rvmUnrestricted.params.nu.toFixed(3)} ${(r.A.lcdm.chi2 - r.A.rvmUnrestricted.chi2).toFixed(2)} ${(100 * r.A.rvmUnrestricted.params.h).toFixed(1)} | ${r.B.rvmDomain.params.nu.toFixed(4)} [${iv(r.B.interval.lo)}, ${iv(r.B.interval.hi)}] ${(r.B.lcdm.chi2 - r.B.rvmDomain.chi2).toFixed(2)}`);
  }
} finally {
  rmSync(build, { recursive: true, force: true });
}

console.log("");
if (failures > 0) {
  console.error(`${failures} check(s) FAILED`);
  process.exit(1);
}
console.log("All exact-fit checks passed.");
