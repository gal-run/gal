# Imagined Cosmos — Reproduction Note

**A dependency-free reference implementation of a Running Vacuum Model background
and its illustrative confrontation with DESI DR1 summary statistics**

> **Status: reproduction note, not original research.** This document re-derives
> and re-implements established, peer-reviewed results. It claims no new theory,
> no new measurement, and no priority. Every physical statement below traces to
> the cited literature. The purpose is pedagogical and engineering: to show that
> the published Running Vacuum Model (RVM) phenomenology can be reproduced
> end-to-end in a few hundred lines of dependency-free code, and to make the
> calculation auditable and runnable by anyone.

---

## Terms used in this paper

A **reproduction** re-derives or implements a published model and compares specified outcomes with the source or stated numerical checks. The **running-vacuum coefficient** ν sets the strength of the leading dependence of vacuum density on the squared Hubble rate in the model used here. **Summary statistics** are quantities derived from observations, such as reported parameter estimates and uncertainties. A fit to them warrants a claim about that approximation. Shared terminology (not in this repository; see README)

## 1. Scope and disclaimer

The cosmological model implemented in this repository — a cosmological "constant"
whose value runs with the Hubble rate `H` — is the **Running Vacuum Model**, a
research program developed over more than a decade by Solà Peracaula, Basilakos,
Polarski, de Cruz Pérez, and collaborators. We reproduce three things:

1. the RVM modified-Friedmann equation and its linearised mapping onto the
   Chevallier–Polarski–Linder (CPL) equation-of-state parameters `(w0, wa)`;
2. a transparent χ² fit of the single running coefficient `ν` to the published
   DESI DR1 + CMB + SN compressed `(w0, wa)` posterior; and
3. the result that — with the **corrected leading-order** CPL slope
   (`wa = +3να + O(ν²)`, see §3.3) —
   the H²-line model is **disfavoured** by the DESI DR1 `(w0, wa)` posterior: the
   best fit remains close to ΛCDM (`ν* ≈ 0.045`) with `χ²_min ≈ 15.23` in the
   illustrative compressed Gaussian used here. Only the *sign* (`ν > 0`) is the literature-supported
   feature — the data prefer `wa < 0` while the model gives `wa > 0`. (An earlier
   version reported a spurious `ν ≈ 0.5` "fit within ~2σ", an artifact of a sign
   error now corrected. See §3.3, §6 and §8.)

Within the repository and UI the implementation is packaged under the label
"CVC." **CVC is not a distinct or competing theory.** It is shorthand for this
project's self-contained encoding of the published RVM equations of state; the
name carries no physical claim beyond what the citations support.

What we **do not** do: solve the cosmological-constant problem, run a Boltzmann
code, use raw likelihoods, perform a full MCMC, or marginalise over the complete
parameter set. The fit uses compressed summary statistics only.

Since the first version of this note, the compressed-likelihood layer has been
extended beyond the `(w0, wa)` Gaussian to the standard background blocks:
DESI DR2 BAO (13 Gaussian points with full covariance), Planck 2018 distance
priors, compressed `fσ8` growth measurements, and Union3 binned supernova
distances, for both the conserved-matter and matter-exchange variants (§6.1–6.3).
These remain compressed, background-level likelihoods — the level at which most
published dark-energy comparisons operate — not Boltzmann-code likelihoods.

## 2. The cosmological-constant problem (background, cited)

Quantum field theory estimates of the vacuum energy density exceed the observed
dark-energy density by ~120 orders of magnitude — "the worst prediction in
physics" (Weinberg 1989; Carroll 2001). The observed late-time acceleration
(Riess et al. 1998; Perlmutter et al. 1999) is well described by a constant `Λ`
in the six-parameter ΛCDM model (Spergel et al. 2003; Planck 2018), but ΛCDM
leaves both the magnitude and the dynamical status of `Λ` unexplained. Two
empirical pressures motivate exploring a *dynamical* dark energy:

- the **Hubble tension**: CMB-inferred `H0 = 67.4 ± 0.5` (Planck 2018) vs the
  local distance-ladder `H0 = 73.04 ± 1.04` (SH0ES, Riess et al. 2022), a ~5σ
  discrepancy; and
- the **DESI DR1 result** (DESI Collaboration 2024): DESI+CMB reported 2.5σ,
  3.5σ, and 3.9σ preferences over ΛCDM with PantheonPlus, Union3, and DES-SN5YR,
  respectively. The `w0≈−0.73, wa≈−1.05` values used here are the DES-SN5YR
  central values; those published significances do not come from our Gaussian.

## 3. The Running Vacuum Model (re-derivation)

### 3.1 Vacuum density running

The RVM posits a renormalisation-group-style running of the vacuum density with
the cosmic expansion scale:

```
ρ_Λ(H) = ρ_Λ0 + (3 ν / 8π) M_P² (H² − H0²)   [ + (ν2 / ...) M_P²(H⁴ − H0⁴)/H0² ]
```

where `ν` is a small dimensionless coefficient (`ν = 0` ⇒ ΛCDM) and `ν2`
governs an optional higher-order `H⁴` term used in early-universe RVM work.
This is the form studied in Basilakos, Polarski & Solà (2012) and in the
Solà Peracaula & de Cruz Pérez (2022, 2024) phenomenology papers.

### 3.2 Modified Friedmann equation (H²-only case)

This project reproduces the **H²-running-vacuum effective background** with
**conserved matter** (`ρ_m ∝ (1+z)³`): substituting `ρ_Λ/ρ_c0 = Ω_Λ0 + ν(E²−1)`
into the Friedmann constraint `E² = Ω_m0(1+z)³ + ρ_Λ/ρ_c0` gives, for the
`H²`-only model, the closed form

```
E²(z) = H²(z)/H0² = [ Ω_m0 (1+z)³ + Ω_Λ0 − ν ] / (1 − ν).
```

`ν = 0` recovers flat-ΛCDM. We keep the matter exponent at **3** (conserved
matter) and treat the running term as an effective dark-energy component with the
equation of state of §3.3. The microphysical mechanism that reconciles a running
vacuum with conserved matter — e.g. a running gravitational coupling, or a
matter–vacuum interaction — is a modelling choice we do not commit to here, and
the exact correspondence to a specific *named* RVM variant in the literature is
left to the cited references (this nomenclature is flagged for expert review).
This conserved-matter form is distinct from the **matter-exchange** variant, in
which matter dilutes anomalously as `(1+z)^{3(1−ν)}` (Basilakos–Polarski–Solà
2012, arXiv:1204.4806; Basilakos 2015, arXiv:1501.03749). The
relation is implemented in `src/lib/physics/theory.ts`; `eval/eval.mjs` verifies
the closed form solves its own Friedmann constraint and checks the CPL sign.

### 3.3 Linearised CPL mapping

Expanding the effective dark-energy equation of state near `z = 0` gives, to
first order in `ν`, the compact mapping used throughout:

```
w0 = −1 + ν α + O(ν²),    wa = +3 ν α + O(ν²),
α ≡ Ω_m0 / Ω_Λ0 ≈ 0.4599 (Planck 2018).
```

For `ν > 0` (quintessence, `w0 > −1`) the slope `wa` is **positive**: the
effective DE density `ρ_DE = E² − Ω_m0(1+z)³` carries a `+ν Ω_m0(1+z)³` term, so
`w_eff` rises toward the past. Eliminating `ν` gives the consistency relation
`wa = +3(1 + w0) + O(ν²)`. This project displays that first-order relation only
for `|ν| ≤ 0.1`, a teaching guardrail rather than an observational bound. (An
earlier version of this note and the code carried
`wa = −3να`; that sign error — corrected here, with an independent sign check
added to `eval/eval.mjs` — spuriously placed the model in DESI's preferred
`wa < 0` quadrant. See §6.) The `H⁴` extension shifts the model off this line; see §6.

## 4. Data (public summary statistics)

| Quantity | Value | Source |
|---|---|---|
| `Ω_m, Ω_Λ, H0` | 0.315, 0.685, 67.4 | Planck 2018 (arXiv:1807.06209) |
| `H0` (local) | 73.04 ± 1.04 | SH0ES, Riess+ 2022 (arXiv:2112.04510) |
| `w0` | −0.727 ± 0.067 | DESI 2024 VI (arXiv:2404.03002) |
| `wa` | −1.05 +0.31/−0.27 (symmetrised here to ±0.29) | DESI 2024 VI |
| `ρ(w0, wa)` | ≈ −0.90 (rounded reconstruction from the published contour/pivot) | Illustrative approximation |

These are encoded immutably in `src/lib/physics/data.ts`. The resulting 2D
Gaussian is a transparent teaching approximation, not the DESI likelihood or a
publication-grade parameter constraint.

The extended likelihood blocks (§6.1–6.3) use the data below. Transcription
sites (file → exported constants; sha256 digests of the committed
fixture copies are recorded in the `bao.ts` and `sne.ts` headers —
`cmb.ts` and `fsigma8.ts` carry
no data-file digest today, their inputs being literature constants):
BAO in `src/lib/physics/bao.ts`
(`DESI_DR2_BAO_POINTS`, `DESI_DR2_BAO_COVARIANCE`; mean/cov file digests
`9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585` /
`252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509`), CMB
priors in `src/lib/physics/cmb.ts`
(`PLANCK_2018_DISTANCE_PRIOR`), growth in `src/lib/physics/fsigma8.ts`
(`FSIGMA8_POINTS`), supernovae in `src/lib/physics/sne.ts` (`UNION3_POINTS`,
`UNION3_COVARIANCE`; lcparam/covmat file digests
`a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7` /
`64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146`,
exported as `UNION3_UPSTREAM` there and entry-by-entry re-verified by
`scripts/verify-union3-data.cjs`):

| Block | Data | Source |
|---|---|---|
| BAO | DESI DR2 all-tracer Gaussian, 13 points + covariance | DESI Collab. 2025 (arXiv:2503.14738), via CobayaSampler/bao_data |
| CMB geometry | Distance priors `R = 1.7502 ± 0.0046`, `l_A = 301.471 ± 0.090`, `ω_b = 0.02236 ± 0.00015` | Chen, Huang & Wang 2019 (arXiv:1808.05724), Table 1 (Planck TT,TE,EE+lowE) |
| Growth | `fσ8` at 6 redshifts | Alam et al. 2021 (arXiv:2007.08991), Table 2 |
| Supernovae | Union3 binned: 22 distance moduli + covariance | Rubin et al. 2023 (arXiv:2311.12098), via CobayaSampler/sn_data |

Sound horizons use the Aubourg et al. (2015) [21] `r_d` fitting formula (see
also Cuesta et al. 2016 [24]) and the Eisenstein & Hu (1998) [23] `r_s(z_*)`
fit with Hu & Sugiyama (1996) [22] `z_*`,
which reproduce Planck `r_s = 144.43`, `r_d = 147.09` Mpc as 144.42 / 147.05 Mpc
in this code. These sub-percent fitting-formula systematics are part of the
error budget of every number in §6.1–6.3 and are one reason the results are
stated as indicative, not publication-grade.

## 5. Likelihood and fit (re-implementation)

We use the correlated 2D Gaussian χ² in the `(w0, wa)` plane:

```
χ²(ν) = 1/(1−ρ²) · [ p_w0² − 2 ρ p_w0 p_wa + p_wa² ],
        p_w0 = (w0(ν) − w0_obs)/σ_w0,   p_wa = (wa(ν) − wa_obs)/σ_wa.
```

Because `w0(ν)` and `wa(ν)` are linear in `ν`, `χ²(ν)` is quadratic and the
minimum is available in closed form (`analyticBestNu` in `optimizer.ts`); the UI
solver also reaches it by damped Newton steps for illustration. The conditional
`Δχ²=1` width on `ν` follows from the curvature at the minimum under this
reconstructed Gaussian and first-order map.

## 6. Results (reproduction)

Running the harness (`npm run eval`) on the compressed DESI DR1 posterior yields:

- **The H²-line model is *disfavoured* by DESI.** With the correct slope
  leading-order `wa = +3να + O(ν²)`, positive `ν` near ΛCDM forces `wa > 0`, but DESI
  DR1 prefers `wa = −1.05 < 0`. The correlated χ² drives the best fit toward
  `ν* ≈ 0.045` (close to ΛCDM), at `w0 ≈ −0.979, wa ≈ +0.062`, with
  **χ²_min ≈ 15.23** and √χ² ≈ 3.90 as a Mahalanobis radius. This radius is not
  a standalone Gaussian Nσ significance.
- **The canonical H²-line RVM does not sit near DESI's `(w0, wa)`.** This is
  consistent with recent running-vacuum work in the DESI era, which examines
  threshold and off-line RVM variants (beyond the simple H²-line) against
  DESI-DR2-era data (de Cruz Pérez, Gómez-Valent & Solà Peracaula 2025,
  arXiv:2512.20616).
- **ΛCDM limit** at `ν = 0` is reproduced exactly.

> **Correction note.** An earlier version reported `ν* ≈ 0.50`, `χ²_min ≈ 3.4`,
> "within ~2σ of DESI." That apparent agreement was an artifact of a **sign error**
> in the CPL slope (`wa = −3να` instead of `+3να`), which flipped the model into
> DESI's preferred `wa < 0` quadrant. `eval/eval.mjs` now derives the slope's sign
> independently from `E(z)` and asserts `wa > 0`, so the regression cannot recur.

The `H⁴` extension ("CVC-2.0") is an optional phenomenological second coefficient
`ν2` that moves the UI control *off* the first-order
`wa = +3(1+w0)+O(ν²)` relation. It is presented
only as a *what-if* knob. The early-universe literature motivation for `H⁴` does
not by itself establish this late-time CPL mapping, and this repository does not
claim it as a fitted or literature-calibrated result.

### 6.1 An exact degeneracy: background distances cannot test the conserved variant

The conserved-matter background of §3.2 obeys an exact identity. Impose
flatness in the model's own present-day fractions, `Ω_Λ0 = 1 − Ω_m0` (so
`Ω_m(0) = Ω_m0` and `ρ_Λ(0)/ρ_crit0 = Ω_Λ0` sum to 1). Then the numerator
of §3.2 is `Ω_m(1+z)³ + (1−ν) − Ω_m`, and dividing by `1−ν` gives

```
E²(z; ν, Ω_m) = Ω_m'(1+z)³ + (1 − Ω_m'),    Ω_m' ≡ Ω_m/(1−ν),
```

i.e. it is *identical* to ΛCDM with a rescaled matter density. Only `E(z)`
coincides: the twin's present-day split `(Ω_m', 1−Ω_m')` is a fictitious
ΛCDM bookkeeping, not the model's own `(Ω_m0, 1−Ω_m0)`. Every purely
geometric background observable — BAO distances, supernova distance moduli,
angular-diameter distances — is therefore exactly degenerate in `ν` once `Ω_m`
(and the respective `H0·r_d` or absolute-magnitude normalisation) is free. The
regression suite (`tests/physics-regression.test.cjs`, cases
"background degeneracy: BAO chi2 invariant under the (nu,Om)->(0,Om/(1-nu)) twin map"
and
"SNe echo the exact background degeneracy for the conserved variant", introduced in the
stacked PRs #2385 and #2390) asserts this numerically, at these test
tolerances: the profiled DESI DR2 [17] BAO χ² and β are invariant under
the twin map `(ν, Ω_m) → (0, Ω_m/(1−ν))` to `< 10⁻⁹`, and the Union3 [20]
χ² and its profiled magnitude offset to `< 10⁻¹⁰` (observed fp64 spread
is ~10⁻¹³; the tolerances guard engine variation). For reference, ΛCDM
fits those blocks well by themselves (BAO: best `Ω_m = 0.297`, `χ² = 10.27`
for 11 dof; Union3: grid node `Ω_m = 0.355`, parabolically refined
`Ω_m* = 0.3559`, `χ² = 23.96` for 20 dof), and no choice of `ν` improves or
worsens either fit.

`ν` becomes testable only through probes sensitive to the *physical* matter
density or its fraction: the CMB (the sound horizon `r_d` and the shift/acoustic
parameters depend on `ω_m = Ω_m h²`, not on the rescaled fraction) and the growth
of structure. For growth the relevant convention, as implemented in
`src/lib/physics/growth.ts`, is `Ω_m(a) = Ω_m0 a⁻³/E²(a)` with the *physical*
(conserved) matter density in the numerator. Relative to the degenerate ΛCDM
twin — same `E(z)`, density `Ω_m' = Ω_m/(1−ν)` — this gives
`Ω_m(a; ν) = (1−ν) · Ω_m,twin(a)`: the rescaling `Ω_m → Ω_m/(1−ν)` *defines*
the twin, and the factor `1−ν` is the physical fraction measured against it.
Implementing those blocks [17–20] gives, at the background level of this note:

- **BAO + CMB distance priors** [18] (profiling `Ω_m, h, ω_b` at each `ν`,
  minima refined off-grid): the profile has a flat bottom in
  `ν ≈ −0.02…−0.01` (refined `χ² ≈ 10.4–12.1` across it;
  `χ²(ν = 0) = 14.97` sits within ~4.5 of the bottom). That offset
  is inside the fitting-formula and density-convention
  systematics of §4 and must not be read as a detection significance —
  we read the result as *no evidence* for `ν ≠ 0`. (Grid-node values
  before refinement read 15.22 / 33.39; most of that apparent depth
  was grid discretization, which is why only refined values are
  quoted.) Positive running is bounded robustly by comparison:
  `ν = +0.02` costs `Δχ² ≈ +28` relative to `ν = 0`, and `ν = +0.04`
  more than `+80`
  (regression case "joint BAO+CMB breaks the background degeneracy on nu",
  PR #2386).
- **Growth `fσ8`** [19]: with `σ8` free, the shape is nearly `ν`-degenerate
  (as the identity suggests). With `σ8` anchored to the Planck amplitude
  the answer depends entirely on *which* amplitude is held equal — and
  an earlier version of this work got it wrong, which we record here
  because the error is instructive. Anchoring `D(a_start) = a_start`
  (equal δ at the arbitrary start epoch) gave `D1` ratio 0.81649,
  implied `σ8 = 0.662` and `Δχ² ≈ +25.7` at `ν = +0.05` — apparently
  decisive. But that ratio carries the factor `a_start^{1−p}` (0.81 at
  `a_start = 10⁻³`, `p` the matter-era growing exponent): it compares
  models at equal δ(10⁻³), not at equal primordial amplitude. What a
  Planck anchor fixes is the coefficient `A` in `D ~ A a^p` (i.e.
  `A_s`). At equal `A` the same computation gives
  `D1(ν=+0.05, Ω_m=0.30) = 0.79383`, `D1_twin(0, 0.3158) = 0.78827`, a
  ratio of 1.00706 — independent of `a_start`, as it must be — and
  anchored `σ8 = 0.8105 × 1.00706 = 0.816`, costing only
  `Δχ² ≈ +0.8` at `ν = +0.05` (and +0.2 at `ν = −0.05`). The ~18%
  "suppression" was the convention, not physics: the reduced source
  `(1−ν)Ω_m(a)` and the reduced exponent `p < 1` nearly cancel in
  `D1` at fixed `A`. Growth therefore does **not** materially break
  the amplitude degeneracy for the conserved variant; what remains
  is the small `f(a)` shape difference, far inside systematics. The
  binding constraints on the conserved variant are the BAO+CMB
  geometry above. (Regression cases "growth under the twin map at equal primordial amplitude: D1 ratio is aStart-invariant"
  and
  "CMB-anchored growth at equal amplitude: no amplitude teeth remain"; growth uses exact
  growing-mode initial conditions with the equal-amplitude
  normalisation, PR #2388.)

### 6.2 The matter-exchange variant is background-testable — and looks like ΛCDM

In the exchange variant (matter diluting as `(1+z)^{3(1−ν)}`, §3.2) the
expansion *shape* itself changes, so the degeneracy of §6.1 is absent: DESI DR2
BAO alone yields a proper profile with `χ²_min = 9.71` versus ΛCDM's
`10.27`; the minimum is flat at grid resolution (tie window
`ν ∈ [+0.015, +0.025]` within Δχ² = 0.05), so no unique best-fit `ν` is
quoted. A `Δχ² ≈ 0.6` improvement for one extra parameter is **not
evidence** for running; it is the size of fluctuation ΛCDM produces routinely.
Union3 is similarly shallow. On the same profiling grid (`Ω_m` profiled,
§6.1), the symmetric slice set is `χ² = 25.67 / 24.73 / 23.96 / 23.36 /
22.93` at `ν = −0.10 / −0.05 / 0 / +0.05 / +0.10` — i.e. relative to
`ν = 0`, `Δχ² = +1.7` at `ν = −0.10` and `−1.0` at `ν = +0.10`. Extending
the same slices beyond the table edge, the Union3 minimum sits near
`ν ≈ +0.20` (`χ² = 22.58`, vs 22.67 at +0.15, 22.65 at +0.25 and
22.88 at +0.30; all nine slices pinned in the regression suite) — a total
gain of only ~1.4 χ² units over ΛCDM for one extra parameter (`ν`; `Ω_m`
and the magnitude offset are profiled in both fits). SNe alone
thus mildly favour positive exchange running at the ~1 χ²-unit level: at
supernova redshifts `Ω_m` absorbs most of the shape change. Growth is
suppressed more strongly than in the conserved variant at the same `ν`.

### 6.3 Recombination consistency crushes the exchange window

Anomalous dilution reaches back to recombination: at `z_* ≈ 1090` the physical
matter density differs from the standard extrapolation by `(1+z_*)^{−3ν}` — a
factor `0.81` already at `ν = +0.01`. Any CMB statement about this variant must
therefore recompute the early sector rather than recycle standard fitting
formulas. We do this at background level: decoupling/drag redshifts from the
HS96 [22] / EH98 [23] fits evaluated at the *locally matched* densities
`ω_eff = ω(1+z_ref)^{−3ν}/(1−ν)` (fixed-point in `z_ref`, where `z_ref` is
the fit's own redshift — `z_* ≈ 1092`, `z_d ≈ 1060` at Planck parameters —
iterated to `|Δz| < 10⁻¹⁰`, capped at 100 iterations with a throw on
non-convergence), and sound horizons
from the exact integral along the true exchange expansion history
(`r_s* = 154.6` Mpc at `ν = +0.01` evaluated at Planck parameters, vs
Planck's `144.4`), ratio-anchored so
`ν = 0` agrees with §6.1's pipeline to ≤10⁻¹² relative (the asserted test
tolerance; the two integral paths differ below that). The `1/(1−ν)` in `ω_eff` is not
imported from the conserved variant: the exchange Friedmann solution itself,
`E² = [Ω_r(1+z)⁴ + Ω_m(1+z)^{3(1−ν)} + Ω_L − ν]/(1−ν)`, carries the overall
`1/(1−ν)`. Matching a standard model's `H²(z_ref)` term by term at the epoch
of interest therefore requires both `Ω_r → Ω_r/(1−ν)` and
`Ω_m → Ω_m(1+z_ref)^{−3ν}/(1−ν)`. Today's physical densities are *not*
rescaled — `E(0) = 1` identically — `ω_eff` parameterises the standard model
that coincides with the exchange model at `z_ref`, nothing more. (The
residual approximation, that the fits' internal radiation content is rescaled
along with everything else, is stated in the code header of
`src/lib/physics/early.ts`.)

A two-stage (coarse + multi-start refined) joint BAO+CMB profile finds
its minimum at `ν ≈ +0.0015` (χ² = 11.61), with `Δχ²` relative to that
minimum of `+22` at `ν = +0.005`, `+146` at `+0.01`, `+75` at `−0.005`
and `+199` at `−0.01` — the asymmetry reflecting the multiplicative
`exp(−21ν)` density factor. Stated plainly: `Δχ²(ν = 0) = 5.11`, and the
`Δχ² ≤ 4` set is the closed interval `[1.53×10⁻⁴, 2.33×10⁻³]` (both endpoints positive),
which excludes zero. That offset is NOT read as a detection: it is of
the same order as the systematics sized below (fitting-formula method
systematic, grid systematics, and the distance-prior compression
itself), so the profile is systematics-dominated rather than
consistent-with-zero at face value, and only the interval — with
its systematics — is quoted.
(Values from PR #2389's final profile: coarse grid `h ∈ [0.55, 0.85]`,
`ω_b ∈ [0.0200, 0.0250]`, refinement seeded from the top-3 distinct
coarse basins — single-start refinement had left coarse-basin
artifacts of 10–15 χ² units in individual rows. The refined bests at
`|ν| = 0.01` sit strictly inside the coarse ranges, so the edge values
are not grid-truncation artifacts. Across the grids tried the minimum
moved χ² = 12.82 → 11.09 → 11.61 and the Δχ² ≤ 4 edge
3.08 → 2.24 → 2.34×10⁻³ — that spread is the grid systematic.
These two sequences are UNVERIFIED DEVELOPMENT HISTORY: recorded
values from superseded grids, not recomputed by any guard test,
and not load-bearing — the quoted interval below derives from the
current grid plus the recorded edge spread, both of which the
guards do pin.) The
profile's residual non-monotonicity near the minimum is ~0.6 χ² units
(`ν = +0.0025` vs `+0.0030` in the transcript), so a parabolic fit
gives only indicative numbers (*formal* `σ_ν ≈ 6.1×10⁻⁴`, vertex
`ν ≈ +1.22×10⁻³` from the monotone-bracket fit; the `Δχ² ≤ 1` set
`[0.86, 1.78]×10⁻³` sits below the profile noise and is indicative
only); the vertex value is reported for
reproducibility only. Sizing the fitting-formula systematics *at*
`ν ≠ 0` (not just at the `ν = 0` anchor): the ratio-anchored `r_s*`
used here and the alternative EH98-fit-at-effective-densities
evaluation differ by 0.48% at `ν = +0.01` (154.56 vs 153.83 Mpc, both
at Planck parameters) and 0.78% at `ν = −0.01` (133.67 vs 134.72 Mpc,
likewise; percentages recomputed by the guard tests), corresponding
via `dln r_s*/dν ≈ 6.8` (finite difference of the anchored `r_s*`
between ν = 0 and ±0.01; approximate, quote to one figure) to
per-side method systematics `Δν_sys ≈ 0.7×10⁻³` (at +0.01) and `≈ 1.2×10⁻³` (at −0.01)
— comparable to the formal width — before the dominant, unquantified
systematics of compressing Planck into distance priors under a
modified early expansion history. The defensible statement at this
level is the two-sided interval itself, quoted with its
across-grid systematic and NOT as a one-sided bound:
**Δχ² ≤ 4: ν ∈ [1.5×10⁻⁴, 2.4×10⁻³]** on this grid (outer edge
2.334×10⁻³). The recorded pre-current grids (original coarse,
first refinement, widened h/ω_b ranges — specs not in this tree,
edges recorded in the profiler script as unrecomputed history)
gave outer edges 3.08, 2.24 and 2.19×10⁻³ respectively: a ~30%
across-grid systematic, the dominant one, so the interval is
quoted at two significant figures only. It disfavours ν = 0 by
Δχ² = 5.11 — the same order as the systematics just sized, so no
displacement from zero is claimed. (The negative side is far
tighter — Δχ² = 7.91 already at ν = −0.0005.) This is for the exchange coefficient, consistent with the `ν ∼ 10⁻³` scale of
full-Boltzmann running-vacuum fits reviewed in [12]. The profile is
regenerable end-to-end (`scripts/exchange-joint-profile.cjs`,
introduced in PR #2389; runtime record 2026-11-12 Israel Standard Time (UTC+02:00) on
a GAL Runtime workstation under Node v24.21.0: 128.2 s standalone for
`node scripts/exchange-joint-profile.cjs` (09:17, load average 1.87),
130.6 s for the corresponding test inside `npm test`, and 352.9 s
for the full 140-test suite):

```
$ node scripts/exchange-joint-profile.cjs
nu         chi2      dChi2     Om      h       wb
-0.0100    210.883466    199.271375  0.286   0.800   0.02345
-0.0050     87.042055     75.429963  0.300   0.729   0.02285
-0.0040     63.341806     51.729714  0.294   0.725   0.02300
-0.0030     51.391524     39.779432  0.302   0.708   0.02260
-0.0025     43.700327     32.088236  0.302   0.704   0.02255
-0.0020     34.784763     23.172671  0.302   0.700   0.02260
-0.0015     29.121809     17.509717  0.302   0.696   0.02255
-0.0010     24.141647     12.529555  0.296   0.696   0.02255
-0.0005     19.519728      7.907636  0.298   0.692   0.02270
 0.0000     16.722390      5.110298  0.304   0.683   0.02245
 0.0005     13.085815      1.473723  0.304   0.679   0.02245
 0.0010     12.426228      0.814136  0.304   0.675   0.02230
 0.0015     11.612092      0.000000  0.300   0.675   0.02245
 0.0020     13.429238      1.817146  0.306   0.667   0.02240
 0.0025     16.695076      5.082984  0.314   0.658   0.02215
 0.0030     16.091814      4.479722  0.310   0.658   0.02230
 0.0040     22.985906     11.373814  0.306   0.654   0.02215
 0.0050     33.840424     22.228332  0.310   0.646   0.02215
 0.0100    157.556172    145.944080  0.334   0.604   0.02130

parabolic fit (7 pts, formal fit statistic — not a likelihood width): vertex nu = 1.22e-3, sigma_nu = 6.06e-4
dChi2<=1 regions: nu in [8.59e-4, 1.78e-3] (below profile noise; indicative only)
dChi2<=4 regions: nu in [1.53e-4, 2.33e-3]
=> the dChi2<=4 set is the two-sided interval [1.527e-4, 2.334e-3] on THIS grid and excludes nu=0 (dChi2=5.11); outer |nu| edge 2.334e-3 is that interval's endpoint — not a detection, because the offset is of the order of the ~1e-3 baseline systematic (cmb.ts). Across-grid stability of dChi2(0) is UNRECORDED (see below), so quote the interval and its grid limitation, not the exclusion as evidence.
   margin over threshold (this grid): dChi2(0)-4 = 1.11 vs profile quantization ~0.6 chi2 units. Recorded historical edges (not recomputed): 3.08e-3, 2.24e-3, 2.19e-3. Quote THIS grid's interval [1.527e-4, 2.334e-3]; it is grid-limited.
JSON {"minChi2":11.612091678424903,"argminNu":0.0015,"dChi2AtZero":5.110297895618849,"vertexNu":0.0012165063784529539,"sigmaNu":0.0006055160133210462,"region4":[0.00015265710214849038,0.002334195057968917],"regions4":[[0.00015265710214849038,0.002334195057968917]],"boundEdge":0.002334195057968917,"recordedHistoricalEdges":[0.00308,0.00224,0.00219]}
```

The excerpt is complete: all 19 evaluated rows, each at its exact `ν`
(printed to 4 decimals; χ² to 6). The parabolic fit uses the 7 rows
of the script's pre-declared fixed bracket (rows with `dChi2 < 6`
from the minimum outward on the rising side): `ν = 0, +0.0005, +0.0010,
+0.0015, +0.0020, +0.0025, +0.0030`. The bracket is not monotone:
`+0.0025` (dChi2 5.08) sits above `+0.0030` (4.48) — grid noise,
stated rather than smoothed over. The script reports every maximal
`Δχ² ≤ level` region rather than assuming a single interval, and
derives the quoted interval from the `Δχ² ≤ 4` regions. A least-squares
parabola through grid-quantized points is only indicative — its
vertex carries a ~±2.5×10⁻⁴ resolution floor and a ~10⁻³ inter-grid
systematic — which is exactly why no significance is attached to it.

The caveat of §4/§8 applies with extra force: the distance priors
were compressed under standard recombination, so this is a geometric
projection, and a Boltzmann-code treatment (as in the Solà-group analyses)
remains the publication standard. The qualitative conclusion — percent-level
exchange running is excluded by early-universe geometry, whatever late-time
distances allow — is far larger than those systematics.

### 6.4 Numerics: the error was quadrature, not floating-point width

This codebase's arithmetic was already IEEE binary64 throughout. Measuring the
actual error budget showed the dominant term was algorithmic: a fixed 200-step
midpoint rule for the comoving-distance integral carried ~7×10⁻⁶ relative
truncation error at `z = 5` (measured in PR #2384's numerics audit
against the adaptive-Simpson replacement; the regression suite's
quadrature cases pin the replacement's accuracy end-to-end) — orders
of magnitude above fp64 roundoff, and
negligible against current percent-level BAO errors (~10⁻² relative), but
unacceptable in a reference implementation. In the stacked PR #2384
(commit `7630339d7`, "fp64 numerics layer + linear growth kernel") all
background integrals moved to adaptive Simpson quadrature at 10⁻¹² tolerance
with compensated (Neumaier) summation (`src/lib/physics/numerics.ts`:
`adaptiveSimpson`, `neumaierSum`, `choleskyDecompose/Solve`), the comoving
distance in `src/lib/physics/theory.ts` switched from the fixed midpoint rule
to the same quadrature, and growth gained an RK4 integrator
(`src/lib/physics/growth.ts`: `solveGrowth`) validated against the
Einstein–de Sitter oracle `D(a) = a` in the regression suite. Scope of
the numerics guards, stated: quadrature accuracy (adaptive Simpson
vs analytic integrals, roundoff-floor accumulation bound, evaluation
budget) and integrator step convergence are regression-pinned;
compensated summation (`neumaierSum`) is unit-tested as a kernel but
is not yet wired into a production sum, and no claimed result in
this note depends on it. This note
records those landed changes; it does not change physics or application
code. Double-precision GPU hardware (the
original motivation for examining fp64) earns its keep at Boltzmann/MCMC scale
— millions of likelihood evaluations — not for one-dimensional background
integrals; the kernels here are the reference implementations such a port
would be validated against. Correspondingly, the constraints above are limited
by data and by fitting-formula systematics, not by arithmetic: sharper tests of
running vacuum will come from better data (DESI full-shape, next-generation
CMB) analysed with a Boltzmann code, in that order — not from wider floats.

## 7. Numerical cross-checks (the eval harness)

`eval/eval.mjs` re-implements the relations above independently of the app code
(`src/lib/physics`) and asserts:

1. the closed-form `E²(z)` solves its own running-vacuum Friedmann constraint
   `E² = Ω_m0(1+z)³ + Ω_Λ0 + ν(E²−1)` to machine precision;
2. **CPL sign self-consistency** — `wa` obtained by numerically differentiating
   the effective EoS `w_eff(z)` derived from `E(z)` is **positive** for `ν > 0`
   and agrees at leading order with `wa = +3να + O(ν²)` (so a regression to `−3να` fails);
3. **DESI confrontation** — the illustrative χ² minimum is `χ²_min ≈ 15.23` at
   `ν* ≈ 0.045`, i.e. the H²-line is disfavoured in the stated approximation;
4. the `ν = 0` ΛCDM limit is exact.

These run in CI on every PR.

## 8. Limitations

- Compressed summary statistics, not full likelihoods; no marginalisation over
  `Ω_m`, `H0`, nuisance parameters.
- The `(w0, wa)` linearisation is first-order in `ν`; large-`ν` behaviour uses
  the exact `E(z)` but the CPL mapping is approximate.
- No Boltzmann/CMB computation; the code makes no quantitative H₀-shift prediction.
- The extended blocks (§6.1–6.3) use CMB *distance priors*, which compress the
  CMB under standard early-universe physics. For the exchange variant — which
  modifies pre-recombination expansion itself — they are a geometric
  projection, and the recombination treatment relies on fitting formulas
  (HS96/EH98/Cuesta) with sub-percent systematics, not RECFAST/HyRec.
- Supernova coverage is Union3 (binned) only. Pantheon+ and DES Y5 require
  their 33 MB / 53 MB covariances, which the in-source data pattern cannot
  host; they are deferred pending a data-loading decision rather than
  approximated with diagonal errors.
- The CVC-2.0/`ν2` path is a CPL-only teaching control; H⁴ background evolution
  is intentionally unimplemented pending a separate derivation.
- Best-fit `ν` is illustrative of the method, not a publication-grade constraint.

## 9. References

1. Einstein, A. (1917). *Kosmologische Betrachtungen zur allgemeinen
   Relativitätstheorie.* Sitzungsber. Preuss. Akad. Wiss.
2. Friedmann, A. (1922). *Über die Krümmung des Raumes.* Z. Phys.
3. Hubble, E. (1929). PNAS 15, 168. doi:10.1073/pnas.15.3.168
4. Riess, A. G. et al. (1998). AJ 116, 1009. arXiv:astro-ph/9805201
5. Perlmutter, S. et al. (1999). ApJ 517, 565. arXiv:astro-ph/9812133
6. Weinberg, S. (1989). Rev. Mod. Phys. 61, 1.
7. Carroll, S. M. (2001). Living Rev. Rel. 4, 1. arXiv:astro-ph/0004075
8. Spergel, D. N. et al. (2003). ApJS 148, 175. arXiv:astro-ph/0302209
9. **Basilakos, S., Polarski, D., Solà, J. (2012).** *Generalizing the running
   vacuum energy model and comparing with the entropic-force models.*
   Phys. Rev. D 86, 043010. arXiv:1204.4806
10. Planck Collaboration (2020). A&A 641, A6. arXiv:1807.06209
11. Riess, A. G. et al. / SH0ES (2022). ApJL 934, L7. arXiv:2112.04510
12. **Solà Peracaula, J., Gómez-Valent, A., de Cruz Pérez, J., Moreno-Pulido, C.
    (2023).** *Running Vacuum in the Universe: Phenomenological Status in Light of
    the Latest Observations, and Its Impact on the σ₈ and H₀ Tensions.* Universe
    9(6), 262. arXiv:2304.11157. doi:10.3390/universe9060262
13. **Solà Peracaula, J. (2024).** *Composite running vacuum in the Universe:
    implications on the cosmological tensions.* arXiv:2410.20382
14. DESI Collaboration (2024). *DESI 2024 VI: Cosmological Constraints from BAO.*
    arXiv:2404.03002
15. Cohen, A. G., Kaplan, D. B., Nelson, A. E. (1999). PRL 82, 4971.
    arXiv:hep-th/9803132
16. Gibbons, G. W., Hawking, S. W. (1977). Phys. Rev. D 15, 2738.
17. DESI Collaboration (2025). *DESI DR2 results.* arXiv:2503.14738
18. Chen, Y., Huang, Q.-G., Wang, F. (2019). *Distance priors from Planck final
    release.* JCAP 02, 028. arXiv:1808.05724
19. Alam, S. et al. (2021). *Completed SDSS-IV extended Baryon Oscillation
    Spectroscopic Survey: Cosmological implications.* Phys. Rev. D 103,
    083533. arXiv:2007.08991
20. Rubin, D. et al. (2023). *Union through UNITY: cosmology with 2,000 SNe.*
    arXiv:2311.12098
21. Aubourg, É. et al. (2015). *Cosmological implications of baryon acoustic
    oscillation measurements.* Phys. Rev. D 92, 123516. arXiv:1411.1074
22. Hu, W., Sugiyama, N. (1996). *Small-scale cosmological perturbations: an
    analytic approach.* ApJ 471, 542. arXiv:astro-ph/9510117
23. Eisenstein, D. J., Hu, W. (1998). *Baryonic features in the matter transfer
    function.* ApJ 496, 605. arXiv:astro-ph/9709112
24. Cuesta, A. J. et al. (2016). *The clustering of galaxies in the completed
    SDSS-III Baryon Oscillation Spectroscopic Survey.* MNRAS 457, 1770.
    arXiv:1602.01148

---

*Prose and figures: CC BY 4.0. Code: Apache-2.0. See repository LICENSE files.*
