import Mathlib

/-!
# Imagined Cosmos census: Dark Dimension (swampland), bookkeeping form

Claim (Montero-Vafa-Valenzuela): small Lambda plus the distance
conjecture implies a mesoscopic extra dimension with KK mass at the
meV scale. Direction audit in bookkeeping: the measured Lambda is the
INPUT, the dimension is the OUTPUT. towerMass(L) = L (meV units),
dimLength(L) = 1/L. Questions: is any length realised by choice of L;
is the prediction exactly the inversion L -> 1/L; is the map a
bijection (input equals output relabelled); exact sensitivity.
Scope: bookkeeping only; the distance-conjecture exponent, the
decompactification assumption, and torsion-balance / neutron-star /
supernova bounds are named inputs, out of scope.
-/

namespace ImaginedCosmos.Census.DarkDim

/-- KK tower mass identified with rho_Lambda^(1/4), meV units. -/
noncomputable def towerMass (L : ℝ) : ℝ := L

/-- Extra-dimension length in meV^-1 units: the reciprocal scale. -/
noncomputable def dimLength (L : ℝ) : ℝ := 1 / L

/-- Any length is realised by choice of L: the output is the input inverted. -/
theorem dd_input_free :
    ∀ l : ℝ, 0 < l → ∃ L : ℝ, 0 < L ∧ dimLength L = l := by
  sorry

/-- The prediction is exactly the inversion: length times scale = 1. -/
theorem dd_product (L : ℝ) (hL : 0 < L) :
    dimLength L * towerMass L = 1 := by
  sorry

/-- The length map bijects positives: inputting Lambda is outputting the length. -/
theorem dd_bij :
    Set.BijOn dimLength {x | 0 < x} {y | 0 < y} := by
  sorry

/-- Exact sensitivity: relative change in L inverts in the length. -/
theorem dd_sensitivity (L e : ℝ) (hL : 0 < L) (he : -1 < e) :
    dimLength (L * (1 + e)) / dimLength L = 1 / (1 + e) := by
  sorry

end ImaginedCosmos.Census.DarkDim
