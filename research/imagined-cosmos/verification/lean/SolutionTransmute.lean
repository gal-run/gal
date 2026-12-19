import Mathlib

namespace ImaginedCosmos.Census.Transmute

noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

theorem transmute_range (M c g : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) :
    0 < transmuteScale M c g ∧ transmuteScale M c g < M := by
  unfold transmuteScale
  have hsq : 0 < g ^ 2 := pow_pos hg 2
  have hdiv : 0 < c / g ^ 2 := div_pos hc hsq
  have hneg : -c / g ^ 2 < 0 := by
    rw [show -c / g ^ 2 = -(c / g ^ 2) from neg_div (g ^ 2) c]
    exact neg_lt_zero.mpr hdiv
  have h1 : Real.exp (-c / g ^ 2) < 1 := by
    have h := Real.exp_lt_exp.mpr hneg
    rwa [Real.exp_zero] at h
  constructor
  · exact mul_pos hM (Real.exp_pos _)
  · calc M * Real.exp (-c / g ^ 2) < M * 1 := mul_lt_mul_of_pos_left h1 hM
      _ = M := mul_one M

theorem transmute_realises (M c L : ℝ) (hM : 0 < M) (hc : 0 < c)
    (hL0 : 0 < L) (hLM : L < M) :
    ∃ g : ℝ, 0 < g ∧ transmuteScale M c g = L := by
  have hML : 1 < M / L := by
    rw [one_lt_div hL0]; exact hLM
  have hlog : 0 < Real.log (M / L) := Real.log_pos hML
  refine ⟨Real.sqrt (c / Real.log (M / L)), Real.sqrt_pos_of_pos (div_pos hc hlog), ?_⟩
  unfold transmuteScale
  have hsq : (Real.sqrt (c / Real.log (M / L))) ^ 2 = c / Real.log (M / L) :=
    Real.sq_sqrt (le_of_lt (div_pos hc hlog))
  have e : c / (c / Real.log (M / L)) = Real.log (M / L) := by
    rw [div_div_eq_mul_div, mul_comm c _, mul_div_assoc, div_self (ne_of_gt hc), mul_one]
  have harg : -c / (Real.sqrt (c / Real.log (M / L))) ^ 2 = -Real.log (M / L) := by
    rw [hsq, show -c / (c / Real.log (M / L)) = -(c / (c / Real.log (M / L))) from neg_div _ c, e]
  rw [harg, Real.exp_neg, Real.exp_log (div_pos hM hL0), inv_div]
  field_simp [ne_of_gt hM]

theorem transmute_strictmono (M c g1 g2 : ℝ) (hM : 0 < M) (hc : 0 < c)
    (hg1 : 0 < g1) (hg2 : 0 < g2) (hlt : g1 < g2) :
    transmuteScale M c g1 < transmuteScale M c g2 := by
  have hs : g1 ^ 2 < g2 ^ 2 := by
    have h := mul_pos (sub_pos.mpr hlt) (add_pos hg1 hg2)
    nlinarith [h]
  have hdiv : c / g2 ^ 2 < c / g1 ^ 2 := by
    have h1 : (1:ℝ) / g2 ^ 2 < 1 / g1 ^ 2 := one_div_lt_one_div_of_lt (pow_pos hg1 2) hs
    have h2 := mul_lt_mul_of_pos_left h1 hc
    rwa [mul_one_div, mul_one_div] at h2
  have hneg : -c / g1 ^ 2 < -c / g2 ^ 2 := by
    rw [show -c / g1 ^ 2 = -(c / g1 ^ 2) from neg_div _ c,
      show -c / g2 ^ 2 = -(c / g2 ^ 2) from neg_div _ c]
    exact neg_lt_neg hdiv
  unfold transmuteScale
  exact mul_lt_mul_of_pos_left (Real.exp_lt_exp.mpr hneg) hM

theorem transmute_target_iff (M c g L : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g)
    (hL0 : 0 < L) (hLM : L < M) :
    transmuteScale M c g = L ↔ g ^ 2 = c / Real.log (M / L) := by
  have hML : 1 < M / L := by
    rw [one_lt_div hL0]; exact hLM
  have hlog : 0 < Real.log (M / L) := Real.log_pos hML
  have hsq : 0 < g ^ 2 := pow_pos hg 2
  constructor
  · intro h
    unfold transmuteScale at h
    have h2 : Real.exp (-c / g ^ 2) = L / M := by
      rw [eq_div_iff (ne_of_gt hM), mul_comm]; exact h
    have h3 : -c / g ^ 2 = Real.log (L / M) := by
      have hh := congrArg Real.log h2
      rwa [Real.log_exp] at hh
    have h4 : Real.log (L / M) = -Real.log (M / L) := by
      rw [Real.log_div (ne_of_gt hL0) (ne_of_gt hM), Real.log_div (ne_of_gt hM) (ne_of_gt hL0)]
      ring
    have h5 : c / g ^ 2 = Real.log (M / L) := by
      rw [show -c / g ^ 2 = -(c / g ^ 2) from neg_div _ c] at h3
      linarith [h3, h4]
    have h6 : c = Real.log (M / L) * g ^ 2 := (div_eq_iff (ne_of_gt hsq)).mp h5
    rw [eq_div_iff (ne_of_gt hlog), mul_comm]; exact h6.symm
  · intro h
    unfold transmuteScale
    have e : c / (c / Real.log (M / L)) = Real.log (M / L) := by
      rw [div_div_eq_mul_div, mul_comm c _, mul_div_assoc, div_self (ne_of_gt hc), mul_one]
    have harg : -c / g ^ 2 = -Real.log (M / L) := by
      conv_lhs => rw [h]
      rw [show -c / (c / Real.log (M / L)) = -(c / (c / Real.log (M / L))) from neg_div _ c, e]
    rw [harg, Real.exp_neg, Real.exp_log (div_pos hM hL0), inv_div]
    field_simp [ne_of_gt hM]

end ImaginedCosmos.Census.Transmute
