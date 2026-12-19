import Mathlib

/-!
# Imagined Cosmos: candidate solution for `Challenge.lean`

The definitions and theorem statements are copied verbatim from the challenge; only the proofs are new.
`lake comparator` accepts this module only if every named theorem has the challenge's exact type over the
challenge's exact definitions, uses only `propext`, `Quot.sound`, `Classical.choice`, and replays through the
kernel(s). Helper lemmas are allowed; they are replayed too.
-/

namespace ImaginedCosmos

noncomputable def matterScale (z : ℝ) : ℝ := (1 + z) ^ 3

noncomputable def lcdmE2 (Ωm z : ℝ) : ℝ := Ωm * matterScale z + (1 - Ωm)

noncomputable def rvmE2 (Ωm ν z : ℝ) : ℝ := (Ωm * matterScale z + (1 - Ωm) - ν) / (1 - ν)

noncomputable def rvmH2 (S : ℝ → ℝ) (h2 ν z : ℝ) : ℝ := (S z + (h2 * (1 - ν) - S 0)) / (1 - ν)

noncomputable def lcdmH2 (S : ℝ → ℝ) (h2 z : ℝ) : ℝ := S z + (h2 - S 0)

noncomputable def comovingDistance (E2 : ℝ → ℝ) (z : ℝ) : ℝ :=
  ∫ x in (0 : ℝ)..z, 1 / Real.sqrt (E2 x)

noncomputable def rhoDE (Ωm ν z : ℝ) : ℝ := rvmE2 Ωm ν z - Ωm * matterScale z

noncomputable def wEff (Ωm ν z : ℝ) : ℝ :=
  -1 + (1 + z) / (3 * rhoDE Ωm ν z) * deriv (rhoDE Ωm ν) z

noncomputable def waSlope (Ωm ν : ℝ) : ℝ := deriv (wEff Ωm ν) 0

theorem lcdm_limit (Ωm z : ℝ) : rvmE2 Ωm 0 z = lcdmE2 Ωm z := by
  unfold rvmE2 lcdmE2
  simp

theorem friedmann_constraint (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν z = Ωm * matterScale z + (1 - Ωm) + ν * (rvmE2 Ωm ν z - 1) := by
  have h : (1 - ν) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν)
  have hE : (Ωm * matterScale z + (1 - Ωm) - ν) / (1 - ν) * (1 - ν)
      = Ωm * matterScale z + (1 - Ωm) - ν := by
    field_simp
  unfold rvmE2
  generalize (Ωm * matterScale z + (1 - Ωm) - ν) / (1 - ν) = E at hE ⊢
  linear_combination hE

theorem rvm_eq_lcdm_effective_matter (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν z = lcdmE2 (Ωm / (1 - ν)) z := by
  have h : (1 - ν) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν)
  have e : Ωm / (1 - ν) * (1 - ν) = Ωm := by field_simp
  unfold rvmE2 lcdmE2
  rw [div_eq_iff h]
  linear_combination (1 - matterScale z) * e

theorem rvm_eq_lcdm_as_functions (Ωm ν : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν = lcdmE2 (Ωm / (1 - ν)) := by
  funext z
  exact rvm_eq_lcdm_effective_matter Ωm ν z hν

theorem rvm_general_eq_lcdm_twin (S : ℝ → ℝ) (h2 ν z : ℝ) (hν : ν ≠ 1) :
    rvmH2 S h2 ν z = lcdmH2 (fun x => S x / (1 - ν)) h2 z := by
  have h : (1 - ν) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν)
  unfold rvmH2 lcdmH2
  first
    | (field_simp; ring)
    | field_simp

theorem distance_degeneracy (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    comovingDistance (rvmE2 Ωm ν) z = comovingDistance (lcdmE2 (Ωm / (1 - ν))) z := by
  rw [rvm_eq_lcdm_as_functions Ωm ν hν]

theorem nu_not_identified_by_distances (Ωm₁ ν₁ ν₂ : ℝ) (hν₁ : ν₁ < 1) (hν₂ : ν₂ < 1)
    (hphys : 0 < Ωm₁ * (1 - ν₂) / (1 - ν₁) ∧ Ωm₁ * (1 - ν₂) / (1 - ν₁) < 1) :
    ∃ Ωm₂ : ℝ, 0 < Ωm₂ ∧ Ωm₂ < 1 ∧ ∀ z : ℝ,
      comovingDistance (rvmE2 Ωm₁ ν₁) z = comovingDistance (rvmE2 Ωm₂ ν₂) z := by
  have hν₁' : ν₁ ≠ 1 := by intro h; linarith
  have hν₂' : ν₂ ≠ 1 := by intro h; linarith
  have h1 : (1 - ν₁) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν₁')
  have h2 : (1 - ν₂) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν₂')
  refine ⟨Ωm₁ * (1 - ν₂) / (1 - ν₁), hphys.1, hphys.2, fun z => ?_⟩
  have hq : Ωm₁ * (1 - ν₂) / (1 - ν₁) / (1 - ν₂) = Ωm₁ / (1 - ν₁) := by
    field_simp
  rw [distance_degeneracy Ωm₁ ν₁ z hν₁',
    distance_degeneracy (Ωm₁ * (1 - ν₂) / (1 - ν₁)) ν₂ z hν₂', hq]

/-! ### the slope wₐ -/

theorem wa_lcdm_limit (Ωm : ℝ) : waSlope Ωm 0 = 0 := by
  have h1 : rhoDE Ωm 0 = fun _ => 1 - Ωm := by
    funext z
    unfold rhoDE rvmE2 matterScale
    simp
  have h2 : wEff Ωm 0 = fun _ => (-1 : ℝ) := by
    funext z
    unfold wEff
    rw [h1]
    simp
  unfold waSlope
  rw [h2]
  simp

/-- ρ_DE(z) = (c + k (1+z)³) / (1 − ν) with c = 1 − Ωm − ν, k = ν Ωm. -/
theorem rhoDE_apply (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    rhoDE Ωm ν z = ((1 - Ωm - ν) + ν * Ωm * (1 + z) ^ 3) / (1 - ν) := by
  have h : (1 - ν) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν)
  unfold rhoDE rvmE2 matterScale
  first
    | (field_simp; ring)
    | field_simp

theorem rhoDE_funext (Ωm ν : ℝ) (hν : ν ≠ 1) :
    rhoDE Ωm ν = fun z => ((1 - Ωm - ν) + ν * Ωm * (1 + z) ^ 3) / (1 - ν) := by
  funext z
  exact rhoDE_apply Ωm ν z hν

theorem rhoDE_hasDerivAt (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    HasDerivAt (rhoDE Ωm ν) (ν * Ωm * (3 * (1 + z) ^ 2) / (1 - ν)) z := by
  rw [rhoDE_funext Ωm ν hν]
  have h1 : HasDerivAt (fun x : ℝ => 1 + x) 1 z := (hasDerivAt_id z).const_add 1
  have h2 : HasDerivAt (fun x : ℝ => (1 + x) ^ 3) (3 * (1 + z) ^ 2) z := by
    simpa using h1.fun_pow 3
  exact ((h2.const_mul (ν * Ωm)).const_add (1 - Ωm - ν)).div_const (1 - ν)

theorem rhoDE_deriv (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    deriv (rhoDE Ωm ν) z = ν * Ωm * (3 * (1 + z) ^ 2) / (1 - ν) :=
  (rhoDE_hasDerivAt Ωm ν z hν).deriv

/-- Closed form of w_eff for z > −1. -/
theorem wEff_formula (Ωm ν z : ℝ) (hΩ : 0 < Ωm) (hν : 0 < ν) (hΛ : ν < 1 - Ωm) (hz : -1 < z) :
    wEff Ωm ν z
      = -1 + ν * Ωm * (1 + z) ^ 3 / ((1 - Ωm - ν) + ν * Ωm * (1 + z) ^ 3) := by
  have hν1 : ν ≠ 1 := by intro h; linarith
  have hd : (1 - ν) ≠ 0 := sub_ne_zero.mpr (Ne.symm hν1)
  have hc : 0 < 1 - Ωm - ν := by linarith
  have hf : 0 < (1 + z) ^ 3 := pow_pos (by linarith) 3
  have hP : 0 < (1 - Ωm - ν) + ν * Ωm * (1 + z) ^ 3 := by
    have : 0 < ν * Ωm * (1 + z) ^ 3 := mul_pos (mul_pos hν hΩ) hf
    linarith
  have hP' : ((1 - Ωm - ν) + ν * Ωm * (1 + z) ^ 3) ≠ 0 := ne_of_gt hP
  unfold wEff
  rw [rhoDE_apply Ωm ν z hν1, rhoDE_deriv Ωm ν z hν1]
  first
    | (field_simp; ring)
    | field_simp

theorem wa_closed_form (Ωm ν : ℝ) (hΩ : 0 < Ωm) (hν : 0 < ν) (hΛ : ν < 1 - Ωm) :
    waSlope Ωm ν = 3 * ν * Ωm * (1 - Ωm - ν) / ((1 - Ωm - ν) + ν * Ωm) ^ 2 := by
  have hc : 0 < 1 - Ωm - ν := by linarith
  have hk : 0 < ν * Ωm := mul_pos hν hΩ
  set W : ℝ → ℝ := fun z =>
    -1 + ν * Ωm * (1 + z) ^ 3 / ((1 - Ωm - ν) + ν * Ωm * (1 + z) ^ 3) with hW
  have hev : wEff Ωm ν =ᶠ[nhds (0 : ℝ)] W := by
    filter_upwards [Ioi_mem_nhds (show (-1 : ℝ) < 0 by norm_num)] with z hz
    exact wEff_formula Ωm ν z hΩ hν hΛ hz
  have h1 : HasDerivAt (fun x : ℝ => 1 + x) 1 0 := (hasDerivAt_id (0 : ℝ)).const_add 1
  have h2 : HasDerivAt (fun x : ℝ => (1 + x) ^ 3) (3 * (1 + 0) ^ 2) 0 := by
    simpa using h1.fun_pow 3
  have hnum : HasDerivAt (fun x : ℝ => ν * Ωm * (1 + x) ^ 3) (ν * Ωm * (3 * (1 + 0) ^ 2)) 0 :=
    h2.const_mul (ν * Ωm)
  have hden : HasDerivAt (fun x : ℝ => (1 - Ωm - ν) + ν * Ωm * (1 + x) ^ 3)
      (ν * Ωm * (3 * (1 + 0) ^ 2)) 0 := hnum.const_add (1 - Ωm - ν)
  have hne : ((1 - Ωm - ν) + ν * Ωm * (1 + (0 : ℝ)) ^ 3) ≠ 0 := by
    have : 0 < (1 - Ωm - ν) + ν * Ωm * (1 + (0 : ℝ)) ^ 3 := by norm_num; linarith
    exact ne_of_gt this
  have hq := hnum.div hden hne
  have hWd : HasDerivAt W _ 0 := hq.const_add (-1)
  unfold waSlope
  rw [hev.deriv_eq, hWd.deriv]
  have hne2 : ((1 - Ωm - ν) + ν * Ωm) ≠ 0 := by
    have : 0 < (1 - Ωm - ν) + ν * Ωm := by linarith
    exact ne_of_gt this
  norm_num
  first
    | (field_simp; ring)
    | field_simp

theorem wa_sign_positive (Ωm ν : ℝ) (hΩ : 0 < Ωm) (hν : 0 < ν) (hΛ : ν < 1 - Ωm) :
    0 < waSlope Ωm ν := by
  have hc : 0 < 1 - Ωm - ν := by linarith
  have hk : 0 < ν * Ωm := mul_pos hν hΩ
  rw [wa_closed_form Ωm ν hΩ hν hΛ]
  apply div_pos
  · exact mul_pos (mul_pos (mul_pos (by norm_num) hν) hΩ) hc
  · exact pow_pos (add_pos hc hk) 2

end ImaginedCosmos
