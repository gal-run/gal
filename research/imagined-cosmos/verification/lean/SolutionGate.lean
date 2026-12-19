import Mathlib

namespace ImaginedCosmos.Census.Gate

def Eobs : ℝ := 2.24

def MPl : ℝ := 1.22089e31

noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

theorem gate_log (M c g : ℝ) (hM : 0 < M) (hg : 0 < g) :
    Real.log (transmuteScale M c g) = Real.log M - c / g ^ 2 := by
  unfold transmuteScale
  rw [Real.log_mul (ne_of_gt hM) (ne_of_gt (Real.exp_pos _)), Real.log_exp]
  ring

theorem gate_required (M c g L : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g)
    (hL0 : 0 < L) (hLM : L < M) :
    transmuteScale M c g = L ↔ c / g ^ 2 = Real.log (M / L) := by
  have hML : 1 < M / L := by
    rw [one_lt_div hL0]; exact hLM
  have hlog : 0 < Real.log (M / L) := Real.log_pos hML
  have hsq : 0 < g ^ 2 := pow_pos hg 2
  constructor
  · intro h
    have h2 : Real.exp (-c / g ^ 2) = L / M := by
      unfold transmuteScale at h
      rw [eq_div_iff (ne_of_gt hM), mul_comm]; exact h
    have h3 : -c / g ^ 2 = Real.log (L / M) := by
      have hh := congrArg Real.log h2
      rwa [Real.log_exp] at hh
    have h4 : Real.log (L / M) = -Real.log (M / L) := by
      rw [Real.log_div (ne_of_gt hL0) (ne_of_gt hM), Real.log_div (ne_of_gt hM) (ne_of_gt hL0)]
      ring
    rw [show -c / g ^ 2 = -(c / g ^ 2) from neg_div _ c] at h3
    linarith [h3, h4]
  · intro h
    unfold transmuteScale
    have harg : -c / g ^ 2 = -Real.log (M / L) := by
      rw [show -c / g ^ 2 = -(c / g ^ 2) from neg_div _ c, h]
    rw [harg, Real.exp_neg, Real.exp_log (div_pos hM hL0), inv_div]
    field_simp [ne_of_gt hM]

theorem gate_exponent_su3 :
    (8 * Real.pi ^ 2 / 9) / (2 * Real.sqrt Real.pi / 5) ^ 2 = 50 * Real.pi / 9 := by
  have hpi : (0:ℝ) < Real.pi := Real.pi_pos
  have hsq : (2 * Real.sqrt Real.pi / 5) ^ 2 = 4 * Real.pi / 25 := by
    have h1 : (Real.sqrt Real.pi) ^ 2 = Real.pi := Real.sq_sqrt (le_of_lt hpi)
    field_simp
    nlinarith [h1]
  rw [hsq]
  field_simp [ne_of_gt hpi]
  ring

theorem gate_primary_miss (c g : ℝ) (hc : 0 < c) (hg : 0 < g)
    (hexp : c / g ^ 2 = 50 * Real.pi / 9) :
    transmuteScale MPl c g ≠ Eobs := by
  have hM : (0:ℝ) < MPl := by unfold MPl; norm_num
  have hE : (0:ℝ) < Eobs := by unfold Eobs; norm_num
  have hEM : Eobs < MPl := by unfold Eobs MPl; norm_num
  have hexp20 : c / g ^ 2 < 25 := by
    rw [hexp]
    have hpi : Real.pi <= 4 := Real.pi_le_four
    nlinarith [hpi, Real.pi_pos]
  have hlog20 : 25 < Real.log (MPl / Eobs) := by
    rw [Real.lt_log_iff_exp_lt (div_pos hM hE)]
    have h20 : Real.exp (25:ℝ) = (Real.exp 1) ^ 25 := by
      rw [← Real.exp_nat_mul]
      norm_num
    rw [h20]
    have he1 : Real.exp (1:ℝ) < 2.72 := by
      have h := Real.exp_one_lt_d9
      linarith
    have hpow : (Real.exp 1) ^ 25 < (2.72:ℝ) ^ 25 :=
      pow_lt_pow_left₀ he1 (le_of_lt (Real.exp_pos 1)) (by norm_num)
    have hnum : (2.72:ℝ) ^ 25 < MPl / Eobs := by
      unfold MPl Eobs
      norm_num
    exact lt_trans hpow hnum
  intro h
  have hreq := (gate_required MPl c g Eobs hM hc hg hE hEM).mp h
  linarith [hreq, hexp20, hlog20]

end ImaginedCosmos.Census.Gate
