import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hfirst : 0 < 2 * s - 1 := by linarith
  have hsecond : 0 < 2 * s - 3 := by linarith
  unfold rightEndpointRatio
  rw [div_pow]
  apply (div_le_div_iff₀ (pow_pos hfirst 2) hsecond).mpr
  nlinarith only [hs]

theorem left_endpoint_telescoping_bound (t : ℝ) (ht : 1 ≤ t) :
    leftEndpointRatio t ≤ t / (t + 1) := by
  have hplus : 0 < 2 * t + 1 := by linarith
  have hsucc : 0 < t + 1 := by linarith
  unfold leftEndpointRatio
  rw [div_pow]
  apply (div_le_div_iff₀ (pow_pos hplus 2) hsucc).mpr
  nlinarith only [ht]

theorem harmonic_product_identity (i r : ℝ) (hi : 0 ≤ i) (hr : i < r) :
    1 / ((i + 1) * (r - i)) = (1 / (i + 1) + 1 / (r - i)) / (r + 1) := by
  have hleft : i + 1 ≠ 0 := by linarith
  have hright : r - i ≠ 0 := by linarith
  have htotal : r + 1 ≠ 0 := by linarith
  field_simp
  <;> ring

theorem harmonic_inverse_norm_bound (d r harmonics inverseNorm : ℝ)
    (hd : 0 < d) (hr : r = d / 2) (hH : 0 ≤ harmonics)
    (hn : inverseNorm ≤ (32 / d) * (2 * harmonics / (r + 1))) :
    inverseNorm ≤ 128 * harmonics / d ^ 2 := by
  have hden : 0 < r + 1 := by linarith
  have hscale : 0 ≤ 32 / d := by positivity
  have hhalf : d / 2 ≤ r + 1 := by linarith
  have hinner :
      2 * harmonics / (r + 1) ≤ 2 * harmonics / (d / 2) :=
    div_le_div_of_nonneg_left (by positivity) (by positivity) hhalf
  calc
    _ ≤ (32 / d) * (2 * harmonics / (d / 2)) :=
      hn.trans (mul_le_mul_of_nonneg_left hinner hscale)
    _ = _ := by field_simp <;> ring

theorem inverse_bound_gives_volume_gap (d harmonics inverseNorm q : ℝ)
    (hd : 0 < d) (hH : 0 < harmonics) (hq : 0 < q)
    (hinv : inverseNorm = 1 / q)
    (hbound : inverseNorm ≤ 128 * harmonics / d ^ 2) :
    Real.sqrt (d ^ 2 / (128 * harmonics)) ≤ Real.sqrt q := by
  rw [hinv] at hbound
  have hprod0 := (div_le_div_iff₀ hq (show 0 < d ^ 2 by positivity)).mp hbound
  have hprod : d ^ 2 ≤ (128 * harmonics) * q := by nlinarith only [hprod0]
  exact Real.sqrt_le_sqrt ((div_le_iff₀ (by positivity)).mpr (by simpa [mul_comm] using hprod))

theorem five_edge_gram_amplification (weights : Fin 5 → ℝ) (g : ℝ) (hg : 0 < g)
    (hpos : ∀ i, 0 < weights i) (hmax : ∀ i, weights i ≤ g) :
    (1 / g) ^ 5 ≤ fiveInverseGramWeight weights := by
  have hpoint (i : Fin 5) :
      1 / g ≤ 1 / weights i :=
    div_le_div_of_nonneg_left (by norm_num) (hpos i) (hmax i)
  unfold fiveInverseGramWeight
  have hprod := Finset.prod_le_prod₀
      (s := (Finset.univ : Finset (Fin 5)))
      (f := fun _ => 1 / g) (g := fun i => 1 / weights i)
      (fun _ _ => by positivity) (fun i _ => hpoint i)
  simpa using hprod

theorem gram_weighted_sum_lower_bound {ι : Type*} (rows : Finset ι)
    (raw transfer : ι → ℝ) (lower : ℝ)
    (hraw : ∀ i ∈ rows, 0 ≤ raw i) (htransfer : ∀ i ∈ rows, lower ≤ transfer i) :
    lower * ∑ i ∈ rows, raw i ≤ ∑ i ∈ rows, transfer i * raw i := by
  rw [Finset.mul_sum]
  exact Finset.sum_le_sum (fun i hi =>
    mul_le_mul_of_nonneg_right (htransfer i hi) (hraw i hi))

theorem positive_volume_gap_transfers_gram_gain (gap lower rawNorm corrNorm volume : ℝ)
    (hgap : 0 ≤ gap) (hnorm : lower * rawNorm ≤ corrNorm)
    (hvolume : gap * corrNorm ≤ volume) :
    gap * lower * rawNorm ≤ volume := by
  rw [mul_assoc]
  exact (mul_le_mul_of_nonneg_left hnorm hgap).trans hvolume

theorem pair_spin_shell_power_counting (n v : ℝ) (hn : n ≠ 0) :
    pairSpinVolumeShellFactor n v = n ^ 5 * v := by
  unfold pairSpinVolumeShellFactor
  field_simp

end ImaginedCosmos.Census.GftEprlEdge
