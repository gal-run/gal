// Exact running-vacuum background: Friedmann line, radiation, neutrinos, distances, sound horizons.
// Pure functions, zero dependencies, no I/O. The late-time algebra is the one in theory.ts,
//
//     E^2(z) = [ sum_i Om_i f_i(z) + OL0 - nu ] / (1 - nu),      OL0 = 1 - sum_i Om_i,
//
// i.e. rho_Lambda(H) = rho_Lambda0 + 3 nu (H^2 - H0^2) / 8 pi G with every conserved species gravitating
// as in the Friedmann line (nu = 0 is flat LambdaCDM). It is extended to the early universe with photons,
// two massless neutrino species and one 0.06 eV massive species (the DESI base model, N_eff = 3.044),
// because a compressed CMB prior needs the expansion rate up to z ~ 1e3 and the sound horizon beyond.
//
// Exact consequence, asserted in the tests and in eval/eval-exact.mjs: at late times E(z; nu, Om) is
// LambdaCDM's E(z; 0, Om/(1-nu)). BAO and supernova distances alone therefore cannot see nu. It is visible
// only through the early universe (r_d, r_*, theta_*), where the 1/(1-nu) rescaling of H is not
// degenerate with a change of matter density at fixed density-to-photon ratios.
//
// Early-sector calibration. The integrals (c_s/H) and D_M(z) are exact Gauss-Legendre quadratures. Two
// numbers are not derived here but taken from CAMB through DESI's own public files (see
// scripts/calibrate-early-sector.py and the Zenodo record 16644577, doi:10.5281/zenodo.16644577):
// the drag redshift (a very weak function of the densities, regressed on DESI's LCDM chain) and the
// recombination redshift (Hu & Sugiyama fit times a constant fixed by DESI's best-fit chi2_CMB values).
// With them this code reproduces CAMB's r_drag to 1 ppm at the same z_drag, and DESI's best-fit LCDM
// chi2 to 0.1 (see exact-fit.ts and eval/eval-exact.mjs).

export const C_KMS = 299792.458;
export const T_CMB = 2.7255;
const K_B_EV = 8.617333262e-5; // eV / K
const A_RAD = 7.565733e-16; // J m^-3 K^-4
const C_SI = 299792458.0;
const MPC_M = 3.0856775814913673e22;
const G_SI = 6.6743e-11;
const RHO_CRIT_H2 = (3 * (1e5 / MPC_M) ** 2) / (8 * Math.PI * G_SI); // kg m^-3 for h = 1

/** Photon density, Omega_gamma h^2. */
export const OMEGA_GAMMA_H2 = (A_RAD * T_CMB ** 4) / C_SI ** 2 / RHO_CRIT_H2;
export const NEFF = 3.044;
export const M_NU_EV = 0.06;
const NU_REL = (7 / 8) * (4 / 11) ** (4 / 3); // per unit N_eff, relative to photons
const T_NU0_EV = (4 / 11) ** (1 / 3) * T_CMB * K_B_EV;
const G_PER_SPECIES = NEFF / 3;
/** Two massless neutrino species, Omega h^2. */
export const OMEGA_NU_MASSLESS_H2 = 2 * G_PER_SPECIES * NU_REL * OMEGA_GAMMA_H2;
/** The massive species' density if it were massless (its a^-4 normalisation), Omega h^2. */
const OMEGA_NU_MASSIVE_REL_H2 = G_PER_SPECIES * NU_REL * OMEGA_GAMMA_H2;

// ---- massive-neutrino density: rho(a) / rho_massless(a) = I(mu) / I(0), mu = m a / (k T_nu0) -------------
const LN_MU0 = Math.log(1e-3);
const LN_MU1 = Math.log(400);
const D_LN_MU = 0.05;
const I0 = (7 * Math.PI ** 4) / 120;

function fdIntegral(mu: number): number {
  const n = 6000;
  const xmax = 60;
  const h = xmax / n;
  const f = (x: number) => (x * x * Math.sqrt(x * x + mu * mu)) / (Math.exp(x) + 1);
  let s = f(0) + f(xmax);
  for (let i = 1; i < n; i++) s += (i % 2 === 1 ? 4 : 2) * f(i * h);
  return (s * h) / 3;
}

let nuTable: Float64Array | null = null;
function nuRatioTable(): Float64Array {
  if (nuTable) return nuTable;
  const n = Math.round((LN_MU1 - LN_MU0) / D_LN_MU) + 1;
  nuTable = new Float64Array(n);
  for (let i = 0; i < n; i++) nuTable[i] = fdIntegral(Math.exp(LN_MU0 + i * D_LN_MU)) / I0;
  return nuTable;
}

/** rho_nu_massive(a) / rho_nu_massless(a): series below the table, 4-point Lagrange in ln(mu) inside it. */
export function nuRatio(a: number): number {
  const mu = (M_NU_EV / T_NU0_EV) * a;
  const lm = Math.log(mu);
  if (lm < LN_MU0) return 1 + (5 / (7 * Math.PI ** 2)) * mu * mu;
  if (lm > LN_MU1) throw new RangeError("nuRatio: scale factor above 1 is outside the table");
  const tab = nuRatioTable();
  const t = (lm - LN_MU0) / D_LN_MU;
  const i0 = Math.min(Math.max(Math.floor(t) - 1, 0), tab.length - 4);
  const s = t - i0;
  const w0 = (-(s - 1) * (s - 2) * (s - 3)) / 6;
  const w1 = (s * (s - 2) * (s - 3)) / 2;
  const w2 = (-s * (s - 1) * (s - 3)) / 2;
  const w3 = (s * (s - 1) * (s - 2)) / 6;
  return w0 * tab[i0] + w1 * tab[i0 + 1] + w2 * tab[i0 + 2] + w3 * tab[i0 + 3];
}

/** The massive species' density today, Omega h^2 (about 6.47e-4 for 0.06 eV). */
export function omegaNuMassiveTodayH2(): number {
  return OMEGA_NU_MASSIVE_REL_H2 * nuRatio(1);
}

// ---- model --------------------------------------------------------------------------------------------
export type ExactModel = "rvm" | "cpl";

export type ExactParams = {
  /** Running coefficient of the H^2 line (0 = LambdaCDM). Ignored when model = "cpl". */
  nu: number;
  /** Physical baryon density Omega_b h^2. */
  omegaB: number;
  /** Physical cold dark matter density Omega_c h^2. */
  omegaC: number;
  /** H0 / (100 km/s/Mpc). */
  h: number;
  model?: ExactModel;
  w0?: number;
  wa?: number;
};

function omegaSumTodayH2(p: ExactParams): number {
  return p.omegaB + p.omegaC + OMEGA_GAMMA_H2 + OMEGA_NU_MASSLESS_H2 + omegaNuMassiveTodayH2();
}

/** H^2 / (100 km/s/Mpc)^2 at scale factor a. For the RVM this includes the 1/(1-nu) of the Friedmann line. */
export function hubbleSquared100(a: number, p: ExactParams): number {
  const matter = (p.omegaB + p.omegaC) / a ** 3;
  const rad = (OMEGA_GAMMA_H2 + OMEGA_NU_MASSLESS_H2) / a ** 4;
  const nuMassive = (OMEGA_NU_MASSIVE_REL_H2 * nuRatio(a)) / a ** 4;
  if (p.model === "cpl") {
    const w0 = p.w0 ?? -1;
    const wa = p.wa ?? 0;
    const deToday = p.h * p.h - omegaSumTodayH2(p);
    return matter + rad + nuMassive + deToday * a ** (-3 * (1 + w0 + wa)) * Math.exp(-3 * wa * (1 - a));
  }
  const vac = p.h * p.h * (1 - p.nu) - omegaSumTodayH2(p); // = h^2 (OL0 - nu)
  return (matter + rad + nuMassive + vac) / (1 - p.nu);
}

/** E(z) = H(z) / H0. */
export function eOfZ(z: number, p: ExactParams): number {
  return Math.sqrt(hubbleSquared100(1 / (1 + z), p)) / p.h;
}

// ---- quadrature ---------------------------------------------------------------------------------------
type Rule = { x: number[]; w: number[] };
const ruleCache = new Map<number, Rule>();

/** Gauss-Legendre nodes and weights on [-1, 1] by Newton iteration on P_n. */
function gaussLegendre(n: number): Rule {
  const hit = ruleCache.get(n);
  if (hit) return hit;
  const x: number[] = new Array(n);
  const w: number[] = new Array(n);
  for (let i = 0; i < Math.ceil(n / 2); i++) {
    let z = Math.cos((Math.PI * (i + 0.75)) / (n + 0.5));
    let pp = 0;
    for (let it = 0; it < 100; it++) {
      let p1 = 1;
      let p2 = 0;
      for (let j = 0; j < n; j++) {
        const p3 = p2;
        p2 = p1;
        p1 = ((2 * j + 1) * z * p2 - j * p3) / (j + 1);
      }
      pp = (n * (z * p1 - p2)) / (z * z - 1);
      const dz = p1 / pp;
      z -= dz;
      if (Math.abs(dz) < 1e-15) break;
    }
    x[i] = -z;
    x[n - 1 - i] = z;
    w[i] = 2 / ((1 - z * z) * pp * pp);
    w[n - 1 - i] = w[i];
  }
  const rule = { x, w };
  ruleCache.set(n, rule);
  return rule;
}

/** Comoving distance D_M(z) in Mpc (flat): GL-32 on [0, min(z, 2.5)] in z, GL-64 in ln(1+z) beyond 2.5. */
export function comovingDistance(z: number, p: ExactParams): number {
  const r32 = gaussLegendre(32);
  const z1 = Math.min(z, 2.5);
  let tot = 0;
  for (let i = 0; i < 32; i++) {
    const zz = 0.5 * z1 * (r32.x[i] + 1);
    tot += r32.w[i] / Math.sqrt(hubbleSquared100(1 / (1 + zz), p));
  }
  tot *= 0.5 * z1;
  if (z > 2.5) {
    const r64 = gaussLegendre(64);
    const xa = Math.log1p(2.5);
    const xb = Math.log1p(z);
    let s = 0;
    for (let i = 0; i < 64; i++) {
      const zz = Math.expm1(0.5 * (xb - xa) * (r64.x[i] + 1) + xa);
      s += (r64.w[i] * (1 + zz)) / Math.sqrt(hubbleSquared100(1 / (1 + zz), p));
    }
    tot += 0.5 * (xb - xa) * s;
  }
  return (C_KMS / 100) * tot;
}

/** Hubble distance D_H(z) = c / H(z) in Mpc. */
export function hubbleDistance(z: number, p: ExactParams): number {
  return C_KMS / (100 * Math.sqrt(hubbleSquared100(1 / (1 + z), p)));
}

/** Sound horizon r_s(z_x) in Mpc: the integral of c_s / H from z_x to infinity, in the model's own H(z). */
export function soundHorizon(zx: number, p: ExactParams): number {
  const aX = 1 / (1 + zx);
  const r48 = gaussLegendre(48);
  let s = 0;
  for (let i = 0; i < 48; i++) {
    const a = 0.5 * aX * (r48.x[i] + 1);
    const rb = ((0.75 * p.omegaB) / OMEGA_GAMMA_H2) * a;
    const cs = C_KMS / Math.sqrt(3 * (1 + rb));
    s += (r48.w[i] * cs) / (100 * Math.sqrt(a ** 4 * hubbleSquared100(a, p)));
  }
  return 0.5 * aX * s;
}

// ---- early sector -------------------------------------------------------------------------------------
/** Hu & Sugiyama (1996) fit times KAPPA_Z_STAR, which calibrates it to CAMB's tau = 1 redshift. */
export const KAPPA_Z_STAR = 0.9983;

export function zStarFit(omegaB: number, omegaM: number): number {
  const g1 = (0.0783 * omegaB ** -0.238) / (1 + 39.5 * omegaB ** 0.763);
  const g2 = 0.56 / (1 + 21.1 * omegaB ** 1.81);
  return KAPPA_Z_STAR * 1048 * (1 + 0.00124 * omegaB ** -0.738) * (1 + g1 * omegaM ** g2);
}

/**
 * CAMB's drag redshift near the DESI posterior: ln z_d is linear in ln omega_b and ln omega_c with rms
 * residual 0.7 ppm over the 11,534 rows of DESI's LCDM chain (DESI DR2 BAO + compressed CMB).
 */
export const Z_DRAG_REF = { z: 1059.8371323, omegaB: 0.0224092044, omegaC: 0.1174093867, aB: 0.0489492426, aC: 0.0080356707 } as const;

export function zDragFit(omegaB: number, omegaCGrav: number): number {
  const r = Z_DRAG_REF;
  return r.z * (omegaB / r.omegaB) ** r.aB * (omegaCGrav / r.omegaC) ** r.aC;
}

export type EarlySector = {
  zStar: number;
  zDrag: number;
  rStar: number;
  rDrag: number;
  dmStar: number;
  thetaStar: number;
};

/**
 * z_*, z_d, r_*, r_d, D_M(z_*) and theta_* of the model, in the model's own H(z). With matchH an RVM
 * universe, which expands 1/sqrt(1-nu) faster at fixed densities, is seen by the (CAMB-calibrated) LCDM
 * fit formulas as gravitating density om/(1-nu) with the thermodynamic omega_b unchanged.
 */
export function earlySector(p: ExactParams, matchH = true): EarlySector {
  const om = p.omegaB + p.omegaC;
  const omGrav = matchH && p.model !== "cpl" ? om / (1 - p.nu) : om;
  const zStar = zStarFit(p.omegaB, omGrav);
  const zDrag = zDragFit(p.omegaB, omGrav - p.omegaB);
  const rStar = soundHorizon(zStar, p);
  const rDrag = soundHorizon(zDrag, p);
  const dmStar = comovingDistance(zStar, p);
  return { zStar, zDrag, rStar, rDrag, dmStar, thetaStar: rStar / dmStar };
}
