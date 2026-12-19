import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.ScramblingClock

noncomputable def gravityFactor (d : ℝ) : ℝ := 1 + 3*d/2

noncomputable def clockHubble (s d h t : ℝ) : ℝ := h / (1 + (s/gravityFactor d)*h*t)

noncomputable def clockPotential (s d h vacuum t : ℝ) : ℝ :=
  (3*gravityFactor d-2*s)*(clockHubble s d h t)^2-vacuum

noncomputable def kineticFactor (s d : ℝ) : ℝ := 2*(3-4*s)+9*d

noncomputable def kineticDenominator (s d : ℝ) : ℝ := 2*(3-2*s)^2+9*(3-s)*d

noncomputable def kineticCoefficient (s d : ℝ) : ℝ :=
  -3*s*kineticFactor s d/kineticDenominator s d

noncomputable def waveTerm (s d : ℝ) : ℝ := 20*(3-2*s)+12*(9-2*s)*d+27*d^2

noncomputable def waveSpeed (s d q : ℝ) : ℝ :=
  (9*d*(2+3*d)*q+s*waveTerm s d)/(-3*s*(2+3*d)*kineticFactor s d)

noncomputable def waveThreshold (s d : ℝ) : ℝ := -s*waveTerm s d/(9*d*(2+3*d))

noncomputable def neutrinoResidual (s integral : ℝ) : ℝ :=
  -3*s*integral/((2*s-4)*(2*s-3)*(2*s-2))

private theorem gravityFactor_pos (d : ℝ) (hd : 0 ≤ d) : 0 < gravityFactor d := by
  unfold gravityFactor
  positivity

private theorem kineticFactor_pos {s d : ℝ} (hs : s < 3/4) (hd : 0 ≤ d) :
    0 < kineticFactor s d := by
  have h : 0 < 3-4*s := by linarith
  unfold kineticFactor
  positivity

private theorem kineticDenominator_pos {s d : ℝ} (hs : s < 3/4) (hd : 0 ≤ d) :
    0 < kineticDenominator s d := by
  have h₁ : 0 < 3-2*s := by linarith
  have h₂ : 0 < 3-s := by linarith
  unfold kineticDenominator
  positivity

theorem arbitrary_vacuum_initial_scale (s d h vacuum : ℝ) :
    clockHubble s d h 0 = h ∧
    3*gravityFactor d*h^2 = vacuum+clockPotential s d h vacuum 0+2*s*h^2 := by
  have hInit : clockHubble s d h 0 = h := by simp [clockHubble]
  refine ⟨hInit, ?_⟩
  unfold clockPotential
  rw [hInit]
  ring

theorem reconstructed_positive_vacuum_history (s d h vacuum t : ℝ)
    (hs : 0 ≤ s) (hd : 0 ≤ d) (hh : 0 < h) (ht : 0 ≤ t) :
    0 < clockHubble s d h t ∧
    HasDerivAt (clockHubble s d h) (-(s/gravityFactor d)*(clockHubble s d h t)^2) t ∧
    3*gravityFactor d*(clockHubble s d h t)^2 =
      vacuum+clockPotential s d h vacuum t+2*s*(clockHubble s d h t)^2 := by
  have hg := gravityFactor_pos d hd
  have hDen : 0 < 1+(s/gravityFactor d)*h*t := by positivity
  have hDer : HasDerivAt (fun u : ℝ => 1+(s/gravityFactor d)*h*u)
      ((s/gravityFactor d)*h) t := by
    convert (hasDerivAt_const t (1:ℝ)).add
      ((hasDerivAt_id t).const_mul ((s/gravityFactor d)*h)) using 1 <;> first | rfl | simp
  have hQuot := (hasDerivAt_const t h).div hDer hDen.ne'
  refine ⟨by unfold clockHubble; positivity, ?_, ?_⟩
  · unfold clockHubble
    convert hQuot using 1
    field_simp [hDen.ne',hg.ne']
    <;> ring
  · unfold clockPotential
    ring

theorem fixed_lapse_matching_transmits_additive_vacuum_shift (s d v r delta y₁ y₂ : ℝ)
    (hs : s < 3/4) (hd : 0 ≤ d)
    (h₁ : (3*gravityFactor d-2*s)*y₁ = r+v)
    (h₂ : (3*gravityFactor d-2*s)*y₂ = r+delta+v) :
    y₂-y₁ = delta/(3*gravityFactor d-2*s) := by
  have hc : 0 < 3*gravityFactor d-2*s := by
    unfold gravityFactor
    linarith
  apply (eq_div_iff hc.ne').2
  nlinarith only [h₁,h₂]

theorem residual_positivity_requires_positive_scrambling (s integral : ℝ)
    (hs : s < 1) (hi : 0 < integral) :
    0 < neutrinoResidual s integral ↔ 0 < s := by
  have h₁ : 0 < 4-2*s := by linarith
  have h₂ : 0 < 3-2*s := by linarith
  have h₃ : 0 < 2-2*s := by linarith
  have hden : 0 < (4-2*s)*(3-2*s)*(2-2*s) := by positivity
  have hrewrite : neutrinoResidual s integral =
      (s*(3*integral))/((4-2*s)*(3-2*s)*(2-2*s)) := by
    unfold neutrinoResidual
    rw [show (2*s-4)*(2*s-3)*(2*s-2) = -((4-2*s)*(3-2*s)*(2-2*s)) by ring,
      div_neg]
    ring
  rw [hrewrite, lt_div_iff₀ hden, zero_mul]
  constructor
  · intro hp
    by_contra! hn
    exact (mul_nonpos_of_nonpos_of_nonneg hn (by positivity)).not_gt hp
  · intro hp
    positivity

theorem positive_scrambling_is_ghost_for_nonnegative_deformation (s d : ℝ)
    (hs : 0 < s) (hsmall : s < 3/4) (hd : 0 ≤ d) :
    kineticCoefficient s d < 0 := by
  have hf := kineticFactor_pos hsmall hd
  have hden := kineticDenominator_pos hsmall hd
  have h0 : -3*s < 0 := by linarith
  exact div_neg_of_neg_of_pos (mul_neg_of_neg_of_pos h0 hf) hden

theorem positive_neutrino_residual_excludes_ghost_free_clock (s d integral : ℝ)
    (hsmall : s < 3/4) (hd : 0 ≤ d) (hi : 0 < integral)
    (hscale : 0 < neutrinoResidual (s/gravityFactor d) integral) :
    kineticCoefficient s d < 0 := by
  have hLow : 1 ≤ gravityFactor d := by unfold gravityFactor; linarith
  have hg := gravityFactor_pos d hd
  have hEf : s/gravityFactor d < 1 := by
    apply (div_lt_iff₀ hg).2
    linarith
  have hPos := (residual_positivity_requires_positive_scrambling _ _ hEf hi).mp hscale
  have hs : 0 < s := by
    have hh := (lt_div_iff₀ hg).mp hPos
    simpa using hh
  exact positive_scrambling_is_ghost_for_nonnegative_deformation s d hs hsmall hd

theorem negative_scrambling_gives_positive_clock_kinetic (s d : ℝ)
    (hs : s < 0) (hd : 0 ≤ d) : 0 < kineticCoefficient s d := by
  have hsmall : s < 3/4 := by linarith
  have hf := kineticFactor_pos hsmall hd
  have hden := kineticDenominator_pos hsmall hd
  have h0 : 0 < -3*s := by linarith
  exact div_pos (mul_pos h0 hf) hden

theorem minimal_negative_clock_has_negative_gradient_at_every_wavenumber (s q : ℝ)
    (hs : s < 0) : waveSpeed s 0 q < 0 := by
  have hsmall : s < 3/4 := by linarith
  have hf := kineticFactor_pos hsmall (le_refl (0:ℝ))
  have h0 : 0 < -3*s := by linarith
  have hw : 0 < waveTerm s 0 := by
    unfold waveTerm
    norm_num
    linarith
  have hdiv : 0 < -3*s*(2+3*(0:ℝ))*kineticFactor s 0 := by positivity
  unfold waveSpeed
  apply div_neg_of_neg_of_pos _ hdiv
  simpa using mul_neg_of_neg_of_pos hs hw

theorem extended_clock_exact_gradient_threshold (s d q : ℝ)
    (hs : s < 0) (hd : 0 < d) :
    0 ≤ waveSpeed s d q ↔ waveThreshold s d ≤ q := by
  have hsmall : s < 3/4 := by linarith
  have hf := kineticFactor_pos hsmall hd.le
  have h0 : 0 < -3*s := by linarith
  have hdiv : 0 < -3*s*(2+3*d)*kineticFactor s d := by positivity
  have hc : 0 < 9*d*(2+3*d) := by positivity
  unfold waveSpeed waveThreshold
  rw [le_div_iff₀ hdiv, zero_mul, div_le_iff₀ hc]
  constructor <;> intro hp <;> linarith only [hp]

theorem exact_threshold_exceeds_leading_approximation (s d : ℝ)
    (hs : s < 0) (hd : 0 < d) :
    -10*s/(3*d) < waveThreshold s d := by
  have hd₁ : 0 < 9*(2+3*d) := by positivity
  have hDiff : 0 < waveTerm s d - 30*(2+3*d) := by
    have hp : 0 < 18*d+27*d^2+(-8*s)*(5+3*d) := by
      have hh : 0 < -8*s := by linarith
      positivity
    convert hp using 1
    unfold waveTerm
    ring
  have hRatio : (10:ℝ)/3 < waveTerm s d/(9*(2+3*d)) := by
    apply (lt_div_iff₀ hd₁).2
    linarith only [hDiff]
  have hm : 0 < -s/d := div_pos (neg_pos.mpr hs) hd
  have hBound := mul_lt_mul_of_pos_left hRatio hm
  have hG : 0 < 2+3*d := by positivity
  unfold waveThreshold
  convert hBound using 1 <;> field_simp [hd.ne',hG.ne'] <;> ring

end ImaginedCosmos.Census.ScramblingClock
