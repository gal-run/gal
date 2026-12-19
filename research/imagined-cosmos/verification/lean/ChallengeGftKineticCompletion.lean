import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
open Filter Set
open scoped Topology

namespace ImaginedCosmos.Census.GftKineticCompletion

noncomputable def positionMomentumVolume (L p v z : ℝ) : ℝ :=
  (v / 4) * (L ^ 2 * z ^ 2 / (1 - z ^ 2) + p ^ 2 * (1 - z ^ 2) ^ 3)

noncomputable def rescaledVolume (L p v z : ℝ) : ℝ :=
  (v / 4) * (L ^ 2 * z ^ 2 / (1 + z) + (1 - z) * p ^ 2 * (1 - z ^ 2) ^ 3)

noncomputable def rescaledVolumeSlope (L p v z : ℝ) : ℝ :=
  (v / 4) * (L ^ 2 * (2 * z + z ^ 2) / (1 + z) ^ 2
    - p ^ 2 * (1 - z ^ 2) ^ 3 - 6 * z * (1 - z) * p ^ 2 * (1 - z ^ 2) ^ 2)

noncomputable def classicalHubble (L p v piChi gamma z : ℝ) : ℝ :=
  (piChi * gamma / (3 * L)) *
    (((1 - z) * rescaledVolumeSlope L p v z + rescaledVolume L p v z) /
      rescaledVolume L p v z ^ 2)

noncomputable def orderingPotential (k L y : ℝ) : ℝ :=
  (k ^ 2 * y ^ 2 - k * (L ^ 2 + y ^ 2)) / (L ^ 2 - y ^ 2) ^ 2

noncomputable def volumeCeiling (L v k energy : ℝ) : ℝ :=
  (v / 4) * (L ^ 2 / 2 + L ^ 3 * Real.sqrt (energy + k ^ 2 / (4 * L ^ 2))
    + (2 * Real.sqrt energy + |k + 3 / 2| / L) ^ 2 - 2)

theorem rescaled_classical_volume_identity (L p v z : ℝ)
    (hzLeft : -1 < z) (hzRight : z < 1) :
    (1 - z) * positionMomentumVolume L p v z = rescaledVolume L p v z := by
  sorry

theorem rescaled_classical_volume_derivative (L p v z : ℝ) (hz : 1 + z ≠ 0) :
    HasDerivAt (rescaledVolume L p v) (rescaledVolumeSlope L p v z) z := by
  sorry

set_option maxHeartbeats 1000000 in
theorem classical_hubble_limit (L p v piChi gamma : ℝ) (hL : 0 < L) (hv : 0 < v) :
    Tendsto (classicalHubble L p v piChi gamma) (nhdsWithin 1 (Iio 1))
      (𝓝 (8 * piChi * gamma / (3 * v * L ^ 3))) := by
  sorry

theorem ordering_potential_difference_is_square (k L y : ℝ) (hL : L ≠ 0)
    (hq : L ^ 2 - y ^ 2 ≠ 0) :
    orderingPotential k L y - orderingPotential 1 L y + k ^ 2 / (4 * L ^ 2) =
      (L * (k - 1) / (L ^ 2 - y ^ 2) - k / (2 * L)) ^ 2 := by
  sorry

theorem ordering_potential_frontier (k L y : ℝ) (hL : L ≠ 0)
    (hq : L ^ 2 - y ^ 2 ≠ 0) :
    orderingPotential 1 L y ≤ orderingPotential k L y + k ^ 2 / (4 * L ^ 2) := by
  sorry

theorem position_from_weighted_identity (L integral energy k moment : ℝ) (hL : 0 < L)
    (_henergy : 0 ≤ energy)
    (hweight : 2 * L ^ 2 * integral - 3 ≤ 2 * L * Real.sqrt energy)
    (htransfer : energy ≤ moment + k ^ 2 / (4 * L ^ 2)) :
    L ^ 4 * integral - L ^ 2 ≤
      L ^ 2 / 2 + L ^ 3 * Real.sqrt (moment + k ^ 2 / (4 * L ^ 2)) := by
  sorry

theorem physical_momentum_coefficient_bound (L y : ℝ) (hL : 0 < L)
    (hq : 0 ≤ L ^ 2 - y ^ 2) :
    |y| * Real.sqrt (L ^ 2 - y ^ 2) / L ^ 3 ≤ 1 / (2 * L) := by
  sorry

theorem conserved_energy_controls_volume (L v k energy form xMoment pNorm : ℝ)
    (hL : 0 < L) (hv : 0 < v) (_hform : 0 ≤ form) (henergy : form ≤ energy)
    (hp : 0 ≤ pNorm)
    (hxBound : xMoment ≤ L ^ 2 / 2 + L ^ 3 * Real.sqrt (form + k ^ 2 / (4 * L ^ 2)))
    (hpBound : pNorm ≤ 2 * Real.sqrt form + |k + 3 / 2| / L) :
    (v / 4) * (xMoment + pNorm ^ 2 - 2) ≤ volumeCeiling L v k energy := by
  sorry

theorem uniform_volume_excludes_eternal_exponential_growth (h vStart bound : ℝ)
    (hh : 0 < h) (hv : 0 < vStart) (volume : ℝ → ℝ)
    (hbound : ∀ t, 0 ≤ t → volume t ≤ bound)
    (hgrowth : ∀ t, 0 ≤ t → vStart * Real.exp (3 * h * t) ≤ volume t) :
    False := by
  sorry

end ImaginedCosmos.Census.GftKineticCompletion
