# Does Barrow and Shaw's causal variation of Λ predict the curvature we measure?

Registered protocol: [CAUSAL-VARIATION-CURVATURE-PROTOCOL.md](CAUSAL-VARIATION-CURVATURE-PROTOCOL.md), with one amendment, both posted before the first run. The agent started this unit on 2026-12-04 under the founder's standing directions "New-idea screening" and "Attack the cancellation", after his message "We need to break this mystery". It tests one published prediction and does not predict the acceleration scale.

## Result

Barrow and Shaw (Phys. Rev. Lett. 106, 101302, arXiv:1007.3086; Phys. Rev. D 83, 043518, arXiv:1010.4262; Gen. Rel. Grav. 43, 2555, arXiv:1105.3105) promote Λ to a field and vary the action only over the observer's causal past. The extra equation makes Λ of order the inverse square of the age, and ties its value to the spatial curvature inside the past light cone. Given the measured Λ, the theory therefore predicts the curvature: Ω_k0 = −0.0055 (−0.0056 in the long paper) for ζ_b = 1/2, where ζ_b is a number from the structure of the nucleon that the authors estimate as 1/2 "to within ±30% or so". They call it falsifiable and name Planck with baryon acoustic oscillations as the test.

**Registered verdict: disfavoured by the measured curvature over the authors' range of ζ_b.**

* **The published number is reproduced.** With Ω_Λ = 0.73, Ω_b = 0.0423, 2.725 K and ζ_b = 1/2 the equation gives Ω_k0 = -0.00554 at h = 0.704 (limit 0.0003 from −0.0055 or −0.0056). At h = 0.68 and 0.72 it is -0.00554 and -0.00554; without radiation -0.00543.
* **The prediction at the Planck 2018 values** (Ω_Λ = 0.6847, Ω_b = 0.0493) **and its distance from the measurements:**

  | ζ_b | Predicted Ω_k0 | From Planck + BAO, 0.0007 ± 0.0019 | From Planck alone, −0.0106 ± 0.0065 |
  | --- | --- | --- | --- |
  | 0.35 | -0.00446 | 2.7 σ | 0.9 σ |
  | 0.50 | -0.00637 | 3.7 σ | 0.7 σ |
  | 0.65 | -0.00827 | 4.7 σ | 0.4 σ |

  The prediction stays within two standard deviations of the Planck + BAO value only for ζ_b below 0.243, half the authors' estimate and outside their range.
* **Planck alone does not disfavour it.** The microwave background by itself prefers a closed universe, and the prediction lies within one standard deviation of that value. The verdict rests on the combination with baryon acoustic oscillations, which is the test the authors named.
* **The published response function is correct.** 𝒜 = δ ln a/δΛ at fixed conformal time, compared with a finite difference of two integrated backgrounds (Planck background, curvature at ζ_b = 1/2):

  | a | Formula | Finite difference | Relative difference |
  | --- | --- | --- | --- |
  | 0.1 | 1.4750e-04 | 1.4750e-04 | 3.5e-10 |
  | 0.3 | 3.9388e-03 | 3.9388e-03 | 7.2e-11 |
  | 0.5 | 1.7263e-02 | 1.7263e-02 | 6.3e-11 |
  | 0.8 | 5.9574e-02 | 5.9574e-02 | 7.9e-11 |
  | 1.0 | 9.9833e-02 | 9.9833e-02 | 1.2e-10 |

* **Dependence on Ω_Λ** (Planck Ω_b and Ω_r, ζ_b = 1/2):

  | Ω_Λ | Ω_k0 | −2Ω_k0/(ζ_bΩ_b0) |
  | --- | --- | --- |
  | 0.50 | -0.00612 | 0.4964 |
  | 0.55 | -0.00617 | 0.5008 |
  | 0.60 | -0.00623 | 0.5058 |
  | 0.65 | -0.00631 | 0.5117 |
  | 0.70 | -0.00640 | 0.5189 |
  | 0.75 | -0.00651 | 0.5279 |
  | 0.80 | -0.00665 | 0.5395 |
  | 0.85 | -0.00685 | 0.5556 |
  | 0.90 | -0.00716 | 0.5806 |

  For matter alone the ratio of the two integrals is exactly 7/90, so −Ω_k0 = (7/30) ζ_bΩ_b0; the run returns 0.077777777777778.

## What this means

This is a clean case: a mechanism for Λ with one published, falsifiable number, and the data it named. The number is reproduced, the mathematics behind it checks, and the measurement the authors asked for has since come in about 3.7 standard deviations away at their central ζ_b and 2.7 at the favourable end of their range. The proposal survives only if ζ_b is below 0.24.

What this unit does not show. ζ_b is a hadronic quantity: the authors' 1/2 comes from the chiral bag model, and a calculation of the nucleon's on-shell Lagrangian density from QCD could move it; I did not assess one. The Planck + BAO curvature assumes ΛCDM with free curvature, which is the right comparison because the theory's history is indistinguishable from general relativity with a constant Λ, but it inherits the tension between Planck alone (closed at about 1.6 σ with lensing) and the combination. Later BAO data (DESI) are reserved and not used. The mechanism gives Λ of order t_U⁻², and its exact value needs the curvature as an input, so it does not predict the acceleration scale by itself. The project has not solved dark energy.

## Prior work

INSPIRE, 2026-12-04: 63 and 68 papers cite the first and third paper (125 distinct). I read every title and the citing passages of three (arXiv:1604.01410, 2003.04935, 2207.06547): they cite the prediction as a reason to measure curvature and do not recompute or test it. I read arXiv:1105.3105 in full and the abstract, the Λ equation, the ζ_b estimate, the prediction and the conclusions of the other two. A test may exist where I did not look.

## Deviations from the registration

1. Amendment 1, before the first run, listed the files and recorded a review of the unrun scripts by three independent reviewers. It states five points the registration left open: the fallback of item 3 is a separate step (not needed: item 3 agrees); the points of item 3 are scale factors on the Planck background; item 4 uses the Planck Ω_b and Ω_r; the verdict's condition over the range of ζ_b is tested through the largest admissible ζ_b; and the matter-only ratio is an unregistered test of the quadrature.
2. One run. No script was changed after the digests were posted, and nothing was rerun.
3. Hand estimates against the run. Held: the published value reproduced, item 3, and the first verdict. Close: about −0.007 at the Planck values (run -0.0064; about 4 σ by hand, 3.7 in the run); about −0.005 and 3 σ at ζ_b = 0.35 (run -0.0045, 2.7). Wrong: I wrote that the prediction "grows as Ω_Λ falls"; at fixed Ω_b it grows slowly as Ω_Λ rises (table above), and the larger value at the Planck inputs comes from the larger Ω_b.
4. A second review of the same scripts, delayed by an outage of the reviewing service, reported after the run. It agrees with the first and adds that the classical action printed in arXiv:1105.3105 has a curvature term three times smaller than its own eq. 3 and the long paper require. The script uses eq. 3, which reproduces the published number.
5. The first reviewing attempt and the run are separated by about two and a half hours in which nothing ran.

## Verification

* **Lean 4.36.0.** `CausalVariationCurvature`, 5 theorems: fresh build, separate kernel replay, and a control in which a module without the theorems is rejected. Replay 2026-12-04 23:55:27 UTC to 2026-12-04 23:55:38 UTC ([audit](results/causal-variation-curvature-proof-audit.txt)).
* **SymPy 1.14.0** rederives 12 identities, including the response of the scale factor to Λ, the changes of variable and the exact matter-only integrals ([list](results/causal-variation-curvature-identities.txt)).
* **Main run.** SciPy 1.18.1, 40565 quadratures, no warning.
* **Independent check.** mpmath 1.3.0 at 30 digits, another variable (u = a^(1/4)), its own Gauss–Legendre nodes and a fixed-point iteration, sharing no code: all 25 comparisons agree, every Ω_k0 to 1.4e-16 (tolerance 10⁻⁶); its 12-panel and 18-panel results differ by 6.163e-32 ([checks](results/causal-variation-curvature-checks.json)).
* **Run.** 2026-12-04 23:55:17 UTC to 2026-12-04 23:56:48 UTC on the research worker. The digests at the head of the [run log](results/causal-variation-curvature-run.log) are those of Amendment 1.

Reproduce, inside the pinned environment:

    python3 verification/python/causal_variation_curvature.py verification/results/causal-variation-curvature.json
    python3 verification/python/causal_variation_curvature_checks.py verification/results/causal-variation-curvature.json verification/results/causal-variation-curvature-checks.json
    python3 verification/python/causal_variation_curvature_identities.py
    (cd tool/mathlib && lake env bash verification/scripts/causal_variation_curvature_replay.sh)

Data: published Planck 2018 parameter values and curvature constraints (A&A 641, A6), as numbers only. No Euclid or DESI data.
