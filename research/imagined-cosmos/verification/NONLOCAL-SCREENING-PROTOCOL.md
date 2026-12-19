# Protocol of the nonlocal-screening test (texts as posted)
Registration and one amendment, posted on pull request 5521, both before any run. The texts below are the posted ones.

---

Registration: private record monorepo#5521 comment 7567112733

## Registration: COSMOS-NONLOCAL-SCREENING-20261209 (before any script)

**Question.** Does Deser and Woodard's own screening of their 2019 nonlocal model (arXiv:1902.08075) operate in the solar system, and if it does not, what do the solar-system tests say?

Started by the agent under the founder's standing directions for this loop and his words of 2026-12-09, "continue the research". It follows the growth unit (#5518) and the lensing unit (#5521). Both concluded that the model needs a screening mechanism: unscreened, Ġ/G = 0.715 H₀, about 646 standard deviations from lunar laser ranging, and cosmic shear excludes it in linear theory. This unit tests the screening the authors proposed. It can only eliminate or fail to eliminate a model whose acceleration scale is an input. No outcome counts as a validated alternative, and dark energy is not solved by any outcome.

**The authors' claim.** Section 2.2 of 1902.08075 says that `Y = □⁻¹(∂X)²` is positive in cosmology and negative in "strongly gravitationally bound systems". Choosing `f(Y) = 0` for `Y ≤ 0` then leaves the solar system unchanged. Section 2.3 answers the objection of Belgacem, Finke, Frassino and Maggiore (arXiv:1812.11181), who showed for the 2007 model that the cosmological solution of `X` persists inside bound systems. The authors say "it is obvious that the same argument does not necessarily apply to either Y or U". They "think it likely" that feedback during structure formation prevents the leak, and they say the problem "clearly deserves further study". Ding and Deng (arXiv:1908.11223, section 5) find Ġ/G = 0.717 H₀ unscreened. They show that near the Earth–Moon system `X` and `Y` superpose as cosmological plus static parts, and they leave `U`, `V` and the size of the static parts "for the future".

**Prior work.** INSPIRE lists 66 records citing 1902.08075; I read the titles and abstracts of all of them. Read in full: the screening sections of 1902.08075, section 5 of 1908.11223, Tian and Zhu (arXiv:1903.11428), Liu and Du (arXiv:2511.07981), and section 4 and the conclusions of 1812.11181. Liu and Du use an isolated black-hole metric with free (ζ, b) and no cosmological values of the auxiliary fields. The black-hole papers among the citing records do the same. I found no computation, for the 2019 model, of the sign of `Y` in the solar system, of the leak of `U` and `V`, or of the PPN parameter γ.

**What is computed.** All background values come from the merged `nonlocal_growth.py`, branch A, unchanged. Today they are `X̄ = −16.07`, `Ȳ = +16.59`, `Ū = 0.563`, `V̄ = 0.357` and `F = 1 + U + f = 0.702`.

* **A. Sign of Y in the solar system.** `Y = Ȳ(t₀) + Y_s`. The static part comes from the identity `(∇X)² = ½∇²(X²) − X∇²X`, which gives `Y_s = ½X_s² + 2G∫X_s ρ d³x'/|x − x'|` with `X_s = 2Φ`. It is evaluated for the Sun (polytrope n = 3), the Earth, the Milky Way (NFW, M₂₀₀ = 1.0 × 10¹² M☉, concentration 10, R₀ = 8.2 kpc), M31 and the Virgo cluster. The locations are the Moon's orbit and the Sun's surface. A neutron star surface (1.4 M☉, 12 km) is added as a labelled extrapolation of the weak-field formula. Label: "the authors' switch does not engage" if `Ȳ − 100|Y_s| > 0` at every location, otherwise "engages".
* **B. Unscreened solar-system predictions.** The model's quasi-static potentials (growth unit, item S) are `Ψ/Ψ_GR = (F + 8V)/[F(F + 6V)]` and `Φ/Φ_GR = (F + 4V)/[F(F + 6V)]`. They give γ = Φ/Ψ = (F + 4V)/(F + 8V). The orbital Newton constant is G_Ψ ∝ (F + 8V)/[F(F + 6V)], and its rate is Ġ_Ψ/G_Ψ; −Ḟ/F, as used by Ding and Deng and the growth unit, is reported too. The static corrections δU = −4V̄Φ, δV = 2f′Φ and `Y_s` are included at the Moon's orbit. Measurements:
  * Cassini, γ − 1 = (2.1 ± 2.3) × 10⁻⁵ (Bertotti, Iess and Tortora 2003);
  * LLR, Ġ/G = (7.1 ± 7.6) × 10⁻¹⁴ yr⁻¹ (Hofmann and Müller 2018);
  * LLR, Ġ/G = (−5.0 ± 9.6) × 10⁻¹⁵ yr⁻¹ (Biskupek et al. 2021).

  H₀ is 67.27 km/s/Mpc, as in the growth unit. Label: "excluded by solar-system tests" if the smallest of n(Cassini), n(Hofmann, G_Ψ) and n(Hofmann, 1/F) is at least 5, otherwise "not excluded by solar-system tests".
* **B′. The switch forced on.** Same as B with `f = f′ = 0` locally and the cosmological `Ū`, `V̄`, so `F = 1 + Ū`. Label: "the switch alone would not screen" if the same smallest n is at least 5.
* **C. Feedback.** Write each auxiliary field at the observer as its retarded integral over the past light cone. In conformal time, with `χ = aJ`, the exact homogeneous kernel is `G₀(η, η′) = a(η)a(η′)∫_{η′}^{η} ds/a²`. Its light-cone part is `Δη` and its tail is `G₀ − Δη`. First, the Green's-function integral must reproduce today's `X̄`, `Ȳ`, `Ū`, `V̄` and their N-derivatives from the ODE background to 10⁻⁶ relative; otherwise the numerics have failed and no label is given. Then the sources are computed from the background:
  * `R`;
  * `−H²X′²`;
  * `R f′(Y)`;
  * `−2VR + 2H²V′X′`.

  The light-cone part within comoving `R_c` is exact. The tail within `R_c` is taken as uniform inside the cone; that is exact in matter domination, where the tail is `1/(4πηη′)`. These give ε(R_c), the fraction of today's value and of today's N-derivative of each field that the cosmological source within `R_c` accounts for, at `R_c` = 1, 3, 10 and 30 Mpc. A local change of the source by a factor A, light-cone weighted, changes a value or rate by at most A·ε. Label: "local feedback cannot remove the cosmological values" if 1/ε ≥ 1000 at 10 Mpc for every field, value and rate; otherwise "feedback not excluded by this bound".
* **Verdict.** If A does not engage, B is excluded and C holds: "the authors' screening does not engage in the solar system; excluded by Cassini and lunar laser ranging". If B′ also holds, "; the switch alone would not screen U and V" is appended. Any other combination is reported as its labels.

**Checks.**
* **S (SymPy).**
  * The identity behind `Y_s`.
  * Deser and Woodard's uniform-sphere `X` and `Y` (their eqs. 11 and 13) from it.
  * γ and d ln G_Ψ/dN from the growth unit's recorded potentials.
  * The first integral `U′ = −2X′V` against the source of `U`.
  * The matter-era kernel: `G₀ = Δη + Δη³/(3ηη′)` with `a = η²`, and a tail `1/(4πηη′)` solving the homogeneous equation with its light-cone value.
  * Controls that must fail: a sign-flipped identity, and a nonzero tail in radiation domination.
* **Lean.** The sign lemma (`0 < Ȳ`, `|δ| < Ȳ` ⇒ `0 < Ȳ + δ`), γ < 1 for `F, V > 0`, and the matter-era kernel identity. Fresh build, separate kernel replay, missing-theorem control.
* **Independent check.** mpmath at 30 digits, importing nothing from the main script or from SciPy. The background comes from the merged mpmath reconstruction; it uses its own quadrature for `Y_s`, the kernel and ε. Tolerance: 10⁻⁶ relative on γ, both Ġ/G, `Y_s` and ε, and 10⁻⁸ on today's `F`.

**Hand estimates (before any code).**

| Quantity | Estimate |
|---|---|
| `Y_s` at the Moon's orbit | ≈ −1 × 10⁻¹¹ (Milky Way ~ −10⁻¹¹, Sun ~ −2.5 × 10⁻¹³) |
| `Y` at the Moon's orbit | +16.59; the switch does not engage, margin ~10¹² |
| `Y_s` at a neutron star surface (extrapolation) | ~ −0.2, still far above −16.59 |
| γ, unscreened | 0.599, n(Cassini) ≈ 17,400 |
| Ġ_Ψ/G_Ψ, unscreened | 0.93 H₀: n ≈ 840 (Hofmann), ≈ 6,600 (Biskupek) |
| −Ḟ/F, unscreened | 0.715 H₀ (n ≈ 646 Hofmann, as in the growth unit) |
| γ, switch forced on | 0.677, n ≈ 14,000 |
| Ġ_Ψ/G_Ψ, switch forced on | −1.27 H₀, n ≈ 1,150 |
| ε(10 Mpc), values | ~1.5 × 10⁻⁶ for X and Y, ~6 × 10⁻⁵ for U and V |
| ε(10 Mpc), rates | of the same order |
| 1/ε at 10 Mpc | ≳ 10⁴ |

Expected verdict: the authors' screening does not engage in the solar system; excluded by Cassini and lunar laser ranging; the switch alone would not screen U and V.

**Assumptions stated now.**
* Weak fields, |Φ| ≤ 10⁻⁵ outside the neutron-star extrapolation.
* Quasi-static local fields: the solar system is 10⁻¹³ of the Hubble radius.
* The FRW Green's function, with the bound region's metric changing propagation only at O(Φ).
* The growth unit's potentials hold at solar-system scales.
* No screening beyond the authors' is modelled.

**Data.** Published numbers only, quoted from the sources named above. No Euclid or DESI data.

**Files.** `python/nonlocal_screening.py`, `python/nonlocal_screening_identities.py`, `python/nonlocal_screening_checks.py`, `lean/NonlocalScreening.lean` and `scripts/nonlocal_screening_replay.sh`. Their digests will be posted in an amendment before the run. No reviewer agents will read the scripts; multi-agent runs are off. The independent check is the review of the numbers.

---

Amendment 1: private record monorepo#5521 comment 7567592092

## Amendment 1 to COSMOS-NONLOCAL-SCREENING-20261209 (before any run)

Posted before any script of this unit has run. Pre-run commit `f9a1f27755816d3d6786c44986a4e6c90c476df6` on branch `cosmos-nonlocal-screening-20261209`. No Python script has run. The Lean module was compiled on the worker as a probe, three times:
1. It failed at `import Mathlib`, because the worker has no full Mathlib build. The module now imports `Mathlib.Tactic`, as the merged modules do.
2. It compiled with one warning: the registered hypothesis `0 < Y` of `sign_stays` is implied by `|d| < Y` and is not used. It is kept and named `_h0`.
3. It compiled with no output.

sha256 of the files the run uses:

```
ec3ab792c40301b68eb733db612ae32384398496200a425368dfe2e1f48a6e3b  python/nonlocal_screening.py
778a2ed07167f31015c1ba91bf81246b22daff78695a7fb2edd15cc000844128  python/nonlocal_screening_checks.py
6e2b6ad762418580a31c04f3834cfb1a22eb54e05e8805a2228193476c4eb4c9  python/nonlocal_screening_identities.py
071e7f19dde70daabeec0352cb9f0a388779b8cc3fcba3953911f572dc5ed114  lean/NonlocalScreening.lean
a25849fd66c5fca31971923587a07f28aeafac59f1722d60ed6b6f5aa4266808  scripts/nonlocal_screening_replay.sh
bfdb4d22e074e2115f13e7e8dfc8186d0d392d42d765c890abea736cf403f9de  python/nonlocal_growth.py            (merged, unchanged)
81e67fe9ca3644af58c1cf8a7b54a1970b2446c2e0eba886dafa11eb9953d180  python/nonlocal_growth_checks.py     (merged, unchanged)
250faa8fc972553bf5cb7452f3c461175aec85835f5246a1b359456779e8d10e  results/nonlocal-growth-identities.json (merged)
```

**Inputs the registration named without values.**

| Body | Values used |
|---|---|
| Sun | GM = 1.32712440018 × 10²⁰ m³ s⁻², R = 6.957 × 10⁸ m, k = 1.5 (polytrope n = 3) |
| Earth | GM = 3.986004418 × 10¹⁴ m³ s⁻², R = 6.371 × 10⁶ m, k = 0.666 (PREM binding energy 2.49 × 10³² J) |
| Moon's orbit | 3.844 × 10⁸ m from the Earth, 1 AU from the Sun |
| Neutron star | 1.4 M☉, 12 km, k = 0.75 (polytrope n = 1) |
| M31 | 1.5 × 10¹² M☉ at 0.765 Mpc, k = 1 |
| Virgo | 1.2 × 10¹⁵ M☉ at 16.5 Mpc, k = 2 |

- Here `U = −kGM²/R`, so the mass-weighted mean of a body's own potential is `−2kGM/R`.
- For M31 and Virgo, R is r₂₀₀ at 200 times the critical density with h = 0.6727 (Virgo ≈ 2.25 Mpc).
- Distant bodies and the mutual potentials of the Milky Way, M31 and Virgo are treated as point masses.
- The Milky Way is an NFW halo truncated at r₂₀₀; its own term is the exact shell integral.
- c = 299,792,458 m/s.

**What the scripts do where the registration left room.**

1. Item A labels with `X_s = 2Φ`, as registered. Beside it, the scripts report `Y_s` scaled by `(2γ − 1)²`. That scaling is the recorded `δX = 4Φ − 2Ψ` with `Φ = γΨ`, unlabelled.
2. Items B and B′ use the growth unit's recorded perturbations with `Φ = γΨ`:
   * `δU = 4V(Ψ − 2Φ)`;
   * `δV = 2f_Y(2Φ − Ψ)`.

   With `Φ = Ψ` these are the registration's `−4V̄Φ` and `2f′Φ`.
   * Locally `F = F̄ + δU + f_Y Y_s`, with the scaled `Y_s`, and `V = V̄ + δV`. In B′, `f_Y = 0`.
   * Rates use a one-sided fourth-order stencil in N with step 10⁻³; the check uses 5 × 10⁻⁴.
   * H₀ = 67.27 km/s/Mpc is 6.880 × 10⁻¹¹ yr⁻¹.
   * n(Biskupek) is reported for both rates but is not part of the label, as registered.
3. Item C, main run:
   * Gauss–Legendre with 8 nodes on segments of width 1/8 in N from N = −45.
   * Below the light-cone boundary `N_R`, segments are graded geometrically, ratio 2 in steps of `R_c`; 4 segments lie between `N_R` and the observer.
   * `Q(N)` and conformal time come from cumulative 16-node Gauss–Legendre tables at spacing 1/64.
   * R̄ uses the cancellation-free form `6H²·y·A` of the merged module.
   * ε for rates comes from the same stencil applied to the part within `R_c`.
   * The 10⁻⁶ reconstruction gate applies to values and N-derivatives of all four fields.
4. Independent check:
   * 6-node Gauss–Legendre with its own nodes; ratio-3 grading; half-unit segments in N from −30.
   * Kernels by mpmath quadrature at 30 digits; `N_R` by bisection.
   * Background from the merged mpmath integrator, branch A.
   * Its own NFW integrals.
   * The Green's-function reconstruction is reported, not toleranced.
5. Item S has 14 checks; 2 of them are controls that must fail.
   * Deser and Woodard's eqs. 11 and 13 were compared with the downloaded text and match as printed.
   * The tail `1/(4πηη′)` is checked three ways: against the homogeneous equation, against the Hadamard light-cone value `∫(a″/a)ds/(8πΔη)`, and against `G₀ − Δη`.

**Two quotations in the registration are corrected here; the posted registration is not edited.**
- Deser and Woodard, section 2.3: the source reads "either Y[g] or U[g]", not "either Y or U", and the sentence continues "because they are sourced differently from X[g]". The registration dropped "[g]" and that clause.
- Ding and Deng, section 5, do not use the words "for the future". They write that "the small-scale effect is magnified in V or U" is a possibility, and that "the deeper research can be studied in the future". The registration's statement that they leave `U`, `V` and the size of the static parts open is my reading, not their words.

No tolerance, label, input value or verdict rule of the registration changes.
