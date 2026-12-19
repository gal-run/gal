# Can the Li–Miao horizon model predict the acceleration scale at all?

Registered protocol: [HORIZON-CLOSURE-PROTOCOL.md](HORIZON-CLOSURE-PROTOCOL.md). The answer is no. This closes the model as a candidate for the project's completion condition; it does not predict the observed acceleration scale, and it is not a new observational test.

## Result

Optical equation along a past light ray: a'' = m/2 + 2 b a³ − k a + γ a/u², u = χ + R.

1. **The constraint removes no freedom.** r = a'² − (m a + b a⁴ − k a² + γ a²/u²) obeys r' = 2γ a²/u³. It is the model's radiation-like constant, one new unknown with its one equation.
2. **Nothing in the model fixes the expansion rate.** If a(χ) is a solution with (m, k, b, R), then a(χ/s) is a solution with (m/s², k/s², b/s², sR) and the same γ. The expansion rate becomes H/s, r becomes r/s², and the deceleration and every density fraction are unchanged. A rate can come only from a dimensionful input: the external vacuum b, or the dust density together with initial data.
3. **With an external vacuum the late rate is that vacuum, rescaled.** a = 1/(H u) solves the equation without dust and curvature exactly when (2 − γ) H² = 2b, and then r = −γ/(2H² u⁴).
4. **Without an external vacuum the amount of acceleration today is initial data.** Flat, H₀ = 1, with the past boundary condition that the radiation constant at a = 0 equals Ω_r = 9.0e-5. On the registered grid every (γ, Ω_m) has exactly one solution for the horizon length in [0.05, 50]. Present deceleration q₀:

| γ \ Ω_m | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3 | -2.626 | -1.884 | -1.330 | -0.885 | -0.520 | -0.216 | +0.036 | +0.240 | +0.397 |
| 0.5 | -1.803 | -1.296 | -0.903 | -0.580 | -0.308 | -0.077 | +0.118 | +0.281 | +0.410 |
| 0.7 | -1.420 | -1.018 | -0.699 | -0.432 | -0.205 | -0.009 | +0.159 | +0.301 | +0.417 |
| 1.0 | -1.109 | -0.789 | -0.530 | -0.309 | -0.118 | +0.049 | +0.194 | +0.319 | +0.423 |
| 1.5 | -0.843 | -0.592 | -0.382 | -0.201 | -0.041 | +0.100 | +0.225 | +0.335 | +0.428 |

   At fixed γ, q₀ ranges over 3.02 at γ = 0.3, 2.21 at γ = 0.5, 1.84 at γ = 0.7, 1.53 at γ = 1.0, 1.27 at γ = 1.5. The registered threshold for "still free" was 0.1; the threshold for "predictive" was 0.01 or a single admissible Ω_m. Every solution grows without bound only as u → 0, following the horizon power law, as the model requires of its future boundary.

   At γ = 0.7 and Ω_m = 0.3, for example, the horizon term is 1.55 of the critical density today and the radiation-like constant is -0.85; together they make up the 0.70 that dust leaves, and q₀ = -0.70.

So the model has the same freedom as a cosmological constant plus one coupling. The size of today's acceleration enters through Ω_m (equivalently the horizon length today) and the rate through H₀. This agrees with the census entry for holographic models ([THEORY-CENSUS.md](THEORY-CENSUS.md), row 22: "the adopted length or mass scale sets the density") and makes it exact for this action.

## Prior work

Li and Miao state that the evolution depends on the initial data a, ȧ, L and λ, that the equations force L → 0 at a → ∞, and that the λ term behaves as dark radiation (arXiv:1210.0966). The follow-up fit treats the coupling and the density fractions as free parameters (arXiv:1211.0756). The free-parameter structure is therefore implicit in the literature. What is added here is the exact scaling statement, the machine-checked first integral and de Sitter condition, and the boundary-value count on a registered grid.

## Deviations from the registration

* The registered root search bracketed sign changes only between starting points that both reach a = 0. The window between the target and the edge of that region is narrower than the grid, so that search found nothing at any grid point (first run, kept in the certificate). The search now continues the function through the edge: a universe that turns around before a = 0 counts as below the target.
* The second run still met the wrong target at some grid points: the integrator stepped over both zero crossings of the scale factor near the edge and missed the bang. The step is now bounded (0.005 in ray distance), and the run asserts that every reported solution meets the registered boundary value (worst error 1.3e-14; second integrator 2.5e-11). The second integrator now checks every solution, not five.
  The superseded second run is kept as `results/horizon-closure-superseded-run.json`; its deceleration values differ from the final ones by less than 6e-4.
* The grid runs in parallel over its 45 points.
* The registered thresholds and grid are unchanged.

## Verification

* Lean 4.36.0 with Mathlib, `lean/HorizonClosure.lean` (SHA-256 c99953489e1908dca41a3a6361aeb371cbdf0f9553f116e979607b59cfe8d1e6): fresh build, separate kernel replay and a missing-theorem control passed. Seven declarations, axioms `propext`, `Classical.choice`, `Quot.sound` only: `first_integral`, `scaled_solution`, `integral_scales`, `clock_scales`, `de_sitter_derivatives`, `de_sitter_iff`, `de_sitter_constant`.
* `python/horizon_closure_checks.py`: SymPy rederives statements 1 to 3 from the equation; SciPy solves the boundary-value problem (DOP853, relative tolerance 1e-11; LSODA as the second integrator; Radau toward the future).

Reproduce, inside the pinned environment:

    (cd tool/mathlib && lake env bash verification/scripts/horizon_closure_replay.sh)
    python3 verification/python/horizon_closure_checks.py

## What this decides

The Li–Miao horizon model cannot supply an independently specified prediction of the acceleration scale. The loop leaves it as a candidate. Its eliminations stand (a large negative external vacuum is excluded by supernova distances; a local clock cannot weigh the vacuum). No data were used here, and Euclid and DESI data stay reserved.
