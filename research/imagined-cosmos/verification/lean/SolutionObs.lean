import Mathlib

namespace ImaginedCosmos.Census.Obs

theorem affine_family_realises_all (c k L : ℝ) (hk : k ≠ 0) :
    ∃ p : ℝ, c + k * p = L := by
  exact ⟨(L - c) / k, by field_simp; ring⟩

theorem affine_family_no_preferred_member (c k : ℝ) :
    (fun p : ℝ => c + k * p) 0 = c := by
  simp

end ImaginedCosmos.Census.Obs
