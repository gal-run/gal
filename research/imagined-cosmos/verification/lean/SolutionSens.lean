import Mathlib

namespace ImaginedCosmos.Census.Sens

noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

theorem sens_ratio (M c g e : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) (he : -1 < e) :
    transmuteScale M c (g * (1 + e)) / transmuteScale M c g
      = Real.exp ((c / g ^ 2) * ((2 * e + e ^ 2) / (1 + e) ^ 2)) := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  have hg' : (0:ℝ) < g * (1 + e) := mul_pos hg h1e
  unfold transmuteScale
  rw [mul_div_mul_left _ _ (ne_of_gt hM), ← Real.exp_sub]
  congr 1
  have hgs : (g ^ 2) ≠ 0 := ne_of_gt (pow_pos hg 2)
  have h1s : ((1 + e) ^ 2) ≠ 0 := ne_of_gt (pow_pos h1e 2)
  field_simp [ne_of_gt hg, ne_of_gt h1e, ne_of_gt hg']
  ring

theorem sens_log_shift (M c g e : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) (he : -1 < e) :
    Real.log (transmuteScale M c (g * (1 + e))) - Real.log (transmuteScale M c g)
      = (c / g ^ 2) * (1 - 1 / (1 + e) ^ 2) := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  have hg' : (0:ℝ) < g * (1 + e) := mul_pos hg h1e
  have p1 : 0 < transmuteScale M c (g * (1 + e)) :=
    mul_pos hM (Real.exp_pos _)
  have p2 : 0 < transmuteScale M c g := mul_pos hM (Real.exp_pos _)
  rw [← Real.log_div (ne_of_gt p1) (ne_of_gt p2), sens_ratio M c g e hM hc hg he,
    Real.log_exp]
  congr 1
  field_simp [ne_of_gt (pow_pos h1e 2)]
  ring

theorem sens_bound (M c g e delta : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g)
    (hdelta : delta < 1) (he : |e| <= delta) :
    |Real.log (transmuteScale M c (g * (1 + e))) - Real.log (transmuteScale M c g)|
      <= (c / g ^ 2) * (2 / (1 - delta) ^ 3) * |e| := by
  have hd0 : (0:ℝ) <= delta := le_trans (abs_nonneg e) he
  have h1d : (0:ℝ) < 1 - delta := by linarith
  have hle : (1:ℝ) - delta <= 1 + e := by
    have h1 : -delta <= e := by have hna := neg_abs_le e; linarith
    linarith
  have h1e : (0:ℝ) < 1 + e := by linarith
  have hcg : (0:ℝ) < c / g ^ 2 := div_pos hc (pow_pos hg 2)
  have hge : (1 - delta) ^ 2 <= (1 + e) ^ 2 := by
    have hprod := mul_nonneg (sub_nonneg.mpr hle) (show (0:ℝ) <= (1 + e) + (1 - delta) by linarith)
    nlinarith [hprod]
  have hnum : |2 * e + e ^ 2| <= |e| * (2 + delta) := by
    have hfac : 2 * e + e ^ 2 = e * (2 + e) := by ring
    rw [hfac, abs_mul]
    have h2e : |2 + e| <= 2 + delta := by
      have h1 : |2 + e| <= |(2:ℝ)| + |e| := abs_add_le 2 e
      rw [abs_of_pos (by norm_num : (0:ℝ) < 2)] at h1
      linarith
    exact mul_le_mul_of_nonneg_left h2e (abs_nonneg e)
  have hfrac : |(2 * e + e ^ 2) / (1 + e) ^ 2| <= |e| * (2 + delta) / (1 - delta) ^ 2 := by
    rw [abs_div, abs_of_pos (pow_pos h1e 2), div_le_div_iff₀ (pow_pos h1e 2) (pow_pos h1d 2)]
    calc |2 * e + e ^ 2| * (1 - delta) ^ 2
        <= |e| * (2 + delta) * (1 - delta) ^ 2 :=
          mul_le_mul_of_nonneg_right hnum (pow_nonneg (le_of_lt h1d) 2)
      _ <= |e| * (2 + delta) * (1 + e) ^ 2 :=
          mul_le_mul_of_nonneg_left hge (mul_nonneg (abs_nonneg e) (by linarith))
  have hcoef : |e| * (2 + delta) / (1 - delta) ^ 2 <= (2 / (1 - delta) ^ 3) * |e| := by
    have hd2 : (0:ℝ) < (1 - delta) ^ 2 := pow_pos h1d 2
    have hd3 : (0:ℝ) < (1 - delta) ^ 3 := pow_pos h1d 3
    rw [show (2 / (1 - delta) ^ 3) * |e| = 2 * |e| / (1 - delta) ^ 3 by ring,
      div_le_div_iff₀ hd2 hd3]
    have key : (2 + delta) * (1 - delta) <= 2 := by nlinarith [hd0]
    calc |e| * (2 + delta) * (1 - delta) ^ 3
        = (|e| * ((2 + delta) * (1 - delta))) * (1 - delta) ^ 2 := by ring
      _ <= (|e| * 2) * (1 - delta) ^ 2 :=
          mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left key (abs_nonneg e)) (pow_nonneg (le_of_lt h1d) 2)
      _ = 2 * |e| * (1 - delta) ^ 2 := by ring
  have hstep : |(2 * e + e ^ 2) / (1 + e) ^ 2| <= (2 / (1 - delta) ^ 3) * |e| :=
    le_trans hfrac hcoef
  rw [sens_log_shift M c g e hM hc hg (by linarith : -1 < e)]
  have hform : (1:ℝ) - 1 / (1 + e) ^ 2 = (2 * e + e ^ 2) / (1 + e) ^ 2 := by
    field_simp [ne_of_gt (pow_pos h1e 2)]
    ring
  rw [hform, abs_mul, abs_of_pos hcg]
  calc (c / g ^ 2) * |(2 * e + e ^ 2) / (1 + e) ^ 2|
      <= (c / g ^ 2) * ((2 / (1 - delta) ^ 3) * |e|) :=
        mul_le_mul_of_nonneg_left hstep (le_of_lt hcg)
    _ = (c / g ^ 2) * (2 / (1 - delta) ^ 3) * |e| := by ring

theorem sens_bound_half (M c g e : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g)
    (he : |e| <= 1 / 2) :
    |Real.log (transmuteScale M c (g * (1 + e))) - Real.log (transmuteScale M c g)|
      <= 16 * (c / g ^ 2) * |e| := by
  have h := sens_bound M c g e (1 / 2) hM hc hg (by norm_num) he
  have hcoef : (2:ℝ) / (1 - (1 / 2 : ℝ)) ^ 3 = 16 := by norm_num
  rw [hcoef] at h
  calc |Real.log (transmuteScale M c (g * (1 + e))) - Real.log (transmuteScale M c g)|
      <= (c / g ^ 2) * 16 * |e| := h
    _ = 16 * (c / g ^ 2) * |e| := by ring

theorem sens_ratio_pos (M c g e : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) (he : 0 < e) :
    1 < transmuteScale M c (g * (1 + e)) / transmuteScale M c g := by
  rw [sens_ratio M c g e hM hc hg (by linarith : -1 < e)]
  rw [Real.one_lt_exp_iff]
  have h1e : (0:ℝ) < 1 + e := by linarith
  apply mul_pos (div_pos hc (pow_pos hg 2))
  apply div_pos _ (pow_pos h1e 2)
  have : 2 * e + e ^ 2 = e * (2 + e) := by ring
  rw [this]
  positivity

end ImaginedCosmos.Census.Sens
