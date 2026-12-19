# What one clock can say about the vacuum

Registered protocol: [CLOCK-BOUND-PROTOCOL.md](CLOCK-BOUND-PROTOCOL.md). This does not predict the observed acceleration scale. It decides what a single local clock measurement can and cannot say about the vacuum term in the homogeneous Li–Miao horizon model.

## Result

The optical equation along a light ray is

    a'' = m/2 + 2 b a³ − k a + γ a/u²,    u = χ + R,

with dust m, curvature k, horizon coupling γ > 0, horizon length u > 0 and vacuum term b = ρ_ext/(3 M_P²). The earlier local test ([CURVED-OPTICS.md](CURVED-OPTICS.md)) compared two universes that share m, k and γ. Here all five quantities are unknown, and a freely falling observer measures the expansion H, deceleration q, jerk j and snap s at one event.

Dust and curvature drop out of one combination of the third and fourth derivatives, which gives an exact identity:

    b/H² = B − γ (aH(1+q) + 3/u) / (6 a⁴ H⁴ u³),    B = (s + 6j − 6q + qj)/12.

For an expanding observer with q > −1 the last term is positive, so

    b/H² < B

for every positive coupling, every horizon length, and every dust and curvature. Every value below B is attained by some positive γ and u with real m and k (the dust is not required to be nonnegative in this existence statement). In flat matter-plus-constant cosmology B equals Ω_Λ exactly.

Consequences:

* A clock jet through snap gives a ceiling on the vacuum term and no floor. It cannot exclude any negative vacuum value in this family, at any precision. The large negative electroweak benchmark always satisfies it.
* The earlier snap separation applies only when dust, curvature and coupling are fixed by independent measurements. Without them, four measured numbers face five unknowns.
* For q ≤ −1 the identity still holds but the sign of the horizon term is no longer fixed, so there is no bound.

## Finite errors

B is linear in s and bilinear in q and j. The exact change under measurement shifts is

    ΔB = ((j−6) Δq + (q+6) Δj + Δs + Δq Δj)/12,

so σ_B² = ∇Bᵀ Σ ∇B + (σ_q² σ_j² + cov(q,j)²)/144 with ∇B = ((j−6)/12, (q+6)/12, 1/12), and the 95% one-sided ceiling is B + 1.645 σ_B. Near the concordance values, σ_s = 1.2 alone or σ_j = 0.22 alone already gives σ_B = 0.1.

## Observation

Fourth-order cosmographic series in y = z/(1+z), original Pantheon catalogue (1,048 supernovae, CMB-frame redshifts), released statistical plus systematic covariance, magnitude offset marginalized analytically. The registered rule calls the measurement informative only if σ_B ≤ 0.1. All three registered variants are reported.

| Variant | q | j | s | B | σ_B | Shortfall |
| --- | --- | --- | --- | --- | --- | --- |
| Fourth order, all supernovae | −1.66 ± 0.52 | 35.0 ± 14.8 | 857 ± 457 | 84.9 | 42.21 | ×422.1 |
| Snap fixed at that best fit | −1.66 ± 0.09 | 35.0 ± 0.3 | fixed | 84.9 | 0.19 | ×1.9 |
| Fourth order, z < 0.8 | −1.33 ± 0.68 | 25.0 ± 19.0 | 565 ± 513 | 57.5 | 49.11 | ×491.1 |

None is informative. The free fits are several hundred times short of the registered precision, and their best-fit deceleration lies below −1, where the bound does not apply. The fourth-order series in y is poorly conditioned over the Pantheon redshift range: the best-fit jerk and snap are far from any smooth expansion history and their errors are strongly correlated. The second row is conditional on a fixed snap and is not a measurement of B. Supernova distances at this order therefore place no useful ceiling on the vacuum term through this route.

## Deviations from the registration

* The distance series assumes spatial flatness. The registration said no dark-energy model would be assumed and did not state this. With curvature free, distances at third order measure j + Ω_k rather than j, which weakens the result further.
* The numerical check first ran with 40 digits and a differentiation step of 1e-4. It found no violation in 240 universes, and a worst equality error of 3.4e-6 against the registered 1e-6, in universes with snap of order −100. It was rerun with 60 digits and step 1e-8, tolerance unchanged: worst equality error 3.4e-14, 169 of 240 universes with q > −1 and no violations.

## Verification

* Lean 4.36.0 with Mathlib, `lean/ClockBound.lean` (SHA-256 223bfc757f8438b81a4e8ba781eb50db652cc223e4e4c57e3048790e448b7c04): fresh build, separate kernel replay and a missing-theorem control passed. Nine declarations, axioms `propext`, `Classical.choice`, `Quot.sound` only. `clock_bound` is the inequality, `vacuum_formula` the identity, `attained` and `every_lower_value` the existence statements, `radial_from_clock` and `cosmographic_substitution` the conversion from clock derivatives to radial derivatives (the fourth-order conversion is `TidalDerivatives.fourth_from_clock_derivatives`).
* `python/clock_bound_checks.py`: SymPy rederives the identity by differentiating the equation along the ray and solving for m, k and b, and checks the flat matter-plus-constant limit from its Friedmann equation. A multiprecision integration of 240 random universes in proper time (both curvature signs, 132 with negative and 108 with positive vacuum) takes the clock derivatives from the integrated solution.
* `python/clock_cosmography.py`: derives the distance series from the Taylor expansion of a(t) and runs the three fits.

Reproduce, inside the pinned environment:

    (cd tool/mathlib && lake env bash verification/scripts/clock_replay.sh)
    python3 verification/python/clock_bound_checks.py
    python3 verification/python/clock_cosmography.py

## What remains open

An independent prediction of the acceleration scale. For this model, a local test of the vacuum needs dust, curvature and coupling from independent measurements, or clock derivatives beyond snap: each further derivative adds one equation, so the fifth and sixth close the system and the seventh would test it. Euclid and DESI data were not used.

The cumulative paper carries this result as its final section, "Can one falling clock weigh the vacuum?", on page 303 of `whitepaper/mono-whitepaper.pdf` (audit in `results/clock-paper-audit.json`).
