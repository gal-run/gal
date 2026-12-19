# Does Deser and Woodard's screening of their nonlocal gravity work in the solar system?

Registered protocol: [NONLOCAL-SCREENING-PROTOCOL.md](NONLOCAL-SCREENING-PROTOCOL.md), with one amendment before the run. The agent started this unit on 2026-12-09 under the founder's standing directions for this research loop and his words of that day, "continue the research". It follows the [growth unit](NONLOCAL-GROWTH.md) and the [lensing unit](NONLOCAL-LENSING.md). Both found that the model needs a screening mechanism. This unit tests the one its authors proposed. It is an interim result. It can only eliminate, or fail to eliminate, a model whose acceleration scale is an input. It does not solve dark energy.

## Result

Deser and Woodard (JCAP 06 (2019) 034, arXiv:1902.08075) add `R f(□⁻¹(∂X)²)` to the Einstein–Hilbert Lagrangian, with `X = □⁻¹R` and `Y = □⁻¹(∂X)²`, and choose `f` so that the expansion is exactly ΛCDM's. To keep the solar system unchanged they argue that `Y` is positive in cosmology and negative in strongly bound systems, and set `f(Y) = 0` for `Y ≤ 0`. Their uniform-sphere example (their eq. 13) is static. But `Y` at any point is a retarded integral over the whole past light cone. The solar system inherits the cosmological value `Ȳ = +16.59` today and adds only a small static part. Belgacem, Finke, Frassino and Maggiore made this point for `X` in the 2007 model (arXiv:1812.11181); this unit computes it for `Y`, `U` and `V` in the 2019 model.

**Registered verdict: the authors' screening does not engage in the solar system; excluded by Cassini and lunar laser ranging; the switch alone would not screen U and V.**

* **A. The sign of `Y`.** The static part follows from `(∇X)² = ½∇²(X²) − X∇²X`. With `X_s = 2Φ` it is `Y_s = ½X_s² + 2G∫X_s ρ d³x′/|x − x′|`, summed over the Sun, the Earth, the Milky Way (NFW), M31 and the Virgo cluster:

  | Term | Moon's orbit | Sun's surface |
  | --- | --- | --- |
  | Sun | -4.38e-13 | -9.41e-11 |
  | Earth | -2.18e-16 | — |
  | Milky Way, own term | -3.84e-12 | -3.84e-12 |
  | Milky Way × M31 and Virgo | -1.64e-11 | -1.64e-11 |
  | M31 | -1.55e-12 | -1.55e-12 |
  | Virgo cluster | -1.42e-09 | -1.42e-09 |
  | ½X_s² | 4.47e-11 | 9.36e-11 |
  | **`Y_s`** | **-1.40e-09** | **-1.44e-09** |

  The largest term is the Virgo cluster's: its potential here (about −3.5 × 10⁻⁶) times the mean of its own potential (about −10⁻⁴). `Y_s/Ȳ` is 8.4e-11 at the Moon's orbit and 8.7e-11 at the Sun's surface. At the surface of a neutron star (1.4 M☉, 12 km), extrapolating the weak-field formula, `Y_s = -0.119`, 0.7 per cent of `Ȳ`. `Y` stays positive everywhere with the registered factor of 100 to spare (smallest margin 4.71, at the neutron star). Label: "the authors' switch does not engage".
* **B. What the solar system then sees.** With the switch off, `f` keeps its cosmological value: `F = 1 + U + f = 0.7020` and `V = 0.3568` at the Moon's orbit, with local corrections of order 10⁻⁶. The growth unit's potentials give γ = Φ/Ψ = (F + 4V)/(F + 8V) and an orbital Newton constant G_Ψ ∝ (F + 8V)/[F(F + 6V)]. n is the distance in standard deviations from Cassini's γ − 1 = (2.1 ± 2.3) × 10⁻⁵ and from lunar laser ranging (Hofmann and Müller 2018, (7.1 ± 7.6) × 10⁻¹⁴ yr⁻¹; Biskupek et al. 2021, (−5.0 ± 9.6) × 10⁻¹⁵ yr⁻¹):

  | Case | `F` | γ | Ġ_Ψ/G_Ψ (H₀) | n, Cassini | n, Ġ_Ψ Hofmann | n, Ġ_Ψ Biskupek | n, −Ḟ/F Hofmann | n, −Ḟ/F Biskupek |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | Unscreened (B) | 0.7020 | 0.5987 | 0.9256 | 17449 | 837 | 6634 | 646 | 5123 |
  | Switch forced on (B′) | 1.5626 | 0.6769 | -1.2696 | 14050 | 1150 | 9098 | 1281 | 10136 |

  Unscreened, −Ḟ/F = 0.7148 H₀, as Ding and Deng (0.717 H₀) and the growth unit (0.715 H₀) found. Ġ_Ψ/G_Ψ = 0.9256 H₀ = 6.37e-11 yr⁻¹. The smallest registered n is 646. Label: "excluded by solar-system tests".
* **B′. The switch forced on.** Even with `f = f′ = 0` imposed locally, `U` and `V` keep their cosmological values: `F = 1 + Ū = 1.5626`, γ = 0.6769 and Ġ_Ψ/G_Ψ = -1.270 H₀. The smallest registered n is 1150. Label: "the switch alone would not screen".
* **C. Can local feedback remove the cosmological values?** Each field is written as its retarded integral over the past light cone with the exact homogeneous kernel of the FRW background. That integral reproduces today's `X`, `Y`, `U`, `V` and their N-derivatives from the background equations to 2e-13 (registered gate 10⁻⁶). The table gives ε, the fraction of today's value / today's rate that the cosmological source within comoving `R_c` accounts for:

  | `R_c` | X | Y | U | V |
  | --- | --- | --- | --- | --- |
  | 1 Mpc | 1.4e-08 / 1.3e-07 | 1.5e-08 / 1.4e-07 | 6.4e-07 / 8.3e-07 | 5.4e-07 / 7.0e-07 |
  | 3 Mpc | 1.3e-07 / 1.1e-06 | 1.3e-07 / 1.3e-06 | 5.8e-06 / 7.5e-06 | 4.8e-06 / 6.3e-06 |
  | 10 Mpc | 1.4e-06 / 1.2e-05 | 1.5e-06 / 1.4e-05 | 6.4e-05 / 8.2e-05 | 5.3e-05 / 6.9e-05 |
  | 30 Mpc | 1.3e-05 / 1.1e-04 | 1.3e-05 / 1.2e-04 | 5.6e-04 / 7.3e-04 | 4.7e-04 / 6.1e-04 |

  A local change of the source by a factor A, weighted over the light cone, changes a value or rate by at most A·ε. At 10 Mpc the largest ε is 8.24e-05 (the rate of U), so 1/ε = 12,139. Removing the cosmological values would need the source within 10 Mpc to have been about ten thousand times its cosmological mean over the light cone. Label: "local feedback cannot remove the cosmological values".

## What this means

The screening that Deser and Woodard proposed does not operate. `Y` inside bound systems is the cosmological value plus a static part ten orders of magnitude smaller, so the switch `f(Y ≤ 0) = 0` never engages. If it did, `U` and `V` would still carry their cosmological values, and the solar system would still see γ = 0.68. Local sources cannot remove those values through the retarded integrals that define the fields. Belgacem et al.'s objection to the 2007 model therefore extends to `Y`, `U` and `V` in the 2019 model. Deser and Woodard anticipated it for `Y` and `U` and hoped that feedback during structure formation would prevent it; the bound in item C leaves no room for that within the FRW Green's function.

Without a screening mechanism of a different kind, the model with the ΛCDM expansion built in is excluded by Cassini at 17,449 standard deviations and by lunar laser ranging at 646 or more. With the growth unit and the lensing unit, its record is now as follows:
* it reproduces the expansion by construction;
* it fits the SDSS DR16 growth as well as a constant;
* it is consistent with CMB lensing;
* it is excluded by cosmic shear in linear theory;
* its own screening does not work, which leaves it excluded in the solar system.

A rescue would need a mechanism that sets `U + f` and `V` to zero inside bound systems while leaving them cosmological outside. Item C shows that, within the FRW Green's function, the fields' own retarded integrals cannot do this from local sources. Such a mechanism would have to come from outside those integrals, for example from a change of the action or of the boundary conditions, and would be tested as a new model.

Beside the verdict, and not registered:
* In the weak-field formula a compact body's static part is about `−4Φ_s²`. Reaching `−Ȳ` would need `|Φ_s| ≈ 2`, far outside the regime where the formula holds; within it, no star or planet turns the switch on.
* The rates of `X` and `Y` within `R_c` are about nine times their values, those of `U` and `V` about 1.3 times. Both are of order `R_c²`, as the light-cone counting predicts.

My hand estimates, posted before any code:

| Quantity | Estimate before code | Run |
| --- | --- | --- |
| `Y_s` at the Moon's orbit | ≈ −1 × 10⁻¹¹ | -1.40e-09 |
| `Y_s` at a neutron star surface | ~ −0.2 | -0.119 |
| γ unscreened, n(Cassini) | 0.599, ≈ 17,400 | 0.5987, 17,449 |
| Ġ_Ψ/G_Ψ unscreened, n(Hofmann), n(Biskupek) | 0.93 H₀, ≈ 840, ≈ 6,600 | 0.9256 H₀, 837, 6,634 |
| −Ḟ/F unscreened, n(Hofmann) | 0.715 H₀, 646 | 0.7148 H₀, 646 |
| γ, switch forced on, n | 0.677, ≈ 14,000 | 0.6769, 14,050 |
| Ġ_Ψ/G_Ψ, switch forced on, n | −1.27 H₀, ≈ 1,150 | -1.2696 H₀, 1,150 |
| ε(10 Mpc), values of X and Y | ~1.5 × 10⁻⁶ | 1.43e-06, 1.45e-06 |
| ε(10 Mpc), values of U and V | ~6 × 10⁻⁵ | 6.37e-05, 5.32e-05 |
| ε(10 Mpc), rates | of the same order | 1.2e-05 to 8.2e-05 |
| 1/ε at 10 Mpc | ≳ 10⁴ | 12,139 |

The static part at the Moon's orbit was 140 times my estimate. I left out the cross term between the Virgo cluster's potential here and the mean of its own potential, which dominates. The rates of `X` and `Y` within `R_c` are an order of magnitude above their values, not of the same order. None of the labels depended on either.

## Prior work

INSPIRE lists 66 records citing arXiv:1902.08075; I read the titles and abstracts of all of them. Read in full:
* the screening sections of 1902.08075;
* section 5 of Ding and Deng (arXiv:1908.11223);
* Tian and Zhu (arXiv:1903.11428);
* Liu and Du (arXiv:2511.07981);
* section 4 and the conclusions of Belgacem et al. (arXiv:1812.11181).

Ding and Deng compute the unscreened Ġ/G and show that `X` and `Y` superpose as cosmological plus static parts near the Earth–Moon system. They note that the small-scale effect might be magnified in `V` or `U` and leave that to further study. Liu and Du, and the black-hole papers among the citing records, use isolated metrics without the cosmological values of the auxiliary fields. I found no computation, for the 2019 model, of the size of `Y`'s static part in the solar system, of γ, or of a bound on local feedback for `U` and `V`.

## Deviations from the registration

1. Amendment 1, posted before the run, gave four things: the digests of every file the run uses; the values of the inputs the registration named without values (the Earth, the neutron star, M31 and Virgo); the quadrature and finite-difference rules; and corrections of two quotations in the registration.
2. Each script ran once (2026-12-09 22:16:30 UTC to 2026-12-09 22:20:04 UTC); nothing was changed or rerun. Before the digests were posted, the Lean module was compiled three times on the worker as a probe:
   * the first compile failed at `import Mathlib`;
   * the second warned that the registered hypothesis `0 < Y` is unused;
   * the third was clean.
3. No reviewer agents read the scripts before the run; multi-agent runs had been turned off that day, and the registration said so. The independent check is the review of the numbers.
4. The two remarks above marked "not registered" are arithmetic on the registered output.

## Verification

* **Lean 4.36.0.** `NonlocalScreening`, 3 theorems: `sign_stays`, `gamma_lt_one` and `matter_kernel`, with axioms `propext`, `Classical.choice` and `Quot.sound`. Checks: fresh build, separate kernel replay, and a control in which a module without the theorems is rejected. Replay ran 2026-12-09 22:16:30 UTC to 2026-12-09 22:16:41 UTC ([audit](results/nonlocal-screening-proof-audit.txt)).
* **SymPy 1.14.0.** 14 of 14 checks as expected ([list](results/nonlocal-screening-identities.json)). They cover:
  * the identity behind `Y_s` and its sign-flipped control;
  * Deser and Woodard's eqs. 11 and 13;
  * γ and d ln G_Ψ/dN from the recorded potentials;
  * the recorded perturbations with Φ = γΨ;
  * the source of `U`;
  * the homogeneous kernel, its matter-era form and tail, and the radiation-era control.
* **Main run.** SciPy 1.18.1, NumPy 2.5.5. Background from the merged `nonlocal_growth.py`, unchanged; no warning.
* **Independent check.** mpmath 1.3.0 at 30 digits, importing nothing from the main script or from SciPy. Background from the merged mpmath reconstruction; its own quadrature rules, grading, finite-difference step and NFW integrals. All 42 comparisons agree; the largest difference is 1.4e-10 (tolerance 10⁻⁶; 10⁻⁸ for `F`) ([checks](results/nonlocal-screening-checks.json)).
* **Run.** 2026-12-09 22:16:30 UTC to 2026-12-09 22:20:04 UTC on the research worker ([log](results/nonlocal-screening-run.log)).

Reproduce, inside the pinned environment:

    (cd verification/python && python3 nonlocal_screening_identities.py ../results/nonlocal-growth-identities.json ../results/nonlocal-screening-identities.json)
    (cd verification/python && python3 nonlocal_screening.py ../results/nonlocal-growth-identities.json ../results/nonlocal-screening-identities.json ../results/nonlocal-screening.json)
    (cd verification/python && python3 nonlocal_screening_checks.py ../results/nonlocal-screening.json ../results/nonlocal-screening-checks.json)
    (cd tool/mathlib && lake env bash verification/scripts/nonlocal_screening_replay.sh)

Data: published measurements as numbers (Bertotti, Iess and Tortora 2003; Hofmann and Müller 2018; Biskupek et al. 2021), standard astronomical constants, and the Planck 2018 parameter values used by the growth unit. No Euclid or DESI data.
