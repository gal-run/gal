import Mathlib

namespace ImaginedCosmos.Census.Menu

def Eobs : ℝ := 2.24

def MPl : ℝ := 1.22089e31

noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

theorem menu_exponent_form (k : ℝ) (hk : 0 < k) :
    (8 * Real.pi ^ 2 / (k / 3)) / (2 * Real.sqrt Real.pi / 5) ^ 2
      = 150 * Real.pi / k := by
  have hpi : (0:ℝ) < Real.pi := Real.pi_pos
  have hsq : (2 * Real.sqrt Real.pi / 5) ^ 2 = 4 * Real.pi / 25 := by
    have h1 : (Real.sqrt Real.pi) ^ 2 = Real.pi := Real.sq_sqrt (le_of_lt hpi)
    field_simp
    nlinarith [h1]
  rw [hsq]
  field_simp [ne_of_gt hk, ne_of_gt hpi]
  ring

set_option maxRecDepth 8192 in
theorem menu_required_band :
    69 < Real.log (MPl / Eobs) ∧ Real.log (MPl / Eobs) < 72 := by
  have hM : (0:ℝ) < MPl := by unfold MPl; norm_num
  have hE : (0:ℝ) < Eobs := by unfold Eobs; norm_num
  have hdiv : (0:ℝ) < MPl / Eobs := div_pos hM hE
  constructor
  · rw [Real.lt_log_iff_exp_lt hdiv]
    have h69 : Real.exp (69:ℝ) = (Real.exp 1) ^ 69 := by
      rw [show (69:ℝ) = ((69:ℕ):ℝ) * 1 by norm_num]
      exact Real.exp_nat_mul 1 69
    rw [h69]
    have he1 : Real.exp (1:ℝ) < 2.72 := by
      have h := Real.exp_one_lt_d9
      linarith
    have hpow : (Real.exp 1) ^ 69 < (2.72:ℝ) ^ 69 :=
      pow_lt_pow_left₀ he1 (le_of_lt (Real.exp_pos 1)) (by norm_num)
    have h23 : (2.72:ℝ) ^ 23 < 1e10 := by norm_num
    have h69' : (2.72:ℝ) ^ 69 < (1e10:ℝ) ^ 3 := by
      have hrw : (2.72:ℝ) ^ 69 = ((2.72:ℝ) ^ 23) ^ 3 := by ring
      rw [hrw]
      exact pow_lt_pow_left₀ h23 (by norm_num) (by norm_num)
    have hnum : ((1e10:ℝ) ^ 3) < MPl / Eobs := by
      unfold MPl Eobs
      norm_num
    exact lt_trans (lt_trans hpow h69') hnum
  · rw [Real.log_lt_iff_lt_exp hdiv]
    have h72 : Real.exp (72:ℝ) = (Real.exp 1) ^ 72 := by
      rw [show (72:ℝ) = ((72:ℕ):ℝ) * 1 by norm_num]
      exact Real.exp_nat_mul 1 72
    have he1 : (2.71:ℝ) < Real.exp 1 := by
      have h := Real.exp_one_gt_d9
      linarith
    have hpow : (2.71:ℝ) ^ 72 < (Real.exp 1) ^ 72 :=
      pow_lt_pow_left₀ he1 (by norm_num) (by norm_num)
    have h24 : (2e10:ℝ) < (2.71:ℝ) ^ 24 := by norm_num
    have h72' : ((2e10:ℝ) ^ 3) < (2.71:ℝ) ^ 72 := by
      have hrw : (2.71:ℝ) ^ 72 = ((2.71:ℝ) ^ 24) ^ 3 := by ring
      rw [hrw]
      exact pow_lt_pow_left₀ h24 (by norm_num) (by norm_num)
    have hnum : MPl / Eobs < ((2e10:ℝ) ^ 3) := by
      unfold MPl Eobs
      norm_num
    rw [h72]
    exact lt_trans (lt_trans hnum h72') hpow

theorem menu_bracket (k : ℕ) (hk : 0 < k) :
    150 * Real.pi / (k : ℝ) < 69 ∨ 72 < 150 * Real.pi / (k : ℝ) := by
  have hpi3 : (3:ℝ) < Real.pi := Real.pi_gt_three
  have hpi315 : Real.pi < (3.15:ℝ) := Real.pi_lt_d2
  have hkpos : (0:ℝ) < (k : ℝ) := by exact_mod_cast hk
  by_cases hk6 : k ≤ 6
  · right
    have hk6r : (k : ℝ) ≤ 6 := by exact_mod_cast hk6
    have h1 : (150:ℝ) * Real.pi / 6 ≤ 150 * Real.pi / (k : ℝ) := by
      apply div_le_div_of_nonneg_left (by positivity : (0:ℝ) ≤ 150 * Real.pi) hkpos hk6r
    have h2 : (150:ℝ) * Real.pi / 6 = 25 * Real.pi := by ring
    linarith
  · left
    have hk7 : 6 < k := Nat.lt_of_not_le hk6
    have hk7r : (7:ℝ) ≤ (k : ℝ) := by exact_mod_cast hk7
    have h1 : (150:ℝ) * Real.pi / (k : ℝ) ≤ 150 * Real.pi / 7 := by
      apply div_le_div_of_nonneg_left (by positivity : (0:ℝ) ≤ 150 * Real.pi) (by norm_num) hk7r
    have h2 : (150:ℝ) * Real.pi / 7 < 69 := by
      rw [div_lt_iff₀ (by norm_num : (0:ℝ) < (7:ℝ))]
      have hlt : (150:ℝ) * Real.pi < 150 * 3.15 := mul_lt_mul_of_pos_left hpi315 (by norm_num)
      linarith
    linarith

theorem menu_no_hit (c g : ℝ) (hc : 0 < c) (hg : 0 < g) (k : ℕ) (hk : 0 < k)
    (hexp : c / g ^ 2 = 150 * Real.pi / (k : ℝ)) :
    transmuteScale MPl c g ≠ Eobs := by
  have hM : (0:ℝ) < MPl := by unfold MPl; norm_num
  have hE : (0:ℝ) < Eobs := by unfold Eobs; norm_num
  have hEM : Eobs < MPl := by unfold Eobs MPl; norm_num
  obtain ⟨hband1, hband2⟩ := menu_required_band
  intro h
  have hML : 1 < MPl / Eobs := by
    rw [one_lt_div hE]; exact hEM
  have hsq : 0 < g ^ 2 := pow_pos hg 2
  have h2 : Real.exp (-c / g ^ 2) = Eobs / MPl := by
    unfold transmuteScale at h
    rw [eq_div_iff (ne_of_gt hM), mul_comm]; exact h
  have h3 : -c / g ^ 2 = Real.log (Eobs / MPl) := by
    have hh := congrArg Real.log h2
    rwa [Real.log_exp] at hh
  have h4 : Real.log (Eobs / MPl) = -Real.log (MPl / Eobs) := by
    rw [Real.log_div (ne_of_gt hE) (ne_of_gt hM), Real.log_div (ne_of_gt hM) (ne_of_gt hE)]
    ring
  have hreq : c / g ^ 2 = Real.log (MPl / Eobs) := by
    rw [show -c / g ^ 2 = -(c / g ^ 2) from neg_div _ c] at h3
    linarith [h3, h4]
  rcases menu_bracket k hk with hb | hb
  · linarith [hreq, hexp, hb, hband1]
  · linarith [hreq, hexp, hb, hband2]

end ImaginedCosmos.Census.Menu
