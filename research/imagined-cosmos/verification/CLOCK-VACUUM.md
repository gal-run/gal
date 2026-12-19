# One clock, known matter: two candidate vacua

Registered protocol: [CLOCK-VACUUM-PROTOCOL.md](CLOCK-VACUUM-PROTOCOL.md). This does not predict the observed acceleration scale. It follows [CLOCK-BOUND.md](CLOCK-BOUND.md), where a clock measurement with everything unknown only capped the vacuum term from above.

## Result

In the optical equation a'' = m/2 + 2 b a³ − k a + γ a/u², let the dust m and curvature k be known from independent measurements, and let a freely falling observer measure H, q, j and s at one event. The coupling γ > 0, the horizon length u > 0 and the vacuum term b are unknown.

The second and third derivatives give the two horizon moments as affine functions of b,

    a γ/u² = w − m/2 + k a − 2a³ b,
    2a² γ/u³ = 4a³ v b + v (w − m/2 + k a) − a k v − a j₃,

where v, w, j₃ and s₄ are the radial derivatives fixed by the clock. Substituting both into the fourth derivative leaves a quadratic in b whose leading coefficient is proportional to (1+q). For q ≠ −1:

* The vacuum term takes at most two values. Three universes with the same dust, curvature and clock measurement cannot have three different vacuum terms, whatever their couplings and horizon lengths.
* Each admissible root (both moments positive) fixes the horizon length and the coupling uniquely (u is the ratio of the two moments), and every pair of positive moments is realized.
* The ambiguity is real. In 2,000 random admissible universes the second root was also admissible in 667 (33.4%): a different universe with the same dust, curvature, expansion, deceleration, jerk and snap, and a different vacuum energy, coupling and horizon length. Of these, 83 had −1 < q < −2/3 and 584 lay outside that band, with q between −0.996 and 35.5. The earlier band applies only when the coupling is shared; with the coupling free the two-fold ambiguity is widespread. No universe in the sample with q below −1 had a second admissible root; that is an observation, not a theorem.

So independent knowledge of dust and curvature turns the one-sided ceiling into a determination of the vacuum term up to a two-fold choice. A fifth clock derivative, or an independent value of the coupling, is needed to choose.

## Finite errors at the registered fiducial

Fiducial: a = 1, H = 1, m = 0.3, k = 0, b = 0.69, γ = 0.03, u = 1, which gives q = −0.56, j = 0.99, s = −0.2592. The quadratic has roots 0.69 and 0.705. The second is not admissible: both horizon moments vanish there, because the registered horizon length equals the Hubble radius, u = 1/(aH). The roots are close, which enlarges the sensitivities below.

| Quantity | ∂b/∂θ | σ_θ that alone gives σ_b = 0.1 |
| --- | --- | --- |
| q | −4.69 | 0.021 |
| j | 0.568 | 0.176 |
| s | −0.568 | 0.176 |
| m | 3.53 | 0.028 |
| k | −3.41 | 0.029 |
| H | −0.740 | 0.135 |

The registered comparison: the route is observationally usable only if the required snap precision is no tighter than what the merged Pantheon fit achieved (σ_s = 457 and 513). The required σ_s is 0.176, a shortfall of about 2,600. It is not usable with present supernova cosmography, as expected. No new data fit was run.

## Deviations from the registration

* The independent check first asserted that its leading coefficient carries H³. The SymPy elimination normalizes the polynomial differently and gives 64 H² a¹⁰ (1+q). The registered statement is proportionality to (1+q); the assertion was corrected to test exactly that. No tolerance was changed.
* The registration did not anticipate that the fiducial's second root would be the degenerate zero-coupling point. It is reported as found.

## Verification

* Lean 4.36.0 with Mathlib, `lean/ClockVacuum.lean` (SHA-256 45788d461162d953c6acb7e4513999f6561e1e6626e623d76fe613199f858ca2): fresh build, separate kernel replay and a missing-theorem control passed. Eight declarations, axioms `propext`, `Classical.choice`, `Quot.sound` only. `at_most_two_vacua` is the main theorem; `vacuum_is_root`, `quadratic_form` and `leading_clock` build the quadratic; `horizon_unique` and `horizon_exists` reconstruct the coupling and length.
* `python/clock_vacuum_checks.py`: an independent SymPy elimination (degree 2, leading coefficient proportional to 1+q); the 2,000-universe sample in 50-digit arithmetic (largest root error 8.6e-47 against the registered 1e-9; every admissible second root rebuilt into a full universe and substituted back, largest residual 2.1e-44); 40 universes integrated in proper time at 60 digits with derivatives taken from the solution (largest root error 1.0e-13 against 1e-6); the forecast.

Reproduce, inside the pinned environment:

    (cd tool/mathlib && lake env bash verification/scripts/clock_vacuum_replay.sh)
    python3 verification/python/clock_vacuum_checks.py

## What remains open

An independent prediction of the acceleration scale. Within this model: which of the two vacua a fifth derivative selects, and whether any permitted data reach the required precision. Euclid and DESI data were not used.
