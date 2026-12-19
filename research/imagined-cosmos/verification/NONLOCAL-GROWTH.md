# Does Deser and Woodard's nonlocal gravity predict a growth of structure that the measurements allow?

Registered protocol: [NONLOCAL-GROWTH-PROTOCOL.md](NONLOCAL-GROWTH-PROTOCOL.md), with two amendments. The agent started this unit on 2026-12-05 under the founder's standing directions for this research loop ("New-idea screening", "Attack the cancellation") and his words of 2026-12-04, "We need to break this mystery". It was chosen by a panel of four proposals, each attacked by an independent skeptic and ranked by a judge. This is an interim result. It does not solve dark energy, and the registration states that no outcome of this unit could count as a validated alternative.

## Result

Deser and Woodard (JCAP 06 (2019) 034, arXiv:1902.08075) replace the cosmological constant by a nonlocal term, `R[1 + f(Y)]` with `X = □⁻¹R` and `Y = □⁻¹(∂X)²`, and choose the function `f` so that the expansion history is exactly that of ΛCDM. They state that the model is then complete and that its tests must come from the growth of structure. Two later papers computed that growth and disagree: Ding and Deng (JCAP 12 (2019) 054, arXiv:1908.11223) find that the growth equation diverges at redshift 0.39; Jackson and Bufalo (arXiv:2303.17552) find no divergence and say that a coefficient of Ding and Deng is wrong. The three papers also publish three different fits of the same function `f`.

**Registered verdict, three parts: the function is unique; the growth is regular; the growth is not distinguished from that of a constant by the SDSS DR16 measurements.**

* **The growth equation.** Perturbing the field equations to first order (SymPy) gives, at order `k²`, `δX = −2(Ψ − 2Φ)`, `δY = 0`, `δV = f′ δX`, `δU = −2V δX`, and

  `Ψ/Ψ_GR = (F + 8V) / [F (F + 6V)]`, `Φ/Φ_GR = (F + 4V) / [F (F + 6V)]`, with `F = 1 + U + f`.

  The coefficient in the denominator is 6, as Ding and Deng print. Jackson and Bufalo's 2 does not follow from the action; Lean proves the elimination and shows that the opposite sign of `δU` gives −6, not 2. The background equations carry the term `V Ẋ²`; eqs. 17, 18, 27 and 28 of the 2019 paper, as converted from the arXiv text, lack the factor `V`.
* **Uniqueness.** In the radiation era the equation for `V` leaves one constant free, `V → (16/35) K y³ ln(y/y*)`; the authors' series has `y* = 1`. Its effect today is small: `V(0) = 0.35682` on the authors' branch, and starting `V` from zero at `N_i` = −12, −16, −20, −30, −45 changes it linearly by 3.8e-05 per e-fold (R² = 0.9999999). The spread over the registered three branches is 0.23 per cent, below the registered 1 per cent: "unique". The control (eq. 44 of the 2019 paper imposed at `N = −14`) agrees with the radiation-era start to 3e-14.

  | Branch | `V` today | `F + 6V` today | `f` today | Δχ² (primary) |
  | --- | --- | --- | --- | --- |
  | A | 0.35682 | 2.8429 | -0.8606 | -0.265 |
  | Z(-12) | 0.35696 | 2.8437 | -0.8610 | -0.265 |
  | Z(-16) | 0.35711 | 2.8446 | -0.8613 | -0.264 |
  | Z(-20) | 0.35726 | 2.8456 | -0.8616 | -0.263 |
  | Z(-30) | 0.35764 | 2.8478 | -0.8625 | -0.261 |
  | Z(-45) | 0.35821 | 2.8513 | -0.8638 | -0.258 |

* **Regular dynamics.** Neither `F` nor `F + 6V` vanishes for `0 ≤ z ≤ 99`, on any branch or at Ω_m = 0.2998 and 0.3334. Today `F = 0.7020`, `V = +0.3568`, `F + 6V = 2.843`, so gravity acting on matter is stronger than in general relativity by the factor 1.78.
* **Growth against SDSS DR16.** Both models start at z = 99 with the same amplitude and Planck's σ8 for ΛCDM today. Planck 2018 TT,TE,EE+lowE inputs; the BAO-plus likelihoods of MGS, BOSS (two bins), eBOSS LRG and eBOSS QSO with their covariances; distances are the same for both models.

  | z | `fσ8` model | `fσ8` ΛCDM | Difference |
  | --- | --- | --- | --- |
  | 0.15 | 0.5499 | 0.4602 | +19.5 % |
  | 0.38 | 0.5367 | 0.4773 | +12.4 % |
  | 0.51 | 0.5218 | 0.4752 | +9.8 % |
  | 0.698 | 0.4959 | 0.4630 | +7.1 % |
  | 0.85 | 0.4734 | 0.4484 | +5.6 % |
  | 1.48 | 0.3857 | 0.3767 | +2.4 % |

  χ² = 18.70 for the model and 18.96 for ΛCDM on the same 14 numbers: Δχ² = -0.27. Over the nine registered cases (three matter densities, three starting redshifts) Δχ² lies between -1.02 and +0.37. Adding the ELG point gives +0.55; the growth values alone give +1.39. The registered label is "not distinguished from a constant": the model's growth is higher by up to 19 per cent at low redshift, and the DR16 errors (8 to 30 per cent per bin) do not resolve it.
* **The published fits explained** (Amendment 2, registered after the first run and before these diagnostics).
  * *Deser and Woodard.* The reconstructed `f` is negative at late times: `f = -0.8662` at `Y = 16.570` with their inputs, where their fit `exp[1.1(Y − 16.7)]` gives +0.8669. The magnitude agrees to 0.1 per cent and the sign is opposite. A line through `ln(−f)` reproduces their fit within the registered tolerances:

    | Window | Slope | Offset |
    | --- | --- | --- |
    | z ≤ 1 | 1.026 | 16.69 |
    | z ≤ 5 | 1.085 | 16.62 |
    | z ≤ 20 | 1.115 | 16.56 |

    In the matter era the equations give `V = ε/10`, `f = −(2/5) ε` with `ε = Ω_Λ a³/Ω_m`, and `Y′ = 8/3`, hence `f = −exp[(9/8)(Y − Y₀)]`; the run gives `V/ε` = 0.122, 0.109, 0.106 and `f/ε` = -0.433, -0.415, -0.405 at z = 30, 10, 3. `f` is positive only before z = 6471. Their own equations agree with this run: in their notation (`N = ln(a₀/a)`, so every first derivative has the opposite sign to ours) their equation for `G = 2V` is ours term by term, and their integral for `U + f` carries the prefactor `−6Ω_Λ`, so `U + f < 0` at every time; with `V > 0`, `U > 0` and `f < U + f < 0`. Their text describes `ln f` as nearly a straight line, so the fit formula as printed, and probably the plotted curve, use `−f`. As registered, item P1 (a fit of `ln f`) is "not reproduced": there is no positive `f` to fit.
  * *Ding and Deng.* With the source term of their printed eq. 3.9, `∂F/∂X` in place of `∂F/∂Y` (`F′/X′` for `F′/Y′`), their inputs and their start at `N = −16`, `V` is negative (-0.434 today) and `F + 6V` vanishes at `N = -0.3268` (z = 0.387); they report `N ≃ −0.328` (z ≃ 0.39). Their divergence is reproduced from the equation as they print it and is absent with the equation that follows from the action. Their fit (2.153, 16.97) is not reproduced by either form. Their value `|Ġ/G| = 0.717 H₀` is reproduced (0.7172); it does not depend on `V`.
  * *Jackson and Bufalo.* They state that Ding and Deng's `6V` should be `2V` and attribute the missing divergence to it. Their paper is not consistent on the point: their potential `Ψ` has `(F + 8V)/[F(F + 2V)]`, while their growth equation in `N` has `F + 6V` in the numerator. With the coefficient 6 that follows from the action and the `V` equation as Deser and Woodard print it there is no divergence, so their conclusion holds and their reason does not. Their fit and their growth curve cannot be tested: the paper gives no parameter values.
* **Lunar laser ranging (description).** The unscreened effective Newton constant `G/F` changes at `Ġ/G = 0.715 H₀ = 4.92e-11` per year. The bound of Biskupek, Müller and Torre (2021) is (−5.0 ± 9.6) × 10⁻¹⁵ per year, about 5,123 standard deviations away. The authors argue that `Y` has the opposite sign inside bound systems so that `f` vanishes there; this unit does not test that argument, and `U` is not covered by it.

## What this means

The model's distinct prediction is now a definite number: with the growth equation that follows from the action, growth is regular and stronger than in ΛCDM, by 19 per cent in `fσ8` at z = 0.15 and 2 per cent at z = 1.5. The divergence in the literature came from one mistyped term, and the sign of the published fit of `f` is wrong; with both corrected, the three questions the registration asked have plain answers. The pre-DESI growth data cannot tell this model from a constant.

That is not support for the model. The function `f` is built from the measured dark-energy fraction, so the acceleration scale is an input and nothing about its size is explained. The same solution makes the unscreened Newton constant drift at 0.7 of the Hubble rate, thousands of standard deviations beyond the lunar bound unless a screening mechanism that nobody has demonstrated removes it. A model with 78 per cent stronger gravity on linear scales today should also show in weak lensing and in the amplitude of clustering today; those were not computed here and are the natural next test.

My pre-estimate for the uniqueness item was wrong. I expected the free constant to make the prediction depend strongly on the initial surface. It does not: in the matter era the free solution grows as `a^1.5` and the forced one as `a³`, so the dependence today is 4 parts in 100,000 per e-fold.

## Prior work

INSPIRE, 2026-12-05 and 2026-12-09: 66 records cite arXiv:1902.08075, 15 cite arXiv:1908.11223 and 9 cite arXiv:2303.17552; I read the titles and abstracts of all of them, and the LaTeX sources of the three papers and of arXiv:2310.03136. The equations quoted above are taken from those sources. Growth is computed only by Ding and Deng (2019) and by Jackson and Bufalo (2023), both normalising σ8 today and giving no χ². The later papers citing either treat black holes, wormholes or gravitational-wave fluxes in the model; arXiv:2310.03136 reconstructs `f` from a kinematic expansion history and fits a positive `exp(αY^n + β)`, which is not comparable with a ΛCDM reconstruction. Park (arXiv:1711.08759), Tian and Zhu (arXiv:1903.11428) and Belgacem et al. (arXiv:1812.11181) treat the original model and the drift of Newton's constant. I found no paper stating the sign of `f`, the origin of the divergence, the size of the dependence on the initial surface, or a χ² against DR16 with early-time normalisation. The full texts of the black-hole papers were not read; where they use the published fit of `f`, its sign matters for them.

## Deviations from the registration

1. Amendment 1, before the first run, records the review of the unrun scripts by three independent reviewers and lists sixteen clarifications, among them: how branch A's starting derivative is set; that the independent check uses an extrapolation integrator and uses the retarded integrals as a cross-check and not as the driver; and that a "unique" outcome withholds the growth verdict until the published fits are explained.
2. One run of the registered scripts. No script of that run was changed after its digests were recorded, and nothing was rerun.
3. Amendment 2, after the first run, states the outcome by the registered rules, registers two diagnostics (D1, D2) and the rule that releases the growth verdict if D1 reproduces Deser and Woodard's fit in magnitude. D1 did. The diagnostics are a new script; they change nothing in the first run.
4. Pre-estimates against the run. Held: the coefficient 6; the factor `V` in the background equations. Wrong: uniqueness (above). Not estimated: today's values, the sign of `f`, the absence of a pole. The matter-era values in Amendment 2 were derived after the first run and before D1.
5. The registration promised a Taylor-series integrator driven by the retarded integrals for the independent check; see item 1.
6. On 2026-12-09, after the diagnostics, the equations quoted from the three papers were checked against their arXiv LaTeX sources (Ding and Deng's eq. 3.9 for `G = 2V`; Deser and Woodard's equations for `U + f` and `G`; Jackson and Bufalo's potentials and growth equation). The check changed the wording of the explanations above, not a number. A separate three-agent review started that evening was stopped before it reported; its downloads were reused.

## Verification

* **Lean 4.36.0.** `NonlocalGrowth`, 7 theorems (the two potentials, the slip, the opposite-sign case, no solution at a pole, the radiation-era slope and exponents): fresh build, separate kernel replay, and a control in which a module without the theorems is rejected. Replay 2026-12-05 05:18:31 UTC to 2026-12-05 05:18:42 UTC ([audit](results/nonlocal-growth-proof-audit.txt)).
* **SymPy 1.14.0.** 13 of 13 required identities hold; the two forms without the factor `V` and the coefficient 2 do not ([list](results/nonlocal-growth-identities.txt), [solved perturbations](results/nonlocal-growth-identities.json)).
* **Main run.** SciPy 1.18.1, relative tolerance 10⁻¹¹ from `N = −45`, no warning. The time-time field equation, which the reconstruction does not use, is satisfied to 3e-12 or better at every tested epoch on every branch.
* **Independent check.** mpmath 1.3.0 at 30 digits, its own extrapolation integrator from `N = −30`, sharing no code: all 30 comparisons agree, the largest difference 1.6e-11 (tolerance 10⁻⁶); its retarded integrals of `X′`, `Y′` and `U + f` agree with the differential equations to 3e-14 or better.
* **Three independent reviewers** rederived the scaled system by hand before the run.
* **Run.** 2026-12-05 05:18:27 UTC to 2026-12-05 05:19:45 UTC on the research worker ([log](results/nonlocal-growth-run.log)); diagnostics 2026-12-05 05:22:03 UTC to 2026-12-05 05:22:05 UTC ([log](results/nonlocal-growth-diagnostics-run.log), [numbers](results/nonlocal-growth-diagnostics.json)).

Reproduce, inside the pinned environment:

    python3 verification/python/nonlocal_growth_identities.py verification/results/nonlocal-growth-identities.json
    python3 verification/python/nonlocal_growth.py verification/results/nonlocal-growth-identities.json verification/data/sdss-dr16-bao-plus verification/results/nonlocal-growth.json
    python3 verification/python/nonlocal_growth_checks.py verification/results/nonlocal-growth.json verification/results/nonlocal-growth-checks.json
    (cd verification/python && python3 nonlocal_growth_diagnostics.py ../results/nonlocal-growth-diagnostics.json)
    (cd tool/mathlib && lake env bash verification/scripts/nonlocal_growth_replay.sh)

Data: Planck 2018 parameter values (A&A 641, A6, Table 2) as numbers; the public SDSS DR16 BAO-plus likelihood files (arXiv:2007.08991), stored with their digests in `data/sdss-dr16-bao-plus`; the lunar laser ranging bounds as numbers. No Euclid or DESI data.
