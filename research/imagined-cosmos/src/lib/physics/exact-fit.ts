// Exact-background fit: DESI DR2 BAO (13 numbers, full covariance) + the compressed early-universe prior
// on (theta_*, omega_b, omega_bc) + one supernova sample, for the exact running-vacuum background of
// exact-background.ts, with no CPL step. Pure functions, zero dependencies, no I/O (the caller passes the
// data, see data/dr2-exact/ and eval/eval-exact.mjs).
//
// chi2 = chi2_BAO + chi2_CMB + chi2_SN. LambdaCDM is the same code with nu = 0, and w0waCDM (CPL) is the
// same code with model = "cpl", so every Delta-chi2 is "fitted the same way".
//
// Supernovae enter as a sufficient statistic. For a model distance modulus f(z) = 5 log10 D_M(z) the
// offset-marginalised chi2 is a quadratic form in f at the supernova redshifts; the preparation script
// (scripts/prepare-dr2-exact-data.py) interpolates f between K knots (4-point Lagrange in ln z) and stores
// c, b, M with chi2_SN = c - 2 b.f + f.M.f. This is exact for any model whose f(z) the interpolation
// reproduces; the script reports the interpolation error against the full 1701 / 1829-supernova
// likelihood, and the Python reference (scripts/exact_rvm_reference.py) uses the full samples.

import {
  type ExactModel,
  type ExactParams,
  comovingDistance,
  earlySector,
  hubbleDistance,
} from "./exact-background";

// ---- data ---------------------------------------------------------------------------------------------
export type BaoKind = "DV_over_rs" | "DM_over_rs" | "DH_over_rs";

export type BaoData = {
  z: number[];
  value: number[];
  kind: BaoKind[];
  /** Full 13 x 13 covariance, in the order of `z`. */
  cov: number[][];
};

export type CmbPrior = {
  /** Means of (theta_*, omega_b, omega_bc). */
  mean: [number, number, number];
  cov: number[][];
};

/** Sufficient statistics of one supernova sample: chi2_SN = c - 2 b.f + f.M.f with f_k = 5 log10 D_M(z_k). */
export type SnCompressed = {
  name: string;
  knotsZ: number[];
  c: number;
  b: number[];
  M: number[][];
};

export type FitData = { bao: BaoData; cmb: CmbPrior | null; sn: SnCompressed | null };

export type FitSetup = {
  /**
   * "A": the CMB prior's omega_bc is the model's conserved matter density today (a change of the
   * expansion rate does not move a density-to-photon ratio). "B": it is the gravitating density
   * omega_bc/(1-nu) (the CMB is taken to see the Friedmann-line density). Only matters for nu != 0.
   */
  variant: "A" | "B";
  /** Feed the CAMB-calibrated LCDM fit formulas the gravitating density om/(1-nu). */
  matchH: boolean;
};

export const DEFAULT_SETUP: FitSetup = { variant: "A", matchH: true };

// ---- dense linear algebra (small, no dependencies) ---------------------------------------------------
function cholesky(a: number[][]): number[][] {
  const n = a.length;
  const l: number[][] = Array.from({ length: n }, () => new Array(n).fill(0));
  for (let i = 0; i < n; i++) {
    for (let j = 0; j <= i; j++) {
      let s = a[i][j];
      for (let k = 0; k < j; k++) s -= l[i][k] * l[j][k];
      if (i === j) {
        if (!(s > 0)) throw new RangeError(`cholesky: matrix is not positive definite at row ${i}`);
        l[i][i] = Math.sqrt(s);
      } else l[i][j] = s / l[j][j];
    }
  }
  return l;
}

/** Solve L x = b for lower-triangular L. */
function forwardSolve(l: number[][], b: number[]): number[] {
  const x = new Array(b.length).fill(0);
  for (let i = 0; i < b.length; i++) {
    let s = b[i];
    for (let k = 0; k < i; k++) s -= l[i][k] * x[k];
    x[i] = s / l[i][i];
  }
  return x;
}

function solveDense(a: number[][], b: number[]): number[] {
  const n = b.length;
  const m = a.map((row, i) => [...row, b[i]]);
  for (let c = 0; c < n; c++) {
    let piv = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(m[r][c]) > Math.abs(m[piv][c])) piv = r;
    [m[c], m[piv]] = [m[piv], m[c]];
    if (m[c][c] === 0) throw new RangeError("solveDense: singular matrix");
    for (let r = c + 1; r < n; r++) {
      const f = m[r][c] / m[c][c];
      for (let k = c; k <= n; k++) m[r][k] -= f * m[c][k];
    }
  }
  const x = new Array(n).fill(0);
  for (let i = n - 1; i >= 0; i--) {
    let s = m[i][n];
    for (let k = i + 1; k < n; k++) s -= m[i][k] * x[k];
    x[i] = s / m[i][i];
  }
  return x;
}

// ---- the likelihood ----------------------------------------------------------------------------------
function sumSq(r: number[]): number {
  return r.reduce((s, v) => s + v * v, 0);
}

export type Chi2Parts = { bao: number; cmb: number; sn: number; total: number };

export type Likelihood = {
  /** Whitened residual vector; its squared norm is chi2 up to the constant `snFloor`. */
  resid: (p: ExactParams) => number[];
  parts: (p: ExactParams) => Chi2Parts;
  /** The part of chi2_SN no model can remove (c minus the best-fit quadratic form); 0 without supernovae. */
  snFloor: number;
};

function baoModel(data: BaoData, p: ExactParams, rDrag: number): number[] {
  return data.z.map((z, i) => {
    switch (data.kind[i]) {
      case "DM_over_rs":
        return comovingDistance(z, p) / rDrag;
      case "DH_over_rs":
        return hubbleDistance(z, p) / rDrag;
      case "DV_over_rs":
        return Math.cbrt(z * comovingDistance(z, p) ** 2 * hubbleDistance(z, p)) / rDrag;
      default:
        throw new RangeError(`unknown BAO kind ${String(data.kind[i])}`);
    }
  });
}

export function prepareLikelihood(data: FitData, setup: FitSetup = DEFAULT_SETUP): Likelihood {
  const lb = cholesky(data.bao.cov);
  const lc = data.cmb ? cholesky(data.cmb.cov) : null;
  let snL: number[][] | null = null;
  let snRhs: number[] = [];
  let snFloor = 0;
  if (data.sn) {
    const mp = data.sn.M.slice(1).map((row) => row.slice(1));
    const bp = data.sn.b.slice(1);
    snL = cholesky(mp);
    snRhs = forwardSolve(snL, bp);
    snFloor = data.sn.c - sumSq(snRhs);
  }

  const cmbVector = (p: ExactParams, thetaStar: number): number[] => {
    const om = p.omegaB + p.omegaC;
    const omCmb = setup.variant === "B" && p.model !== "cpl" ? om / (1 - p.nu) : om;
    return [thetaStar, p.omegaB, omCmb];
  };

  const snResid = (p: ExactParams): number[] => {
    const sn = data.sn as SnCompressed;
    const f = sn.knotsZ.map((z) => 5 * Math.log10(comovingDistance(z, p)));
    const k = f.length;
    const l = snL as number[][];
    // r = L^T f' - L^-1 b', with f'_k = f_k - f_0 for k = 1..K-1
    const r: number[] = new Array(k - 1).fill(0);
    for (let j = 0; j < k - 1; j++) {
      let s = 0;
      for (let i = j; i < k - 1; i++) s += l[i][j] * (f[i + 1] - f[0]);
      r[j] = s - snRhs[j];
    }
    return r;
  };

  /** Whitened BAO residuals and, with a CMB prior, whitened CMB residuals. */
  const baoCmbResid = (p: ExactParams): { bao: number[]; cmb: number[] } => {
    const e = earlySector(p, setup.matchH);
    const d = baoModel(data.bao, p, e.rDrag).map((v, i) => v - data.bao.value[i]);
    const prior = data.cmb;
    const cmb = lc && prior ? forwardSolve(lc, cmbVector(p, e.thetaStar).map((x, i) => x - prior.mean[i])) : [];
    return { bao: forwardSolve(lb, d), cmb };
  };

  const resid = (p: ExactParams): number[] => {
    const { bao, cmb } = baoCmbResid(p);
    return data.sn ? [...bao, ...cmb, ...snResid(p)] : [...bao, ...cmb];
  };

  const parts = (p: ExactParams): Chi2Parts => {
    const { bao, cmb } = baoCmbResid(p);
    const chi = { bao: sumSq(bao), cmb: sumSq(cmb), sn: data.sn ? sumSq(snResid(p)) + snFloor : 0 };
    return { ...chi, total: chi.bao + chi.cmb + chi.sn };
  };

  return { resid, parts, snFloor };
}

// ---- minimiser: Levenberg-Marquardt with central-difference Jacobians -------------------------------
export type ParamName = "nu" | "omegaB" | "omegaC" | "h" | "w0" | "wa";

const SCALE: Record<ParamName, number> = { nu: 0.01, omegaB: 1e-4, omegaC: 1e-3, h: 3e-3, w0: 0.1, wa: 0.3 };
const START: Record<ParamName, number> = { nu: 0, omegaB: 0.02235, omegaC: 0.118, h: 0.68, w0: -0.9, wa: -0.3 };

export function paramNames(model: ExactModel): ParamName[] {
  return model === "rvm" ? ["nu", "omegaB", "omegaC", "h"] : ["omegaB", "omegaC", "h", "w0", "wa"];
}

export type FitResult = {
  model: ExactModel;
  params: ExactParams;
  chi2: number;
  parts: Chi2Parts;
  iterations: number;
};

export function minimise(
  lik: Likelihood,
  model: ExactModel,
  fixed: Partial<Record<ParamName, number>> = {},
  start: Partial<Record<ParamName, number>> = {},
): FitResult {
  const names = paramNames(model).filter((n) => !(n in fixed));
  const x0 = { ...START, ...start };
  const build = (u: number[]): ExactParams => {
    const v: Record<string, number> = { nu: 0, w0: -1, wa: 0, ...fixed };
    names.forEach((n, i) => (v[n] = u[i] * SCALE[n]));
    return {
      nu: v.nu,
      omegaB: v.omegaB,
      omegaC: v.omegaC,
      h: v.h,
      model,
      w0: v.w0,
      wa: v.wa,
    };
  };
  const jacobian = (u: number[], r0: number[]): number[][] => {
    const step = 1e-4;
    const cols = names.map((_, j) => {
      const up = [...u];
      const um = [...u];
      up[j] += step;
      um[j] -= step;
      const rp = lik.resid(build(up));
      const rm = lik.resid(build(um));
      return rp.map((v, i) => (v - rm[i]) / (2 * step));
    });
    return r0.map((_, i) => cols.map((c) => c[i]));
  };

  let u = names.map((n) => x0[n] / SCALE[n]);
  let r = lik.resid(build(u));
  let cost = sumSq(r);
  let lambda = 1e-3;
  let iterations = 0;
  let calm = 0;
  for (; iterations < 300; iterations++) {
    const jac = jacobian(u, r);
    const n = names.length;
    const jtj: number[][] = Array.from({ length: n }, () => new Array(n).fill(0));
    const jtr = new Array(n).fill(0);
    for (let i = 0; i < r.length; i++)
      for (let a = 0; a < n; a++) {
        jtr[a] += jac[i][a] * r[i];
        for (let b = 0; b < n; b++) jtj[a][b] += jac[i][a] * jac[i][b];
      }
    let accepted = false;
    for (let tries = 0; tries < 30 && !accepted; tries++) {
      const damped = jtj.map((row, a) => row.map((v, b) => (a === b ? v * (1 + lambda) + 1e-300 : v)));
      let delta: number[];
      try {
        delta = solveDense(damped, jtr.map((v) => -v));
      } catch {
        lambda *= 10;
        continue;
      }
      const un = u.map((v, i) => v + delta[i]);
      let rn: number[];
      try {
        rn = lik.resid(build(un));
      } catch {
        lambda *= 10;
        continue;
      }
      const cn = sumSq(rn);
      if (Number.isFinite(cn) && cn < cost) {
        const gain = cost - cn;
        u = un;
        r = rn;
        cost = cn;
        lambda = Math.max(lambda / 5, 1e-12);
        accepted = true;
        calm = gain < 1e-11 * (1 + cost) ? calm + 1 : 0;
      } else lambda *= 4;
    }
    if (!accepted || calm >= 2) break;
  }
  const params = build(u);
  const parts = lik.parts(params);
  return { model, params, chi2: parts.total, parts, iterations };
}

export type ProfilePoint = { nu: number; chi2: number; params: ExactParams };

/** chi2 profiled over (omega_b, omega_c, h) at each fixed nu, warm-started from the previous point. */
export function profileNu(lik: Likelihood, grid: number[]): ProfilePoint[] {
  const out: ProfilePoint[] = [];
  let start: Partial<Record<ParamName, number>> = {};
  for (const nu of grid) {
    const f = minimise(lik, "rvm", { nu }, start);
    start = { omegaB: f.params.omegaB, omegaC: f.params.omegaC, h: f.params.h };
    out.push({ nu, chi2: f.chi2, params: f.params });
  }
  return out;
}

export type NuReport = {
  lcdm: FitResult;
  cpl: FitResult;
  /** nu confined to `domain`; atBoundary is true when the minimum sits on a domain edge. */
  rvmDomain: FitResult & { atBoundary: boolean };
  /** Delta-chi2 = 1 crossings of the profile around rvmDomain.nu; null where it does not reach 1 inside the domain. */
  interval: { lo: number | null; hi: number | null };
  /** nu unrestricted (the global minimum, which can lie far outside any perturbative domain). */
  rvmUnrestricted: FitResult;
  /** Delta-chi2 of the profile against LambdaCDM on `grid`. */
  profile: { nu: number; dchi2: number }[];
};

export const DEFAULT_GRID = [-0.1, -0.05, -0.02, -0.01, 0, 0.01, 0.02, 0.05, 0.1];

/**
 * LambdaCDM, w0waCDM and the RVM (nu confined to [domain], and unrestricted), all fitted the same way,
 * with the Delta-chi2 = 1 interval of the nu profile. Mirrors `nu_report` in scripts/exact_rvm_reference.py.
 */
export function nuReport(lik: Likelihood, domain: [number, number] = [-0.1, 0.1], grid: number[] = DEFAULT_GRID): NuReport {
  const lcdm = minimise(lik, "rvm", { nu: 0 });
  const cpl = minimise(lik, "cpl");
  const warm = { omegaB: lcdm.params.omegaB, omegaC: lcdm.params.omegaC, h: lcdm.params.h };
  const cache = new Map<number, FitResult>();
  const at = (nu: number): FitResult => {
    let hit = cache.get(nu);
    if (!hit) {
      hit = minimise(lik, "rvm", { nu }, warm);
      cache.set(nu, hit);
    }
    return hit;
  };

  // coarse scan to bracket the minimum, then golden-section search inside the bracket
  const n = 40;
  const scan = Array.from({ length: n + 1 }, (_, i) => domain[0] + ((domain[1] - domain[0]) * i) / n);
  const chis = scan.map((nu) => at(nu).chi2);
  const k = chis.indexOf(Math.min(...chis));
  let lo = scan[Math.max(k - 1, 0)];
  let hi = scan[Math.min(k + 1, n)];
  const gr = (Math.sqrt(5) - 1) / 2;
  let x1 = hi - gr * (hi - lo);
  let x2 = lo + gr * (hi - lo);
  let f1 = at(x1).chi2;
  let f2 = at(x2).chi2;
  for (let i = 0; i < 60 && hi - lo > 1e-10; i++) {
    if (f1 < f2) {
      hi = x2;
      x2 = x1;
      f2 = f1;
      x1 = hi - gr * (hi - lo);
      f1 = at(x1).chi2;
    } else {
      lo = x1;
      x1 = x2;
      f1 = f2;
      x2 = lo + gr * (hi - lo);
      f2 = at(x2).chi2;
    }
  }
  let star = at(f1 < f2 ? x1 : x2);
  for (const edge of domain) if (at(edge).chi2 < star.chi2) star = at(edge);
  const nuStar = star.params.nu;
  const atBoundary = domain.some((e) => Math.abs(nuStar - e) < 1e-6);

  const target = star.chi2 + 1;
  const crossing = (a: number, b: number): number | null => {
    let fa = at(a).chi2 - target;
    const fb = at(b).chi2 - target;
    if (fa * fb > 0) return null;
    let x = a;
    let y = b;
    for (let i = 0; i < 60 && y - x > 1e-10; i++) {
      const mid = 0.5 * (x + y);
      const fm = at(mid).chi2 - target;
      if (fa * fm <= 0) y = mid;
      else {
        x = mid;
        fa = fm;
      }
    }
    return 0.5 * (x + y);
  };
  const interval = {
    lo: nuStar > domain[0] ? crossing(domain[0], nuStar) : null,
    hi: nuStar < domain[1] ? crossing(nuStar, domain[1]) : null,
  };

  const rvmUnrestricted = minimise(lik, "rvm", {}, { nu: 0.3, h: 0.8 });
  const profile = profileNu(lik, grid).map((p) => ({ nu: p.nu, dchi2: p.chi2 - lcdm.chi2 }));
  return { lcdm, cpl, rvmDomain: { ...star, atBoundary }, interval, rvmUnrestricted, profile };
}
