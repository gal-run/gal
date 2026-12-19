# Pre-registration (draft v0): Euclid's first cosmology release against evolving dark energy

**Label: pre-registration of a test between two published hypotheses. Nothing here is a new effect and nothing is claimed as new.**
Drafted 2026-11-17 about 19:35 Asia/Jerusalem (IST, UTC+2), before any Euclid cosmology product exists. Public data only. The
repository stays private; only a hash is timestamped (see `prereg/euclid-dr1-v0.stamp.md`).

Founder, 2026-11-17 about 19:2x IST: "Yes, and pre-register for Euclid (Recommended)": every note gets six scores; this agent's
next goal is one sharp prediction, written and timestamped before Euclid's June 2027 cosmology release. (The June 2027 date comes
from a partner-institute page and is unconfirmed; `whitepaper/dr2-update-20261117.md` §2.3.)

## 1. The prediction in one paragraph

**Observable.** The (w₀, wₐ) posterior of the Euclid first cosmology release, Euclid probes combined with a CMB prior only (no DESI,
no supernovae), summarised by its mean **m_E** and covariance **C_E** exactly as Euclid publishes them.
**Prediction.** m_E lies within Euclid's own 95 % region of ΛCDM, (w₀, wₐ) = (−1, 0), and is closer, in Euclid's metric, to ΛCDM than
to the DESI DR2 evolving-dark-energy point (−0.752, −0.86). **Decision rule** in §5; it is fixed now and not changed after the data.
**Credence**: 0.60 that both parts hold (low confidence, §6).

## 2. Candidate ideas, and why this one

| Idea (from this track) | What it predicts for Euclid | Testable by DR1? |
|---|---|---|
| The H² running-vacuum line, conserved matter (`dr2-exact-fit-20261117.md`) | Late-time E(z) is exactly ΛCDM's at Ωₘ/(1−ν); BAO and supernova distances identical. With the full Planck + DESI BAO fit its early-gravity form G_eff = G/(1−ν) has ν = 0.02–0.05 ± 0.03, which moves the S8 a ΛCDM analysis of lensing would infer by +0.002 to +0.010 (CLASS best fits, `data/dr2-exact/planck-geff-s8.json`). | **No**: no difference larger than errors. |
| Early-gravity rescale as a Hubble-tension fix | H₀ = 70.1 at ν = 0.05 for free in χ², 72.3 at ν = 0.10 at Δ = +8; S8 goes up, not down. | No, and it does not fix S8. |
| **DESI DR2 evolving dark energy** (not ours) | w₀wₐ gains Δχ² = 7.5–17.9 over ΛCDM in our pipeline (DESI's own best fits: 7.6–18.0), but the distance observables it predicts differ from ΛCDM by only ≤ 0.5 % in D_M/r_d and ≤ 0.8 % in D_H/r_d at z = 0.9–1.8 (best-fit DESI+CMB+DES-SN5YR, §4). | **Yes**, through Euclid's lensing and clustering amplitude and its own (w₀, wₐ) constraint, if C_E is tight enough (§5 power rule). |

Our own idea is untestable by Euclid, so it is the wrong thing to pre-register. The live question that Euclid can answer and that this
track's pipeline can score, and the one the North Star turns on, is whether the DESI signal persists. This note takes the ΛCDM side
because every test run in this track (exact degeneracy, Dovekie recalibration, full-CMB profile) found nothing that supports
the evolving-dark-energy side, and says so as a bet, not a theory.

## 3. Hypotheses (points in the (w₀, wₐ) plane)

- **H0 (this prediction): ΛCDM**, **m_Λ** = (−1, 0). The exact RVM H² line and its G_eff variants are ΛCDM-like at late times and
  predict the same.
- **H1: DESI DR2 evolving dark energy**, **m_D** = (−0.752, −0.86), the DESI+CMB+DES-SN5YR posterior means
  (arXiv:2503.14738v3 Eq. 28; w₀ = −0.752 ± 0.057, wₐ = −0.86 +0.23 −0.20). Chosen as the strongest published claim (4.2σ), so that a
  win for H0 is against the hardest version of H1. The weaker DR2 combinations lie between the two points
  (Pantheon+ (−0.838, −0.62), Union3 (−0.667, −1.09)).

## 4. Context from public data (derived here)

Distance observables of the DESI+CMB+DES-SN5YR best fits (Zenodo 16644577, `iminuit/{base,base_w_wa}/desi-bao-all_desy5sn_CMB-compressed-…`),
w₀wₐ against ΛCDM, same pipeline as `dr2-exact-fit-20261117.md`:

| z | D_M/r_d difference | D_H/r_d difference | D_V/r_d difference |
|---|---|---|---|
| 0.9 | −0.54 % | −0.06 % | −0.38 % |
| 1.1 | −0.44 % | +0.35 % | −0.18 % |
| 1.3 | −0.34 % | +0.61 % | −0.02 % |
| 1.5 | −0.25 % | +0.76 % | +0.09 % |
| 1.8 | −0.14 % | +0.83 % | +0.18 % |

Both hypotheses fit the BAO data DESI already has. Euclid's spectroscopic BAO alone cannot separate them (differences below 1 %); the
test needs Euclid's combined (w₀, wₐ) constraint, which is why the observable is the posterior and not a distance.

## 5. Observable, statistic and decision rule (fixed now)

Let Δ = m_D − m_Λ = (0.248, −0.86), and from Euclid's published mean m_E and covariance C_E (Gaussianised if only marginals and a
correlation are given):

- d²_Λ = (m_E − m_Λ)ᵀ C_E⁻¹ (m_E − m_Λ), d²_D = (m_E − m_D)ᵀ C_E⁻¹ (m_E − m_D),
- **T = d²_D − d²_Λ** (twice the log likelihood ratio of H0 to H1 for two simple hypotheses), and **s² = ΔᵀC_E⁻¹Δ** (the separation of
  the two points in Euclid's metric).

**Validity (power) rule.** The test is scored only if Euclid publishes (w₀, wₐ) with its covariance for Euclid + CMB without DESI or
supernovae, and **s² ≥ 4**. Otherwise it is recorded as "not decisive", not as a result.

**Predictions of H0.** (P1) d²_Λ < 6.18 (ΛCDM inside the 95 % region, 2 dof); (P2) T > 0, with T ≈ s² ± 2s. If H0 is true and Euclid's
errors are Gaussian: P(P1 fails) = 4.6 %, P(d²_Λ ≥ 11.83) = 0.27 %, P(T < 0) = Φ(−s/2) (16 % at s = 2, 2.3 % at s = 4, 0.1 % at s = 6).
H1 predicts the opposite: T ≈ −s² ± 2s.

**Decision rule.**
1. **H0 falsified** if d²_Λ ≥ 11.83 (3σ for 2 dof) **or** T ≤ −6 (likelihood ratio against H0 of about 20).
2. **H1 falsified** if T ≥ +6 **and** d²_D ≥ 6.18.
3. Anything else is **inconclusive**, reported as such. No change of H1, of the CMB prior, of the Gaussianisation or of the thresholds after
   the data are seen. If Euclid publishes several analyses, the first one it labels its baseline for the combination above is used.

## 6. Why 0.60, and what would change it

Evidence for H0: DESI's own caveats (the significance falls from 3.1σ to 2.4σ with the minimal CMB prior; it runs 2.8–4.2σ across the
three supernova samples); our DES-Dovekie rerun, where the recalibrated DES sample moves w₀wₐ's gain from 17.9 to 10.7
(`dr2-exact-fit-20261117.md` §1); the BAO–CMB tension that the exact line cannot explain. Evidence for H1: four DESI+CMB combinations
all prefer w₀ > −1, wₐ < 0 at 2.8–4.2σ, and the preference grew from DR1 to DR2 (2.5–3.9σ → 2.8–4.2σ), which is what a real effect does
and a fluctuation need not. A credence near 0.6 is a weak bet; it would move to 0.4 if the DESI DR2 Lyα or LRG systematics checks fail and
to 0.8 if a supernova-free low-z (BAO-only) combination reaches 3σ.

## 7. Limits, stated plainly

- Euclid's DR1 errors are not known yet (14 % of the final area); if they are too large (s² < 4) the test returns nothing.
- Euclid's analysis choices (nuisance parameters, intrinsic alignments, baryonic feedback) can shift m_E; the rule uses what it publishes.
- The (w₀, wₐ) summary is the CPL parametrisation; a model that is not CPL-shaped can be right and still lose this test.
- This pre-registers a test of a published claim. It is **not** a new result and is scored "New: No" below.
- The release date is unconfirmed (§ header); if the cosmology release is split or delayed, the rule applies to the first release that meets the validity rule.

## 8. Scorecard

| Test | Status | Evidence |
|---|---|---|
| **New** | **No** | The hypotheses are published (DESI DR2: arXiv:2503.14738v3; ΛCDM); the test design is standard. |
| **Testable** (difference from ΛCDM larger than next release's errors) | **Not yet known** | §4: BAO differences ≤ 0.8 %; the (w₀, wₐ) separation s² in Euclid's metric is known only at release; §5 power rule. |
| **Pre-registered** | **Yes, once stamped** | Signed git tag and OpenTimestamps proof, `prereg/euclid-dr1-v0.stamp.md`; date before any Euclid cosmology product. |
| **Explains a known puzzle** | **No** | It tests a puzzle; it explains none. |
| **Confirmed by data at ≥ 3σ** | **No** | No data yet. |
| **Independently reproduced** | **No** | Nothing to reproduce yet; the context numbers of §4 come from one pipeline validated against DESI's own fits. |

## 9. Data, code, timestamps

Public data: DESI DR2 (Zenodo doi:10.5281/zenodo.16644577, arXiv:2503.14738v3), the Euclid release when it exists. Code:
`research/imagined-cosmos` at the tagged commit. The note's SHA-256, the signed tag (`prereg/euclid-dr1-v0`), the signer's public key
and the OpenTimestamps proof are in `prereg/euclid-dr1-v0.stamp.md`. A later version (v1) gets a new tag and a new proof; v0 stays as the
earliest stamped statement.
