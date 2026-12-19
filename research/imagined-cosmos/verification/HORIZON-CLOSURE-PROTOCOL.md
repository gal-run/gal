# Horizon closure protocol

Registered on 2026-12-01 at 14:26 Israel time, before any proof build or numerical run, as private record monorepo#5381 comment 7311142841. The text below is that comment, unchanged.

## Can the Li–Miao horizon model predict the acceleration scale at all?

Registered 2026-12-01, before any proof build or numerical run. Disclosure: I worked the algebra of statements 1 to 3 by hand before writing this; nothing has been checked by Lean, SymPy or any integration. I have not computed anything for statement 4 and do not know its outcome.

**Why.** The clock results (#5378 to #5381) treated the expansion rate as free data. This test asks whether the model's own first integral and boundary conditions remove that freedom. If they do not, the model cannot meet the project's completion condition and the loop leaves it.

**Setting.** Optical equation a'' = m/2 + 2b a³ − k a + γ a/u² along a past light ray, u = χ + R, with dust m, curvature k, external vacuum b, coupling γ > 0.

**Statements to prove or refute.**
1. *First integral.* r := a'² − (m a + b a⁴ − k a² + γ a²/u²) obeys r' = 2γ a²/u³. So the constraint equation brings one new unknown (the model's radiation-like constant) with its one equation and removes no freedom.
2. *Scaling.* If a(χ) solves the equation with (m, k, b, R), then a(χ/s) solves it with (m/s², k/s², b/s², sR) and the same γ, for every s > 0; the expansion rate becomes H/s, r becomes r/s², and q, j, the snap and every density fraction are unchanged. So nothing in the model fixes H except a dimensionful input.
3. *With an external vacuum.* a = 1/(H u) is an exact solution with m = k = 0 if and only if (2 − γ) H² = 2b, with r = −γ/(2H² u⁴). The late-time rate is then the external vacuum rescaled, not predicted.
4. *Without an external vacuum (b = 0, flat), after the boundary conditions the model supplies.* Units H₀ = 1, a₀ = 1. Unknowns: γ, m = Ω_m, u₀. Past boundary condition: a'² at a = 0 (the radiation constant) equals Ω_r = 9.0e-5. Grid: γ ∈ {0.3, 0.5, 0.7, 1.0, 1.5}, Ω_m ∈ {0.1, 0.2, …, 0.9}; for each, find every u₀ ∈ [0.05, 50] that meets the condition (root search on 400 log-spaced starting points) and report q₀ = 1 − Ω_m/2 − γ/u₀². Also integrate each solution toward the future and report whether a grows without bound only as u → 0.
   *Prediction:* at fixed γ the present deceleration q₀ still varies with Ω_m (range over the grid above 0.1 for every γ that has solutions at two or more grid points), so the amount of acceleration today is initial data. *The model would instead be predictive, and I would say so,* if for some γ the boundary conditions admit solutions at only one grid value of Ω_m, or q₀ varies by less than 0.01 across the grid.

**Checks.** Lean 4.36.0 with Mathlib for 1 to 3 (fresh build, kernel replay, axiom audit, missing-theorem control). Independent SymPy derivation of 1 to 3. Statement 4 by SciPy integration (relative tolerance 1e-11) with a second integrator as a cross-check on five grid points; numbers reported as found, including grid points with no solution or several.

**Scope.** No observational data are used. Euclid and DESI data stay reserved. Whatever the outcome, this does not predict the observed acceleration scale; it decides whether this model could.
