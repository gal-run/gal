import Mathlib

namespace ImaginedCosmos.Census.Sens3

noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

private theorem log_shift_form (M c g e : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g)
    (he : -1 < e) :
    Real.log (transmuteScale M c (g * (1 + e))) - Real.log (transmuteScale M c g)
      = (c / g ^ 2) * (1 - ((1 + e) ^ 2)⁻¹) := by
  have h1e : (0:ℝ) < 1 + e := by linarith
  have hg' : (0:ℝ) < g * (1 + e) := mul_pos hg h1e
  have hratio : transmuteScale M c (g * (1 + e)) / transmuteScale M c g
      = Real.exp ((c / g ^ 2) * (1 - ((1 + e) ^ 2)⁻¹)) := by
    unfold transmuteScale
    rw [mul_div_mul_left _ _ (ne_of_gt hM), ← Real.exp_sub]
    congr 1
    have h1s : ((1 + e) ^ 2) ≠ 0 := ne_of_gt (pow_pos h1e 2)
    field_simp [ne_of_gt hg, ne_of_gt h1e, ne_of_gt hg']
    ring
  have p1 : 0 < transmuteScale M c (g * (1 + e)) := mul_pos hM (Real.exp_pos _)
  have p2 : 0 < transmuteScale M c g := mul_pos hM (Real.exp_pos _)
  rw [← Real.log_div (ne_of_gt p1) (ne_of_gt p2), hratio, Real.log_exp]

theorem sens_sharp (M c g : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) :
    Filter.Tendsto
      (fun e => (Real.log (transmuteScale M c (g * (1 + e)))
        - Real.log (transmuteScale M c g)) / e)
      (nhdsWithin 0 {0}ᶜ) (nhds (2 * (c / g ^ 2))) := by
  have ha : HasDerivAt (fun e : ℝ => (1 + e) ^ 2) 2 0 := by
    have hbase : HasDerivAt (fun e : ℝ => 1 + e) 1 0 := (hasDerivAt_id (0:ℝ)).const_add (1:ℝ)
    have hpow := hbase.pow 2
    convert hpow using 1
    norm_num
  have hb : HasDerivAt (fun e : ℝ => ((1 + e) ^ 2)⁻¹) (-2) 0 := by
    have h := ha.inv (by norm_num : ((1:ℝ) + 0) ^ 2 ≠ 0)
    convert h using 1
    norm_num
  have hG : HasDerivAt (fun e : ℝ => (c / g ^ 2) * (1 - ((1 + e) ^ 2)⁻¹))
      (2 * (c / g ^ 2)) 0 := by
    have h := ((hasDerivAt_const 0 (1:ℝ)).sub hb).const_mul (c / g ^ 2)
    convert h using 1
    ring
  have hslope : Filter.Tendsto (fun e => ((c / g ^ 2) * (1 - ((1 + e) ^ 2)⁻¹) - (c / g ^ 2) * (1 - ((1 + (0:ℝ)) ^ 2)⁻¹)) / (e - 0)) (nhdsWithin 0 {0}ᶜ) (nhds (2 * (c / g ^ 2))) := by
    have h := (hasDerivAt_iff_tendsto_slope).mp hG
    apply Filter.Tendsto.congr' _ h
    filter_upwards [self_mem_nhdsWithin] with e he
    simp only [Set.mem_compl_iff, Set.mem_singleton_iff] at he
    unfold slope
    simp only [vsub_eq_sub, smul_eq_mul, div_eq_mul_inv, mul_comm]
  have hG0 : (c / g ^ 2) * (1 - ((1 + (0:ℝ)) ^ 2)⁻¹) = 0 := by norm_num
  have heq : (fun e => (Real.log (transmuteScale M c (g * (1 + e)))
        - Real.log (transmuteScale M c g)) / e)
      =ᶠ[nhdsWithin 0 {0}ᶜ] (fun e => ((c / g ^ 2) * (1 - ((1 + e) ^ 2)⁻¹)
        - (c / g ^ 2) * (1 - ((1 + (0:ℝ)) ^ 2)⁻¹)) / (e - 0)) := by
    filter_upwards [nhdsWithin_le_nhds (Ioi_mem_nhds (show (-1:ℝ) < 0 by norm_num)),
      self_mem_nhdsWithin] with e he1 he0
    simp only [Set.mem_Ioi] at he1
    simp only [Set.mem_compl_iff, Set.mem_singleton_iff] at he0
    rw [log_shift_form M c g e hM hc hg he1, hG0, sub_zero, sub_zero]
  exact Filter.Tendsto.congr' heq.symm hslope

end ImaginedCosmos.Census.Sens3
