# Does Deser and Woodard's nonlocal gravity bend light as much as the measurements allow?

Registered protocol: [NONLOCAL-LENSING-PROTOCOL.md](NONLOCAL-LENSING-PROTOCOL.md), with one amendment before the run. The agent started this unit on 2026-12-09 under the founder's standing directions for this research loop ("New-idea screening", "Attack the cancellation"; "We need to break this mystery", 2026-12-04) and his words of 2026-12-09, "continue the research". It follows the [growth unit](NONLOCAL-GROWTH.md), whose result named lensing as the natural next test. This is an interim result. It does not solve dark energy, and the registration states that no outcome of this unit could count as a validated alternative.

## Result

Deser and Woodard (JCAP 06 (2019) 034, arXiv:1902.08075) choose the function `f` of their nonlocal term so that the expansion history is exactly that of ΛCDM. The growth unit established the two potentials, `Ψ/Ψ_GR = (F + 8V)/[F (F + 6V)]` and `Φ/Φ_GR = (F + 4V)/[F (F + 6V)]` with `F = 1 + U + f`, and found the growth regular and not distinguished from a constant by SDSS DR16, with gravity on matter today 1.78 times that of general relativity. Light responds to the sum `Φ + Ψ`, and that sum is simpler than either potential: `(Φ + Ψ)/(Φ + Ψ)_GR = Σ = 1/F`. It follows from the time-time and trace-free equations alone, whatever the perturbation of `U`. Today `F = 0.7020`, so `Σ = 1.4246`: light is bent 42 per cent more than in general relativity before the stronger growth is counted.

**Registered verdict, two parts: consistent with CMB lensing; excluded by cosmic shear in linear theory, no screening.**

* **The lensing potential.** SymPy, from the order-`k²` equations recorded by the growth unit: `Σ = 1/F` with the recorded perturbations; `Φ + Ψ = −src a²/F` with the perturbations of `U` and `Y` left free; both earlier potentials reproduced; two controls fail as they must (8 of 8 as expected). Lean proves `(Ψ + Φ) F = 2S` from the two metric equations, `Σ = 1/F` for `F, S ≠ 0`, and `1 < 1/F` for `0 < F < 1`.
* **Size by redshift.** Both models start at z = 99 with the same amplitude (`F − 1 = -5.5e-07` there). The last column is the factor by which the lensing power of matter at that redshift exceeds ΛCDM's.

  | z | `F` | `Σ` | `δ/δ_ΛCDM` | `Σ² (δ/δ_ΛCDM)²` |
  | --- | --- | --- | --- | --- |
  | 0 | 0.7020 | 1.4246 | 1.0574 | 2.269 |
  | 0.25 | 0.8039 | 1.2439 | 1.0359 | 1.660 |
  | 0.5 | 0.8689 | 1.1508 | 1.0232 | 1.386 |
  | 1 | 0.9364 | 1.0679 | 1.0108 | 1.165 |
  | 2 | 0.9795 | 1.0209 | 1.0034 | 1.049 |
  | 3 | 0.9912 | 1.0089 | 1.0015 | 1.021 |
  | 5 | 0.9974 | 1.0027 | 1.0004 | 1.006 |

  The model's `σ8` today is 0.8586, against 0.8120 for ΛCDM.
* **Lensing of the microwave background.** Limber, linear theory, Planck 2018 inputs, `χ* = 13,863` Mpc, the ratio `R(L)` of the model's convergence power to ΛCDM's on the same background:

  | L | `R(L)` |
  | --- | --- |
  | 8 | 1.4060 |
  | 40 | 1.1992 |
  | 100 | 1.1236 |
  | 200 | 1.0913 |
  | 400 | 1.0691 |

  `R` falls with `L`: at higher multipoles the nearby matter, where `Σ` is large, is seen on smaller scales with less power. The registered rule takes the least unfavourable value, `R = 1.0691` at L = 400, which a general-relativity analysis would read as `σ8 Ω_m^0.25 = 0.6298` against the measured 0.589 ± 0.020 (Planck 2018 lensing, 8 ≤ L ≤ 400): `n = 1.93` standard deviations, against 0.95 for ΛCDM. Label: "consistent with CMB lensing". Controls: the BBKS shape gives 1.0683; `z*` = 1080 and 1100 give 1.0691 and 1.0691; starting at z = 49 gives 1.0691.

  Beside the verdict, and not registered: the mean of `R` over the range, 1.112, would give `n = 2.53`, and `R` at L = 100, 1.124, would give `n = 2.68`, both "in tension". The label "consistent" rests on the registered choice of the least unfavourable multipole.
* **Cosmic shear.** Same construction for one source bin `n(z) ∝ z² exp[−(z/z0)^1.5]`:

  | Median z | `z0` | `R(100)` | `R(300)` | `R(1000)` | Smallest `R`, 100 ≤ l ≤ 1000 |
  | --- | --- | --- | --- | --- | --- |
  | 0.5 | 0.3540 | 1.6751 | 1.6330 | 1.6095 | 1.6095 |
  | 0.7 | 0.4957 | 1.5856 | 1.5360 | 1.5086 | 1.5086 |
  | 0.9 | 0.6373 | 1.5229 | 1.4689 | 1.4391 | 1.4391 |

  The least unfavourable value, `R = 1.4391`, reads as `S8 = 1.0007`, against 0.8342 for ΛCDM (BBKS shape: `R = 1.4365`):

  | Measurement | `S8` | `n` |
  | --- | --- | --- |
  | KiDS-1000 | 0.759 (+0.024) | 8.38 |
  | DES Y3 | 0.759 (+0.025) | 8.14 |
  | DES Y3 + KiDS-1000 | 0.790 (+0.018) | 8.75 |

  Label, from the joint value: "excluded by cosmic shear in linear theory".

## What this means

The model's distinct signature is in light as much as in matter. With `Σ = 1/F` and the stronger growth, the lensing power of nearby matter is 2.27 times ΛCDM's today, 1.39 times at z = 0.5 and 1.05 times at z = 2. Lensing of the microwave background collects matter from z of about 0.5 to 5, mostly where the factor is small, so it sees the model at 1.9 standard deviations with the registered rule and 2.5 with the mean ratio. Cosmic shear sees matter below z = 1 and, in linear theory, reads the model as `S8 = 1.00` against the measured 0.76 to 0.79, 8.1 to 8.7 standard deviations away.

The exclusion rests on the two assumptions stated before the run. The survey analyses use nonlinear scales, where an unscreened model would be expected to deviate more than in linear theory. A screening mechanism would have to remove the factor `1/F` from the matter that lenses the surveys' galaxies; the authors' argument (the sign of `Y` inside bound systems) concerns `f`, while `F` also contains `U`, which is +0.56 today. No screening is computed here. The source distribution is one analytic bin, not the surveys' own; intrinsic alignments and baryons are not modelled; and the Planck temperature spectra that fix `σ8` would themselves be more lensed in this model.

With the growth unit, the tests of this model now cover expansion, growth and lensing at the linear level: it reproduces the expansion by construction, fits the DR16 growth as well as a constant, is marginal against the lensing of the microwave background, and without screening is excluded by cosmic shear at more than eight standard deviations, while its unscreened Newton constant drifts at 0.71 H₀, thousands of standard deviations beyond lunar laser ranging. Both failures ask for the same thing, a screening mechanism that has not been demonstrated.

My hand estimates were too high everywhere, because I let `F − 1` follow the dark-energy fraction, which overstates it at every redshift above zero (at z = 0.5 I had `F = 0.83`; the run gives 0.87):

| Quantity | Estimate before code | Run |
| --- | --- | --- |
| `Σ` at z = 0.5, 1, 2 | 1.2, 1.1, 1.03 | 1.151, 1.068, 1.021 |
| Model `σ8` today | 0.88 | 0.859 |
| CMB lensing, least unfavourable `R` | 1.10 to 1.20 | 1.069 |
| CMB lensing, `n` and label | 2.4 to 3.7, "in tension" or "disfavoured" | 1.93, "consistent" |
| Cosmic shear, least unfavourable `R` | 1.7 to 1.9 | 1.439 |
| Cosmic shear, `S8` and `n` | 1.09 to 1.15, above 12 | 1.001, 8.75 |

The cosmic-shear label was estimated correctly; the CMB label was not.

## Prior work

INSPIRE, 2026-12-05 and 2026-12-09: 66 records cite arXiv:1902.08075; I read the titles and abstracts of all of them. The lensing papers among them treat black holes (arXiv:2601.16572, 2604.13223) or the solar system (arXiv:2511.07981). I found no computation of the cosmological lensing potential, of CMB lensing or of cosmic shear for the 2019 model. Work on the original 2007 model, which has a different `f` and no `V`, was not reread. The measured values are quoted from the abstracts of arXiv:1807.06210 (Planck 2018 lensing), 2007.15633 (KiDS-1000), 2105.13543 and 2105.13544 (DES Y3) and 2305.17173 (DES Y3 + KiDS-1000).

## Deviations from the registration

1. Amendment 1, before the run, gives the digests of every file the run uses and six points of method the registration left open (above `z_i` both models have `δ = a`; the quadrature rules of both scripts; the contents of item S and of the Lean module; the ranges over which the least unfavourable `R` is taken).
2. One run of each script (2026-12-09 21:34:41 UTC to 2026-12-09 21:36:11 UTC); nothing was changed or rerun. Before the digests were posted, the Lean module was compiled once on the worker as a probe, without output.
3. No reviewer agents read the scripts before the run; multi-agent runs had been turned off that day, and the registration said so. The independent check is the review of the numbers.
4. The values of `n` at the mean `R` and at L = 100 above are arithmetic on the registered output after the run, not registered items.

## Verification

* **Lean 4.36.0.** `NonlocalLensing`, 3 theorems (axioms `propext`, `Classical.choice`, `Quot.sound`): fresh build, separate kernel replay, and a control in which a module without the theorems is rejected. Replay 2026-12-09 21:34:41 UTC to 2026-12-09 21:34:52 UTC ([audit](results/nonlocal-lensing-proof-audit.txt)).
* **SymPy 1.14.0.** 8 of 8 checks as expected ([list](results/nonlocal-lensing-identities.json)).
* **Main run.** SciPy 1.18.1, NumPy 2.5.5; background and growth from the merged `nonlocal_growth.py`, unchanged; no warning.
* **Independent check.** mpmath 1.3.0 at 30 digits, importing nothing from the main script, from `nonlocal_growth.py` or from SciPy: background and growth from the merged mpmath reconstruction, its own quadrature rules, distances and transfer function. All 15 comparisons agree; the largest difference in `R` is 1.9e-08 (tolerance 10⁻⁶), and `Σ` today agrees to 1e-13 ([checks](results/nonlocal-lensing-checks.json)).
* **Run.** 2026-12-09 21:34:41 UTC to 2026-12-09 21:36:11 UTC on the research worker ([log](results/nonlocal-lensing-run.log)).

Reproduce, inside the pinned environment:

    (cd verification/python && python3 nonlocal_lensing_identities.py ../results/nonlocal-growth-identities.json ../results/nonlocal-lensing-identities.json)
    (cd verification/python && python3 nonlocal_lensing.py ../results/nonlocal-lensing-identities.json ../results/nonlocal-lensing.json)
    (cd verification/python && python3 nonlocal_lensing_checks.py ../results/nonlocal-lensing.json ../results/nonlocal-lensing-checks.json)
    (cd tool/mathlib && lake env bash verification/scripts/nonlocal_lensing_replay.sh)

Data: Planck 2018 parameter values (A&A 641, A6, Table 2) and the lensing, KiDS-1000 and DES Y3 values above, as numbers. No Euclid or DESI data.
