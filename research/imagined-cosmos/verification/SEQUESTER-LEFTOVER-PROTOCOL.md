### What leftover does vacuum-energy sequestering force?

Registered before any proof build or numerical run. The founder chose on 2026-12-01 to start from mechanisms that stop vacuum energy from gravitating and to derive the leftover each one forces. The census (row 15) records the leftover of sequestering as finite but arbitrary. Kaloper and Padilla (arXiv:1406.0711, section 4) state that the leftover is the history average of the trace of matter, ρ_left = ⟨τ⟩/4, that its sign follows the equation of state near the turning point, that a large old universe must be spatially closed, and that the two free numbers of a solution must be picked to satisfy the constraint. They give estimates, not the value. This unit computes the value for ordinary matter and tests one causal variant of my own.

Disclosure: before registering I estimated by hand that the closed dust universe has one solution with the leftover near 0.48 of the matter density at the turning point, that the flat case has none, and that the causal variant leads to a quadratic with negative discriminant.

**A. Global sequestering with dust, radiation and curvature.** Reduced Planck units. 3H² = ρ_m + ρ_r − 3k/a² − λ, with the constraint λ = ⟨ρ_m⟩/4, the average taken with weight a³ dt from bang to crunch. Write β = λ/ρ_m and r = ρ_r/ρ_m at the turning point.
1. Lean: for flat dust the time average of a³ is M/(2λ), so the constraint reads λ = λ/2 and has no nonzero solution.
2. Numerics: for r in {0, 1e-4, 1e-2, 0.1, 1}, find every β in (0, 1+r) that satisfies the constraint, by quadrature, and confirm each by an independent integration of the Friedmann equation in conformal time (agreement of ⟨ρ_m⟩/(4λ) with 1 to 1e-8). Exact checks: the time average of (a/a_max)³ is 1/2 at β = 1 and 35/64 at β = 0, both for r = 0.
3. Lean: with one solution β, the density fractions at any epoch obey Ω_left Ω_m² (1 + r − β)³ = β Ω_k³, and the deceleration Ω_m/2 + Ω_r − Ω_left is positive.

Verdict for A: the leftover is **fixed** if every r has exactly one solution, **free** if any r has a continuum or more than one, **absent** if none. Registered expectation: fixed, negative, and such a universe never accelerates.

**B. A causal variant (mine, a toy without an action).** Replace the whole-history average by the average over the past only, so the leftover is knowable at each time, and let dust absorb the energy the changing leftover releases. Flat, dust only. Lean and SymPy: test whether any power-law expansion a ∝ tⁿ with 3n > 1 satisfies the Friedmann equation, the past-average constraint and energy conservation together. Registered expectation: none does.

No observational data are used. Neither outcome predicts the acceleration scale; the unit decides whether the census entry "arbitrary" should read "fixed, with the wrong sign".
