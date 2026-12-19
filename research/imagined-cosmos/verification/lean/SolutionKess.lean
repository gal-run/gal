import Mathlib

namespace ImaginedCosmos.Census.Kess

noncomputable def soundSpeedSq (a b : ℝ) : ℝ := b / a

def Stable (a b : ℝ) : Prop := 0 < a ∧ 0 ≤ soundSpeedSq a b

theorem kess_x2_stable (X : ℝ) (hX : 0 < X) :
    Stable (6 * X) (2 * X) ∧ soundSpeedSq (6 * X) (2 * X) = 1 / 3 := by
  unfold Stable soundSpeedSq
  constructor
  · constructor
    · positivity
    · exact div_nonneg (by positivity) (by positivity)
  · field_simp [ne_of_gt hX]
    ring

theorem kess_cs2_form (p : ℝ) (hp0 : p ≠ 0) (hp2 : 2 * p - 1 ≠ 0) :
    soundSpeedSq (p * (2 * p - 1)) p = 1 / (2 * p - 1) := by
  unfold soundSpeedSq
  field_simp [hp0, hp2]

theorem kess_stable_iff (p : ℝ) :
    Stable (p * (2 * p - 1)) p ↔ 1 / 2 < p := by
  unfold Stable soundSpeedSq
  constructor
  · intro h
    obtain ⟨ha, hb⟩ := h
    have hp : 0 < p := by
      by_contra hcon
      push_neg at hcon
      by_cases hp0 : p = 0
      · rw [hp0] at ha
        norm_num at ha
      · have hplt : p < 0 := by exact lt_of_le_of_ne hcon hp0
        have h2 : 2 * p - 1 < 0 := by linarith
        have hcs : p / (p * (2 * p - 1)) = 1 / (2 * p - 1) := by
          field_simp [hp0, ne_of_lt h2]
        rw [hcs] at hb
        have hneg : (1:ℝ) / (2 * p - 1) < 0 :=
          div_neg_of_pos_of_neg (by norm_num) h2
        linarith
    by_contra hcon
    push_neg at hcon
    have h2 : 2 * p - 1 ≤ 0 := by linarith
    by_cases h20 : 2 * p - 1 = 0
    · rw [h20] at ha
      simp at ha
    · have h2lt : 2 * p - 1 < 0 := by exact lt_of_le_of_ne h2 h20
      have ha' : p * (2 * p - 1) < 0 := mul_neg_of_pos_of_neg hp h2lt
      linarith
  · intro hp
    have h1 : (0:ℝ) < 2 * p - 1 := by linarith
    have ha : (0:ℝ) < p * (2 * p - 1) := mul_pos (by linarith) h1
    exact ⟨ha, div_nonneg (by linarith) (le_of_lt ha)⟩

theorem kess_subluminal (p : ℝ) (hp : 1 ≤ p) :
    0 < soundSpeedSq (p * (2 * p - 1)) p ∧ soundSpeedSq (p * (2 * p - 1)) p ≤ 1 := by
  have hp0 : p ≠ 0 := by linarith
  have hp2 : 2 * p - 1 ≠ 0 := by
    intro hzz
    linarith
  rw [kess_cs2_form p hp0 hp2]
  constructor
  · rw [div_pos_iff]
    exact Or.inl ⟨by norm_num, by linarith⟩
  · rw [div_le_one (by linarith : (0:ℝ) < 2 * p - 1)]
    linarith

end ImaginedCosmos.Census.Kess
