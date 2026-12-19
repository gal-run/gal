# Does Stenflo's boundary condition give Ω_Λ ≈ 0.67 and remove the H₀ tension?

Registered protocol: [OBSERVER-BOUNDARY-PROTOCOL.md](OBSERVER-BOUNDARY-PROTOCOL.md), with three amendments, each posted before the run it concerns. The agent started this unit on 2026-12-04 under the founder's standing directions "New-idea screening" and "Attack the cancellation". It does not predict the observed acceleration scale: it tests one published prediction of the dark-energy fraction and the consequences its author draws from it.

## Result

Stenflo (arXiv:1901.01317, 1909.01731, 2010.07743, 2302.13820, 2506.12279) proposes that the constant term in the redshift-distance relation does not belong to the dynamics. The scale factor in proper time follows matter and radiation alone; the scale factor along the past light cone carries an added constant, so distances are those of flat ΛCDM. The constant is Ω_Λ = (2/3)(π/x_c)², with x_c the particle horizon in Hubble radii (published 67.2%, later 0.671), and in the 2025 paper exactly 2/3. The acoustic angle of the microwave background is to be computed without the constant, which the papers say removes the H₀ tension: predicted ratio 1.099 (2023) and 1.093 (2025), observed 1.086 ± 0.021.

**Registered verdict: not reproduced.** The precondition P asked for six published numbers. Five are reproduced. The sixth, the 2025 paper's ratio 1.093, is not: its own formula at Ω_Λ = 2/3 gives 1.0977 (h = 0.674) and 1.0976 (h = 0.732), 0.0047 away against a limit of 0.003. By the registered rule the remaining items are descriptions, and no verdict is drawn from them.

| Published | Value | This run |
| --- | --- | --- |
| Ω_Λ with radiation (2019, 2020; 2023) | 67.2%; 0.671 | 0.6719 at h = 0.674, 0.6712 at h = 0.732 |
| x_c (2023) | 3.13 | 3.1294, 3.1311 |
| Ω_Λ without radiation | 66.3% | 0.6627 |
| Ω_Λ, radiation only | 93.1% | 0.9313 |
| Age, 2023, H₀ = 73.2 | 15.52 Gyr | 15.52 |
| Age, 2025, H₀ = 73.2 | 15.4 Gyr | 15.42 |
| Ratio of Hubble constants, 2023 | 1.099 | 1.0991 |
| Ratio of Hubble constants, 2025 | 1.093 | **1.0977** |

What the descriptions show, without the weight of a verdict:

1. **The mode number** (item 1). The 2023 condition admits every integer number n of half-wavelengths, and the paper selects n = 2 because "only the single-wavelength mode satisfies the observational constraints".

   | n | Ω_Λ, h = 0.674 | Ω_Λ, h = 0.732 | Ω_Λ without radiation |
   | --- | --- | --- | --- |
   | 1 | 0.3079 | 0.3075 | 0.3027 |
   | 2 | 0.6719 | 0.6712 | 0.6627 |
   | 3 | 0.8451 | 0.8444 | 0.8359 |
   | 4 | 0.9204 | 0.9198 | 0.9122 |

   The condition gives a ladder of fractions, and the observed one picks the rung.
2. **The Hubble constant with the theory's own matter density** (item 2). The papers insert Planck's sound horizon, 144.43 Mpc, into H₀ = c x_* θ_*/r_*. That number belongs to ω_m = 0.1430. In the theory Ω_M is fixed, so the matter density follows from h. For the 2025 constant (Ω_M = 1/3 − Ω_r):

   | Route | h | ω_m = Ω_M h² |
   | --- | --- | --- |
   | h_P: the papers' evaluation, with Planck's r_* | 0.7233 | 0.1743 |
   | h_A: the acoustic angle, with r_* computed at the theory's own density | 0.8179 | 0.2230 (r_* = 127.8 Mpc) |
   | h_B: the density the acoustic peaks measure, 0.1430 ± 0.0011 | 0.6551 (0.6526 to 0.6576) | 0.1430 |
   | distance ladder, as the papers quote it | 0.732 ± 0.013 | 0.1786 |

   h_A and h_B differ by 24.9%. With the 2023 constant the three are 0.7281, 0.8233 and 0.6594. With z_* held at 1089.92, h_A is 0.8111. The sound-horizon integral returns 144.11 Mpc at Planck's densities against 144.43, and that ratio (1.0023) multiplies every r_* here. Had P held, the registered rule would have read this as "the Hubble-constant agreement does not survive the theory's own matter density" (limit 5%). It is reported as a description: the agreement near 73 appears when a sound horizon computed for one matter density is combined with a theory that fixes another. The proper age is 13.8 Gyr at h_A and 17.2 Gyr at h_B.
3. **Exact statements** (item 3; Lean and SymPy).
   (a) For a function of distance alone the squared gradient is f′(r)²: the three Cartesian terms add up to one f′², not three (Lean `gradient_norm`). The redshift a₀/a(η₀ − r) − 1 has gradient a₀a′(η₀)/a(η₀)², that is (ȧ/a)₀, at the observer in every direction (`redshift_gradient`). The 2025 paper's eq. 12, H₀² = 3(ȧ/a)₀², adds the same radial derivative three times.
   (b) Given eq. 12, the constant is 2/3 of H₀² (`constant_two_thirds`); with d directions it would be (d − 1)/d (`constant_general`). The value 2/3 is the count of transverse directions.
   (c) With the 2020 paper's eq. 19, H_F0 = H₀√(1 − Ω_Λ), the age of the intrinsic model is 2/(3H₀√(1 − Ω_Λ)), longer than 2/(3H₀) (`intrinsic_age`, `intrinsic_age_exceeds`). At H₀ = 67.4 and Ω_Λ = 0.685 that is 17.2 Gyr. The paper's "9.7 Gyr" is 2/(3H₀) = 9.67 Gyr, the age for an expansion rate of H₀ itself.
   (d) For the metric of the 2023 paper's eq. 6, to first order in h (SymPy, from the metric): R_θθ contains −(r²∇²h + r h′)/2, and the paper's eq. 9 lacks the term −r h′/2. R_rr contains −(h″ + ∇²h)/2, so "the other components are analogous" does not hold: R^r_r − R^θ_θ = −(h″ − h′/r)/(2a²). A source that is isotropic about the observer needs h″ = h′/r, whose general solution is h = A + Br², a constant spatial curvature (`curvature_profile`). The mode sin(kr)/r that carries the boundary condition satisfies it only for k = 0. The perturbation the 2023 derivation quantizes is not a solution of the field equations it starts from.
   (e) In the unperturbed metric light obeys dr = dt/a(t), so d(1/a)/dr = ȧ/a with the a(t) of the same metric. A second function a(r) with another constant is not that metric restricted to the light cone.
4. **The record of the published values** (item 4).

   | Paper | Derivation | Fraction | Early universe | Age |
   | --- | --- | --- | --- | --- |
   | 1901.01317 (2018) | periodic in Euclidean conformal time | (2/3)(π t_H/t_c)² | Λ acts at all epochs; all dark matter baryonic | not given |
   | 1909.01731 (2019) | the same | 67.2% | Λ acts at all epochs, 93.1% in the radiation era | not given |
   | 2010.07743 (2020) | the same | 67.2% | intrinsic model without Λ; non-baryonic dark matter restored | 9.7 Gyr |
   | 2302.13820 (2023) | standing mode of a spatial perturbation, n = 2 chosen by the data | 0.671 | without Λ | 15.52 Gyr |
   | 2506.12279 (2025) | three equal gradient components at the observer | 2/3 exactly | without Λ | 15.4 Gyr |

## What this means

The number is reproduced; the route to it is not fixed. Three different derivations in five papers arrive at about two thirds. Of the two that can be checked exactly, the 2023 one quantizes a perturbation that does not solve the field equations and takes the mode number from the data, and the 2025 one counts one radial derivative three times. The formula Ω_Λ = (2/3)(π/x_c)² does return 0.672, within two standard deviations of Planck's 0.685 ± 0.007, and this unit does not explain that closeness.

The claimed removal of the H₀ tension rests on Planck's sound horizon, which assumes a matter density the theory does not have. With the theory's own density the acoustic angle gives h ≈ 0.82 and the peak heights give h ≈ 0.66. This is a description and not the registered verdict, because the 2025 ratio could not be reproduced and the rule then stops.

What this unit does not show: that distances fail (in the theory they are those of flat ΛCDM with Ω_m = 1/3, not tested here), or anything about growth, galaxy ages or the full microwave-background spectrum. I do not know how the 2025 paper obtained 1.093; one untested guess is a different Ω_Λ in the standard-cosmology integral. The proposal does not predict the acceleration scale. The project has not solved dark energy.

## Prior work

INSPIRE, 2026-12-04: the five papers are cited by one to three papers each, all by the author except Gaztañaga (arXiv:2101.07368), Escamilla-Rivera and Gamboa (arXiv:2202.06907) and Paliathanasis (arXiv:2405.20683). I found no test of the Hubble-constant claim and no recomputation of the fractions. I read the 2020, 2023 and 2025 papers in full and the abstract, derivation, numerical results and conclusions of the 2018 and 2019 papers. One may exist where I did not look.

## Deviations from the registration

1. Amendment 1, before the first run, listed the files, two constants the registration did not name, the root brackets and the seven Lean theorems. The Lean module was compiled four times while I wrote it (three failures: two imports not built on the worker, one lemma name).
2. The first run (21:07:49 UTC) stopped at the first root: SciPy refuses a relative tolerance of 4 × 10⁻¹⁶. No number had been produced. The identities script completed in that run and I saw its 19 lines. Amendment 2 raised the tolerance to 10⁻¹⁵.
3. The second run (21:08:33 UTC) completed the main script, and I read its result file in full. The check script stopped on a fault of its own helper. Amendment 3 states what I had seen, the registered verdict included, and changes one line of the check script. The third run (2026-12-04 21:09:44 UTC) is the one reported; its main result equals the second run's, since the main script did not change.
4. Hand estimates against the run. Held: h_B (0.655; run 0.6551), h_A (about 0.81; run 0.8179) and ω_m there (0.22; run 0.223), n = 1 (0.31; run 0.303 without radiation), the two ages of 3(c), and every expectation for item 3. Missed: n = 3 (0.86 by hand; run 0.836), h_P (0.733; run 0.7233, because Ω_M is 1/3 and not 0.329 and radiation is kept), and my expectation that P would hold.
5. The calibration of the sound-horizon integral passed its registered test (0.22% from Planck's value, limit 0.3%).

## Verification

* **Lean 4.36.0.** `ObserverBoundary`, 7 theorems: fresh build, separate kernel replay, and a control in which a module without the theorems is rejected. Axioms: `propext`, `Classical.choice`, `Quot.sound`. Replay 2026-12-04 21:07:56 UTC to 2026-12-04 21:08:08 UTC ([audit](results/observer-boundary-proof-audit.txt)).
* **SymPy 1.14.0** rederives 19 identities from the metric without reading the Lean module ([list](results/observer-boundary-identities.txt)).
* **Main run.** SciPy 1.18.1, 283 quadratures at relative tolerance 10⁻¹², no warning.
* **Independent check.** mpmath 1.3.0 at 30 digits, its own integrands in a different variable, sharing no code: all 38 comparisons agree, the largest difference 3.1e-14 against a tolerance of 10⁻⁷ ([checks](results/observer-boundary-checks.json)).
* **Run.** 2026-12-04 21:09:44 UTC to 2026-12-04 21:09:53 UTC on the research worker. The digests at the head of the [run log](results/observer-boundary-run.log) are those of Amendment 3.

Reproduce, inside the pinned environment:

    python3 verification/python/observer_boundary.py verification/results/observer-boundary.json
    python3 verification/python/observer_boundary_checks.py verification/results/observer-boundary.json verification/results/observer-boundary-checks.json
    python3 verification/python/observer_boundary_identities.py
    (cd tool/mathlib && lake env bash verification/scripts/observer_boundary_replay.sh)

Data: published Planck 2018 parameter values (θ_*, ω_b, ω_m, z_*, r_*) and the distance-ladder value the papers quote, as numbers only. No sky map, no Euclid or DESI data.
