import Mathlib

namespace ImaginedCosmos.Census.Degen

noncomputable def vacA (a s : ℝ) : ℝ := a + s

noncomputable def vacB (b t : ℝ) : ℝ := b + t

theorem degen_realises :
    ∀ L : ℝ, ∃ a b s t : ℝ, vacA a s = L ∧ vacB b t = L := by
  intro L
  exact ⟨L, L, 0, 0, by unfold vacA; ring, by unfold vacB; ring⟩

theorem degen_condition (a b s t : ℝ) :
    vacA a s = vacB b t ↔ a - b = t - s := by
  unfold vacA vacB
  constructor <;> intro h <;> linarith

theorem degen_sensitivity (a b s t δ : ℝ) :
    vacA a (s + δ) - vacB b t = (vacA a s - vacB b t) + δ := by
  unfold vacA vacB
  ring

theorem degen_shift_free (a b t : ℝ) :
    ∃ s : ℝ, vacA a s = vacB b t ∧ vacA a s = b + t := by
  exact ⟨b + t - a, by unfold vacA vacB; ring, by unfold vacA; ring⟩

end ImaginedCosmos.Census.Degen
