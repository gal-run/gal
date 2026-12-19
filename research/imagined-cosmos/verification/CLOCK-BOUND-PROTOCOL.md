# Clock bound protocol

Registered on 2026-12-01 at 13:13 Israel time, before the calculation, as private record monorepo#5378 comment 7309335811. The text below is that comment, unchanged.

## Can a free-fall clock measure the vacuum when nothing else is known?

Registered before the calculation, 2026-12-01. It follows the local snap theorem in this PR, which compared two universes that share dust, curvature and coupling and match exactly at lower order. A real observer has one universe, measurement errors, and no independent knowledge of those shared quantities.

**Question.** In the homogeneous Li–Miao optical equation a'' = m/2 + 2b a³ − k a + γ a/u², take the dust m, curvature k, coupling γ>0, horizon length u>0 and vacuum b all as unknown. An observer measures expansion H, deceleration q, jerk j and snap s at one event, with a joint covariance. Which values of b are compatible?

**Conjecture to prove or refute.** Counting gives four measured numbers against five unknowns, so b is not determined. I expect a one-sided statement: for H>0 and q>−1, b/H² ≤ B := (s + 6j − 6q + qj)/12, with every smaller value attained by some real m, k and positive γ, u. If this holds, a clock jet through snap can never exclude a negative vacuum shift in this family at any precision, and the earlier local test applies only when m, k and γ are fixed independently. The conjecture is refuted if Lean or the independent check finds an admissible parameter set with b/H² > B, or a value below B that is not attained.

**Checks.** (1) Lean 4.36.0 with Mathlib, fresh build, kernel replay, axiom audit and a missing-theorem control. (2) Independent SymPy derivation that applies d/dχ = −a d/dτ to the equation without using the Lean expressions, and the flat ΛCDM limit, where B must equal Ω_Λ. (3) Numerical integration of at least 200 random admissible universes (both curvature signs, positive and negative b), with proper-time derivatives taken from the integrated solution, testing b/H² ≤ B to relative 1e-6.

**Finite errors.** σ_B² = ∇Bᵀ Σ ∇B with ∇B = ((j−6)/12, (q+6)/12, 1/12) in (q, j, s), plus the second-order term for the qj product. The 95% one-sided limit is B + 1.645 σ_B.

**Observation.** Fit a fourth-order cosmographic luminosity-distance series in y = z/(1+z) to the original Pantheon catalogue already in the repository (all 1,048 supernovae, absolute magnitude marginalized analytically, flat priors, the released covariance if it is in the repository inputs and the diagonal errors otherwise, stated). No dark-energy model is assumed. Report B, σ_B and the limit. The measurement counts as informative only if σ_B ≤ 0.1; otherwise I report the precision shortfall as a factor. Series truncation is a known systematic: I will also report the third-order fit with s fixed by the fourth-order best fit, and the result for z < 0.8 only, and I will not choose among them after seeing the numbers. Euclid and DESI data stay reserved and are not used.

**Scope.** This cannot predict the observed acceleration scale. It decides what one local clock measurement can and cannot say about the vacuum in this model family.
