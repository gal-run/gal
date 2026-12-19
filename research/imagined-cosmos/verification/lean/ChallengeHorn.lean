import Mathlib

/-!
# Imagined Cosmos census: Horndeski/Galileon GW-speed filter, conditional form

In Horndeski-type theories the tensor speed excess α_T shifts the gravitational-wave
speed: c_T² = 1 + α_T. GW170817/GRB170817A bound |α_T| at the 10⁻¹⁵ level (data, taken
here as a named hypothesis ε, not proved). Questions at this level: which candidates
the filter passes exactly, and what it excludes under the stated bound. Perturbations,
screening and the surviving EFT functions are dynamics, outstanding (census).
-/

namespace ImaginedCosmos.Census.Horn

/-- Squared tensor speed in terms of the Horndeski excess α_T. -/
def cT2 (αT : ℝ) : ℝ := 1 + αT

/-- Exactly luminal propagation iff the excess vanishes. -/
theorem horndeski_luminal_iff (αT : ℝ) :
    cT2 αT = 1 ↔ αT = 0 := by
  sorry

/-- Under the stated data bound (viable candidates satisfy |α_T| ≤ ε), any candidate above the bound is excluded. -/
theorem horndeski_excluded (αT ε : ℝ) (h : ε < |αT|) :
    ¬ (|αT| ≤ ε) := by
  sorry

end ImaginedCosmos.Census.Horn
