import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
namespace ImaginedCosmos.Census.PregeometricSector

open scoped BigOperators

noncomputable def curvatureRatio (a : ℝ) (k : ℕ) : ℝ :=
  (3*Real.pi/2)/(a+2*Real.pi*(k:ℝ))

noncomputable def sectorEntropy (a : ℝ) (k : ℕ) : ℝ :=
  2*a+4*Real.pi*(k:ℝ)

noncomputable def entropyWeight (a : ℝ) (k : ℕ) : ℝ :=
  Real.exp (sectorEntropy a k)

noncomputable def cutoffTotal (a : ℝ) (N : ℕ) : ℝ :=
  ∑ k ∈ Finset.range (N+1), entropyWeight a k

noncomputable def cutoffProbability (a : ℝ) (N k : ℕ) : ℝ :=
  if k ≤ N then entropyWeight a k / cutoffTotal a N else 0

theorem curvature_ratio_recovers_exact_entropy (a : ℝ) (k : ℕ) (ha : 0<a) :
    3*Real.pi/curvatureRatio a k = sectorEntropy a k := by
  sorry

theorem curvature_falls_between_adjacent_sectors (a : ℝ) (k : ℕ) (ha : 0<a) :
    curvatureRatio a (k+1)<curvatureRatio a k := by
  sorry

theorem adjacent_entropy_weight_ratio (a : ℝ) (k : ℕ) :
    entropyWeight a (k+1)=entropyWeight a k*Real.exp (4*Real.pi) := by
  sorry

theorem entropy_weight_strictly_increases (a : ℝ) :
    StrictMono (entropyWeight a) := by
  sorry

theorem no_finite_maximum_entropy_sector (a : ℝ) (k : ℕ) :
    ∃ j>k, entropyWeight a k<entropyWeight a j := by
  sorry

theorem cutoff_total_positive (a : ℝ) (N : ℕ) : 0<cutoffTotal a N := by
  sorry

theorem entropy_totals_exceed_every_finite_bound (a bound : ℝ) (ha : 0<a) :
    ∃ N, bound<cutoffTotal a N := by
  sorry

theorem finite_cutoff_mode_is_its_upper_boundary (a : ℝ) (N k : ℕ) (hk : k<N) :
    cutoffProbability a N k<cutoffProbability a N N := by
  sorry

theorem exact_weighted_sector_ratio_at_finite_cutoff (a : ℝ) (N k : ℕ) (hk : k ≤ N) :
    cutoffProbability a N k =
      cutoffProbability a N N*Real.exp (4*Real.pi*((k:ℝ)-(N:ℝ))) := by
  sorry

end ImaginedCosmos.Census.PregeometricSector
