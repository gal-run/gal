# Clock vacuum determination protocol

Registered on 2026-12-01 at 13:42 Israel time, before the calculation, as private record monorepo#5379 comment 7310031732. The text below is that comment, unchanged.

## If dust and curvature are measured independently, does one clock fix the vacuum?

Registered before the calculation, 2026-12-01. The merged result says that with dust m, curvature k, horizon coupling γ and horizon length u all unknown, a clock measurement through snap only caps the vacuum term b from above. Here m and k are taken as known from independent measurements; γ > 0, u > 0 and b stay unknown. The observer measures H, q, j and s at one event.

**Conjectures to prove or refute.**
1. The three measured derivatives leave at most two values of b when q ≠ −1: b is a root of an explicit quadratic whose leading coefficient is proportional to (1+q).
2. Each admissible root (γ/u² > 0 and γ/u³ > 0) fixes γ and u uniquely.
3. The two-fold ambiguity is real: in a random sample of 2,000 admissible universes, the second root is also admissible in a nonzero fraction. I do not predict the fraction. The earlier theorem with a shared coupling confined exact matches to −1 < q < −2/3; with the coupling free I expect matches outside that band and will report the observed range of q.

Refutation: an admissible universe whose b is not a root (relative 1e-9 in 50-digit arithmetic), three distinct admissible values of b for one measurement, a root with more than one (γ, u), or no universe with two admissible roots in the sample.

**Checks.** Lean 4.36.0 with Mathlib (fresh build, kernel replay, axiom audit, missing-theorem control) for 1 and 2. An independent SymPy elimination that does not use the Lean polynomial. The 2,000-universe sample computed algebraically, with every admissible second root rebuilt into a full universe and substituted back into all three equations. Forty universes cross-checked by 60-digit integration in proper time with derivatives taken from the solution, tolerance 1e-6.

**Finite errors.** At one fiducial universe fixed now (a = 1, H = 1, m = 0.3, k = 0, b = 0.69, γ = 0.03, u = 1), report ∂b/∂θ for θ in (q, j, s, m, k, H) by differentiating the selected root, and for each θ the standard deviation that alone gives σ_b = 0.1. No new data fit is run. The registered comparison is with the snap precision already measured in the merged Pantheon fit (σ_s = 457 and 513): the route counts as observationally usable only if the required σ_s is at least that large. I expect it is not.

**Scope.** Homogeneous Li–Miao optical equation. This cannot predict the observed acceleration scale. Euclid and DESI data stay reserved.
