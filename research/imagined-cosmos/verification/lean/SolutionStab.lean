import Mathlib

namespace ImaginedCosmos.Census.Stab

noncomputable def soundSpeedSq (a b : ℝ) : ℝ := b / a

def Stable (a b : ℝ) : Prop := 0 < a ∧ 0 ≤ soundSpeedSq a b

noncomputable def forceRatio (α : ℝ) : ℝ := 1 + 2 * α ^ 2

theorem stab_sound_sign (a b : ℝ) (ha : 0 < a) :
    0 ≤ soundSpeedSq a b ↔ 0 ≤ b := by
  unfold soundSpeedSq
  constructor
  · intro h
    by_contra hb
    push_neg at hb
    have hneg : b / a < 0 := div_neg_of_neg_of_pos hb ha
    linarith
  · intro h
    exact div_nonneg h (le_of_lt ha)

theorem stab_region (a b : ℝ) :
    Stable a b ↔ 0 < a ∧ 0 ≤ b := by
  unfold Stable
  constructor
  · intro h
    obtain ⟨ha, hb⟩ := h
    exact ⟨ha, (stab_sound_sign a b ha).mp hb⟩
  · intro h
    obtain ⟨ha, hb⟩ := h
    exact ⟨ha, (stab_sound_sign a b ha).mpr hb⟩

theorem stab_subluminal (a b : ℝ) (ha : 0 < a) (hb0 : 0 ≤ b) (hba : b ≤ a) :
    0 ≤ soundSpeedSq a b ∧ soundSpeedSq a b ≤ 1 := by
  unfold soundSpeedSq
  constructor
  · exact div_nonneg hb0 (le_of_lt ha)
  · rw [div_le_one ha]
    exact hba

theorem stab_force (α : ℝ) :
    forceRatio α = 1 ↔ α = 0 := by
  unfold forceRatio
  constructor
  · intro h
    have h2 : 2 * α ^ 2 = 0 := by linarith
    have h3 : α ^ 2 = 0 := by linarith
    by_contra hne
    have hpos : (0:ℝ) < α ^ 2 := sq_pos_of_ne_zero hne
    linarith
  · intro h
    rw [h]
    norm_num

end ImaginedCosmos.Census.Stab
