#!/usr/bin/env node
// Reproduction eval harness — runs under plain `node` after `npm ci`
// (Test 6 compiles the production TS kernels with the repo TypeScript,
// exactly like the regression suite, and exercises them directly).
//
// This re-derives the H^2-only phenomenological conserved-matter effective
// background used by CVC-1.0 INDEPENDENTLY of
// src/lib/physics so the harness is a genuine cross-check, not a tautology.
// Crucially, it derives the CPL slope wa by NUMERICALLY differentiating the
// effective dark-energy EoS obtained from E(z) — which is what catches a sign
// error in the closed-form (w0, wa) mapping. It asserts:
//
//   1. Friedmann constraint: the closed-form E^2(z) solves its own running-vacuum
//      Friedmann equation  E^2 = Om(1+z)^3 + OL + nu*(E^2 - 1)  to machine precision.
//   2. CPL sign self-consistency: wa derived numerically from E(z) is POSITIVE for
//      nu>0 and agrees at leading order with wa = +3*nu*alpha. (A previous version coded
//      wa = -3*nu*alpha; this test now rejects that sign.)
//   3. DESI confrontation (honest): on its first-order consistency relation
//      wa = +3(1+w0) + O(nu^2), within |nu|<=0.1, the
//      H^2-line model is DISFAVOURED by DESI DR1 — best-fit nu collapses toward
//      LCDM and chi^2_min ~ 15 in the stated compressed Gaussian. DESI prefers wa < 0,
//      but this conserved-matter H^2 effective background with
//      nu>0 (quintessence, w0>-1) gives wa > 0. Reaching DESI's wa<0 needs the
//      model to move off its H^2 consistency line; the UI's H^4 / CVC-2.0 knob is
//      a phenomenological what-if, not a literature-calibrated late-time fit. The earlier
//      "fits within 2 sigma (nu~0.5,
//      chi^2~3.4)" result was an artifact of the wa sign error.
//   4. LCDM limit: nu = 0 reproduces standard flat-LCDM exactly.
//   5. CVC-2.0 teaching coefficient: an independent H^4 fixed-point expansion gives
//      dw0/dnu2 = 2*alpha and dwa/dnu2 = 6*(1+Om)*alpha at leading order, not 8*alpha.
//   6. DESI DR2 (added alongside DR1; checks 1-5 are unchanged): the same chi^2 fit of nu against the
//      DR2 (w0, wa) posteriors for DESI+CMB and DESI+CMB+{Pantheon+, Union3, DESY5}. It asserts the chain
//      moments reproduce the published marginals, the fit reproduces its own scan, the compressed
//      Gaussian tracks the published preference, and the DR1 conclusion (H^2 line disfavoured, verdict
//      "needs revision", not strongly disfavoured) is what DR2 gives. Reproduction; nothing new is claimed.
//
// Physics references (reproduction, not discovery):
//   Basilakos, Polarski, Sola (2012), PRD 86 043010 / arXiv:1204.4806 (H^2 RVM)
//   Sola Peracaula, Gomez-Valent, de Cruz Perez, Moreno-Pulido (2023),
//     Universe 9(6) 262 / arXiv:2304.11157 (running-vacuum phenomenology, w(z))
//   Sola Peracaula (2024), arXiv:2410.20382 (composite running vacuum, DESI-era)
//   Planck 2018 (arXiv:1807.06209); SH0ES Riess+ 2022 (arXiv:2112.04510);
//   DESI 2024 VI (arXiv:2404.03002)
//   DESI DR2 Results II (arXiv:2503.14738v3; PRD 112, 083515), Eqs. 25-28 and Table 6; chains: Zenodo
//     doi:10.5281/zenodo.16644577 (CC BY 4.0), summarised in data/desi-dr2-chain-moments.json

import { readFileSync } from "node:fs";

// ---- Published observational constraints (public summary statistics) --------
const PLANCK = { omega_m: 0.315, omega_lambda: 0.685, H0: 67.4 };
// DESI reports asymmetric wa errors (+0.31/-0.27). This teaching likelihood
// symmetrises them to 0.29. rho=-0.90 is a rounded reconstruction from the
// published contour/pivot, not a covariance value tabulated by DESI.
const DESI = { w0: -0.727, w0_err: 0.067, wa: -1.05, wa_err: 0.29, rho: -0.90 };
const ALPHA = PLANCK.omega_m / PLANCK.omega_lambda; // ~= 0.4599
const LINEARISED_NU_MAX_ABS = 0.1;

// ---- RVM relations (re-derived inline) --------------------------------------

// Linearised CPL mapping (conserved-matter CVC-1.0):
// w0 = -1 + nu*alpha, wa = +3*nu*alpha, to first order in nu.
// wa is POSITIVE for nu>0 (quintessence-like: w rises toward the past).
function cplFromNu(nu, alpha = ALPHA) {
  return { w0: -1 + nu * alpha, wa: 3 * nu * alpha };
}

// Analytic closed-form modified Friedmann (conserved-matter H^2 RVM, matter ~(1+z)^3):
//   E^2(z) = [Om*(1+z)^3 + OL - nu] / (1 - nu)
function E2Analytic(z, nu, Om = PLANCK.omega_m, OL = PLANCK.omega_lambda) {
  return (Om * Math.pow(1 + z, 3) + OL - nu) / (1 - nu);
}

// Effective dark-energy EoS derived FROM E(z), independent of the closed-form wa:
//   rho_DE(z)/rho_c0 = E^2 - Om(1+z)^3 ;  1 + w_eff = (1+z)/(3 rho_DE) d(rho_DE)/dz
function wEffFromE(z, nu) {
  const h = 1e-6;
  const rhoDE = (zz) => E2Analytic(zz, nu) - PLANCK.omega_m * Math.pow(1 + zz, 3);
  const dr = (rhoDE(z + h) - rhoDE(z - h)) / (2 * h);
  return -1 + ((1 + z) / (3 * rhoDE(z))) * dr;
}

// Analytic chi^2 minimum of the correlated 2D Gaussian over (w0, wa) vs nu.
// First-order map: w0(nu) = -1 + nu*alpha, wa(nu) = +3*nu*alpha.
function analyticBestNu(o = DESI, alpha = ALPHA) {
  const a = alpha / o.w0_err;        // (dw0/dnu)/sigma_w0
  const b = 3 * alpha / o.wa_err;    // (dwa/dnu)/sigma_wa  (+3, was -3)
  const c0 = (-1 - o.w0) / o.w0_err;
  const ca = -o.wa / o.wa_err;
  const rho = o.rho;
  const numerator = -a * c0 + rho * (a * ca + b * c0) - b * ca;
  const denominator = a * a - 2 * rho * a * b + b * b;
  return numerator / (denominator || 1e-10);
}

function chi2(nu, o = DESI) {
  const { w0, wa } = cplFromNu(nu);
  const pw0 = (w0 - o.w0) / o.w0_err;
  const pwa = (wa - o.wa) / o.wa_err;
  const rho = o.rho;
  return (1 / (1 - rho * rho)) * (pw0 * pw0 - 2 * rho * pw0 * pwa + pwa * pwa);
}

// ---- test runner ------------------------------------------------------------
let failures = 0;
function check(name, cond, detail) {
  const ok = !!cond;
  if (!ok) failures++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`);
}

console.log("Imagined Cosmos — reproduction eval harness\n");

// --- Test 1: closed-form E^2(z) solves the running-vacuum Friedmann constraint ---
{
  const nuTest = 0.05;
  let maxAbs = 0, worstZ = 0;
  for (let z = 0; z <= 4.2 + 1e-9; z += 0.02) {
    const E2 = E2Analytic(z, nuTest);
    // Friedmann + running vacuum (matter conserved):
    //   E^2 = Om(1+z)^3 + [ OL + nu(E^2 - 1) ]
    const residual = E2 - (PLANCK.omega_m * Math.pow(1 + z, 3) + PLANCK.omega_lambda + nuTest * (E2 - 1));
    if (Math.abs(residual) > maxAbs) { maxAbs = Math.abs(residual); worstZ = z; }
  }
  check(
    "closed-form E^2(z) solves E^2 = Om(1+z)^3 + OL + nu(E^2-1) (conserved-matter Friedmann)",
    maxAbs < 1e-12,
    `max |residual| = ${maxAbs.toExponential(2)} at z=${worstZ.toFixed(2)}`
  );
}

// --- Test 2: CPL sign self-consistency — wa from E(z) matches +3*nu*alpha at leading order
{
  const nuTest = 0.01;
  const hz = 1e-4;
  const waNumerical = (wEffFromE(hz, nuTest) - wEffFromE(-hz, nuTest)) / (2 * hz); // dw/dz|0 = wa
  const waClosed = cplFromNu(nuTest).wa; // = +3*nu*alpha
  check(
    "CPL slope is positive for small nu>0 and matches +3*nu*alpha at leading order",
    waNumerical > 0,
    `wa(numerical dw/dz|0 from E(z)) = ${waNumerical.toFixed(5)} (> 0)`
  );
  check(
    "linearised wa matches the E(z)-derived slope at leading order (consistency of theory.ts mapping)",
    Math.abs(waNumerical - waClosed) < 0.02 * Math.abs(waClosed),
    `closed-form +3*nu*alpha = ${waClosed.toFixed(5)} vs derived ${waNumerical.toFixed(5)}`
  );
}

// --- Test 3: DESI confrontation (honest) — the H^2-line model is DISFAVOURED --
{
  const nuStar = analyticBestNu();
  const { w0, wa } = cplFromNu(nuStar);
  const chi2min = chi2(nuStar);

  check(
    "H^2-line is DESI-DISFAVOURED in the stated compressed Gaussian: chi^2_min > 9",
    chi2min > 9,
    `chi^2_min = ${chi2min.toFixed(2)}, sqrt(chi^2) Mahalanobis radius = ${Math.sqrt(chi2min).toFixed(2)}`
  );
  check(
    "best-fit nu collapses toward LCDM (|nu*| < 0.1), not the spurious ~0.5",
    Math.abs(nuStar) < 0.1,
    `nu* = ${nuStar.toFixed(4)}, at which w0 = ${w0.toFixed(3)}, wa = ${wa.toFixed(3)}`
  );
  check(
    "within the teaching range, nu>0 gives wa>0, opposite to DESI's central wa<0",
    cplFromNu(LINEARISED_NU_MAX_ABS / 2).wa > 0 && DESI.wa < 0,
    `wa(nu=${LINEARISED_NU_MAX_ABS / 2}) = +${cplFromNu(LINEARISED_NU_MAX_ABS / 2).wa.toFixed(3)} vs DESI wa = ${DESI.wa}`
  );

  // Cross-check: brute-force scan minimum matches the analytic solution.
  let scanBestNu = 0, scanBest = Infinity;
  for (let nu = -LINEARISED_NU_MAX_ABS; nu <= LINEARISED_NU_MAX_ABS; nu += 0.0001) {
    const c = chi2(nu);
    if (c < scanBest) { scanBest = c; scanBestNu = nu; }
  }
  check(
    "analytic nu* matches brute-force chi^2 scan within the first-order domain",
    Math.abs(scanBestNu - nuStar) < 0.01,
    `scan nu = ${scanBestNu.toFixed(4)}, analytic = ${nuStar.toFixed(4)}`
  );
}

// --- Test 4: LCDM limit at nu = 0 --------------------------------------------
{
  const { w0, wa } = cplFromNu(0);
  check("LCDM limit: w0(nu=0) = -1", Math.abs(w0 + 1) < 1e-12, `w0 = ${w0}`);
  check("LCDM limit: wa(nu=0) = 0", Math.abs(wa) < 1e-12, `wa = ${wa}`);
  let maxRel = 0;
  for (let z = 0; z <= 4.2; z += 0.05) {
    const e = Math.sqrt(E2Analytic(z, 0));
    const lcdm = Math.sqrt(PLANCK.omega_m * Math.pow(1 + z, 3) + PLANCK.omega_lambda);
    maxRel = Math.max(maxRel, Math.abs(e - lcdm) / lcdm);
  }
  check("LCDM limit: E(z) equals flat-LCDM form", maxRel < 1e-12,
    `max rel.err = ${maxRel.toExponential(2)}`);
}

// --- Test 5: CVC-2.0 (H^4) nu2 CPL coefficients — wa is 6*(1+Om)*alpha, NOT 8*alpha ---
{
  const Om = PLANCK.omega_m, OL = PLANCK.omega_lambda;
  // exact H^4 Friedmann fixed-point (independent of theory.ts):
  //   E^2 = Om(1+z)^3 + OL + nu(E^2-1) + nu2(E^4-1)
  const E2v = (z, nu, nu2) => {
    let E = Om * Math.pow(1 + z, 3) + OL;
    for (let i = 0; i < 300; i++) {
      const n = Om * Math.pow(1 + z, 3) + OL + nu * (E - 1) + nu2 * (E * E - 1);
      if (Math.abs(n - E) < 1e-15) { E = n; break; } E = n;
    }
    return E;
  };
  const rhoDEv = (z, nu, nu2) => E2v(z, nu, nu2) - Om * Math.pow(1 + z, 3);
  const hz = 1e-5;
  const w0Of = (nu, nu2) =>
    -1 + ((rhoDEv(hz, nu, nu2) - rhoDEv(-hz, nu, nu2)) / (2 * hz)) / (3 * rhoDEv(0, nu, nu2));
  const waOf = (nu, nu2) => {
    const we = (z) => -1 + ((1 + z) / (3 * rhoDEv(z, nu, nu2))) *
      ((rhoDEv(z + hz, nu, nu2) - rhoDEv(z - hz, nu, nu2)) / (2 * hz));
    return (we(hz) - we(-hz)) / (2 * hz);
  };
  const eps = 1e-4;
  const dwa_dnu2 = (waOf(0, eps) / eps) / ALPHA;     // linear coeff, in units of alpha
  const dw0_dnu2 = ((w0Of(0, eps) + 1) / eps) / ALPHA;
  // Coefficient in units of alpha. Under flatness, OL+Om=1, so
  // 6*(OL+2*Om) = 6*(1+Om) = 7.890; multiplying by alpha gives
  // 6*Om*(OL+2*Om)/OL.
  const expected = 6 * (1 + Om);
  check(
    "CVC-2.0 H^4 wa-coefficient is 6*(1+Om)*alpha (~7.89a), NOT 8a",
    Math.abs(dwa_dnu2 - expected) < 0.05 && Math.abs(dwa_dnu2 - 8) > 0.05,
    `dwa/dnu2 = ${dwa_dnu2.toFixed(3)}a vs expected ${expected.toFixed(3)}a (8a rejected)`
  );
  check(
    "CVC-2.0 H^4 leading w0-coefficient is 2*alpha",
    Math.abs(dw0_dnu2 - 2) < 0.02,
    `dw0/dnu2 = ${dw0_dnu2.toFixed(3)}a (expect 2a)`
  );
}

// --- Test 6: DESI DR2 (reproduction). Same chi^2 fit of nu, new dataset; DR1 checks above are untouched.
// Published inputs, transcribed here independently of src/lib/physics/data.ts:
//   arXiv:2503.14738v3 Eqs. 25-28 (w0, wa marginals; wa errors are +/- asymmetric) and Table 6
//   (Delta chi2_MAP and significance of w0waCDM over LCDM). rho is not published; it comes from the
//   paper's public chains via data/desi-dr2-chain-moments.json (derived, labelled as such).
{
  const moments = JSON.parse(
    readFileSync(new URL("../data/desi-dr2-chain-moments.json", import.meta.url), "utf8")
  ).combinations;
  const symm = (p, m) => (p + m) / 2;
  const PUB = {
    desi_cmb:              { label: "DESI+CMB",           w0: -0.42,  w0e: 0.21,  wa: -1.75, wap: 0.58, wam: 0.58, dchi2: 12.5, sigma: 3.1 },
    desi_cmb_pantheonplus: { label: "DESI+CMB+Pantheon+", w0: -0.838, w0e: 0.055, wa: -0.62, wap: 0.22, wam: 0.19, dchi2: 10.7, sigma: 2.8 },
    desi_cmb_union3:       { label: "DESI+CMB+Union3",    w0: -0.667, w0e: 0.088, wa: -1.09, wap: 0.31, wam: 0.27, dchi2: 17.4, sigma: 3.8 },
    desi_cmb_desy5:        { label: "DESI+CMB+DESY5",     w0: -0.752, w0e: 0.057, wa: -0.86, wap: 0.23, wam: 0.20, dchi2: 21.0, sigma: 4.2 },
  };
  const recipes = (key) => {
    const p = PUB[key], m = moments[key];
    return {
      published: { w0: p.w0, w0_err: p.w0e, wa: p.wa, wa_err: symm(p.wap, p.wam), rho: +m.rho.toFixed(4) },
      "chain-moments": { w0: m.w0.mean, w0_err: m.w0.std, wa: m.wa.mean, wa_err: m.wa.std, rho: m.rho },
      "published, DR1 rho": { w0: p.w0, w0_err: p.w0e, wa: p.wa, wa_err: symm(p.wap, p.wam), rho: DESI.rho },
    };
  };

  // One row per (combination, recipe): the fit, solved once and reused by every check below.
  const rows = [];
  for (const key of Object.keys(PUB)) {
    for (const [recipe, o] of Object.entries(recipes(key))) {
      const nu = analyticBestNu(o);
      const a = ALPHA / o.w0_err, b = 3 * ALPHA / o.wa_err;
      const curvature = (2 / (1 - o.rho * o.rho)) * (a * a - 2 * o.rho * a * b + b * b);
      rows.push({ key, recipe, o, nu, nuErr: Math.sqrt(2 / curvature), cmin: chi2(nu, o), c0: chi2(0, o) });
    }
  }
  const headline = (key) => rows.find((r) => r.key === key && r.recipe === "published");
  const label = (key) => PUB[key].label;

  console.log(
    "\n  combination          recipe               nu*      +-     chi2_min  chi2(LCDM)  d-chi2   verdict\n" +
      rows
        .map((r) => `  ${label(r.key).padEnd(20)} ${r.recipe.padEnd(20)} ${r.nu.toFixed(4).padStart(7)} ${r.nuErr.toFixed(4).padStart(7)} ${r.cmin.toFixed(2).padStart(9)} ${r.c0.toFixed(2).padStart(11)} ${(r.c0 - r.cmin).toFixed(2).padStart(7)}   ${r.cmin > 25 ? "strongly disfavoured" : r.cmin > 4 ? "needs revision" : "within threshold"}`)
        .join("\n") +
      "\n"
  );

  // (a) the chains the correlation comes from reproduce the published marginals
  let maxMeanDiff = 0, maxSigmaRel = 0;
  for (const key of Object.keys(PUB)) {
    const p = PUB[key], m = moments[key];
    maxMeanDiff = Math.max(maxMeanDiff, Math.abs(m.w0.mean - p.w0), Math.abs(m.wa.mean - p.wa));
    maxSigmaRel = Math.max(maxSigmaRel, Math.abs(m.w0.std - p.w0e) / p.w0e, Math.abs(m.wa.std - symm(p.wap, p.wam)) / symm(p.wap, p.wam));
  }
  check(
    "DR2 chain moments reproduce the published marginals (Eqs. 25-28): means within 0.01, sigmas within 5%",
    maxMeanDiff < 0.01 && maxSigmaRel < 0.05,
    `max |mean diff| = ${maxMeanDiff.toFixed(4)}, max relative sigma diff = ${(100 * maxSigmaRel).toFixed(1)}%`
  );
  check(
    "DR2 chain correlations are strongly negative, as DR1's reconstructed -0.90 assumed",
    Object.keys(PUB).every((k) => moments[k].rho < -0.85 && moments[k].rho > -0.99),
    Object.keys(PUB).map((k) => `${label(k)}: ${moments[k].rho.toFixed(3)}`).join("; ")
  );

  // (b) the fit reproduces its own brute-force scan on every combination and recipe
  let maxScanDiff = 0;
  for (const r of rows) {
    let scanNu = 0, scanBest = Infinity;
    for (let nu = -LINEARISED_NU_MAX_ABS; nu <= LINEARISED_NU_MAX_ABS; nu += 0.0001) {
      const c = chi2(nu, r.o);
      if (c < scanBest) { scanBest = c; scanNu = nu; }
    }
    maxScanDiff = Math.max(maxScanDiff, Math.abs(scanNu - r.nu));
  }
  check("DR2: analytic nu* matches a brute-force chi^2 scan for every combination and recipe",
    maxScanDiff < 0.002, `max |scan - analytic| = ${maxScanDiff.toExponential(2)}`);

  // (c) pinned reference values for the headline (published) recipe, cross-checked against a second,
  // separate implementation (Python) when this check was written
  const PIN = {
    desi_cmb:              { nu: -0.0565, chi2min: 8.41 },
    desi_cmb_pantheonplus: { nu: -0.0028, chi2min: 9.43 },
    desi_cmb_union3:       { nu:  0.0038, chi2min: 14.71 },
    desi_cmb_desy5:        { nu:  0.0275, chi2min: 18.12 },
  };
  check(
    "DR2 headline fit: nu* and chi^2_min match the pinned reference values (nu within 0.001, chi^2 within 0.02)",
    Object.keys(PIN).every((k) => Math.abs(headline(k).nu - PIN[k].nu) < 0.001 && Math.abs(headline(k).cmin - PIN[k].chi2min) < 0.02),
    Object.keys(PIN).map((k) => `${label(k)}: nu*=${headline(k).nu.toFixed(4)}, chi2_min=${headline(k).cmin.toFixed(2)}`).join("; ")
  );

  // (d) the DR1 conclusion against DR2
  const cmins = rows.map((r) => r.cmin);
  check(
    "DR2 does not rescue the H^2 line: chi^2_min > 4 (not within the teaching threshold) for every combination and recipe",
    Math.min(...cmins) > 4,
    `smallest chi^2_min = ${Math.min(...cmins).toFixed(2)}`
  );
  check(
    "DR2 verdict stays 'needs revision': 4 < chi^2_min < 25 for every combination and recipe (none crosses 'strongly disfavoured')",
    Math.min(...cmins) > 4 && Math.max(...cmins) < 25 && rows.every((r) => Math.abs(r.nu) < LINEARISED_NU_MAX_ABS),
    `largest chi^2_min = ${Math.max(...cmins).toFixed(2)}`
  );
  check(
    "DR2 DESI+CMB+DESY5 (the DR1 combination) is more disfavoured than DR1: chi^2_min above DR1's",
    headline("desi_cmb_desy5").cmin > chi2(analyticBestNu()),
    `DR2 ${headline("desi_cmb_desy5").cmin.toFixed(2)} vs DR1 ${chi2(analyticBestNu()).toFixed(2)}`
  );
  const maxNuSig = Math.max(...rows.map((r) => Math.abs(r.nu / r.nuErr)));
  check(
    "no combination prefers a non-zero nu beyond 2 conditional sigma (|nu*|/sigma_nu < 2)",
    maxNuSig < 2,
    `max |nu*|/sigma_nu = ${maxNuSig.toFixed(2)}`
  );

  // (e) the compressed Gaussian tracks the published LCDM preference
  const ratios = Object.keys(PUB).map((k) => headline(k).c0 / PUB[k].dchi2);
  const order = (f) => Object.keys(PUB).sort((x, y) => f(x) - f(y)).join(" < ");
  check(
    "compressed Gaussian chi^2(LCDM) is 0.7-1.05 of the published |Delta chi^2_MAP| (Table 6) for every combination",
    ratios.every((r) => r > 0.7 && r < 1.05),
    Object.keys(PUB).map((k, i) => `${label(k)}: ${headline(k).c0.toFixed(1)} vs ${PUB[k].dchi2} (${ratios[i].toFixed(2)})`).join("; ")
  );
  check(
    "compressed Gaussian ranks the combinations' LCDM tension in the published order (Table 6 significance)",
    order((k) => headline(k).c0) === order((k) => PUB[k].sigma),
    order((k) => headline(k).c0)
  );

  // (f) the chains' own tail mass beyond the best H^2-line point agrees with the Gaussian expectation
  const tailRatios = Object.keys(PUB).map((k) => {
    const t = moments[k].gaussian_check.rvm_line_min;
    return t.chain_tail_mass / t.gaussian_tail_mass;
  });
  check(
    "the chains' tail mass beyond the best H^2-line point is within a factor 2 of the Gaussian expectation exp(-chi^2/2)",
    tailRatios.every((r) => r > 0.5 && r < 2),
    Object.keys(PUB).map((k, i) => `${label(k)}: ${tailRatios[i].toFixed(2)}`).join("; ")
  );
}

// --- Test 7: fp64 numerics — quadrature and growth-ODE cross-checks ----------
// Production numerics kernels (src/lib/physics/numerics.ts, growth.ts)
// exercised directly — compiled with the repo's TypeScript the same way
// the regression suite does it — and cross-checked against independent
// oracles: a fine trapezoid for distances, the Einstein-de Sitter
// analytic D(a)=a and the Carroll-Press-Turner fit for growth. The
// physics closed forms above (E2Analytic etc.) stay re-derived here;
// only the numerical kernels are the shipped ones, so a bug in the
// shipped kernel fails this harness instead of being mirrored by a copy.
// All arithmetic is IEEE-754 binary64.
{
  const { execFileSync } = await import("node:child_process");
  const { mkdtempSync, rmSync } = await import("node:fs");
  const { tmpdir } = await import("node:os");
  const { dirname, join, resolve } = await import("node:path");
  const { fileURLToPath } = await import("node:url");
  const { createRequire } = await import("node:module");
  const evalRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
  const buildDir = mkdtempSync(join(tmpdir(), "imagined-cosmos-eval-"));
  // Compiler JS entry via this very node (no .bin shim: on Windows
  // that shim is tsc.cmd, not execFileSync-able without a shell).
  const requireForTsc = createRequire(import.meta.url);
  // ONE try/catch/finally: the catch labels a compile failure
  // (the usual cause is a missing `npm ci`), the finally always
  // removes the temp build dir.
  let compiled = false;
  try {
    execFileSync(
      process.execPath,
      [requireForTsc.resolve("typescript/bin/tsc", { paths: [evalRoot] }),
       "src/lib/physics/data.ts", "src/lib/physics/numerics.ts", "src/lib/physics/growth.ts",
       "--outDir", buildDir, "--rootDir", "src/lib", "--module", "commonjs",
       "--target", "es2020", "--moduleResolution", "node", "--skipLibCheck"],
      { cwd: evalRoot, stdio: "pipe" },
    );
    compiled = true;
    const requireCjs = createRequire(import.meta.url);
    const numerics = requireCjs(join(buildDir, "physics", "numerics.js"));
    const growth = requireCjs(join(buildDir, "physics", "growth.js"));
    const dataMod = requireCjs(join(buildDir, "physics", "data.js"));
    // The D(1) pin below is shared with the regression suite, which
    // derives it from FIDUCIAL defaults: assert eval's PLANCK literal
    // IS the production FIDUCIAL source, so the two pins can never
    // silently describe different densities.
    check(
      "eval PLANCK literal equals production FIDUCIAL densities (shared D(1) pin source)",
      dataMod.FIDUCIAL.omega_m0 === PLANCK.omega_m && dataMod.FIDUCIAL.omega_lambda0 === PLANCK.omega_lambda,
      `FIDUCIAL (${dataMod.FIDUCIAL.omega_m0}, ${dataMod.FIDUCIAL.omega_lambda0}) vs PLANCK (${PLANCK.omega_m}, ${PLANCK.omega_lambda})`
    );

    const trap = (f, a, b, n) => {
      const h = (b - a) / n;
      let s = (f(a) + f(b)) / 2;
      for (let i = 1; i < n; i++) s += f(a + i * h);
      return s * h;
    };
    // nu = 0 AND nu != 0: the trapezoid integrates eval's own
    // re-derived E2Analytic, so the non-LCDM branch also has an
    // oracle independent of the shipped kernel.
    for (const [z, nu] of [[1, 0], [5, 0], [2, 0.05], [2, -0.05]]) {
      const invE = (x) => 1 / Math.sqrt(E2Analytic(x, nu));
      const sVal = numerics.adaptiveSimpson(invE, 0, z, 1e-13);
      const tVal = trap(invE, 0, z, 200000);
      check(
        `comoving chi(z=${z}, nu=${nu}): production adaptive Simpson and 200k-step trapezoid agree`,
        Math.abs(sVal - tVal) / sVal < 1e-9,
        `Simpson=${sVal.toPrecision(13)} trapezoid rel.diff=${((tVal - sVal) / sVal).toExponential(2)}`
      );
    }

    const growthD1 = (nu, Om, OL) =>
      growth.solveGrowth({ nu, omega_m0: Om, omega_lambda0: OL }).D1;
    const eds = growthD1(0, 1, 0);
    check(
      "production solveGrowth reproduces Einstein-de Sitter oracle D(1) = 1",
      Math.abs(eds - 1) < 1e-8,
      `D(1) = ${eds.toPrecision(12)}`
    );
    const Om = PLANCK.omega_m, OL = PLANCK.omega_lambda;
    const lcdmD = growthD1(0, Om, OL);
    const cpt = (2.5 * Om) / (Math.pow(Om, 4 / 7) - OL + (1 + Om / 2) * (1 + OL / 70));
    check(
      "production solveGrowth LCDM D(1) pins the converged value and matches Carroll-Press-Turner",
      Math.abs(lcdmD - 0.78781260287) < 1e-8 && Math.abs(lcdmD - cpt) < 2e-3,
      `D(1) = ${lcdmD.toPrecision(12)}, CPT fit = ${cpt.toFixed(6)}`
    );
    const rvmD = growthD1(0.05, Om, OL);
    // Equal primordial amplitude (D ~ A a^p, A = 1): at fixed Om0 the
    // nu=0.05 background's D(1) EXCEEDS LCDM's. The pre-#2388
    // "suppression" reading was the D(aStart) = aStart convention
    // factor and is retracted (see growth.ts).
    check(
      "nu = 0.05 D(1) at fixed Om0 under equal primordial amplitude (production solveGrowth)",
      rvmD > lcdmD && Math.abs(rvmD - 0.80248779689) < 1e-8,
      `D(1, nu=0.05) = ${rvmD.toPrecision(12)} > D(1, LCDM) = ${lcdmD.toPrecision(12)}`
    );
  } catch (err) {
    if (!compiled) {
      console.error("eval: could not compile production kernels with the repo TypeScript (run npm ci first)");
      if (err && err.stderr) console.error(String(err.stderr));
    }
    throw err;
  } finally {
    rmSync(buildDir, { recursive: true, force: true });
  }
}

// --- Test 8: exchange variant closed form + LCDM reduction --------------------
// The exchange background E^2 = [Om(1+z)^{3(1-nu)} + OL - nu]/(1-nu) is
// the type-I running-vacuum exchange closure of Basilakos, Plionis &
// Sola (2009, arXiv:0907.4555) / Gomez-Valent & Sola (2015): matter
// dilutes as (1+z)^{3(1-nu)} under vacuum-matter exchange, with the
// Friedmann constraint renormalized by 1/(1-nu). Scope: the closed
// form is RE-DERIVED here and must agree with an independent
// fixed-point solution of its own implicit Friedmann equation
//   E^2 = Om(1+z)^{3(1-nu)} + OL + nu (E^2 - 1)
// (iteration from E^2 = 1, contraction factor |nu| — a different
// computational path from the closed-form division, so a slip in
// solving for E^2, e.g. dividing by (1+nu), IS caught), and must
// reduce to the conserved/LCDM form at nu=0. That the SHIPPED
// theory.exchangeE2/exchangeEz implement the same form is asserted
// against the real code in tests/physics-regression.test.cjs;
// cross-implementation (transcription) validation lives in that
// suite's prototype pins — no published-value validation of the
// exchange closure is claimed at this level.
{
  const E2x = (z, nu, Om, OL) => (Om * Math.pow(1 + z, 3 * (1 - nu)) + OL - nu) / (1 - nu);
  const E2xFixedPoint = (z, nu, Om, OL) => {
    let e2 = 1;
    for (let i = 0; i < 300; i++) {
      e2 = Om * Math.pow(1 + z, 3 * (1 - nu)) + OL + nu * (e2 - 1);
    }
    return e2;
  };
  let maxRes = 0, maxRed = 0;
  for (const nu of [-0.05, 0.02, 0.08]) {
    for (let z = 0; z <= 4.2; z += 0.05) {
      const closed = E2x(z, nu, PLANCK.omega_m, PLANCK.omega_lambda);
      const iterated = E2xFixedPoint(z, nu, PLANCK.omega_m, PLANCK.omega_lambda);
      maxRes = Math.max(maxRes, Math.abs(closed - iterated));
    }
  }
  for (let z = 0; z <= 4.2; z += 0.05) {
    maxRed = Math.max(maxRed, Math.abs(E2x(z, 0, PLANCK.omega_m, PLANCK.omega_lambda) - E2Analytic(z, 0)));
  }
  // (Scope stated once in the Test 8 header above.)
  check(
    "exchange-variant E^2 closed form matches fixed-point Friedmann solution and reduces to LCDM at nu=0",
    maxRes < 1e-12 && maxRed < 1e-15,
    `max |closed-form - fixed-point| = ${maxRes.toExponential(2)}, max |nu=0 reduction diff| = ${maxRed.toExponential(2)}`
  );
}

console.log("");
if (failures > 0) {
  console.error(`${failures} check(s) FAILED`);
  process.exit(1);
}
console.log("All reproduction checks passed.");
