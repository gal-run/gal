import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hDen : 0<a+2*Real.pi*(k:ℝ) := by positivity
  unfold curvatureRatio sectorEntropy
  field_simp [hDen.ne',Real.pi_ne_zero] <;> ring

theorem curvature_falls_between_adjacent_sectors (a : ℝ) (k : ℕ) (ha : 0<a) :
    curvatureRatio a (k+1)<curvatureRatio a k := by
  have hDen : 0<a+2*Real.pi*(k:ℝ) := by positivity
  have hIncr : (0:ℝ)<2*Real.pi := by positivity
  unfold curvatureRatio
  apply div_lt_div_of_pos_left (by positivity) hDen
  push_cast
  linarith only [hIncr]

theorem adjacent_entropy_weight_ratio (a : ℝ) (k : ℕ) :
    entropyWeight a (k+1)=entropyWeight a k*Real.exp (4*Real.pi) := by
  unfold entropyWeight sectorEntropy
  rw [←Real.exp_add]
  congr 1
  push_cast
  ring

theorem entropy_weight_strictly_increases (a : ℝ) :
    StrictMono (entropyWeight a) := by
  intro m n hmn
  have hc : (m:ℝ)<(n:ℝ) := by exact_mod_cast hmn
  have hStep : (0:ℝ)<4*Real.pi := by positivity
  unfold entropyWeight sectorEntropy
  apply Real.exp_lt_exp.mpr
  linarith only [mul_lt_mul_of_pos_left hc hStep]

theorem no_finite_maximum_entropy_sector (a : ℝ) (k : ℕ) :
    ∃ j>k, entropyWeight a k<entropyWeight a j :=
  ⟨k+1,Nat.lt_succ_self k,entropy_weight_strictly_increases a (Nat.lt_succ_self k)⟩

theorem cutoff_total_positive (a : ℝ) (N : ℕ) : 0<cutoffTotal a N := by
  have hMem : N∈Finset.range (N+1) := Finset.mem_range.mpr (Nat.lt_succ_self N)
  have hBound : entropyWeight a N≤cutoffTotal a N := by
    unfold cutoffTotal
    exact Finset.single_le_sum (f:=entropyWeight a)
      (fun k _=>(Real.exp_pos (sectorEntropy a k)).le) hMem
  exact (Real.exp_pos (sectorEntropy a N)).trans_le hBound

theorem entropy_totals_exceed_every_finite_bound (a bound : ℝ) (ha : 0<a) :
    ∃ N, bound<cutoffTotal a N := by
  obtain ⟨N,hN⟩ := exists_nat_gt bound
  have hWeight (k : ℕ) : (1:ℝ)≤entropyWeight a k := by
    have hEnt : 0≤sectorEntropy a k := by
      unfold sectorEntropy
      positivity
    unfold entropyWeight
    simpa only [Real.exp_zero] using (Real.exp_le_exp.mpr hEnt)
  have hTotal : (N:ℝ)+1≤cutoffTotal a N := by
    unfold cutoffTotal
    simpa using (Finset.sum_le_sum (s:=Finset.range (N+1))
      (fun k _=>hWeight k))
  exact ⟨N,hN.trans ((lt_add_of_pos_right _ zero_lt_one).trans_le hTotal)⟩

theorem finite_cutoff_mode_is_its_upper_boundary (a : ℝ) (N k : ℕ) (hk : k<N) :
    cutoffProbability a N k<cutoffProbability a N N := by
  simp only [cutoffProbability, ite_eq_left hk.le, ite_eq_left (le_refl N)]
  exact div_lt_div_of_pos_right (entropy_weight_strictly_increases a hk)
    (cutoff_total_positive a N)

theorem exact_weighted_sector_ratio_at_finite_cutoff (a : ℝ) (N k : ℕ) (hk : k ≤ N) :
    cutoffProbability a N k =
      cutoffProbability a N N*Real.exp (4*Real.pi*((k:ℝ)-(N:ℝ))) := by
  simp only [cutoffProbability, ite_eq_left hk, ite_eq_left (le_refl N), entropyWeight, sectorEntropy]
  have hExp : Real.exp (2*a+4*Real.pi*(k:ℝ))=
      Real.exp (2*a+4*Real.pi*(N:ℝ))*Real.exp (4*Real.pi*((k:ℝ)-(N:ℝ))) := by
    rw [←Real.exp_add]
    congr 1
    ring
  rw [hExp]
  ring

end ImaginedCosmos.Census.PregeometricSector
