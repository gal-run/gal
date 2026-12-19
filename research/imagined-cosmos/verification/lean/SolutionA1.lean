import Mathlib

namespace ImaginedCosmos.CC.A1

def lambdaEffS (κ Λ ρ Δ S : ℝ) : ℝ := Λ + κ * (ρ + Δ - S)

theorem a1_shift_independent_of_subtraction (κ Λ ρ Δ S : ℝ) :
    lambdaEffS κ Λ ρ Δ S - lambdaEffS κ Λ ρ 0 S = κ * Δ := by
  unfold lambdaEffS
  ring

theorem a1_instability_any_additive_scheme (κ Λ ρ Δ S τ : ℝ)
    (h1 : |lambdaEffS κ Λ ρ 0 S| ≤ τ) (h2 : |lambdaEffS κ Λ ρ Δ S| ≤ τ) :
    |κ * Δ| ≤ 2 * τ := by
  have h : κ * Δ = lambdaEffS κ Λ ρ Δ S - lambdaEffS κ Λ ρ 0 S := by
    unfold lambdaEffS
    ring
  rw [h]
  calc |lambdaEffS κ Λ ρ Δ S - lambdaEffS κ Λ ρ 0 S|
      ≤ |lambdaEffS κ Λ ρ Δ S| + |lambdaEffS κ Λ ρ 0 S| := abs_sub _ _
    _ ≤ τ + τ := add_le_add h2 h1
    _ = 2 * τ := by ring

theorem a1_nonadditive_counterexample :
    ∃ κ Λ ρ Δ τ : ℝ, |Λ + κ * ρ + κ ^ 2 * Δ| ≤ τ ∧ |Λ + κ * ρ| ≤ τ ∧ 2 * τ < |κ * Δ| := by
  exact ⟨1 / 2, -3 / 4, 0, 6, 1, by norm_num, by norm_num, by norm_num⟩

end ImaginedCosmos.CC.A1
