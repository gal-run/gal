// Early-universe background helpers for CMB distance priors — pure functions.
//
// The radiation-extended version of the CVC-1.0 background follows from the
// same Friedmann constraint with a radiation component added:
//   E^2 = Or(1+z)^4 + Om(1+z)^3 + OL + nu(E^2 - 1)
//   => E^2(z) = [Or(1+z)^4 + Om(1+z)^3 + OL - nu] / (1 - nu),
// with flatness Or + Om + OL = 1. The exact Om/(1-nu) background degeneracy
// of the late-time sector (see bao.ts) is broken here because the physical
// densities om_r (fixed by the CMB temperature) and om_b enter separately:
// the sound horizon and decoupling/drag redshifts depend on om_m = Om h^2
// and om_b, not only on the rescaled fractions.
//
// Fitting formulas: z_* from Hu & Sugiyama (1996), z_drag from
// Eisenstein & Hu (1998). These are standard, sub-percent-accurate
// approximations to full recombination physics (RECFAST/HyRec in CLASS/CAMB);
// they are the same formulas used with distance priors in the literature.
// Massive neutrinos are treated as radiation at early times via N_eff.

import { adaptiveSimpson } from "./numerics";

/** CMB temperature (single source for the module). */
export const T_CMB_K = 2.7255;
// Provenance: T_CMB = 2.7255 K is Fixsen 2009 (the value Planck
// 2018 adopts), and 2.469e-5 is the photon density Omega_gamma h^2
// AT that temperature — the canonical pairing used by CAMB/CLASS
// (Omega_gamma h^2 = 2.469e-5 (T/2.7255 K)^4). The ratio keeps the
// reference exact (and single-sourced) if T_CMB_K ever changes.
// History: an earlier revision wrote the ratio against 2.725,
// double-scaling the density by (2.7255/2.725)^4 = 1.00073; the
// #2386-era correction removed exactly that factor (the resulting
// ~0.05 chi2 profile shift is recorded in CHANGELOG.md).
export const OMEGA_GAMMA_H2 = 2.469e-5 * Math.pow(T_CMB_K / 2.7255, 4); // photons
/**
 * Domain error for the exchange early sector: thrown (fail-closed) when
 * exchange parameters leave the documented domain. Extends RangeError so
 * existing RangeError handling keeps working, but lets profile scans
 * distinguish genuine out-of-domain nodes from unrelated RangeErrors
 * (e.g. V8 stack overflow), which must propagate.
 */
export class ExchangeDomainError extends RangeError {
  constructor(message: string) {
    super(message);
    this.name = "ExchangeDomainError";
    Object.setPrototypeOf(this, ExchangeDomainError.prototype);
  }
}

/** Documented exchange teaching domain: |nu| <= EXCHANGE_NU_MAX. */
export const EXCHANGE_NU_MAX = 0.1;

/**
 * Fixed-point non-convergence in the exchange early sector. Deliberately
 * NOT an ExchangeDomainError: non-convergence signals a fitting-formula
 * or iteration failure (a bug-class event) and must propagate, never be
 * silently counted as an out-of-domain profile node.
 */
export class ExchangeNonConvergenceError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "ExchangeNonConvergenceError";
    Object.setPrototypeOf(this, ExchangeNonConvergenceError.prototype);
  }
}

export function assertExchangeDomain(fn: string, nu: number): void {
  // |nu| <= 0.1 bound: the HS96/EH98 fitting formulas are calibrated near
  // standard densities, and the locally-matched rescaling already reaches
  // exp(-+21*0.1) ~ 8x density shifts at the bound — a strong
  // extrapolation. (No fp64 overflow is involved: (1+z)^{-3nu} at
  // z ~ 1100, |nu| = 0.1 is only ~8.) The bound is a validity limit of
  // the fitting-formula treatment, not of the background itself.
  // Implies 1 - nu > 0.
  if (!Number.isFinite(nu) || !(1 - nu > 0) || Math.abs(nu) > EXCHANGE_NU_MAX) {
    throw new ExchangeDomainError(
      `${fn} requires 1 - nu > 0 and |nu| <= ${EXCHANGE_NU_MAX} (exchange domain; got nu=${nu})`,
    );
  }
}

export const N_EFF = 3.046;
export const OMEGA_R_H2 = OMEGA_GAMMA_H2 * (1 + 0.2271 * N_EFF); // photons + neutrinos

const C_KM_S = 299792.458;

export function omegaR0(h: number): number {
  return OMEGA_R_H2 / (h * h);
}

/** Radiation-extended E^2(z) for the conserved-matter H^2 background. */
export function extendedE2(z: number, nu: number, omega_m0: number, h: number): number {
  if (
    ![z, nu, omega_m0, h].every(Number.isFinite) ||
    !(z > -1) || !(nu < 1) || nu < -0.5 || !(h > 0) || !(omega_m0 >= 0 && omega_m0 < 1)
  ) {
    throw new RangeError(
      `extendedE2 requires finite z > -1, -0.5 <= nu < 1, h > 0, 0 <= omega_m0 < 1 (got z=${z}, nu=${nu}, omega_m0=${omega_m0}, h=${h})`,
    );
  }
  const omega_r0 = omegaR0(h);
  const omega_lambda0 = 1 - omega_m0 - omega_r0;
  const zp1 = 1 + z;
  return (omega_r0 * zp1 ** 4 + omega_m0 * zp1 ** 3 + omega_lambda0 - nu) / (1 - nu);
}

export function extendedEz(z: number, nu: number, omega_m0: number, h: number): number {
  const e2 = extendedE2(z, nu, omega_m0, h);
  if (!(e2 > 0)) {
    throw new RangeError(
      `extendedEz: E^2 <= 0 at z=${z} (nu=${nu}, omega_m0=${omega_m0}, h=${h}); refusing to clamp`,
    );
  }
  return Math.sqrt(e2);
}

/** Shared fail-closed guard for the density-only fitting formulas
 * (zStar / referenceZDragEH98): fractional powers of a negative density
 * would otherwise flow through as silent NaN. */
function validateFitDensityPair(name: string, omega_m_h2: number, omega_b_h2: number): void {
  if (!(omega_m_h2 > 0) || !(omega_b_h2 > 0) || !Number.isFinite(omega_m_h2) || !Number.isFinite(omega_b_h2)) {
    throw new RangeError(
      `${name} requires finite omega_m_h2 > 0 and omega_b_h2 > 0 (got omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2})`,
    );
  }
}

/** Decoupling redshift z_* (Hu & Sugiyama 1996 fitting formula). */
export function zStar(omega_m_h2: number, omega_b_h2: number): number {
  validateFitDensityPair("zStar", omega_m_h2, omega_b_h2);
  const g1 =
    (0.0783 * Math.pow(omega_b_h2, -0.238)) / (1 + 39.5 * Math.pow(omega_b_h2, 0.763));
  const g2 = 0.56 / (1 + 21.1 * Math.pow(omega_b_h2, 1.81));
  return 1048 * (1 + 0.00124 * Math.pow(omega_b_h2, -0.738)) * (1 + g1 * Math.pow(omega_m_h2, g2));
}

/**
 * Baryon drag-epoch redshift z_d (Eisenstein & Hu 1998 fitting formula).
 * @deprecated Reference/comparison only — production rd uses the
 * Cuesta fit (dragSoundHorizonMpc). Kept exported because the
 * whitepaper's formula audit cites it.
 * NOTE: at Planck densities this 1998 fit gives z_d ~ 1021 vs the modern
 * recombination value ~1060; used with the true sound-horizon integral it
 * overestimates r_d by ~2.4%. It is retained for reference only — r_d below
 * uses the Planck-calibrated Cuesta et al. formula instead.
 */
export function referenceZDragEH98(omega_m_h2: number, omega_b_h2: number): number {
  validateFitDensityPair("referenceZDragEH98", omega_m_h2, omega_b_h2);
  const b1 = 0.313 * Math.pow(omega_m_h2, -0.419) * (1 + 0.607 * Math.pow(omega_m_h2, 0.674));
  const b2 = 0.238 * Math.pow(omega_m_h2, 0.223);
  return (
    (1291 * Math.pow(omega_m_h2, 0.251)) / (1 + 0.659 * Math.pow(omega_m_h2, 0.828)) *
    (1 + b1 * Math.pow(omega_b_h2, b2))
  );
}

/**
 * Comoving sound horizon at redshift z, in units of c/H0:
 *   r_s(z)/(c/H0) = int_z^inf (c_s/c)/E(z') dz'
 *                 = int_0^{a(z)} (c_s/c) / (a^2 E(a)) da,
 * with c_s/c = 1/sqrt(3(1+R_b)), R_b = (3 om_b / 4 om_g) a. The combination
 * a^2 E(a) = sqrt([Or + Om a + (OL - nu) a^4]/(1 - nu)) is finite at a = 0,
 * so the integral is numerically tame in fp64.
 */
// Zero densities are VALID here by design (unlike the fitting
// formulas): this is the exact-integral cross-check helper, and the
// baryon-free limit (omega_b_h2 = 0 => R_b = 0, c_s = c/sqrt(3)) and
// matter-free limit are well-defined integrals used as oracles.
export function soundHorizonDimless(
  z: number,
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2: number,
): number {
  if (
    ![z, nu, omega_m0, h, omega_b_h2].every(Number.isFinite) ||
    !(z > -1) || !(nu < 1) || nu < -0.5 || !(h > 0) ||
    !(omega_m0 >= 0 && omega_m0 < 1) || !(omega_b_h2 >= 0)
  ) {
    throw new RangeError(
      `soundHorizonDimless requires finite z > -1, -0.5 <= nu < 1, h > 0, 0 <= omega_m0 < 1, omega_b_h2 >= 0 ` +
        `(got z=${z}, nu=${nu}, omega_m0=${omega_m0}, h=${h}, omega_b_h2=${omega_b_h2})`,
    );
  }
  const omega_r0 = omegaR0(h);
  const omega_lambda0 = 1 - omega_m0 - omega_r0;
  const rbPrefactor = (3 * omega_b_h2) / (4 * OMEGA_GAMMA_H2);
  const integrand = (a: number): number => {
    const csOverC = 1 / Math.sqrt(3 * (1 + rbPrefactor * a));
    // Same fail-closed rule as extendedEz: E^2 <= 0 throws, never clamps.
    const a4e2 = (omega_r0 + omega_m0 * a + (omega_lambda0 - nu) * a ** 4) / (1 - nu);
    if (!(a4e2 > 0)) {
      throw new RangeError(
        `soundHorizonDimless: a^4 E^2 <= 0 at a=${a} (nu=${nu}, omega_m0=${omega_m0}, h=${h})`,
      );
    }
    return csOverC / Math.sqrt(a4e2);
  };
  return adaptiveSimpson(integrand, 0, 1 / (1 + z), 1e-12);
}

/**
 * Physical neutrino density for sum m_nu = 0.06 eV (minimal normal
 * hierarchy). Only this hierarchy is supported: rd/rs* carry that
 * assumption; no sum-m_nu parameter is exposed at this level.
 */
export const OMEGA_NU_H2_MINIMAL = 0.000645;

/**
 * Sound horizon at the drag epoch, r_d in Mpc — Cuesta et al. / Aubourg et
 * al. (2015), arXiv:1411.1074, Eq. (16), calibrated against Boltzmann codes
 * to ~0.1% for standard cosmologies:
 *   r_d = 55.154 / (om_cb^0.25351 om_b^0.12807 exp(((om_nu+0.0006)/0.1176)^2))
 * For nu != 0 the early expansion rate of this background equals a standard
 * one with all physical densities rescaled by 1/(1-nu) (see header), so the
 * fit is evaluated at the rescaled densities. That substitution is exact for
 * the expansion rate and approximate for the drag microphysics (which also
 * involves the true baryon/photon densities); treat the nu != 0 values as
 * carrying an additional systematic that is EXPLICITLY UNQUANTIFIED
 * in this component (expected sub-percent by analogy with the
 * measured r_s* convention spread, but not measured against an
 * independent drag integral here — do not quote a number for it).
 */
function validateFitDensities(name: string, omega_m_h2: number, omega_b_h2: number, nu: number): void {
  // Finiteness is checked EXPLICITLY for the densities too: Infinity
  // satisfies the > comparisons and would otherwise flow into the
  // fits as silent NaN.
  if (
    !Number.isFinite(nu) || !(nu < 1) || nu < -0.5 ||
    !Number.isFinite(omega_m_h2) || !Number.isFinite(omega_b_h2) ||
    !(omega_b_h2 > 0) || !(omega_m_h2 > OMEGA_NU_H2_MINIMAL)
  ) {
    throw new RangeError(
      `${name} requires finite densities with -0.5 <= nu < 1, omega_b_h2 > 0, omega_m_h2 > ${OMEGA_NU_H2_MINIMAL} ` +
        `(got nu=${nu}, omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2})`,
    );
  }
}

/** The single rescaling site: effective densities the early plasma
 * sees under the rescaled E^2 (see distancePriorPredictions). The
 * scale factor itself is returned so no caller recomputes it. */
function rescaleDensities(omega_m_h2: number, omega_b_h2: number, nu: number): { wm: number; wb: number; scale: number } {
  const scale = 1 / (1 - nu);
  return { wm: omega_m_h2 * scale, wb: omega_b_h2 * scale, scale };
}

export function dragSoundHorizonMpc(omega_m_h2: number, omega_b_h2: number, nu: number): number {
  validateFitDensities("dragSoundHorizonMpc", omega_m_h2, omega_b_h2, nu);
  const { wm: wmEff, wb: omega_b_eff, scale } = rescaleDensities(omega_m_h2, omega_b_h2, nu);
  const omega_cb_eff = wmEff - OMEGA_NU_H2_MINIMAL * scale;
  // The rescaled cb density feeds a fractional power. Validation
  // keeps omega_m_h2 > OMEGA_NU_H2_MINIMAL, so omega_cb_eff is
  // positive in exact arithmetic — but as omega_m_h2 approaches the
  // floor the difference underflows toward 0 in fp64 and rd blows
  // up through 1/pow(0+, 0.25351). This entry point is exported, so
  // it guards its own output exactly as distancePriorPredictions
  // guards its struct.
  if (!(omega_cb_eff > 0)) {
    throw new RangeError(
      `dragSoundHorizonMpc: rescaled omega_cb = ${omega_cb_eff} <= 0 (omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2}, nu=${nu})`,
    );
  }
  const omega_nu_eff = OMEGA_NU_H2_MINIMAL * scale; // 0.0006 below is an UNSCALED fit constant of the published formula, not a density
  // Published form (Aubourg+2015/Cuesta+): numerator carries
  // exp(-((w_nu+0.0006)/0.1176)^2); written here as division by
  // exp(+x^2) — identical, sign included deliberately.
  const nuFactor = Math.exp(((omega_nu_eff + 0.0006) / 0.1176) ** 2);
  const rd = 55.154 / (Math.pow(omega_cb_eff, 0.25351) * Math.pow(omega_b_eff, 0.12807) * nuFactor);
  if (!Number.isFinite(rd)) {
    throw new RangeError(
      `dragSoundHorizonMpc: non-finite rd=${rd} (omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2}, nu=${nu})`,
    );
  }
  return rd;
}

/**
 * Sound horizon at decoupling r_s(z_*) in Mpc — Eisenstein & Hu (1998)
 * analytic fit (their Eqs. 2-6) evaluated at z_* from Hu & Sugiyama (1996),
 * the calibrated pairing used by SimpleMC/CosmoMC-era distance-prior codes.
 * At Planck densities it gives 144.41 Mpc (Planck: 144.43), whereas the raw
 * integral (soundHorizonDimless) with the HS96 z_* gives 144.12: the fit pair
 * is jointly calibrated, the integral is not. l_A therefore uses this fit;
 * the integral remains exported as an independent cross-check (agreement
 * ~0.2%). Densities are rescaled by 1/(1-nu) for nu != 0, as in
 * dragSoundHorizonMpc, with the same documented approximation.
 */
export function soundHorizonStarFitMpc(omega_m_h2: number, omega_b_h2: number, nu: number): number {
  validateFitDensities("soundHorizonStarFitMpc", omega_m_h2, omega_b_h2, nu);
  const { wm, wb } = rescaleDensities(omega_m_h2, omega_b_h2, nu);
  const T = T_CMB_K;
  const zeq = 2.5e4 * wm * Math.pow(T / 2.7, -4);
  const keq = 7.46e-2 * wm * Math.pow(T / 2.7, -2); // 1/Mpc
  const zs = zStar(wm, wb);
  const rStar = 31.5 * wb * Math.pow(T / 2.7, -4) * (1e3 / zs);
  const rEq = 31.5 * wb * Math.pow(T / 2.7, -4) * (1e3 / zeq);
  const rsStar = ((2 / 3 / keq) * Math.sqrt(6 / rEq) *
    Math.log((Math.sqrt(1 + rStar) + Math.sqrt(rStar + rEq)) / (1 + Math.sqrt(rEq))));
  // Same output finiteness guard as dragSoundHorizonMpc: fit
  // arithmetic on validated inputs can still overflow at the
  // domain edges; never hand a caller a silent NaN/Infinity.
  if (!Number.isFinite(rsStar) || !(rsStar > 0)) {
    throw new RangeError(
      `soundHorizonStarFitMpc: non-finite or non-positive fit result ${rsStar} (omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2}, nu=${nu})`,
    );
  }
  return rsStar;
}

/**
 * Provenance consumers must not miss: zStar/rsStar come from
 * HS96/EH98 fits at RESCALED densities (see rescaleDensities)
 * while chi(z*) integrates the TRUE background; and the fit pair
 * carries a pinned +1.7-sigma lA baseline offset vs the Planck
 * prior mean at LCDM (cmb.ts header) — lA here is the raw fit
 * value, the offset is NOT subtracted anywhere.
 */
export type DistancePriorPredictions = {
  R: number; // CMB shift parameter sqrt(Om) * chi(z_*)
  lA: number; // acoustic scale pi * chi(z_*) / r_s(z_*)
  zStar: number;
  rsStarMpc: number; // sound horizon at decoupling, Mpc (EH98 fit; integral cross-check exported)
  rdMpc: number; // sound horizon at drag epoch, Mpc (Cuesta et al. fit)
  beta: number; // c/(H0 * rd) (matches bao.ts definition)
};

export function distancePriorPredictions(
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2: number,
): DistancePriorPredictions {
  // Scalar entry points fail closed (same contract as the profilers):
  // NaN from Math.pow(negative, fractional) must never flow silently.
  // Strictly positive densities: the fits evaluate wb^-0.238 and
  // (wm - wnu)^0.25351, so wb = 0 or wm <= wnu_min produce
  // Infinity/NaN instead of a throw without these bounds.
  if (
    !Number.isFinite(nu) || !(nu < 1) || nu < -0.5 ||
    !Number.isFinite(h) || !Number.isFinite(omega_m0) || !Number.isFinite(omega_b_h2) ||
    !(h > 0) || !(omega_m0 >= 0 && omega_m0 < 1) || !(omega_b_h2 > 0) ||
    !(omega_m0 * h * h > OMEGA_NU_H2_MINIMAL)
  ) {
    throw new RangeError(
      `distancePriorPredictions requires finite inputs with -0.5 <= nu < 1, h > 0, 0 <= omega_m0 < 1, omega_b_h2 > 0, omega_m0*h^2 > ${OMEGA_NU_H2_MINIMAL} ` +
        `(got nu=${nu}, omega_m0=${omega_m0}, h=${h}, omega_b_h2=${omega_b_h2})`,
    );
  }
  const omega_m_h2 = omega_m0 * h * h;
  // Density convention (single, stated): the fitting formulas (z*, rs*,
  // rd) are evaluated at the EFFECTIVE densities omega/(1-nu) that the
  // early plasma sees under the rescaled E^2 — z* here is the same
  // rescaled value the rs* fit computes internally, so the chi*
  // integral limit and the fit agree. The omega_b PRIOR residual in
  // cmb.ts instead compares the UNRESCALED physical omega_b_h2, because
  // the compressed prior measures the present-day physical density.
  // Mixing the two deliberately is the documented convention; the
  // regression tests pin it at nu != 0.
  const { wm: wmEff, wb: wbEff } = rescaleDensities(omega_m_h2, omega_b_h2, nu);
  const zs = zStar(wmEff, wbEff);
  // chi* is O(3.3) (dimensionless); 1e-12 absolute matches the
  // exchange path's documented identity budget (the integrand is
  // smooth and bounded, so adaptive Simpson reaches 1e-12 readily).
  const chiStar = adaptiveSimpson((zp) => 1 / extendedEz(zp, nu, omega_m0, h), 0, zs, 1e-12);
  const cOverH0Mpc = C_KM_S / (100 * h);
  const rsStarMpc = soundHorizonStarFitMpc(omega_m_h2, omega_b_h2, nu);
  const rdMpc = dragSoundHorizonMpc(omega_m_h2, omega_b_h2, nu);
  const out = {
    R: Math.sqrt(omega_m0) * chiStar,
    lA: (Math.PI * chiStar * cOverH0Mpc) / rsStarMpc,
    zStar: zs,
    rsStarMpc,
    rdMpc,
    beta: cOverH0Mpc / rdMpc,
  };
  // Final struct guard: no field of a returned prediction may be
  // non-finite (defense in depth behind the input validation above —
  // a fit evaluated at rescaled densities could still overflow).
  for (const [field, v] of Object.entries(out)) {
    if (!Number.isFinite(v)) {
      throw new RangeError(
        `distancePriorPredictions: non-finite ${field}=${v} (nu=${nu}, omega_m0=${omega_m0}, h=${h}, omega_b_h2=${omega_b_h2})`,
      );
    }
  }
  return out;
}

// ---------------------------------------------------------------------------
// Exchange variant: recombination-consistent early sector.
//
// The exchange background (theory.ts) dilutes matter anomalously,
// rho_m ~ (1+z)^{3(1-nu)}, so the conserved variant's trick — evaluating
// standard fitting formulas at densities rescaled by 1/(1-nu) — is invalid:
// at recombination the physical matter density differs from the standard
// extrapolation by (1+z_*)^{-3 nu} (a factor ~0.81 for nu = +0.01). The
// radiation-extended exchange background is
//   E^2 = [Or(1+z)^4 + Om(1+z)^{3(1-nu)} + OL - nu] / (1-nu).
//
// Treatment (background-level, documented as such):
// - Decoupling/drag redshifts from the HS96/EH98 fits evaluated at the
//   *locally matched* standard densities om_eff = om (1+z_ref)^{-3nu}/(1-nu)
//   (likewise om_b): the standard model whose matter density, and hence
//   H(z_ref) under uniform rescaling of all densities by 1/(1-nu), matches
//   the exchange model at z_ref. The fits' internal microphysics (which
//   assumes the standard radiation content) is not rescaled with it — that
//   is the residual approximation. z_ref is the fit output itself, solved
//   by fixed-point iteration. Recombination is mostly atomic physics, so
//   this captures the leading density dependence; it is not a substitute
//   for RECFAST/HyRec in a Boltzmann code.
// - Sound horizons by the exact integral along the true exchange expansion
//   history, with the true baryon loading R_b(a) ~ a^{1+3nu} (baryons share
//   the single exchanging matter sector of this model). To keep the nu = 0
//   anchor on the Boltzmann-calibrated fit pair above, the reported r_s*
//   and r_d are the nu = 0 fit values times the ratio
//   integral_exchange / integral_standard, so fit systematics cancel in the
//   ratio and only the nu-dependence rides on the integrals. At nu = 0 the
//   exchange predictions are numerically identical to
//   distancePriorPredictions (agreement <= 1e-11 relative, the asserted
//   test tolerance; the a-space/z-space integral paths differ below that).
// - chi(z_*) uses the true exchange E(z). Planck distance priors were
//   compressed under standard early physics; for the exchange variant they
//   are a geometric projection only (see cmb.ts caveats). Full-Boltzmann
//   RVM analyses (Sola and collaborators) remain the publication standard.
// - R and the omega_b prior comparison deliberately use the *unrescaled*
//   present-day densities, and that is exact, not an approximation: the
//   Friedmann sum is E^2 = Om(1+z)^{3(1-nu)} + Or(1+z)^4 + OL + nu(E^2-1),
//   so rho_m(0) = Om * rho_crit0 with rho_crit0 defined by H0 (E(0) = 1).
//   The 1/(1-nu) in the solved E^2 is bookkeeping from moving nu*E^2 to
//   the left-hand side; it does not rescale today's physical densities.
//   (Early-time matching densities for the fitting formulas are a separate
//   construction — see the first bullet — because there what must match is
//   H(z_ref) itself.) Hence R = sqrt(Om) chi_* and the raw omega_b_h2
//   comparison in cmb.ts carry no rescaling bias.
// - Baseline-offset degeneracy: at nu = 0 and Planck parameters the fit-pair
//   predictions sit at lA = 301.63 vs the prior's 301.471, a +1.7 sigma pull
//   (R and omega_b pulls are < 0.2 sigma; regression-asserted). A small
//   positive nu lowers lA toward the prior, so the profile's formal vertex
//   near nu ~ +0.0015 is degenerate with that formula-level baseline offset.
//   This is one more reason the exchange result is quoted as a bound, not a
//   measurement. The bound also carries a grid-resolution systematic of
//   the same order as its stated precision (edge moved ~30% across the
//   grids tried); current values live only in
//   scripts/exchange-joint-profile.expected.txt and are deliberately not
//   restated here, because they drift with grid choices.
// - The nu-dependence is intrinsically asymmetric: the early-density factor
//   (1+z_*)^{-3nu} = exp(-3 nu ln(1+z_*)) ~ exp(-21 nu) is multiplicative, so
//   |nu| = 0.01 scales the recombination-era matter density by x1.23 for
//   nu < 0 but only x0.81 for nu > 0. Joint-profile dChi2 values are
//   correspondingly larger on the negative side (transcript values in the
//   golden; not restated here).
// - Parameter handling fails closed: nu outside the documented domain
//   |nu| <= 0.1 (which implies 1 - nu > 0; the bound is the fitting
//   formulas' calibrated range, see assertExchangeDomain) and
//   non-finite/non-positive E^2 throw
//   ExchangeDomainError (a RangeError subclass) instead of being clamped
//   into plausible-but-wrong distances. For z >= 0 and
//   1 - nu > 0, E^2 > 0 is guaranteed: the numerator equals
//   (1-nu) + Or[(1+z)^4 - 1] + Om[(1+z)^{3(1-nu)} - 1] >= 1 - nu. The
//   guarantee is stated for z >= 0 only; negative z is accepted and the
//   pointwise E^2 > 0 guard still applies (it throws where E^2 <= 0).
// ---------------------------------------------------------------------------

/** Radiation-extended E^2(z) for the exchange background. */
export function exchangeExtendedE2(z: number, nu: number, omega_m0: number, h: number): number {
  assertExchangeDomain("exchangeExtendedE2", nu);
  if (!Number.isFinite(z) || !(z > -1)) {
    throw new ExchangeDomainError(
      `exchangeExtendedE2 requires finite z > -1 (got z=${z}) — same domain as exchangeSoundHorizonDimless`,
    );
  }
  if (!Number.isFinite(h) || !(h > 0) || !(omega_m0 > 0 && omega_m0 < 1)) {
    throw new ExchangeDomainError(
      `exchangeExtendedE2 requires h > 0 and 0 < omega_m0 < 1 (got h=${h}, omega_m0=${omega_m0})`,
    );
  }
  const omega_r0 = omegaR0(h);
  const omega_lambda0 = 1 - omega_m0 - omega_r0;
  const zp1 = 1 + z;
  const e2 =
    (omega_r0 * zp1 ** 4 + omega_m0 * Math.pow(zp1, 3 * (1 - nu)) + omega_lambda0 - nu) / (1 - nu);
  if (!Number.isFinite(e2) || !(e2 > 0)) {
    throw new ExchangeDomainError(
      `exchangeExtendedE2: E^2 not finite positive at z=${z} (nu=${nu}, omega_m0=${omega_m0}, h=${h})`,
    );
  }
  return e2;
}

export function exchangeExtendedEz(z: number, nu: number, omega_m0: number, h: number): number {
  return Math.sqrt(exchangeExtendedE2(z, nu, omega_m0, h));
}

// Fixed-point controls for selfConsistentRedshift. The iteration contracts
// fast: the HS96/EH98 fits depend weakly on density (|d ln z_fit/d ln om| is
// at most ~0.25) and the (1+z)^{-3nu} rescaling moves slowly in z, so the
// 1e-10 absolute tolerance on z is reached within a handful of iterations
// across |nu| <= 0.1 (asserted in tests). The 100-iteration cap is a
// fail-safe bound: exhausting it throws instead of silently returning an
// unconverged (plausible but wrong) redshift.
const FIXED_POINT_TOLERANCE = 1e-10;
const FIXED_POINT_MAX_ITERATIONS = 100;
let fixedPointMaxIterationsOverride: number | null = null;

/** Test hook: override the fixed-point iteration cap. Returns a
 * restore closure that clears the override EXACTLY (restoring null
 * when no override was active, so the compiled-in default applies
 * again — writing the numeric default back would leave a permanent
 * override indistinguishable from an intentional one). Exists so the
 * ExchangeNonConvergenceError branch is exercisable. */
export function __setFixedPointMaxIterationsForTests(n: number): () => void {
  assertNotProduction("__setFixedPointMaxIterationsForTests");
  if (!Number.isInteger(n) || n < 0) {
    throw new RangeError(`__setFixedPointMaxIterationsForTests: n must be a non-negative integer (0 forces non-convergence in tests) (got ${n})`);
  }
  const prev = fixedPointMaxIterationsOverride;
  fixedPointMaxIterationsOverride = n;
  let restored = false;
  return () => {
    if (!restored) {
      fixedPointMaxIterationsOverride = prev;
      restored = true;
    }
  };
}

function selfConsistentRedshift(
  fit: (omega_m_h2: number, omega_b_h2: number) => number,
  omega_m_h2: number,
  omega_b_h2: number,
  nu: number,
): number {
  assertExchangeDomain("selfConsistentRedshift", nu);
  // Input-domain validation (distinct from iteration failure): negative
  // or non-finite densities are caller/domain errors and surface as
  // ExchangeDomainError; ExchangeNonConvergenceError below is reserved
  // for genuine fitting-formula/iteration regressions on valid inputs.
  if (!(omega_m_h2 > 0) || !Number.isFinite(omega_m_h2) || !(omega_b_h2 > 0) || !Number.isFinite(omega_b_h2)) {
    throw new ExchangeDomainError(
      `selfConsistentRedshift requires finite positive densities (got omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2})`,
    );
  }
  let z = fit(omega_m_h2, omega_b_h2);
  const maxIter = fixedPointMaxIterationsOverride ?? FIXED_POINT_MAX_ITERATIONS;
  for (let i = 0; i < maxIter; i++) {
    const f = Math.pow(1 + z, -3 * nu) / (1 - nu);
    const next = fit(omega_m_h2 * f, omega_b_h2 * f);
    if (Math.abs(next - z) < FIXED_POINT_TOLERANCE) return next;
    z = next;
  }
  // The iteration is a contraction across the physical density range
  // (asserted in tests for |nu| <= 0.1), so exhausting the cap means
  // unphysical inputs (e.g. negative densities feeding NaN through the
  // fitting formulas) or a formula regression — propagate, never skip.
  throw new ExchangeNonConvergenceError(
    `selfConsistentRedshift did not converge in ${maxIter} iterations ` +
      `(omega_m_h2=${omega_m_h2}, omega_b_h2=${omega_b_h2}, nu=${nu}, last z=${z})`,
  );
}

/** Decoupling redshift for the exchange background (self-consistent HS96). */
export function zStarExchange(omega_m_h2: number, omega_b_h2: number, nu: number): number {
  return selfConsistentRedshift(zStar, omega_m_h2, omega_b_h2, nu);
}

/** Drag-epoch redshift for the exchange background (self-consistent EH98). */
export function zDragExchange(omega_m_h2: number, omega_b_h2: number, nu: number): number {
  return selfConsistentRedshift(referenceZDragEH98, omega_m_h2, omega_b_h2, nu);
}

/**
 * Comoving sound horizon at redshift z along the exchange expansion
 * history, in units of c/H0. With a = 1/(1+z):
 *   a^2 E(a) = sqrt([Or + Om a^{1+3nu} + (OL - nu) a^4]/(1 - nu)),
 *   R_b(a) = (3 om_b / 4 om_g) a^{1+3nu}.
 * Reduces to soundHorizonDimless at nu = 0.
 */
export function exchangeSoundHorizonDimless(
  z: number,
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2: number,
): number {
  assertExchangeDomain("exchangeSoundHorizonDimless", nu);
  if (!Number.isFinite(h) || !Number.isFinite(omega_b_h2) || !(h > 0) || !(omega_m0 > 0 && omega_m0 < 1) || !(omega_b_h2 > 0) || !(z > -1)) {
    throw new ExchangeDomainError(
      `exchangeSoundHorizonDimless requires h > 0, 0 < omega_m0 < 1, omega_b_h2 > 0, z > -1 (got h=${h}, omega_m0=${omega_m0}, omega_b_h2=${omega_b_h2}, z=${z})`,
    );
  }
  const omega_r0 = omegaR0(h);
  const omega_lambda0 = 1 - omega_m0 - omega_r0;
  const rbPrefactor = (3 * omega_b_h2) / (4 * OMEGA_GAMMA_H2);
  const power = 1 + 3 * nu;
  const integrand = (a: number): number => {
    const aPow = Math.pow(a, power);
    const csOverC = 1 / Math.sqrt(3 * (1 + rbPrefactor * aPow));
    // a^4 E^2(a); positive for a in (0, 1] whenever 1 - nu > 0 (see header),
    // so a non-positive value means out-of-domain input: fail closed.
    const a4e2 = (omega_r0 + omega_m0 * aPow + (omega_lambda0 - nu) * a ** 4) / (1 - nu);
    if (!Number.isFinite(a4e2) || !(a4e2 > 0)) {
      throw new ExchangeDomainError(
        `exchangeSoundHorizonDimless: a^4 E^2 not finite positive at a=${a} (nu=${nu}, omega_m0=${omega_m0}, h=${h})`,
      );
    }
    return csOverC / Math.sqrt(a4e2);
  };
  // Same 1e-12 tolerance as soundHorizonDimless (the conserved path was
  // tightened from 1e-10 in this PR so the nu=0 identity assertion
  // against the exchange path holds to 1e-12 relative; conserved
  // predictions shift only at the 1e-10 level): the integrand is smooth and
  // bounded, so adaptive Simpson reaches it in ~10^2 evaluations; measured
  // cost is negligible next to the chi(z_*) integral in profile grids.
  return adaptiveSimpson(integrand, 0, 1 / (1 + z), 1e-12);
}

type StandardAnchors = {
  rsStarFitMpc: number;
  rdFitMpc: number;
  rsStarIntegral: number;
  rdIntegral: number;
};

// The nu = 0 anchors (fit pair + standard integrals) depend only on
// (omega_m0, h, omega_b_h2), yet profile grids re-evaluate them for every
// nu at the same grid point. Memoize per exact parameter triple; grid
// scans reuse each entry once per nu slice. Bounded with oldest-first
// eviction (<= 65536 entries). Isolation: anchors are pure functions of
// the key and the stored objects are never mutated, so sharing the cache
// across scans/tests cannot change results — eviction only costs
// recomputation.
// Sized for a full profile scan: 19 nu slices x ~(1794 coarse + 3x1089
// multi-start refined) anchor keys ~ 96k worst case, of which the
// coarse anchors are the shared reuse set; 65536 keeps the whole
// coarse set resident across slices (4096 evicted it after ~2 slices).
/** Anchor-cache entry cap. LIFECYCLE: the cache is module-global
 * and lives for the process lifetime (measured ~4 MB heap at the
 * 65536-entry cap on Node 24, 2026-11-11; budget tens of MB
 * across runtimes),
 * entries are pure functions of their keys). Any long-lived host
 * that imports this module MUST call clearStandardAnchorCache()
 * on teardown/reload to release it; there is no app bootstrap in
 * this repo importing early.ts yet (physics consumers are the
 * solver, tests, and scripts), so the requirement is documented
 * here, at the public surface, for the first host that does. */
export const STANDARD_ANCHOR_CACHE_MAX = 65536;
let standardAnchorCacheMaxOverride: number | null = null;
const standardAnchorCache = new Map<string, StandardAnchors>();
// The trailing 0 arguments below are nu = 0 (the rescaling parameter of
// soundHorizonStarFitMpc/dragSoundHorizonMpc/soundHorizonDimless): these
// are by definition the standard-model anchors the exchange ratios are
// measured against.
const NU_ANCHOR = 0;
/** Test/diagnostic hook: anchor-cache occupancy. */
export function standardAnchorCacheSize(): number {
  return standardAnchorCache.size;
}

/** Drop all memoized anchors. Long-lived hosts SHOULD call this on
 * teardown/reload: the cache otherwise lives for the process
 * lifetime (bounded: 65536 entries; measured ~4 MB heap at cap
 * on Node 24, 2026-11-11 — the single stated figure). */
export function clearStandardAnchorCache(): void {
  standardAnchorCache.clear();
}

function assertNotProduction(hookName: string): void {
  // Two-factor test gate, SAME allow-list contract as bao.ts:
  // NODE_ENV in {"test", "development"} AND the explicit
  // IC_ALLOW_TEST_HOOKS=1 marker; browsers refuse outright.
  // (A denylist — "!= production" — fails open on staging/unset.)
  if (typeof (globalThis as { window?: unknown }).window !== "undefined") {
    throw new Error(`${hookName} is test-only: refused in a browser build`);
  }
  const proc = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process;
  const allowed = proc?.env !== undefined
    && (proc.env.NODE_ENV === "test" || proc.env.NODE_ENV === "development")
    && proc.env.IC_ALLOW_TEST_HOOKS === "1";
  if (!allowed) {
    throw new Error(
      `${hookName} is test-only: requires NODE_ENV in {"test", "development"} AND IC_ALLOW_TEST_HOOKS=1`,
    );
  }
}

/**
 * Test-only: shrink the anchor-cache cap so LRU eviction is
 * exercisable without 65k distinct triples. Returns a restore
 * closure (same pattern as __setFixedPointMaxIterationsForTests).
 */
export function __setStandardAnchorCacheMaxForTests(n: number): () => void {
  assertNotProduction("__setStandardAnchorCacheMaxForTests");
  if (!Number.isInteger(n) || n < 1) {
    throw new RangeError(`__setStandardAnchorCacheMaxForTests: n must be a positive integer (got ${n})`);
  }
  const prev = standardAnchorCacheMaxOverride;
  standardAnchorCacheMaxOverride = n;
  let restored = false;
  return () => {
    if (!restored) {
      standardAnchorCacheMaxOverride = prev;
      restored = true;
    }
  };
}

/** Test-only surface, grouped so the production API stays readable.
 * The named exports above remain for compatibility. */
export const __testHooks = {
  setFixedPointMaxIterations: __setFixedPointMaxIterationsForTests,
  standardAnchorCacheSize,
  clearStandardAnchorCache,
  STANDARD_ANCHOR_CACHE_MAX,
  setStandardAnchorCacheMax: __setStandardAnchorCacheMaxForTests,
  // The keys inspector is routed through the same two-factor gate
  // as the mutators. standardAnchorCacheSize (a bare count) and
  // clearStandardAnchorCache stay ungated on purpose: the count
  // reveals nothing, and clearing a pure memo can only cost
  // recomputation — and the clear is the production teardown API
  // (see STANDARD_ANCHOR_CACHE_MAX), so gating it test-only would
  // defeat its purpose.
  standardAnchorCacheKeys: (): string[] => {
    assertNotProduction("__testHooks.standardAnchorCacheKeys");
    return [...standardAnchorCache.keys()];
  },
} as const;

function standardAnchors(omega_m0: number, h: number, omega_b_h2: number): StandardAnchors {
  // Key by value stringification (String(-0) === "0", so signed zeros
  // already share a key). Differently-computed but mathematically equal
  // triples may miss and recompute — a cost-only miss, never incorrect.
  const key = `${omega_m0}|${h}|${omega_b_h2}`;
  let anchors = standardAnchorCache.get(key);
  if (anchors !== undefined) {
    // True LRU: refresh recency on hit so the coarse anchors (reused
    // on every nu slice) are evicted last, not first.
    standardAnchorCache.delete(key);
    standardAnchorCache.set(key, anchors);
    return anchors;
  }
  {
    const omega_m_h2 = omega_m0 * h * h;
    anchors = {
      rsStarFitMpc: soundHorizonStarFitMpc(omega_m_h2, omega_b_h2, NU_ANCHOR),
      rdFitMpc: dragSoundHorizonMpc(omega_m_h2, omega_b_h2, NU_ANCHOR),
      rsStarIntegral: soundHorizonDimless(zStar(omega_m_h2, omega_b_h2), NU_ANCHOR, omega_m0, h, omega_b_h2),
      rdIntegral: soundHorizonDimless(referenceZDragEH98(omega_m_h2, omega_b_h2), NU_ANCHOR, omega_m0, h, omega_b_h2),
    };
    // While, not if: after the cap is lowered (test hook) a cache
    // already above the new cap must shrink back to it on the
    // next insert, not only asymptotically.
    while (standardAnchorCache.size >= (standardAnchorCacheMaxOverride ?? STANDARD_ANCHOR_CACHE_MAX)) {
      const oldest = standardAnchorCache.keys().next().value as string;
      standardAnchorCache.delete(oldest);
    }
    standardAnchorCache.set(key, anchors);
  }
  return anchors;
}

/**
 * Distance-prior predictions for the exchange variant. r_s* and r_d are the
 * calibrated nu = 0 fit values rescaled by exact-integral ratios (see the
 * block header); at nu = 0 this is numerically identical to
 * distancePriorPredictions (asserted to 1e-11 relative in tests).
 */
export function exchangeDistancePriorPredictions(
  nu: number,
  omega_m0: number,
  h: number,
  omega_b_h2: number,
): DistancePriorPredictions {
  assertExchangeDomain("exchangeDistancePriorPredictions", nu);
  if (!Number.isFinite(h) || !Number.isFinite(omega_b_h2) || !(h > 0) || !(omega_m0 > 0 && omega_m0 < 1) || !(omega_b_h2 > 0)) {
    throw new ExchangeDomainError(
      `exchangeDistancePriorPredictions requires h > 0, 0 < omega_m0 < 1, omega_b_h2 > 0 (got h=${h}, omega_m0=${omega_m0}, omega_b_h2=${omega_b_h2})`,
    );
  }
  const omega_m_h2 = omega_m0 * h * h;
  const zs = zStarExchange(omega_m_h2, omega_b_h2, nu);
  const zd = zDragExchange(omega_m_h2, omega_b_h2, nu);
  const anchors = standardAnchors(omega_m0, h, omega_b_h2);
  // Same 1e-12 quadrature tolerance as the conserved path, so the nu=0
  // identity between the two pipelines is not tolerance-limited.
  const chiStar = adaptiveSimpson((zp) => 1 / exchangeExtendedEz(zp, nu, omega_m0, h), 0, zs, 1e-12);
  const cOverH0Mpc = C_KM_S / (100 * h);
  const rsStarMpc =
    (anchors.rsStarFitMpc * exchangeSoundHorizonDimless(zs, nu, omega_m0, h, omega_b_h2)) /
    anchors.rsStarIntegral;
  const rdMpc =
    (anchors.rdFitMpc * exchangeSoundHorizonDimless(zd, nu, omega_m0, h, omega_b_h2)) /
    anchors.rdIntegral;
  return {
    R: Math.sqrt(omega_m0) * chiStar,
    lA: (Math.PI * chiStar * cOverH0Mpc) / rsStarMpc,
    zStar: zs,
    rsStarMpc,
    rdMpc,
    beta: cOverH0Mpc / rdMpc,
  };
}
