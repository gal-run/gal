import Mathlib

namespace ImaginedCosmos.Census.Dyn

noncomputable def soundSpeedSq (a b : ℝ) : ℝ := b / a

def Stable (a b : ℝ) : Prop := 0 < a ∧ 0 ≤ soundSpeedSq a b

theorem dyn_canonical_stable :
    Stable 1 1 ∧ soundSpeedSq 1 1 = 1 := by
  unfold Stable soundSpeedSq
  constructor
  · constructor <;> norm_num
  · norm_num

theorem dyn_phantom_ghost (b : ℝ) :
    ¬ Stable (-1) b := by
  unfold Stable
  intro h
  linarith [h.1]

theorem dyn_gradient_fail (a b : ℝ) (ha : 0 < a) (hb : b < 0) :
    ¬ Stable a b := by
  unfold Stable soundSpeedSq
  intro h
  have hneg : b / a < 0 := div_neg_of_neg_of_pos hb ha
  linarith [h.2]

theorem dyn_coeff_free :
    (∀ s : ℝ, 0 ≤ s → ∃ a b : ℝ, Stable a b ∧ soundSpeedSq a b = s)
    ∧ (∀ s : ℝ, s < 0 → ∃ a b : ℝ, soundSpeedSq a b = s ∧ ¬ Stable a b) := by
  constructor
  · intro s hs
    refine ⟨1, s, ?_, ?_⟩
    · unfold Stable soundSpeedSq
      constructor <;> simp [hs]
    · unfold soundSpeedSq
      norm_num
  · intro s hs
    refine ⟨1, s, ?_, ?_⟩
    · unfold soundSpeedSq
      norm_num
    · unfold Stable soundSpeedSq
      intro h
      obtain ⟨h1, h2⟩ := h
      rw [div_one] at h2
      linarith

end ImaginedCosmos.Census.Dyn
