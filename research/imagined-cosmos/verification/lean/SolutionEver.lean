import Mathlib

namespace ImaginedCosmos.Census.Ever

noncomputable def everRho (V : ℝ) : ℝ := 1 / Real.sqrt V

theorem ever_free :
    ∀ rho : ℝ, 0 < rho → ∃ V : ℝ, 0 < V ∧ everRho V = rho := by
  intro rho hrho
  refine ⟨1 / rho ^ 2, by positivity, ?_⟩
  unfold everRho
  have h1 : Real.sqrt (1 / rho ^ 2) = 1 / rho := by
    rw [Real.sqrt_div (by norm_num), Real.sqrt_one, Real.sqrt_sq (le_of_lt hrho)]
  rw [h1]
  field_simp [ne_of_gt hrho]

theorem ever_bij :
    Set.BijOn everRho {x | 0 < x} {y | 0 < y} := by
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp only [Set.mem_setOf_eq] at hx ⊢
    unfold everRho
    positivity
  · intro x hx y hy hxy
    simp only [Set.mem_setOf_eq] at hx hy
    unfold everRho at hxy
    have h1 : Real.sqrt x = Real.sqrt y := by
      have hsx : (0:ℝ) < Real.sqrt x := Real.sqrt_pos_of_pos hx
      have hsy : (0:ℝ) < Real.sqrt y := Real.sqrt_pos_of_pos hy
      field_simp [ne_of_gt hsx, ne_of_gt hsy] at hxy
      linarith [hxy]
    exact (Real.sqrt_inj (le_of_lt hx) (le_of_lt hy)).mp h1
  · intro y hy
    simp only [Set.mem_setOf_eq] at hy
    refine ⟨1 / y ^ 2, by simp only [Set.mem_setOf_eq]; positivity, ?_⟩
    unfold everRho
    have h1 : Real.sqrt (1 / y ^ 2) = 1 / y := by
      rw [Real.sqrt_div (by norm_num), Real.sqrt_one, Real.sqrt_sq (le_of_lt hy)]
    rw [h1]
    field_simp [ne_of_gt hy]

theorem ever_sensitivity (V e : ℝ) (hV : 0 < V) (he : -1 < e) :
    everRho (V * (1 + e)) / everRho V = 1 / Real.sqrt (1 + e) := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  unfold everRho
  rw [Real.sqrt_mul (le_of_lt hV)]
  field_simp [ne_of_gt (Real.sqrt_pos_of_pos hV),
    ne_of_gt (Real.sqrt_pos_of_pos (mul_pos hV h1e)),
    ne_of_gt (Real.sqrt_pos_of_pos h1e)]

theorem ever_age_input (T : ℝ) (hT : 0 < T) :
    everRho (T ^ 4) = 1 / T ^ 2 := by
  unfold everRho
  have h1 : Real.sqrt (T ^ 4) = T ^ 2 := by
    rw [show T ^ 4 = (T ^ 2) ^ 2 by ring, Real.sqrt_sq (by positivity)]
  rw [h1]

end ImaginedCosmos.Census.Ever
