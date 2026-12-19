import Mathlib

namespace ImaginedCosmos.Census.Meta

noncomputable def metaScale (m H : ℝ) : ℝ := if H ≤ m then m else H

theorem meta_frozen (m H : ℝ) (h : H ≤ m) :
    metaScale m H = m := by
  unfold metaScale
  rw [if_pos h]

theorem meta_unfrozen (m H : ℝ) (h : m < H) :
    metaScale m H = H := by
  unfold metaScale
  rw [if_neg (by linarith : ¬ H ≤ m)]

theorem meta_threshold_iff (m H : ℝ) (hm : 0 < m) (hH : 0 < H) :
    metaScale m H = m ↔ H ≤ m := by
  unfold metaScale
  by_cases h : H ≤ m
  · rw [if_pos h]
    exact iff_of_true rfl h
  · rw [if_neg h]
    constructor
    · intro hcontra
      have : m < H := by
        by_contra hc
        push_neg at hc
        exact h hc
      linarith
    · intro habs
      exact absurd habs h

theorem meta_input :
    ∀ L : ℝ, 0 < L → ∃ m H : ℝ, metaScale m H = L := by
  intro L hL
  exact ⟨L, L / 2, by
    unfold metaScale
    rw [if_pos (by linarith : L / 2 ≤ L)]⟩

end ImaginedCosmos.Census.Meta
