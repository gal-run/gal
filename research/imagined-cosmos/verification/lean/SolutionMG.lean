import Mathlib

namespace ImaginedCosmos.Census.MG

def frDensity (ρm α X : ℝ) : ℝ := ρm + α * X

theorem fr_scale_input (ρm X L : ℝ) (hX : X ≠ 0) :
    ∃ α : ℝ, frDensity ρm α X = L := by
  exact ⟨(L - ρm) / X, by unfold frDensity; field_simp; ring⟩

theorem fr_stability_sign (α : ℝ) :
    (0 < 2 * α) ↔ (0 < α) := by
  constructor <;> intro h <;> linarith

theorem mg_scale_input (c L : ℝ) (hc : 0 < c) (hL : 0 ≤ L) :
    ∃ μ : ℝ, 0 ≤ μ ∧ μ * c = L := by
  exact ⟨L / c, div_nonneg hL (le_of_lt hc), by field_simp⟩

theorem mg_higuchi_sign (m H : ℝ) (h : m ^ 2 < 2 * H ^ 2) :
    m ^ 2 - 2 * H ^ 2 < 0 := by
  linarith

theorem dgp_scale_input (κ H L : ℝ) (hκ : 0 < κ) (hH : 0 < H) (hL : 0 < L) :
    ∃ rc : ℝ, 0 < rc ∧ (3 / κ) * (H / rc) = L := by
  refine ⟨3 * H / (κ * L), by positivity, ?_⟩
  field_simp

end ImaginedCosmos.Census.MG
