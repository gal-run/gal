import Mathlib

namespace ImaginedCosmos.Census.Mono

noncomputable def seesawRho (m Mp : ℝ) : ℝ := m ^ 6 / Mp ^ 2

theorem mono_free (Mp : ℝ) (hMp : 0 < Mp) :
    ∀ rho : ℝ, 0 < rho → ∃ m : ℝ, 0 < m ∧ seesawRho m Mp = rho := by
  intro rho hrho
  have hy : 0 < rho * Mp ^ 2 := mul_pos hrho (pow_pos hMp 2)
  refine ⟨(rho * Mp ^ 2) ^ ((1:ℝ)/6), Real.rpow_pos_of_pos hy _, ?_⟩
  unfold seesawRho
  have h6 : ((rho * Mp ^ 2) ^ ((1:ℝ)/6)) ^ 6 = rho * Mp ^ 2 := by
    rw [← Real.rpow_natCast ((rho * Mp ^ 2) ^ ((1:ℝ)/6)) 6,
      ← Real.rpow_mul (le_of_lt hy)]
    norm_num
  rw [h6]
  field_simp [ne_of_gt (pow_pos hMp 2)]

theorem mono_ratio (m Mp e : ℝ) (hm : 0 < m) (hMp : 0 < Mp) (he : -1 < e) :
    seesawRho (m * (1 + e)) Mp / seesawRho m Mp = (1 + e) ^ 6 := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  unfold seesawRho
  field_simp [ne_of_gt (pow_pos hMp 2), ne_of_gt (pow_pos hm 6)]

theorem mono_bij (Mp : ℝ) (hMp : 0 < Mp) :
    Set.BijOn (fun m : ℝ => seesawRho m Mp) {x | 0 < x} {y | 0 < y} := by
  have hfun : ∀ x : ℝ, seesawRho x Mp = x ^ 6 / Mp ^ 2 := fun x => rfl
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp only [Set.mem_setOf_eq] at hx ⊢
    rw [hfun]
    positivity
  · intro x hx y hy hxy
    simp only [Set.mem_setOf_eq] at hx hy
    have hxy2 : x ^ 6 / Mp ^ 2 = y ^ 6 / Mp ^ 2 := by
      rw [← hfun x, ← hfun y]; exact hxy
    have h2 : x ^ 6 = y ^ 6 := by
      have hMp2 : (0:ℝ) < Mp ^ 2 := pow_pos hMp 2
      have h4 : x ^ 6 * Mp ^ 2 = y ^ 6 * Mp ^ 2 := (div_eq_div_iff (ne_of_gt hMp2) (ne_of_gt hMp2)).mp hxy2
      exact mul_right_cancel₀ (ne_of_gt hMp2) h4
    exact (pow_left_inj₀ hx.le hy.le (by norm_num : (6:ℕ) ≠ 0)).mp h2
  · intro y hy
    simp only [Set.mem_setOf_eq] at hy
    have hy2 : 0 < y * Mp ^ 2 := mul_pos hy (pow_pos hMp 2)
    refine ⟨(y * Mp ^ 2) ^ ((1:ℝ)/6), Real.rpow_pos_of_pos hy2 _, ?_⟩
    show seesawRho ((y * Mp ^ 2) ^ ((1:ℝ)/6)) Mp = y
    rw [hfun]
    have h6 : ((y * Mp ^ 2) ^ ((1:ℝ)/6)) ^ 6 = y * Mp ^ 2 := by
      rw [← Real.rpow_natCast ((y * Mp ^ 2) ^ ((1:ℝ)/6)) 6,
        ← Real.rpow_mul (le_of_lt hy2)]
      norm_num
    rw [h6]
    field_simp [ne_of_gt (pow_pos hMp 2)]

theorem mono_inversion (m Mp rho : ℝ) (hMp : 0 < Mp) :
    seesawRho m Mp = rho ↔ m ^ 6 = rho * Mp ^ 2 := by
  unfold seesawRho
  rw [div_eq_iff (ne_of_gt (pow_pos hMp 2))]

end ImaginedCosmos.Census.Mono
