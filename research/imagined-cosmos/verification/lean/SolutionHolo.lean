import Mathlib

namespace ImaginedCosmos.Census.Holo

noncomputable def holoRho (Mp L : ℝ) : ℝ := Mp ^ 2 / L ^ 2

theorem holo_L_free (Mp : ℝ) (hMp : 0 < Mp) :
    ∀ rho : ℝ, 0 < rho → ∃ L : ℝ, 0 < L ∧ holoRho Mp L = rho := by
  intro rho hrho
  refine ⟨Real.sqrt (Mp ^ 2 / rho), Real.sqrt_pos_of_pos (div_pos (pow_pos hMp 2) hrho), ?_⟩
  unfold holoRho
  have hsq : (Real.sqrt (Mp ^ 2 / rho)) ^ 2 = Mp ^ 2 / rho :=
    Real.sq_sqrt (le_of_lt (div_pos (pow_pos hMp 2) hrho))
  rw [hsq]
  field_simp [ne_of_gt hrho]

theorem holo_hubble_form (Mp H : ℝ) (hH : 0 < H) :
    holoRho Mp (1 / H) = Mp ^ 2 * H ^ 2 := by
  unfold holoRho
  field_simp [ne_of_gt hH]

theorem holo_bij (Mp : ℝ) (hMp : 0 < Mp) :
    Set.BijOn (fun H : ℝ => holoRho Mp (1 / H)) {x | 0 < x} {y | 0 < y} := by
  have hfun : ∀ H : ℝ, H ≠ 0 → holoRho Mp (1 / H) = Mp ^ 2 * H ^ 2 := by
    intro H hH
    unfold holoRho
    field_simp [hH]
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp only [Set.mem_setOf_eq] at hx ⊢
    rw [hfun x (ne_of_gt hx)]
    positivity
  · intro x hx y hy hxy
    simp only [Set.mem_setOf_eq] at hx hy
    have hxy2 : Mp ^ 2 * x ^ 2 = Mp ^ 2 * y ^ 2 := by
      rw [← hfun x (ne_of_gt hx), ← hfun y (ne_of_gt hy)]; exact hxy
    have h2 : x ^ 2 = y ^ 2 := mul_left_cancel₀ (ne_of_gt (pow_pos hMp 2)) hxy2
    exact (pow_left_inj₀ hx.le hy.le (by norm_num : (2:ℕ) ≠ 0)).mp h2
  · intro y hy
    simp only [Set.mem_setOf_eq] at hy
    refine ⟨Real.sqrt y / Mp, by simp only [Set.mem_setOf_eq]; positivity, ?_⟩
    show holoRho Mp (1 / (Real.sqrt y / Mp)) = y
    rw [hfun _ (ne_of_gt (div_pos (Real.sqrt_pos_of_pos hy) hMp))]
    have hsq : (Real.sqrt y / Mp) ^ 2 = y / Mp ^ 2 := by
      rw [div_pow, Real.sq_sqrt (le_of_lt hy)]
    rw [hsq]
    field_simp [ne_of_gt (pow_pos hMp 2)]

theorem holo_ratio (Mp H e : ℝ) (hMp : 0 < Mp) (hH : 0 < H) (he : -1 < e) :
    holoRho Mp (1 / (H * (1 + e))) / holoRho Mp (1 / H) = (1 + e) ^ 2 := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  have hf : ∀ x : ℝ, x ≠ 0 → holoRho Mp (1 / x) = Mp ^ 2 * x ^ 2 := by
    intro x hx
    unfold holoRho
    field_simp [hx]
  rw [hf _ (ne_of_gt (mul_pos hH h1e)), hf _ (ne_of_gt hH)]
  field_simp [ne_of_gt (mul_pos hH h1e), ne_of_gt hH]

end ImaginedCosmos.Census.Holo
