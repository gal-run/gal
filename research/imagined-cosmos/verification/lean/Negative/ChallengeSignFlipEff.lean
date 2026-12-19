import Mathlib

/-!
PAIRED CHALLENGE for N1: the statement of the sign-flipped world (ν ↦ −ν). Not a canonical claim; it exists so
that `Negative.SignFlipEff` can be shown to be accepted against its own statement.
-/

namespace ImaginedCosmos

noncomputable def matterScale (z : ℝ) : ℝ := (1 + z) ^ 3

noncomputable def lcdmE2 (Ωm z : ℝ) : ℝ := Ωm * matterScale z + (1 - Ωm)

noncomputable def rvmE2 (Ωm ν z : ℝ) : ℝ := (Ωm * matterScale z + (1 - Ωm) + ν) / (1 + ν)

theorem rvm_eq_lcdm_effective_matter (Ωm ν z : ℝ) (hν : ν ≠ -1) :
    rvmE2 Ωm ν z = lcdmE2 (Ωm / (1 + ν)) z := by
  sorry

end ImaginedCosmos
