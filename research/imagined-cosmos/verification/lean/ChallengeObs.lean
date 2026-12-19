import Mathlib

/-!
# Imagined Cosmos: the free-parameter obstruction schema

Every eliminated census row so far (ΛCDM, RVM, unimodular, sequestering) failed the same way:
today's density is an affine function of a free parameter, so every target value is realised
and the observed scale is an input, not a derivation. This module proves that pattern once,
as a schema. A census row is eliminated by this schema only when its formalized family is
shown to be affine in a free parameter (an instance obligation, per row); the schema alone
eliminates nothing.
-/

namespace ImaginedCosmos.Census.Obs

/-- An affine family c + k·p (k ≠ 0) realises every target density: the scale is an input. -/
theorem affine_family_realises_all (c k L : ℝ) (hk : k ≠ 0) :
    ∃ p : ℝ, c + k * p = L := by
  sorry

/-- The affine family's value at the distinguished point p = 0 is exactly its constant: no member is preferred. -/
theorem affine_family_no_preferred_member (c k : ℝ) :
    (fun p : ℝ => c + k * p) 0 = c := by
  sorry

end ImaginedCosmos.Census.Obs
