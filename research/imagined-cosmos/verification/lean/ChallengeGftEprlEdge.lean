import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
open scoped BigOperators

namespace ImaginedCosmos.Census.GftEprlEdge

noncomputable def rightEndpointRatio (s : ℝ) : ℝ :=
  (2 * s / (2 * s - 1)) ^ 2

noncomputable def leftEndpointRatio (t : ℝ) : ℝ :=
  (2 * t / (2 * t + 1)) ^ 2

noncomputable def fiveInverseGramWeight (weights : Fin 5 → ℝ) : ℝ :=
  ∏ i, 1 / weights i

noncomputable def pairSpinVolumeShellFactor (dimension rawVolume : ℝ) : ℝ :=
  dimension ^ 2 * (dimension ^ 10 / dimension ^ 5) *
    (1 / dimension ^ 2) * rawVolume

theorem right_endpoint_telescoping_bound (s : ℝ) (hs : 2 ≤ s) :
    rightEndpointRatio s ≤ (2 * s - 1) / (2 * s - 3) := by
  sorry

theorem left_endpoint_telescoping_bound (t : ℝ) (ht : 1 ≤ t) :
    leftEndpointRatio t ≤ t / (t + 1) := by
  sorry

theorem harmonic_product_identity (i r : ℝ) (hi : 0 ≤ i) (hr : i < r) :
    1 / ((i + 1) * (r - i)) = (1 / (i + 1) + 1 / (r - i)) / (r + 1) := by
  sorry

theorem harmonic_inverse_norm_bound (d r harmonics inverseNorm : ℝ)
    (hd : 0 < d) (hr : r = d / 2) (hH : 0 ≤ harmonics)
    (hn : inverseNorm ≤ (32 / d) * (2 * harmonics / (r + 1))) :
    inverseNorm ≤ 128 * harmonics / d ^ 2 := by
  sorry

theorem inverse_bound_gives_volume_gap (d harmonics inverseNorm q : ℝ)
    (hd : 0 < d) (hH : 0 < harmonics) (hq : 0 < q)
    (hinv : inverseNorm = 1 / q)
    (hbound : inverseNorm ≤ 128 * harmonics / d ^ 2) :
    Real.sqrt (d ^ 2 / (128 * harmonics)) ≤ Real.sqrt q := by
  sorry

theorem five_edge_gram_amplification (weights : Fin 5 → ℝ) (g : ℝ) (hg : 0 < g)
    (hpos : ∀ i, 0 < weights i) (hmax : ∀ i, weights i ≤ g) :
    (1 / g) ^ 5 ≤ fiveInverseGramWeight weights := by
  sorry

theorem gram_weighted_sum_lower_bound {ι : Type*} (rows : Finset ι)
    (raw transfer : ι → ℝ) (lower : ℝ)
    (hraw : ∀ i ∈ rows, 0 ≤ raw i) (htransfer : ∀ i ∈ rows, lower ≤ transfer i) :
    lower * ∑ i ∈ rows, raw i ≤ ∑ i ∈ rows, transfer i * raw i := by
  sorry

theorem positive_volume_gap_transfers_gram_gain (gap lower rawNorm corrNorm volume : ℝ)
    (hgap : 0 ≤ gap) (hnorm : lower * rawNorm ≤ corrNorm)
    (hvolume : gap * corrNorm ≤ volume) :
    gap * lower * rawNorm ≤ volume := by
  sorry

theorem pair_spin_shell_power_counting (n v : ℝ) (hn : n ≠ 0) :
    pairSpinVolumeShellFactor n v = n ^ 5 * v := by
  sorry

end ImaginedCosmos.Census.GftEprlEdge
