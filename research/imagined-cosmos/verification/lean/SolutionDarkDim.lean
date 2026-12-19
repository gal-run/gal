import Mathlib

namespace ImaginedCosmos.Census.DarkDim

noncomputable def towerMass (L : ℝ) : ℝ := L

noncomputable def dimLength (L : ℝ) : ℝ := 1 / L

theorem dd_input_free :
    ∀ l : ℝ, 0 < l → ∃ L : ℝ, 0 < L ∧ dimLength L = l := by
  intro l hl
  refine ⟨1 / l, by positivity, ?_⟩
  unfold dimLength
  rw [one_div_one_div]

theorem dd_product (L : ℝ) (hL : 0 < L) :
    dimLength L * towerMass L = 1 := by
  unfold dimLength towerMass
  field_simp [ne_of_gt hL]

theorem dd_bij :
    Set.BijOn dimLength {x | 0 < x} {y | 0 < y} := by
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp only [Set.mem_setOf_eq] at hx ⊢
    unfold dimLength
    positivity
  · intro x hx y hy hxy
    simp only [Set.mem_setOf_eq] at hx hy
    unfold dimLength at hxy
    have h1 : (1:ℝ) / x ≠ 0 := by positivity
    have h2 : x = 1 / (1 / x) := by rw [one_div_one_div]
    rw [h2, hxy, one_div_one_div]
  · intro y hy
    simp only [Set.mem_setOf_eq] at hy
    refine ⟨1 / y, by simp only [Set.mem_setOf_eq]; positivity, ?_⟩
    show dimLength (1 / y) = y
    unfold dimLength
    rw [one_div_one_div]

theorem dd_sensitivity (L e : ℝ) (hL : 0 < L) (he : -1 < e) :
    dimLength (L * (1 + e)) / dimLength L = 1 / (1 + e) := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  unfold dimLength
  field_simp [ne_of_gt hL, ne_of_gt h1e, ne_of_gt (mul_pos hL h1e)]

end ImaginedCosmos.Census.DarkDim
