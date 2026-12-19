import Mathlib.Tactic

/-! Algebra behind the sub-horizon growth equation of Deser and Woodard's 2019 nonlocal model (arXiv:1902.08075).
`F = 1 + U + f(Y)` and `V` are background values, `Φ` and `Ψ` the two potentials, `dU` the perturbation of `U`,
and `S = -4 π G a² ρ δ / k²` the source. The three hypotheses are the time-time equation, the trace-free
space-space equation and the perturbed equation of `U`, all at order `k²`. -/

namespace NonlocalGrowth

/-- The potential `Ψ` obeys `Ψ F (F + 6V) = S (F + 8V)`: the coefficient in the denominator is 6. -/
theorem newtonian_potential (F V Φ Ψ dU S : ℝ) (h1 : F * Φ - dU / 2 = S) (h2 : F * (Φ - Ψ) = dU)
    (h3 : dU = 4 * V * (Ψ - 2 * Φ)) : Ψ * (F * (F + 6 * V)) = S * (F + 8 * V) := by
  linear_combination (F + 8 * V) * h1 - (F + 4 * V) * h2 - (F / 2) * h3

/-- The other potential obeys `Φ F (F + 6V) = S (F + 4V)`. -/
theorem spatial_potential (F V Φ Ψ dU S : ℝ) (h1 : F * Φ - dU / 2 = S) (h2 : F * (Φ - Ψ) = dU)
    (h3 : dU = 4 * V * (Ψ - 2 * Φ)) : Φ * (F * (F + 6 * V)) = S * (F + 4 * V) := by
  linear_combination (F + 4 * V) * h1 - (2 * V) * h2 + (F / 2) * h3

/-- Gravitational slip: `(Ψ - Φ)(F + 6V) = 2V (Ψ + Φ)`. -/
theorem slip (F V Φ Ψ dU : ℝ) (h2 : F * (Φ - Ψ) = dU) (h3 : dU = 4 * V * (Ψ - 2 * Φ)) :
    (Ψ - Φ) * (F + 6 * V) = 2 * V * (Ψ + Φ) := by
  linear_combination -h2 - h3

/-- With the opposite sign of `dU` the denominator has `-6V`, not `2V`. -/
theorem opposite_sign (F V Φ Ψ dU S : ℝ) (h1 : F * Φ - dU / 2 = S) (h2 : F * (Φ - Ψ) = dU)
    (h3 : dU = -(4 * V * (Ψ - 2 * Φ))) : Ψ * (F * (F - 6 * V)) = S * (F - 8 * V) := by
  linear_combination (F - 8 * V) * h1 - (F - 4 * V) * h2 - (F / 2) * h3

/-- Where `F + 6V = 0` with a non-zero source and `F + 8V ≠ 0`, the three equations have no solution. -/
theorem no_solution_at_pole (F V Φ Ψ dU S : ℝ) (h1 : F * Φ - dU / 2 = S) (h2 : F * (Φ - Ψ) = dU)
    (h3 : dU = 4 * V * (Ψ - 2 * Φ)) (hp : F + 6 * V = 0) (hS : S ≠ 0) (hn : F + 8 * V ≠ 0) : False := by
  have h := newtonian_potential F V Φ Ψ dU S h1 h2 h3
  have h0 : S * (F + 8 * V) = 0 := by rw [← h, hp]; ring
  exact mul_ne_zero hS hn h0

/-- Radiation era: the scaled equation `v'' + 7 v' = 16/5` is solved by `(16/35) N + c` for every constant `c`;
stated for the first derivative `w = v'`, which is the constant `16/35`. -/
theorem early_slope : 7 * ((16 : ℝ) / 35) = 16 / 5 := by norm_num

/-- The exponents of the homogeneous solutions of the `V` equation in the radiation era are 3 and -4. -/
theorem early_exponents (l : ℝ) : l ^ 2 + l - 12 = 0 ↔ l = 3 ∨ l = -4 := by
  constructor
  · intro h
    have : (l - 3) * (l + 4) = 0 := by linear_combination h
    rcases mul_eq_zero.mp this with h1 | h1
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num

end NonlocalGrowth
