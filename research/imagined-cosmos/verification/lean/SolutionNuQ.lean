import Mathlib

namespace ImaginedCosmos.Census.NuQ

noncomputable def rhoNuQ (c m1 : ℝ) : ℝ := c * m1 ^ 4

def Eobs : ℝ := 2.24

theorem nuq_coef_free (m1 : ℝ) (hm1 : 0 < m1) :
    ∀ rho : ℝ, 0 < rho → ∃ c : ℝ, 0 < c ∧ rhoNuQ c m1 = rho := by
  intro rho hrho
  refine ⟨rho / m1 ^ 4, div_pos hrho (pow_pos hm1 4), ?_⟩
  unfold rhoNuQ
  rw [div_mul_cancel₀ rho (ne_of_gt (pow_pos hm1 4))]

theorem nuq_fixed_predicts (m1 : ℝ) (hm1 : 0 ≤ m1)
    (h : rhoNuQ 1 m1 = Eobs ^ 4) : m1 = Eobs := by
  unfold rhoNuQ at h
  rw [one_mul] at h
  have hE : (0:ℝ) ≤ Eobs := by unfold Eobs; norm_num
  exact (pow_left_inj₀ hm1 hE (by norm_num : (4:ℕ) ≠ 0)).mp h

theorem nuq_m1_input :
    Set.BijOn (fun m1 : ℝ => rhoNuQ 1 m1) {x | 0 ≤ x} {y | 0 ≤ y} := by
  have hfun : ∀ x : ℝ, rhoNuQ 1 x = x ^ 4 := by
    intro x; unfold rhoNuQ; rw [one_mul]
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp only [Set.mem_setOf_eq] at hx ⊢
    rw [hfun x]
    positivity
  · intro x hx y hy hxy
    simp only [Set.mem_setOf_eq] at hx hy
    have hxy2 : x ^ 4 = y ^ 4 := by
      rw [← hfun x, ← hfun y]; exact hxy
    exact (pow_left_inj₀ hx hy (by norm_num : (4:ℕ) ≠ 0)).mp hxy2
  · intro y hy
    simp only [Set.mem_setOf_eq] at hy
    refine ⟨Real.sqrt (Real.sqrt y), Real.sqrt_nonneg _, ?_⟩
    show rhoNuQ 1 (Real.sqrt (Real.sqrt y)) = y
    rw [hfun]
    have h1 : (Real.sqrt (Real.sqrt y)) ^ 2 = Real.sqrt y :=
      Real.sq_sqrt (Real.sqrt_nonneg y)
    calc (Real.sqrt (Real.sqrt y)) ^ 4
        = ((Real.sqrt (Real.sqrt y)) ^ 2) ^ 2 := by ring
      _ = (Real.sqrt y) ^ 2 := by rw [h1]
      _ = y := Real.sq_sqrt hy

theorem nuq_a1_reapplies (m1 Δ : ℝ) (κ τ : ℝ)
    (hκ : 0 < κ) (hΔ : 2 * τ < |κ * Δ|) :
    ∀ bare : ℝ, |bare + rhoNuQ 1 m1 + κ * Δ| ≤ τ →
      bare ∈ Set.Icc (-(rhoNuQ 1 m1) - κ * Δ - τ) (-(rhoNuQ 1 m1) - κ * Δ + τ) := by
  intro bare hb
  obtain ⟨h1, h2⟩ := abs_le.mp hb
  rw [Set.mem_Icc]
  constructor <;> linarith

end ImaginedCosmos.Census.NuQ
