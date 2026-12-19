// Observational constraints — immutable ground truth
// All values from published papers cited in /papers

export const PLANCK_2018 = {
  H0: 67.4,          // km/s/Mpc
  H0_err: 0.5,
  omega_m: 0.315,
  omega_m_err: 0.007,
  omega_lambda: 0.685,
  source: "Planck Collaboration 2020 (arXiv:1807.06209)",
} as const;

export const SHOES_2022 = {
  H0: 73.04,         // km/s/Mpc
  H0_err: 1.04,
  source: "Riess et al. 2022 (arXiv:2112.04510)",
} as const;

export const DESI_2024 = {
  // DESI DR1 + CMB + DES-SN5YR (highest significance combination)
  w0: -0.727,
  w0_err: 0.067,
  wa: -1.05,
  // Published wa is asymmetric: -1.05 (+0.31/-0.27). The compressed teaching
  // likelihood uses the arithmetic mean, 0.29; it is not the DESI likelihood.
  wa_err: 0.29,
  // Anti-correlation sign is DESI's; the rounded magnitude is reconstructed from
  // the published pivot/contour and is not a separately tabulated covariance.
  rho: -0.90,
  // Published by DESI for DESI+CMB+DES-SN5YR vs LambdaCDM; not computed by the
  // reconstructed Gaussian below. Other supernova combinations gave 2.5/3.5 sigma.
  published_desi_cmb_desy5_lcdm_preference_sigma: 3.9,
  source: "DESI Collaboration 2024 (arXiv:2404.03002)",
  likelihood_note:
    "Illustrative Gaussian from rounded DESI DR1+CMB+DES-SN5YR marginals; wa error symmetrized to 0.29 and rho approximately reconstructed as -0.90. Published 2.5/3.5/3.9 sigma preferences across supernova combinations are not derived from this Gaussian.",
} as const;

export const FIDUCIAL = {
  // Baseline cosmological parameters (Planck 2018 flat ΛCDM)
  omega_m0: PLANCK_2018.omega_m,
  omega_lambda0: PLANCK_2018.omega_lambda,
  H0: PLANCK_2018.H0,
  // Ratio used throughout CVC
  alpha: PLANCK_2018.omega_m / PLANCK_2018.omega_lambda, // ≈ 0.4599
} as const;

// A compressed correlated Gaussian in the (w0, wa) plane. Widened from the literal DESI DR1 values so
// the same fit can be run against any published (w0, wa) posterior, DR1 and DR2 alike.
export type WoWaGaussian = {
  w0: number;
  w0_err: number;
  wa: number;
  wa_err: number;
  rho: number;
};

export type ObservationalConstraints = WoWaGaussian & {
  H0_planck: number;
  H0_shoes: number;
  H0_shoes_err: number;
};

export const CONSTRAINTS: ObservationalConstraints = {
  ...DESI_2024,
  H0_planck: PLANCK_2018.H0,
  H0_shoes: SHOES_2022.H0,
  H0_shoes_err: SHOES_2022.H0_err,
};

// ---------------------------------------------------------------------------------------------
// DESI DR2 (reproduction; added alongside DR1, which is unchanged above)
//
// Every number below is published: the marginals are DESI Collaboration, "DESI DR2 Results II",
// arXiv:2503.14738v3 (Phys. Rev. D 112, 083515), Eqs. 25-28 and Table 6. The paper tabulates no
// (w0, wa) covariance, so rho comes from the paper's own public chains (Zenodo
// doi:10.5281/zenodo.16644577, CC BY 4.0), summarised by scripts/derive-dr2-posteriors.mjs into
// data/desi-dr2-chain-moments.json. rho here is a derived number, not a published one. Unlike the DR1
// rho (-0.90, reconstructed from a contour), it is computed from samples.
// ---------------------------------------------------------------------------------------------

export type Dr2Key =
  | "desi_cmb"
  | "desi_cmb_pantheonplus"
  | "desi_cmb_union3"
  | "desi_cmb_desy5";

export type Dr2Combination = {
  label: string;
  /** Equation of arXiv:2503.14738v3 that quotes the marginals. */
  equation: string;
  w0: number;
  w0_err: number;
  wa: number;
  /** Published asymmetric 68% errors on wa; the compressed Gaussian uses their arithmetic mean. */
  wa_err_plus: number;
  wa_err_minus: number;
  wa_err: number;
  /** Correlation of (w0, wa) computed from the public chains (derived, not published). */
  rho: number;
  /** Chain moments (posterior mean and standard deviation) from the same chains; derived. */
  chain: { w0: number; w0_err: number; wa: number; wa_err: number };
  /** Published preference for w0waCDM over LambdaCDM (Table 6): not computed by the Gaussian below. */
  published: { delta_chi2_map: number; sigma: number; delta_dic: number };
};

// wa_err is the arithmetic mean of the two published sides, as the DR1 fit did for +0.31/-0.27.
const dr2 = (c: Omit<Dr2Combination, "wa_err">): Dr2Combination => ({
  ...c,
  wa_err: (c.wa_err_plus + c.wa_err_minus) / 2,
});

export const DESI_DR2_2025: Record<Dr2Key, Dr2Combination> = {
  desi_cmb: dr2({
    label: "DESI DR2 BAO + CMB",
    equation: "Eq. 25",
    w0: -0.42, w0_err: 0.21,
    wa: -1.75, wa_err_plus: 0.58, wa_err_minus: 0.58,
    rho: -0.9777,
    chain: { w0: -0.4178, w0_err: 0.2051, wa: -1.7515, wa_err: 0.5796 },
    published: { delta_chi2_map: -12.5, sigma: 3.1, delta_dic: -8.7 },
  }),
  desi_cmb_pantheonplus: dr2({
    label: "DESI DR2 BAO + CMB + Pantheon+",
    equation: "Eq. 26",
    w0: -0.838, w0_err: 0.055,
    wa: -0.62, wa_err_plus: 0.22, wa_err_minus: 0.19,
    rho: -0.894,
    chain: { w0: -0.838, w0_err: 0.0552, wa: -0.6166, wa_err: 0.2076 },
    published: { delta_chi2_map: -10.7, sigma: 2.8, delta_dic: -6.8 },
  }),
  desi_cmb_union3: dr2({
    label: "DESI DR2 BAO + CMB + Union3",
    equation: "Eq. 27",
    w0: -0.667, w0_err: 0.088,
    wa: -1.09, wa_err_plus: 0.31, wa_err_minus: 0.27,
    rho: -0.9331,
    chain: { w0: -0.6669, w0_err: 0.0885, wa: -1.0853, wa_err: 0.2933 },
    published: { delta_chi2_map: -17.4, sigma: 3.8, delta_dic: -13.5 },
  }),
  desi_cmb_desy5: dr2({
    label: "DESI DR2 BAO + CMB + DES-SN5YR",
    equation: "Eq. 28",
    w0: -0.752, w0_err: 0.057,
    wa: -0.86, wa_err_plus: 0.23, wa_err_minus: 0.2,
    rho: -0.9052,
    chain: { w0: -0.7521, w0_err: 0.0572, wa: -0.8611, wa_err: 0.2213 },
    published: { delta_chi2_map: -21.0, sigma: 4.2, delta_dic: -17.2 },
  }),
};

/**
 * Published DESI DR2 preference for evolving dark energy over LambdaCDM for every combination in
 * Table 6 of arXiv:2503.14738v3: the change in the effective chi2 at the maximum-posterior point,
 * the corresponding frequentist significance for 2 extra parameters, and Delta(DIC).
 * These are DESI's numbers, not results of this project.
 */
export const DESI_DR2_TABLE6 = [
  { datasets: "DESI", delta_chi2_map: -4.7, sigma: 1.7, delta_dic: -0.8 },
  { datasets: "DESI+(theta*,omega_b,omega_bc)CMB", delta_chi2_map: -8.0, sigma: 2.4, delta_dic: -4.4 },
  { datasets: "DESI+CMB (no lensing)", delta_chi2_map: -9.7, sigma: 2.7, delta_dic: -5.9 },
  { datasets: "DESI+CMB", delta_chi2_map: -12.5, sigma: 3.1, delta_dic: -8.7 },
  { datasets: "DESI+Pantheon+", delta_chi2_map: -4.9, sigma: 1.7, delta_dic: -0.7 },
  { datasets: "DESI+Union3", delta_chi2_map: -10.1, sigma: 2.7, delta_dic: -6.0 },
  { datasets: "DESI+DESY5", delta_chi2_map: -13.6, sigma: 3.3, delta_dic: -9.3 },
  { datasets: "DESI+DESY3 (3x2pt)", delta_chi2_map: -7.3, sigma: 2.2, delta_dic: -2.8 },
  { datasets: "DESI+DESY3 (3x2pt)+DESY5", delta_chi2_map: -13.8, sigma: 3.3, delta_dic: -9.1 },
  { datasets: "DESI+CMB+Pantheon+", delta_chi2_map: -10.7, sigma: 2.8, delta_dic: -6.8 },
  { datasets: "DESI+CMB+Union3", delta_chi2_map: -17.4, sigma: 3.8, delta_dic: -13.5 },
  { datasets: "DESI+CMB+DESY5", delta_chi2_map: -21.0, sigma: 4.2, delta_dic: -17.2 },
] as const;

export const DESI_DR2_SOURCE =
  "DESI Collaboration 2025, DESI DR2 Results II (arXiv:2503.14738v3; Phys. Rev. D 112, 083515)";

export type Dr2Recipe =
  /** The DR1 recipe: published central values, symmetrised wa error, correlation from the chains. */
  | "published"
  /** Posterior mean, standard deviation and correlation of the public chains. */
  | "chain-moments"
  /** The published marginals with the DR1 reconstructed correlation (-0.90), as a sensitivity check. */
  | "published-rho-dr1";

/** The compressed Gaussian for one DR2 combination, in the same shape the DR1 fit consumes. */
export function dr2Constraints(
  key: Dr2Key,
  recipe: Dr2Recipe = "published",
): ObservationalConstraints {
  const c = DESI_DR2_2025[key];
  const base = {
    H0_planck: PLANCK_2018.H0,
    H0_shoes: SHOES_2022.H0,
    H0_shoes_err: SHOES_2022.H0_err,
  };
  if (recipe === "chain-moments") {
    return {
      w0: c.chain.w0,
      w0_err: c.chain.w0_err,
      wa: c.chain.wa,
      wa_err: c.chain.wa_err,
      rho: c.rho,
      ...base,
    };
  }
  return {
    w0: c.w0,
    w0_err: c.w0_err,
    wa: c.wa,
    wa_err: c.wa_err,
    rho: recipe === "published-rho-dr1" ? DESI_2024.rho : c.rho,
    ...base,
  };
}
