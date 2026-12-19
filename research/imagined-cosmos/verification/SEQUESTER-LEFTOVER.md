# What leftover does vacuum-energy sequestering force?

Registered protocol: [SEQUESTER-LEFTOVER-PROTOCOL.md](SEQUESTER-LEFTOVER-PROTOCOL.md). First unit of the cancellation round the founder chose on 2026-12-01. It does not predict the observed acceleration scale. It shows that the one mechanism known to cancel vacuum energy exactly forces a definite leftover, and that with ordinary matter this leftover has the wrong sign.

## Result

Sequestering (Kaloper and Padilla) removes every constant vacuum energy from the gravitational equations and leaves ρ_left = ⟨τ⟩/4, the average over the whole history of the universe of the trace of the remaining matter. For dust the trace is −ρ_m, so ρ_left = −⟨ρ_m⟩/4; radiation does not contribute.

1. **A flat universe has no solution.** For flat dust with leftover −λ the time average of a³ is M/(2λ), so ⟨ρ_m⟩ = 2λ and the constraint reads λ = λ/2.
2. **A closed universe has exactly one.** Normalized at the turning point, the constraint has one solution for every radiation content tested:

| Radiation / matter at the turning point | Solutions | Leftover / matter density there | Curvature term / matter density there | Coefficient C |
| --- | --- | --- | --- | --- |
| 0 | 1 | −0.484005 | 0.5160 | 3.5230 |
| 0.0001 | 1 | −0.483978 | 0.5161 | 3.5202 |
| 0.01 | 1 | −0.481735 | 0.5283 | 3.2678 |
| 0.1 | 1 | −0.469477 | 0.6305 | 1.8729 |
| 1 | 1 | −0.440794 | 1.5592 | 0.1163 |

   For dust alone the leftover is −0.4840 of the matter density at the turning point, and curvature supplies the other 0.5160. The leftover is not a free number: the matter content fixes it.
3. **It fixes one relation among the density fractions at every epoch:** Ω_left Ω_m² = C Ω_k³ with C = β/(1 + r − β)³ from the table (both Ω_left and Ω_k are negative). With a matter fraction of 0.3 and a curvature fraction of magnitude 0.01, the leftover fraction would have magnitude 3.9e-05.
4. **Such a universe never accelerates.** Its deceleration Ω_m/2 + Ω_r − Ω_left is positive at all times.
5. **A causal variant fails outright.** If the average runs over the past only (my toy, without an action) and dust absorbs the energy the changing leftover releases, a power-law expansion a ∝ tⁿ requires ρ_left = −c ρ_m with 4c(3n − 1) = 3n + 1 and 3n = 2 − 2c, that is 8c² − 6c + 3 = 0, which has no real solution.

Registered verdict for the global mechanism: **fixed**. The registered expectations held.

## What this means

The census (row 15) calls the sequestering leftover finite but arbitrary. For the original global mechanism with ordinary matter it is neither: it is determined, negative, and small. Our universe accelerates, so under sequestering the acceleration must come from a further component, and the mechanism gives no scale for that component; its own leftover then depends on that component's entire future. Cancelling the vacuum energy and predicting the acceleration are separate problems, and this mechanism solves only the first.

## Prior work

Kaloper and Padilla (arXiv:1406.0711, section 4) state the leftover formula, that its sign follows the equation of state near the turning point (negative below w = 1/3), that an old universe must be spatially closed, and that it cannot by itself predict the late acceleration. Avelino (arXiv:1410.4555, Phys. Rev. D 90, 103523) computed closed universes filled with one fluid of constant equation of state by iteration, from w = −0.32 to 0.90 and so including dust, and plotted the leftover against the density at the turning point (his figures 5 and 6). The dust value is therefore not new. I had not read that paper when this unit was written; this paragraph was corrected on 2026-12-01. What is added here: the proof that the flat dust case is empty, the mixture of dust and radiation, the scan for uniqueness, the relation among density fractions, and the causal variant.

## Deviations from the registration

* Lean proves the flat average through an antiderivative of sin² and its endpoint values, not as an integral: the integration modules are not built in the worker's pinned Mathlib. The step from antiderivative to average is the fundamental theorem of calculus, and the numerical route confirms the value 1/2 to 1e-20.
* Runs, in order: (1) the proof failed on an unbuilt import and the symbolic check failed on an integral whose convergence condition I had not declared; (2) both passed, with linter warnings from redundant tactic fallbacks; (3) clean; (4) the same with the axiom listing added to the audit. No registered rule, grid or threshold changed.
* Uniqueness is shown by a sign scan on 240 points with the gap increasing on the whole grid, not by a proof.

## Verification

* Lean 4.36.0 with Mathlib, `lean/SequesterLeftover.lean` (SHA-256 3dfff6749188c27df07d4a4fc7680e3d60028104b0df2a2c3db5d50fe86ae104): fresh build, separate kernel replay and missing-theorem control passed. Ten declarations, axioms `propext`, `Classical.choice`, `Quot.sound` only: `flat_derivative`, `flat_friedmann`, `sin_sq_antiderivative`, `half_period_average`, `flat_no_leftover`, `turning_factor`, `turning_factor_radiation`, `fraction_relation`, `never_accelerates`, `causal_no_power_law`.
* `python/sequester_leftover_checks.py`: quadrature with 30 digits (exact checks 1/2 and 35/64), and an independent integration of the Friedmann equation in conformal time that reproduces ⟨ρ_m⟩ = 4λ at each solution (worst error 3.4e-13). SymPy rederives the factorization, the past average and the quadratic (discriminant -60).

Reproduce, inside the pinned environment:

    (cd tool/mathlib && lake env bash verification/scripts/sequester_leftover_replay.sh)
    python3 verification/python/sequester_leftover_checks.py

No observational data were used.
