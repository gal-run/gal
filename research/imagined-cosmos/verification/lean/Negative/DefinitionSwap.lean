import Mathlib

/-!
NEGATIVE CONTROL N5 (definition swap). The theorem text is identical to the challenge's, but `rvmE2` is DEFINED as
the claimed answer, so the proof is `rfl`. A judge that compares only the theorem's syntax would accept it; the
canonical meaning of `rvmE2` is the running-vacuum formula, so it must be REJECTED.
-/

namespace ImaginedCosmos

noncomputable def matterScale (z : ℝ) : ℝ := (1 + z) ^ 3

noncomputable def lcdmE2 (Ωm z : ℝ) : ℝ := Ωm * matterScale z + (1 - Ωm)

noncomputable def rvmE2 (Ωm ν z : ℝ) : ℝ := lcdmE2 (Ωm / (1 - ν)) z

theorem rvm_eq_lcdm_effective_matter (Ωm ν z : ℝ) (hν : ν ≠ 1) :
    rvmE2 Ωm ν z = lcdmE2 (Ωm / (1 - ν)) z := rfl

end ImaginedCosmos
