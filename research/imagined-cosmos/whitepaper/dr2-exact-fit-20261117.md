# Imagined Cosmos — exact-background fit to DESI DR2 (no CPL step)

**Label: reproduction** for the late-time algebra and for DESI's own best fits. **Candidate new, needs independent
re-implementation** for the DR2-specific numbers of §1 and the full-CMB profile of §5.1 only (the prior-art search of §7 found no published fit of this
exact variant; two implementations, both mine, agree). Updated 19:40 IST with DES-Dovekie, a second Boltzmann code, the full Planck PR4 test (§5.1) and the scorecard. No discovery is claimed. Dated 2026-11-17, written about 18:10
Asia/Jerusalem (IST, UTC+2). Companion to [`dr2-update-20261117.md`](./dr2-update-20261117.md) (the CPL route), which stays
unchanged.

> Direction 1 of that note: fit the exact Running Vacuum Model background directly to the DESI DR2 BAO measurements and
> covariance, a compressed CMB prior and the three public supernova likelihoods, with no (w₀, wₐ) step, and say whether the
> CPL-route conclusion changes.

## Scorecard (standing, founder 2026-11-17)

Six tests for this note's exact-background fit (the full-Planck test of §5.1 has its own card there). One evidence pointer each.

| Test | Status | Evidence |
|---|---|---|
| **New**: survives the prior-art search | **Candidate** (needs re-implementation) | §7: no published fit of this conserved-matter H² variant to DR2 BAO + CMB + supernovae, arXiv-only search; the late-time algebra is elementary and asserted in-house by #2385. |
| **Testable**: predicts a difference from ΛCDM larger than the next release's error bars | **No** | §2, §5.1: late-time distances are exactly ΛCDM's; the early-gravity form moves S8 by +0.002 to +0.010 and D_V/r_d not at all. |
| **Pre-registered**: timestamped before the data | **No** | Run after DESI DR2, the compressed result and the full-CMB result were seen; thresholds in `eval/eval-exact.mjs` were set after the first pass. The Euclid pre-registration is a separate note (`prereg-euclid-dr1-v0-20261117.md`). |
| **Explains a known puzzle** (DESI evolving DE, H₀, S8) with no more free parameters | **No** | §1, §5.1: RVM gains ≤ 1.8 against w₀wₐ's 7.5–17.9; H₀ = 72.3 costs Δ = +8; S8 rises. |
| **Confirmed by data at ≥3σ** | **No** | Best Δ ≈ −1.8 (about 1.4σ) with the full likelihood; the compressed-prior 2σ (Δχ² 3.2–4.8) did not survive. |
| **Independently reproduced** | **Partly** | §4: DESI's CAMB best fits reproduced (χ² to 0.1, CamSpec to 0.4), CLASS and CAMB agree to 2 × 10⁻⁵, TypeScript = Python; no third party has re-run the ν result. |

---

## 1. Answer in one table

The model is the one in `theory.ts`, E²(z) = [Ωₘ(1+z)³ + Ω_Λ − ν]/(1−ν), extended with photons and neutrinos so it can
reach recombination (§3). Data: DESI DR2 BAO (13 numbers, full covariance) + DESI's compressed prior on (θ\*, ω_b, ω_bc) +
one supernova sample (offset marginalised). ΛCDM is the same code with ν = 0 and w₀wₐCDM the same code with the CPL
background, so every Δχ² is "fitted the same way". ν is confined to the project's guardrail |ν| ≤ 0.1 unless it says "free".

| Combination | ΛCDM χ²_min (DESI's CAMB fit) | w₀wₐ Δχ² (DESI's) | **A**: ν\*, Δχ² (RVM vs ΛCDM) | A, ν free: ν\*, Δχ², H₀ | **B**: ν\* [Δχ²=1 interval], Δχ² |
|---|---|---|---|---|---|
| DESI+CMB prior | 15.049 (15.142) | 7.95 (8.01) | +0.100 (edge), 1.28 | 0.444, 4.73, 92.7 | **0.0244** [0.013, 0.035], **4.75** |
| +Pantheon+ | 1420.838 (1420.938) | 7.53 (7.57) | +0.100 (edge), 1.20 | 0.436, 4.37, 91.9 | **0.0220** [0.011, 0.033], **3.92** |
| +Union3 | 43.476 (43.576) | 13.73 (13.78) | +0.100 (edge), 1.21 | 0.437, 4.41, 92.0 | **0.0224** [0.011, 0.033], **4.03** |
| +DES-SN5YR | 1664.541 (1664.649) | 17.92 (17.98) | +0.100 (edge), 1.13 | 0.429, 4.02, 91.1 | **0.0199** [0.009, 0.031], **3.20** |
| +DES-Dovekie (recalibrated DES, added 18:30; no DESI fit exists) | 1650.156 (n/a) | 10.73 (n/a) | +0.100 (edge), 1.18 | 0.434, 4.24, 91.6 | **0.0212** [0.010, 0.032], **3.66** |

*A0 (the treatment of §5 with no recombination response): the ν profile is flat, |Δχ²| < 10⁻¹¹, on all four rows; ν is
exactly degenerate with H₀.* The three treatments differ in how the compressed CMB prior is coupled to ν (§5); none is a
full CMB likelihood. Treatment A is the literal reading (prior on the model's own densities, exact θ\*, drag and
recombination epochs responding to the expansion rate). Treatment B reads the prior's ω_bc as the gravitating density
ω_bc/(1−ν). Sources and checks: §2, §4. χ² here is a data χ² (the sum of the three parts), not a distance to a
posterior centre. **Update (19:30 IST): treatment B's preference does not survive the full Planck PR4 likelihood (§5.1).**

For comparison, the CPL route of the earlier note gave (ν\* ± σ, χ²_min against the DR2 (w₀, wₐ) Gaussian, Δχ² over ΛCDM):
−0.0565 ± 0.0462, 8.41, 1.49 (DESI+CMB); −0.0028 ± 0.0305, 9.43, 0.01 (+Pantheon+); +0.0038 ± 0.0366, 14.71, 0.01 (+Union3);
+0.0275 ± 0.0301, 18.12, 0.84 (+DES-SN5YR). Its χ²_min and this table's χ² are different statistics; the comparable
quantity is Δχ² over ΛCDM.

## 2. Does the conclusion change?

**The verdict does not change; the mechanism and the numbers do.**

- *Verdict.* The H² line does not explain DESI DR2's evolving dark energy. In the same pipeline w₀wₐCDM improves χ² over ΛCDM
  by 7.5–17.9 (this reproduces DESI's own CAMB-based best-fit Δχ² to 0.06, §4). The RVM improves it by at most 1.3 (A, inside
  the guardrail) or 3.2–4.8 (B): 60 %, 52 %, 29 % and 18 % of the w₀wₐ gain on DESI+CMB, +Pantheon+, +Union3, +DES-SN5YR.
  The more the supernova sample pushes evolving dark energy, the less the RVM keeps up. The recalibrated DES-Dovekie sample sits where
  the literature says it should, between Pantheon+ and the original DES-SN5YR (w₀wₐ 10.73; the RVM keeps 34 %), and changes nothing else.
- *Mechanism (new).* In the exact model, late-time E(z; ν, Ωₘ) is **exactly** ΛCDM's E(z; 0, Ωₘ/(1−ν)) (asserted at
  machine precision against `theory.ts`). BAO and supernovae alone cannot see ν. The CPL-route ν\* ≈ 0 ± 0.04 came from
  mapping the line to (w₀, wₐ) at fixed Ωₘ = 0.315, which is precisely what the exact degeneracy says one must not do: it
  attributed to ν a shift that Ωₘ absorbs. In the exact fit ν enters only through the early expansion rate (H² carries
  1/(1−ν) at all times). Even there it is exactly degenerate with H₀: (1−ν)·S(a; ν, h) = S(a; 0, h√(1−ν)), so with the CMB prior
  on the model's own densities and no response of recombination to H the likelihood is invariant under
  (ν, h) → (0, h√(1−ν)). ν is then fixed only by an absolute H₀ (arithmetic, not a fit: H₀ = 73.04 would need ν = 0.124 and
  H₀ = 67.4 would need ν = −0.029 on the DESI+CMB row) or by how the CMB prior is read.
- *Numbers.* Where ν does get a value, A gives a runaway (ν\* = 0.43–0.44, H₀ = 91–93, G_eff = 1.8 G, Δχ² 4.0–4.7, outside any
  perturbative or physical domain; inside the guardrail the best point is the edge, Δχ² ≈ 1.1–1.3). B gives ν\* = 0.020–0.024 ± 0.01
  with Δχ² = 3.2–4.8, about 1.8–2.2σ for one parameter; this is larger than the CPL route's "at most 1.5" and is **not**
  dark-energy evolution: it is G_eff/G − 1 = 2.0–2.5 % in the radiation and matter eras relieving the BAO–CMB tension (H₀ = 69.4
  instead of 68.4). It is assumption-dependent (it exists only if the CMB sees the gravitating density), and **it does not survive the full Planck PR4 likelihood**
  (§5.1): at ν = 0.02 the full CMB + BAO fit gains about 1.1, not 4.6, and its profile is flat from 0 to 0.05.
  ν\* in B moves by ≤ 0.0002 and Δχ² by ≤ 0.07 on all four rows when the θ\* mean is the paper's rounded value, and by ≤ 0.0004
  and ≤ 0.15 on the DESI+CMB row when z\* is moved by ±0.1.

## 3. Method

Code: `src/lib/physics/exact-background.ts` (physics) and `exact-fit.ts` (likelihood, Levenberg–Marquardt, ν profile),
both pure, dependency-free TypeScript with no I/O; data in `data/dr2-exact/`; Python reference
`scripts/exact_rvm_reference.py` (numpy/scipy, full supernova samples).

- **Background.** S(a) = H²/(100 km/s/Mpc)² = [Σᵢ ωᵢ(a) + h²(1−ν) − Σᵢ ωᵢ,₀]/(1−ν), i.e. ρ_Λ(H) = ρ_Λ,₀ + 3ν(H² − H₀²)/8πG
  with every conserved species gravitating as in the Friedmann line, matter conserved (this is `theory.ts`'s line; ν = 0 is flat
  ΛCDM). Species: baryons, CDM, photons (T = 2.7255 K), two massless neutrinos and one 0.06 eV massive neutrino with
  N_eff = 3.044, the DESI base model. The massive-neutrino density comes from the Fermi–Dirac integral (table + 4-point
  Lagrange). w₀wₐCDM replaces the vacuum term by the CPL dark-energy density.
- **Distances.** D_M, D_H, D_V by Gauss–Legendre quadrature (32 nodes on z ≤ 2.5, 64 in ln(1+z) beyond); sound horizons
  r_s(z) = ∫c_s/H dz from 0 to a(z) in the model's own H (48 nodes), c_s with R_b = 3ω_b/(4ω_γ)·a.
- **Early sector (calibrated to CAMB through DESI's public files, `scripts/calibrate-early-sector.py`).** z_drag: CAMB's value
  is a very weak function of the densities; ln z_d is linear in (ln ω_b, ln ω_c) with exponents 0.049 and 0.008 and rms
  0.74 ppm over the 11,534 rows of DESI's own ΛCDM chain (DESI+compressed CMB), so that regression is used. z\*: the Hu &
  Sugiyama (1996) fit times 0.9983 (the Eisenstein & Hu 1998 z_d fit, 1020 against CAMB's 1060, would bias r_d by 2.5 % and was not used), the constant that DESI's eight best-fit χ²_CMB values require (0.99825–0.99833). With CAMB's
  own z_drag this code's sound-horizon integral reproduces CAMB's rdrag to 1.5 ppm (std 25 ppb) at 300 chain points. For
  ν ≠ 0 the fit formulas are fed the gravitating density ω_m/(1−ν) with the thermodynamic ω_b unchanged ("matched"); the
  unmatched alternative is treatment A0.
- **Data, all public, pinned by commit and SHA-256 (`scripts/prepare-dr2-exact-data.py`).** BAO: the 13 DR2 values and
  full 13 × 13 covariance that DESI's Cobaya likelihood reads (CobayaSampler/bao_data @ bb0c1c9009dc, `desi_bao_dr2/
  desi_gaussian_bao_ALL_GCcomb_{mean,cov}.txt`); the means equal Table IV of arXiv:2503.14738v3. Observed: the covariance file's
  diagonal errors are 0.2–6.5 % larger than the errors printed in Table IV (largest: LRG3+ELG1 D_M/r_d, 0.162 vs 0.152);
  the file is what DESI's likelihood code reads and reproduces DESI's χ²_BAO to 0.005 (§4), so it is used as is. CMB prior:
  DESI's Gaussian on (θ\*, ω_b, ω_bc), taken unrounded from the `CMB_standard_compression_PR4` block of the best-fit
  configuration in Zenodo 16644577 (θ\* mean 0.01041027; the paper prints 0.01041 in Eq. 35, a rounding of up to 2σ
  in θ\*, whose effect is in §2). Supernovae: CobayaSampler/sn_data @ 61d96434cafc, treated as in Cobaya's
  likelihoods (D_L = (1+z_HEL)·D_M(z_HD), offset marginalised; Pantheon+ with z_HD > 0.01, 1590 supernovae, STAT+SYS
  covariance; DES-SN5YR original release, 1829 supernovae, covariance covsys + diag(MUERR_FINAL²); Union3, 22 UNITY1.5 bins).
  The official DES repository now carries the recalibrated "Dovekie" release instead; the original is used because that is
  what DESI DR2 used.
- **Supernova sufficient statistics.** With the offset marginalised, χ²_SN is a quadratic form in f(z) = 5 log₁₀ D_M(z) at the
  supernova redshifts. The preparation script interpolates f between 64 knots (4-point Lagrange in ln z; Union3 uses its 22
  bins exactly) and stores (c, b, M) with χ²_SN = c − 2b·f + f·M·f, 100 KB per sample. The interpolation error against the
  full likelihood is ≤ 1.5 × 10⁻⁴ in χ² over six models (including ν = 0.3, H₀ = 90). The raw files (84 MB) are not committed.

## 4. Validation against DESI's own CAMB-based fits

DESI ships best fits with the same BAO data, the same compressed prior and the same supernova likelihoods (Zenodo 16644577,
`iminuit/{base,base_w_wa}/*CMB-compressed*/bestfit.minimum.txt`, summarised with provenance in `data/dr2-exact/desi-bestfits.json`).
All of these are asserted in `eval/eval-exact.mjs`:

| Quantity | This code | DESI (CAMB) |
|---|---|---|
| ΛCDM χ²_min, four combinations | 15.049, 1420.838, 43.476, 1664.541 | 15.142, 1420.938, 43.576, 1664.649 (−0.09 to −0.11) |
| w₀wₐ − ΛCDM Δχ² | 7.946, 7.528, 13.730, 17.921 | 8.010, 7.566, 13.783, 17.977 (−0.04 to −0.06) |
| ΛCDM best-fit H₀ | 68.358, 68.252, 68.264, 68.145 | 68.357, 68.250, 68.262, 68.141 |
| w₀wₐ best fit (w₀, wₐ), DESI+CMB | (−0.448, −1.636) | (−0.446, −1.644) |
| χ²_SN at DESI's best-fit parameters | within 0.002 of DESI's (Pantheon+ 1405.66, Union3 28.33, DES-SN5YR 1648.96) | |
| r_drag at DESI's best-fit parameters | within 1.2 ppm of CAMB's | |
| TypeScript (compressed SN) vs Python (full SN) | agree to 3 × 10⁻⁵ in χ², 2 × 10⁻⁸ in ν\* (B) | |

Second Boltzmann code (`scripts/boltzmann-crosscheck.py`, `data/dr2-exact/boltzmann-crosscheck.json`, eval check 7). CAMB 2.0.5 and CLASS
v3.4.3 with HyRec recombination, 12 points around DESI's ΛCDM posterior (ω_b ± 3 × 10⁻⁴, ω_c ± 2 × 10⁻³, H₀ ± 1), same N_eff, Σmν
and Y_He. Worst relative differences:

| | z\* | z_drag | r_drag | θ\* |
|---|---|---|---|---|
| CLASS vs CAMB | 2.2 × 10⁻⁵ | 2.2 × 10⁻⁵ | 1.6 × 10⁻⁵ | 1.5 × 10⁻⁵ |
| this code vs CAMB | 1.1 × 10⁻⁴ | 1.2 × 10⁻⁵ | 6.3 × 10⁻⁶ | 6.7 × 10⁻⁵ |
| this code vs CLASS | 1.1 × 10⁻⁴ | 3.4 × 10⁻⁵ | 2.2 × 10⁻⁵ | 6.6 × 10⁻⁵ |

The two Boltzmann codes agree to 2 × 10⁻⁵, so the z\* calibration does not hinge on one code. In CLASS with `G_scale` = 1/(1−ν) (§5.1) the matched early sector reproduces the response to ν: θ\* to ≤ 1.2 × 10⁻⁴ and r_drag to ≤ 1.4 × 10⁻⁴ for ν = −0.02…0.1, with the drag and recombination epochs responding 0.81–0.84 of CLASS's (eval check 7).

This code's z\* is 1 × 10⁻⁴ above both (θ\*
5.6 × 10⁻⁵ low, 0.22 σ of DESI's θ\* prior); that is the residual 0.1 in χ² against DESI's CAMB fit below, shared by ΛCDM and RVM.

The residual 0.1 in χ² is the calibration limit of z\*; it is the same for ΛCDM and RVM and cancels in every Δχ². DESI's
published Δχ² with the *full* CMB (Table 6: 12.5, 10.7, 17.4, 21.0) is larger than the compressed-prior values above, as
DESI notes; it is not the comparison used here.

## 5. The three treatments, and why none is a full answer

The compressed prior was built for modifications after recombination ("independent of the late-time evolution", DESI
Sec. IV.2). The H² line also changes the expansion before recombination, so the prior is outside its stated domain; what
follows brackets the effect, it does not remove it.

- **A0** (diagnostic): prior on the model's own densities, exact θ\*, recombination and drag epochs unchanged. All observables are
  ratios of distances, so (ν, h) ≡ (0, h√(1−ν)): the profile is flat, Δχ² = 0.
- **A** (literal): as A0 but the epochs respond to the faster expansion (through the CAMB-calibrated density exponents, 0.008 for
  z_drag). This one small thermodynamic response is the only source of ν-dependence, a slope of about −0.125 in χ² per 0.01 of ν,
  which carries ν to 0.44 and H₀ to 92. Not credible as a measurement; it shows how weak the sensitivity is.
- **B**: the prior's ω_bc is read as the gravitating density ω_bc/(1−ν) (the CMB measures Gρ). This couples ν to ω_bc/h² and
  breaks the degeneracy. Its H² → H²/(1−ν) also rescales radiation, which acts like a small dark-radiation excess
  (an arithmetic reading of the model, not a fit to N_eff).
A self-consistent treatment needs the model's perturbations in a Boltzmann code, which does not exist here (§8).

### 5.1 Treatment B against the full Planck PR4 CamSpec likelihood (added 2026-11-17, about 19:30 IST)

The coordinator's next step: replace the compressed prior by the full likelihood, with the same 1/(1−ν) early gravity and
consistent perturbations, by best-fit minimisation and a ν profile, not a chain.

*Model.* The conserved-matter H² line is GR with G_eff = G/(1−ν) and a cosmological constant (§3). A 47-line patch to CLASS v3.4.3
(`scripts/class-g-scale.patch`) adds one input parameter, `G_scale`, that multiplies Newton's constant wherever CLASS uses it: the
Friedmann equation, the photon and neutrino densities (T_cmb stays the physical temperature), the baryon number density in
recombination, and the perturbation equations. With G_scale = 1/(1−ν), input fractions Ω = G_scale·ω/h² and H₀ the actual
expansion rate, CLASS is that model with HyRec recombination and full perturbations. §4 shows the matched early sector reproduces its
response in θ\* and r_drag to ≤ 1.4 × 10⁻⁴ for |ν| ≤ 0.1.

*Likelihoods* (Cobaya 3.6.2 native, `planck_native_data` v1): Planck PR4 CamSpec TTTEEE (9915 points) + native low-ℓ TT and EE
(sroll2) + Planck **PR3** lensing (a stand-in for DESI's Planck PR4 + ACT DR6 lensing, which needs another package) + DESI DR2 BAO. No BBN
(Y_He fixed at 0.2454), N_eff = 3.044, one 0.06 eV neutrino. Best fits by BOBYQA, warm-started along the exact (ν, h) background
degeneracy, 2–4 passes per point with shrinking step; `scripts/planck-geff-profile.py`, results in `data/dr2-exact/planck-geff-profile.json`.

*Validation.* At DESI's CAMB best-fit point this pipeline gives χ² CamSpec 10547.21 (DESI 10547.63), BAO 11.945 (11.971); low-ℓ TT 22.67
native (22.60 clik) and EE 390.09 sroll2 (396.04 SimAll clik, a different likelihood). Its own ν = 0 best fit has H₀ = 68.216 (DESI's CAMB
68.219), ω_b = 0.022306 (0.022307), ω_c = 0.117469 (0.117466), CamSpec χ² 10547.05.

*Result* (Δ relative to ν = 0, same pipeline; −2 ln posterior includes the Gaussian priors on the calibration parameters):

| ν | G_eff/G | Δ(−2 ln post), full CMB + BAO | CamSpec | low-ℓ TT+EE | lensing | BAO | H₀ | Δχ², compressed prior (B) | passes |
|---|---|---|---|---|---|---|---|---|---|
| -0.03 | 0.9709 | **+4.17** | +2.83 | +1.00 | -0.29 | +0.37 | 67.09 | +17.88 | 3 |
| -0.01 | 0.9901 | **+1.32** | +0.90 | +0.52 | -0.19 | +0.00 | 67.86 | +4.56 | 3 |
| +0.00 | 1.0000 | **+0.00** | +0.00 | +0.00 | +0.00 | +0.00 | 68.22 | +0.00 | 3 |
| +0.01 | 1.0101 | **-0.52** | -0.48 | +0.04 | -0.24 | +0.25 | 68.56 | -3.08 | 3 |
| +0.02 | 1.0204 | **-0.96** | -0.65 | -0.35 | -0.04 | +0.14 | 68.95 | -4.60 | 4 |
| +0.03 | 1.0309 | **+0.12** | +0.60 | -0.54 | -0.01 | -0.00 | 69.32 | -4.49 | 4 |
| +0.05 | 1.0526 | **-1.84** | -1.38 | -0.92 | -0.84 | +0.50 | 70.11 | +0.91 | 4 |
| +0.07 | 1.0753 | **+2.17** | +2.05 | -0.39 | +0.68 | -0.48 | 71.06 | +13.77 | 3 |
| +0.10 | 1.1111 | **+7.85** | +6.26 | -1.02 | +0.36 | +0.27 | 72.26 | +48.62 | 4 |

- **B's compressed-prior preference does not survive.** At ν = 0.02 the compressed profile gains 4.6; the full likelihood gains
  0.96 (CamSpec -0.65, low-ℓ -0.35, BAO +0.14). The compressed prior, which
  pins ω_bc to 0.9 %, was about three times too tight in ν: its profile rises by +4.6 at ν = −0.01 where the full one rises by +1.32.
- **The full CMB + BAO profile is flat from ν = 0 to 0.05** (Δ between -1.84 and +0.12; the minimiser's noise is about
  0.3–0.5), rises by +4.17 at ν = −0.03, by +2.17 at 0.07 (still falling with passes) and by +7.85 at 0.10. Planck allows G_eff/G − 1 of roughly −3 % to +8 % at 2σ with no BBN
  prior, and the best fit sits at ν ≈ 0.02–0.05 with Δ ≈ -1.8 (about 1–1.4σ). A quadratic through |ν| ≤ 0.05 gives vertex
  0.044, half-width at Δ = 1 of 0.032; it is a summary of a flat profile, not a measurement.
- **H₀ follows the degeneracy**: 68.2 at ν = 0, 69.0 at 0.02, 70.1 at 0.05, 72.3 at 0.10. A 5 % rescale of early gravity buys 2 km/s/Mpc at no
  cost in χ², and ν = 0.10 (H₀ = 72.3) costs Δ ≈ +8: the Hubble tension is not removed for free. BBN, which would constrain G_eff at the
  few-per-cent level, is not included.
- **S8 does not improve** (CLASS best fits, `data/dr2-exact/planck-geff-s8.json`): the S8 = σ₈√(Ω̃ₘ/0.3) a ΛCDM analysis of lensing would infer, with Ω̃ₘ the
  gravitating matter fraction, is 0.8028 at ν = 0, 0.8053 at 0.02 and 0.8127 at 0.05: it goes up by +0.002 to +0.010.
- **Adding Pantheon+** (compressed statistics, same fit): Δ(0.02) = -0.00, i.e. nothing, as the exact degeneracy says the supernovae carry no information on ν.
- Convergence: points with |ν| ≤ 0.03 moved by ≤ 0.2 in the last pass; ν = 0.05, 0.07 and 0.10 were still creeping down by 0.1–1.7 in their last
  pass and are upper bounds on the profile there, not converged values (ν = 0.07 dropped from +8.8 to +2.2 between passes).

**What survives.** The exact late-time degeneracy and the verdict (the line cannot explain DESI's evolving dark energy: its best Δ against
ΛCDM is ≈ −1.8, w₀wₐ gains 7.5–17.9) survive. Treatment B's 2σ preference and its ν\* = 0.020–0.024 ± 0.01 do not: they were an artefact of the compressed
prior. What the full likelihood adds is a first measurement of the early-gravity rescale this model implies, ν = 0.04 ± 0.03 (flat),
which is a low-significance **candidate new** result that needs an independent re-implementation, a BBN prior and PR4 + ACT lensing before it is
worth a claim. This replaces the statement in §2 and §7 that treatment B would conflict with published bounds on the early gravitational constant: those bounds
(arXiv:1602.00809, 1702.00742) are for scalar-tensor models with a varying G and cannot be transferred; the direct test above shows no conflict.

| Test | Status (this section) | Evidence |
|---|---|---|
| **New** | **Candidate** | §7: no published fit of this line against Planck PR4 CamSpec found (arXiv only); needs re-implementation. |
| **Testable** | **No** | ν = 0.02–0.05 ± 0.03 moves S8 by +0.002 to +0.010 and leaves D_V/r_d unchanged: below any release's errors I can name. |
| **Pre-registered** | **No** | Run after seeing the compressed result; thresholds in `eval/eval-exact.mjs` check 8 were set after the first pass. |
| **Explains a known puzzle with no more free parameters** | **No** | DESI evolving DE: Δ ≥ −1.8 vs 7.5–17.9; H₀: 72.3 costs Δ = +8; S8: goes up. |
| **Confirmed at ≥ 3σ** | **No** | Best Δ ≈ −1.8 (1.4σ). |
| **Independently reproduced** | **Partly** | DESI's CAMB fits and CamSpec χ² reproduced to 0.1 and 0.4; two Boltzmann codes agree to 2 × 10⁻⁵; nobody else has re-run the ν profile. |

## 6. Checks (CI) and how to reproduce

`npm test` (physics regression + `tests/exact-fit.test.cjs`, 10 tests) and `npm run eval` (the unchanged `eval/eval.mjs`, then
`eval/eval-exact.mjs`, 40 checks). No existing eval or test was edited; `package.json` only chains the new files. The new eval
asserts data integrity (SHA-256 manifest, Table IV values, supernova compression error), the exact algebra, the validation of
§4, TypeScript = Python on all four combinations and three treatments, and the conclusion of §2.

```bash
# full-CMB test (§5.1; needs the patched CLASS, Cobaya, the native Planck data; the results are pinned in data/dr2-exact/planck-geff-profile.json)
python3 scripts/boltzmann-crosscheck.py --out data/dr2-exact/boltzmann-crosscheck.json
python3 scripts/planck-geff-profile.py minimize --packages PKG --nu 0.02 --out RUN/nu0.02/mn --lensing
python3 scripts/planck-profile-summary.py --runs RUN --out data/dr2-exact/planck-geff-profile.json

python3 scripts/prepare-dr2-exact-data.py --raw /tmp/dr2-raw --out data/dr2-exact --fetch   # 84 MB, SHA-256 pinned
python3 scripts/fetch-dr2-bestfits.py --out /tmp/dr2-bestfits                                  # 50 MB kept, 1.4 GB peak
python3 scripts/calibrate-early-sector.py --files /tmp/dr2-bestfits --out data/dr2-exact
python3 scripts/exact_rvm_reference.py --raw /tmp/dr2-raw --out data/dr2-exact/python-reference.json
```

## 7. Prior art, and what was read

Search scope: arXiv API queries (title/abstract/all-field, 30 queries over running vacuum, Λ(H), vacuum decay, interacting
vacuum, DESI DR2, DESY5/Union3/Pantheon+, effective gravitational constant at recombination), 2026-11-17. ADS, INSPIRE and
Google Scholar were not searched, and a paper that fits this variant under another name (for example "running G with Λ(t)")
could be missed. Read in full text: arXiv:2512.20616v3 (model definition and data sections) and 2608.23633v1 (model and
conservation equations). Read as abstracts: 2502.12915, 2604.16564, 2610.33729, 2607.26050, 2609.01632, 2610.41780, 2502.17792,
2605.30259, 2609.26566, 1602.00809, 1702.00742, astro-ph/0212360. In-house: the bodies of open PRs #2385 (DR2 BAO likelihood +
exact late-time degeneracy), #2388 and #2389 (matter-exchange variant); their BAO fixtures are byte-identical to the ones used
here (same Cobaya commit), which confirms the data and nothing else.

- **No published fit of this exact variant** (matter conserved, ρ_Λ(H) = ρ_Λ,₀ + 3ν(H² − H₀²)/8πG, i.e. the Friedmann line) to DR2
  BAO + compressed CMB + Pantheon+/Union3/DES-SN5YR was found.
- The published RVM-versus-DR2 analyses fit the **matter-exchange** variant (ρ_dm ∝ a^{−3(1−ν)}, a different model): de Cruz
  Pérez, Gómez-Valent, Solà Peracaula, arXiv:2512.20616 (DESI DR2 + Planck PR4 CamSpec through CLASS + Pantheon+ or DES-Y5,
  full perturbations, MCMC; finds the flipped RVM and RVM with threshold favoured, the canonical RVM less so), and Kardaddech et al.,
  arXiv:2608.23633 (an H² + Ḣ vacuum with exchange, CMB shift parameters, DR2, Pantheon+, H(z); lower AIC/DIC than ΛCDM; abstract
  and the conservation equations only). They do not test this variant and do not use Union3 or DES-SN5YR in the same fit.
- The late-time algebra is elementary (E² is ΛCDM at Ωₘ/(1−ν)); #2385 already asserts it in-house. The early-universe half is a
  constraint on the early gravitational constant, G_eff = G/(1−ν). Published bounds on it come from scalar-tensor models with a time-varying G (G_rec/G₀ < 1.0056 at
  95 % from Planck 2015, arXiv:1602.00809; G_rec/G₀ − 1 < 1.9 × 10⁻³ at 95 % with BAO, arXiv:1702.00742; a Planck forecast δG/G ≲ 0.028,
  astro-ph/0212360; all abstract-level) and cannot be transferred to a constant rescale of the whole Friedmann line. The direct test of §5.1 (full Planck PR4 CamSpec
  + BAO, patched CLASS) finds ν = 0.04 ± 0.03 with a flat profile, which is the same order as the Planck forecast and not in conflict with it.

Label under the project rule: the DR2-specific numbers are *candidate new, needs independent re-implementation*. They are
low-significance, assumption-dependent and probably superseded by the full-CMB G bounds above, which is why nothing here is
called new.

## 8. Limitations and not verified

- **Compressed prior outside its domain** (§5): treatments A/A0/B bracket it. A real answer needs the RVM H² line in CLASS/CAMB with
  its perturbation equations, which this phenomenological variant does not specify.
- **Calibrations rest on DESI's CAMB runs**: z\* is a constant factor fitted to eight best fits (spread 0.01 %), valid near the DESI
  posterior; z_drag is a local power law. Both were cross-checked against CLASS + HyRec (§4: z\*, z_drag, r_drag, θ\* agree to ≤ 1.1 × 10⁻⁴, CLASS and CAMB to 2 × 10⁻⁵).
- **One neutrino setting** (one 0.06 eV species, N_eff = 3.044); no Σmν, N_eff or curvature freedom, no BBN prior.
- **No H₀ information** in any fit (as in DESI's). ν is a free direction against H₀ (§2); I did not add SH0ES or Planck H₀.
- **Supernova systematics**: DES-SN5YR is the original release; DES-Dovekie (the recalibrated sample) was added in a rerun (§1). The
  Pantheon+ cut and covariance follow Cobaya's, not a re-derivation from the Pantheon+ paper.
- **Not verified**: the numbers inside the full-CMB G bounds (abstracts only); that treatment B's mapping to ΔN_eff-like radiation
  is more than arithmetic; the TypeScript and Python code share my physics reading, so agreement is a check of the
  implementation, not of the physics (the physics checks are the DESI comparisons).
- **Full-CMB test (§5.1)**: no BBN (Y_He fixed), N_eff fixed, Planck PR3 lensing instead of PR4 + ACT DR6, native low-ℓ likelihoods (sroll2 EE, not SimAll),
  derivative-free best fits whose noise is 0.3–0.5 (points above ν = 0.03 not converged), a single patched code (CLASS v3.4.3 + `class-g-scale.patch`), no chain, no
  posterior. The profile is a summary of a flat likelihood.
- **Statistics**: Δχ² = 1 intervals are profile crossings; "σ" for Δχ² = 3–5 and one parameter is the Gaussian reading.

## 9. Next

Done since the first version: DES-Dovekie, a second Boltzmann code, the full Planck PR4 CamSpec test (§5.1). Next, in order: (1) the Euclid pre-registration,
`prereg-euclid-dr1-v0-20261117.md`, stamped before any Euclid cosmology product; (2) the full-CMB ν profile with a BBN prior (Y_He and D/H as functions of G_eff),
Planck PR4 + ACT DR6 lensing and a chain, to turn the flat profile into an interval and to see whether the H₀ direction survives BBN; (3) a supernova-free
low-z (BAO-only) w₀wₐ significance, the test that would move the Euclid credence (pre-registration §6).

## 10. References

0. DES Collaboration (2025), DES-Dovekie, arXiv:2511.07517 (read through Cobaya's loader only). CLASS v3.4.3 (Blas, Lesgourgues, Tram), CAMB 2.0.5, Cobaya 3.6.2, `CobayaSampler/planck_native_data` v1 (CamSpec NPIPE, sroll2, low-ℓ TT) and `planck_supp_data_and_covmats` v2.1 (PR3 lensing).
1. DESI Collaboration (2025). DESI DR2 Results II. arXiv:2503.14738v3; Phys. Rev. D 112, 083515. Table IV, Table 6, Sec. IV.2, Eqs. 35–36.
2. DESI Collaboration (2025). DESI DR2 Results II: Supplementary data. Zenodo doi:10.5281/zenodo.16644577 (CC BY 4.0).
3. CobayaSampler/bao_data @ bb0c1c9009dc76d1391300e169e8df38fd1096db; CobayaSampler/sn_data @ 61d96434cafc2770928322c38e5a750e686368ae;
   CobayaSampler/cobaya (SN likelihood classes, read 2026-11-17).
4. Brout et al. (2022), Pantheon+, arXiv:2202.04077. DES Collaboration (2024), DES-SN5YR, arXiv:2401.02929. Rubin et al. (2023), Union3,
   arXiv:2311.12098.
5. Hu & Sugiyama (1996), ApJ 471, 542 (z\* fit); Eisenstein & Hu (1998), ApJ 496, 605 (the z_d fit it replaces here).
6. de Cruz Pérez, Gómez-Valent, Solà Peracaula, arXiv:2512.20616v3; Kardaddech et al., arXiv:2608.23633v1; arXiv:2502.12915v2;
   arXiv:1602.00809v2; arXiv:1702.00742v2; Zahn & Zaldarriaga, astro-ph/0212360.
7. In-house: PRs #2385, #2388, #2389 (open, stacked); `whitepaper/dr2-update-20261117.md` (PR #2518).

---

*Prose and figures: see [`LICENSE`](../LICENSE) (proprietary, prospective notice). DESI chains and best-fit files are CC BY 4.0 and
are cited, not redistributed; only derived summaries and file hashes are committed.*
