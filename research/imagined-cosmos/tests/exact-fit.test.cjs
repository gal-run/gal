/* eslint-disable @typescript-eslint/no-require-imports -- Node's built-in test runner loads temporary CommonJS output. */
// Unit tests for the exact-background fit (src/lib/physics/exact-background.ts, exact-fit.ts). The headline
// numbers and the comparison with DESI's own best fits and with the Python reference live in
// eval/eval-exact.mjs; these tests pin the engine's building blocks and its failure modes.
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { mkdtempSync, readFileSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join, resolve } = require("node:path");
const { after, before, test } = require("node:test");

const root = resolve(__dirname, "..");
let buildDir;
let bg;
let fit;
const J = (f) => JSON.parse(readFileSync(join(root, "data", "dr2-exact", f), "utf8"));

before(() => {
  buildDir = mkdtempSync(join(tmpdir(), "imagined-cosmos-exact-test-"));
  execFileSync(
    join(root, "node_modules", ".bin", "tsc"),
    ["src/lib/physics/exact-background.ts", "src/lib/physics/exact-fit.ts", "--outDir", buildDir, "--rootDir", "src/lib", "--module", "commonjs", "--target", "es2020", "--moduleResolution", "node", "--skipLibCheck", "--strict"],
    { cwd: root, stdio: "pipe" },
  );
  bg = require(join(buildDir, "physics", "exact-background.js"));
  fit = require(join(buildDir, "physics", "exact-fit.js"));
});

after(() => rmSync(buildDir, { recursive: true, force: true }));

const P = { nu: 0, omegaB: 0.02237, omegaC: 0.1179, h: 0.6815, model: "rvm" };

function simpson(f, a, b, n) {
  const h = (b - a) / n;
  let s = f(a) + f(b);
  for (let i = 1; i < n; i++) s += (i % 2 ? 4 : 2) * f(a + i * h);
  return (s * h) / 3;
}

test("photon and neutrino densities match the standard values", () => {
  assert.ok(Math.abs(bg.OMEGA_GAMMA_H2 / 2.4728e-5 - 1) < 1e-3, "omega_gamma h^2 = 2.4728e-5 for T = 2.7255 K");
  const wnu = bg.omegaNuMassiveTodayH2();
  assert.ok(wnu > 6.40e-4 && wnu < 6.50e-4, `0.06 eV massive species today: ${wnu}`);
  assert.ok(Math.abs(wnu / (0.06 / 93.14) - 1) < 0.01, "within 1% of m / 93.14 eV");
  assert.ok(Math.abs(bg.nuRatio(1e-7) - 1) < 1e-9, "relativistic limit");
  let prev = 0;
  for (const a of [1e-4, 1e-3, 1e-2, 0.1, 0.5, 1]) {
    const r = bg.nuRatio(a);
    assert.ok(r > prev, "the massive-neutrino density ratio grows with a");
    prev = r;
  }
  assert.throws(() => bg.nuRatio(1.5), RangeError, "outside the table");
});

test("E(0) = 1 for the RVM and for CPL, and CPL(-1, 0) is LambdaCDM", () => {
  for (const nu of [-0.2, 0, 0.3]) assert.ok(Math.abs(bg.eOfZ(0, { ...P, nu }) - 1) < 1e-14);
  const cpl = { ...P, model: "cpl", w0: -0.7, wa: -0.9 };
  assert.ok(Math.abs(bg.eOfZ(0, cpl) - 1) < 1e-14);
  for (const z of [0.3, 1, 5, 1000]) {
    assert.ok(Math.abs(bg.eOfZ(z, { ...P, model: "cpl", w0: -1, wa: 0 }) / bg.eOfZ(z, P) - 1) < 1e-13);
  }
});

test("quadratures agree with brute-force Simpson integration", () => {
  const p = { ...P, nu: 0.05 };
  for (const z of [0.3, 2.33, 10, 1089]) {
    const x = (zz) => 1 / bg.eOfZ(zz, p);
    // integrate in ln(1+z) for the high-redshift cases so Simpson stays accurate
    const ref = (299792.458 / (100 * p.h)) * simpson((u) => Math.exp(u) * x(Math.expm1(u)), 0, Math.log1p(z), 200000);
    assert.ok(Math.abs(bg.comovingDistance(z, p) / ref - 1) < 1e-9, `D_M(${z})`);
  }
  const zx = 1060;
  const aX = 1 / (1 + zx);
  const ref = simpson((a) => {
    const rb = ((0.75 * p.omegaB) / bg.OMEGA_GAMMA_H2) * a;
    return 299792.458 / Math.sqrt(3 * (1 + rb)) / (100 * Math.sqrt(a ** 4 * bg.hubbleSquared100(a, p)));
  }, 1e-14, aX, 20000); // a = 0 itself is 0 * infinity; the part below 1e-14 is ~2e-11 of r_s
  assert.ok(Math.abs(bg.soundHorizon(zx, p) / ref - 1) < 1e-9, "sound horizon");
});

test("the Friedmann-line identity (1-nu) S(a; nu, h) = S(a; 0, h sqrt(1-nu)) holds exactly", () => {
  for (const nu of [-0.3, 0.07, 0.44]) for (const a of [1, 0.5, 1e-3, 1e-5]) {
    const lhs = (1 - nu) * bg.hubbleSquared100(a, { ...P, nu });
    const rhs = bg.hubbleSquared100(a, { ...P, nu: 0, h: P.h * Math.sqrt(1 - nu) });
    assert.ok(Math.abs(lhs / rhs - 1) < 1e-13);
  }
});

test("a larger nu expands the early universe faster and shrinks the sound horizon as sqrt(1-nu)", () => {
  const base = bg.earlySector({ ...P }, false);
  const nu = 0.1;
  const run = bg.earlySector({ ...P, nu }, false);
  assert.ok(Math.abs(run.rDrag / base.rDrag - Math.sqrt(1 - nu) * 1) < 2e-3, "r_d scales as sqrt(1 - nu) at fixed densities (the late-time part and H0 move it slightly)");
  assert.ok(run.rDrag < base.rDrag);
});

test("the fixtures are consistent supernova sufficient statistics", () => {
  for (const f of ["sn-union3.json", "sn-pantheonplus.json", "sn-desy5.json"]) {
    const sn = J(f);
    assert.equal(sn.knotsZ.length, sn.b.length);
    assert.equal(sn.M.length, sn.b.length);
    assert.ok(Math.abs(sn.b.reduce((s, v) => s + v, 0)) < 1e-6, `${f}: b sums to zero (offset invariance)`);
    for (const row of sn.M) assert.ok(Math.abs(row.reduce((s, v) => s + v, 0)) < 1e-6, `${f}: M 1 = 0`);
    assert.ok(sn.compression_check.max_abs_dchi2_vs_full_over_6_models < 1e-3);
  }
});

function lik(snFile, setup) {
  const sn = snFile ? J(snFile) : null;
  const cmb = J("cmb-prior.json");
  return fit.prepareLikelihood({ bao: J("bao.json"), cmb: { mean: cmb.mean, cov: cmb.cov }, sn: sn && { name: sn.name, knotsZ: sn.knotsZ, c: sn.c, b: sn.b, M: sn.M } }, setup ?? { variant: "A", matchH: true });
}

test("chi2 parts agree with the whitened residual vector, and the supernova offset is marginalised", () => {
  const l = lik("sn-union3.json");
  for (const p of [P, { ...P, nu: 0.02, h: 0.69 }, { ...P, model: "cpl", w0: -0.8, wa: -0.5 }]) {
    const parts = l.parts(p);
    const r = l.resid(p);
    assert.ok(Math.abs(parts.total - (r.reduce((s, v) => s + v * v, 0) + l.snFloor)) < 1e-8);
    assert.ok(Math.abs(parts.bao + parts.cmb + parts.sn - parts.total) < 1e-10);
  }
  // an additive offset in the distance modulus (a change of H0 that only rescales D_M) leaves chi2_SN unchanged
  const a = l.parts({ ...P, nu: 0, h: 0.6815 }).sn;
  const b = l.parts({ ...P, nu: 0.3, h: 0.6815 / Math.sqrt(1 - 0.3) }).sn;
  assert.ok(Math.abs(a - b) < 1e-8, "D_M -> D_M / sqrt(1-nu)-type rescalings are offsets");
});

test("the minimiser recovers a synthetic LambdaCDM universe exactly", () => {
  const bao = J("bao.json");
  const truth = { nu: 0, omegaB: 0.0224, omegaC: 0.1180, h: 0.68, model: "rvm" };
  const e = bg.earlySector(truth, true);
  const model = bao.z.map((z, i) => {
    const dm = bg.comovingDistance(z, truth);
    const dh = bg.hubbleDistance(z, truth);
    return bao.kind[i] === "DM_over_rs" ? dm / e.rDrag : bao.kind[i] === "DH_over_rs" ? dh / e.rDrag : Math.cbrt(z * dm * dm * dh) / e.rDrag;
  });
  const cmb = J("cmb-prior.json");
  const l = fit.prepareLikelihood({ bao: { ...bao, value: model }, cmb: { mean: [e.thetaStar, truth.omegaB, truth.omegaB + truth.omegaC], cov: cmb.cov }, sn: null }, { variant: "A", matchH: true });
  const r = fit.minimise(l, "rvm", { nu: 0 }, { h: 0.7, omegaC: 0.12 });
  assert.ok(r.chi2 < 1e-9, `chi2 = ${r.chi2}`);
  assert.ok(Math.abs(r.params.h - truth.h) < 1e-6 && Math.abs(r.params.omegaC - truth.omegaC) < 1e-6 && Math.abs(r.params.omegaB - truth.omegaB) < 1e-7);
  const cpl = fit.minimise(l, "cpl");
  assert.ok(cpl.chi2 < 1e-6, "w0waCDM contains LambdaCDM");
  assert.ok(Math.abs(cpl.params.w0 + 1) < 1e-3 && Math.abs(cpl.params.wa) < 1e-2);
});

test("failure modes are loud", () => {
  const bao = J("bao.json");
  const bad = { ...bao, kind: [...bao.kind.slice(0, 12), "bogus"] };
  const l = fit.prepareLikelihood({ bao: bad, cmb: null, sn: null }, { variant: "A", matchH: true });
  assert.throws(() => l.parts(P), RangeError, "unknown BAO kind");
  const notPd = { ...bao, cov: bao.cov.map((row, i) => row.map((v, j) => (i === j ? -1 : v))) };
  assert.throws(() => fit.prepareLikelihood({ bao: notPd, cmb: null, sn: null }), RangeError, "covariance must be positive definite");
});

test("the two CMB-prior couplings (A, B) coincide at nu = 0 and differ for nu != 0", () => {
  const a = lik(null, { variant: "A", matchH: true });
  const b = lik(null, { variant: "B", matchH: true });
  assert.equal(a.parts(P).total, b.parts(P).total);
  const q = { ...P, nu: 0.03 };
  assert.notEqual(a.parts(q).total, b.parts(q).total);
});
