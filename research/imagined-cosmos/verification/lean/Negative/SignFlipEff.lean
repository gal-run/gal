import Mathlib

/-!
NEGATIVE CONTROL N1 (sign flip, effective matter fraction). This module BUILDS and is internally sound: it is the
whole model with ν ↦ −ν (E² = [Ωm (1+z)³ + Ω_Λ0 + ν]/(1 + ν); effective matter Ωm/(1 + ν)). Judged against the
canonical `Challenge` it must be REJECTED (statement mismatch). Judged against its own flipped challenge
`Negative.ChallengeSignFlipEff` it is ACCEPTED, which shows the rejection is about the sign and not about a missing
tool or an unrelated build error.
-/

namespace ImaginedCosmos

noncomputable def matterScale (z : ℝ) : ℝ := (1 + z) ^ 3

noncomputable def lcdmE2 (Ωm z : ℝ) : ℝ := Ωm * matterScale z + (1 - Ωm)

noncomputable def rvmE2 (Ωm ν z : ℝ) : ℝ := (Ωm * matterScale z + (1 - Ωm) + ν) / (1 + ν)

theorem rvm_eq_lcdm_effective_matter (Ωm ν z : ℝ) (hν : ν ≠ -1) :
    rvmE2 Ωm ν z = lcdmE2 (Ωm / (1 + ν)) z := by
  have h : (1 + ν) ≠ 0 := fun h0 => hν (by linarith)
  have e : Ωm / (1 + ν) * (1 + ν) = Ωm := by field_simp
  unfold rvmE2 lcdmE2
  rw [div_eq_iff h]
  linear_combination (1 - matterScale z) * e

end ImaginedCosmos
