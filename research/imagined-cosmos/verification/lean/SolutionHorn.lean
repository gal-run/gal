import Mathlib

namespace ImaginedCosmos.Census.Horn

def cT2 (αT : ℝ) : ℝ := 1 + αT

theorem horndeski_luminal_iff (αT : ℝ) :
    cT2 αT = 1 ↔ αT = 0 := by
  unfold cT2
  constructor <;> intro h <;> linarith

theorem horndeski_excluded (αT ε : ℝ) (h : ε < |αT|) :
    ¬ (|αT| ≤ ε) := by
  exact not_le_of_gt h

end ImaginedCosmos.Census.Horn
