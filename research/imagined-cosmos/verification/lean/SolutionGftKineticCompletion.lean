import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FunProp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hsum : 1 + z ≠ 0 := by linarith
  have hproduct : 1 - z ^ 2 ≠ 0 := by
    rw [show 1 - z ^ 2 = (1 - z) * (1 + z) by ring]
    exact mul_ne_zero (by linarith) hsum
  unfold positionMomentumVolume rescaledVolume
  field_simp
  ring

theorem rescaled_classical_volume_derivative (L p v z : ℝ) (hz : 1 + z ≠ 0) :
    HasDerivAt (rescaledVolume L p v) (rescaledVolumeSlope L p v z) z := by
  have hvar := hasDerivAt_id z
  have hquot := ((hvar.pow 2).const_mul (L ^ 2)).div (hvar.const_add 1) hz
  have hrest := ((((hasDerivAt_const z (1 : ℝ)).sub hvar).mul
      (hasDerivAt_const z (p ^ 2))).mul
      (((hasDerivAt_const z (1 : ℝ)).sub (hvar.pow 2)).pow 3))
  convert (hquot.add hrest).const_mul (v / 4) using 1
  · rfl
  · unfold rescaledVolumeSlope
    simp only [Pi.sub_apply, Pi.pow_apply, Pi.mul_apply, id_eq]
    field_simp <;> ring

set_option maxHeartbeats 1000000 in
theorem classical_hubble_limit (L p v piChi gamma : ℝ) (hL : 0 < L) (hv : 0 < v) :
    Tendsto (classicalHubble L p v piChi gamma) (nhdsWithin 1 (Iio 1))
      (𝓝 (8 * piChi * gamma / (3 * v * L ^ 3))) := by
  have hsum : (1 : ℝ) + 1 ≠ 0 := by norm_num
  have hs : ContinuousAt (rescaledVolume L p v) 1 := by
    unfold rescaledVolume
    fun_prop (disch := assumption)
  have hsumSq : ((1 : ℝ) + 1) ^ 2 ≠ 0 := pow_ne_zero 2 hsum
  have hslope : ContinuousAt (rescaledVolumeSlope L p v) 1 := by
    have hnum : ContinuousAt (fun z : ℝ => L ^ 2 * (2 * z + z ^ 2)) 1 := by fun_prop
    have hden : ContinuousAt (fun z : ℝ => (1 + z) ^ 2) 1 := by fun_prop
    have hfirst : ContinuousAt (fun z : ℝ => p ^ 2 * (1 - z ^ 2) ^ 3) 1 := by fun_prop
    have hlinear : ContinuousAt (fun z : ℝ => 1 - z) 1 := continuousAt_const.sub continuousAt_id
    have hpoly : ContinuousAt (fun z : ℝ => 1 - z ^ 2) 1 :=
      continuousAt_const.sub (continuousAt_id.pow 2)
    have hconst : ContinuousAt (fun _ : ℝ => p ^ 2) (1 : ℝ) := continuousAt_const
    have hsix : ContinuousAt (fun z : ℝ => 6 * z) 1 := continuousAt_const.mul continuousAt_id
    have hsecond : ContinuousAt (fun z : ℝ => 6 * z * (1 - z) * p ^ 2 * (1 - z ^ 2) ^ 2) 1 :=
      (((hsix.mul hlinear).mul hconst).mul (hpoly.pow 2))
    exact continuousAt_const.mul (((hnum.div hden hsumSq).sub hfirst).sub hsecond)
  have hboundary : rescaledVolume L p v 1 = v * L ^ 2 / 8 := by
    unfold rescaledVolume
    ring
  have hshape : rescaledVolume L p v 1 ^ 2 ≠ 0 := by
    rw [hboundary]
    positivity
  have hc : ContinuousAt (classicalHubble L p v piChi gamma) 1 := by
    have hleft : ContinuousAt (fun z : ℝ => 1 - z) 1 := by fun_prop
    exact continuousAt_const.mul (((hleft.mul hslope).add hs).div (hs.pow 2) hshape)
  have heq : classicalHubble L p v piChi gamma 1 =
      8 * piChi * gamma / (3 * v * L ^ 3) := by
    unfold classicalHubble
    rw [hboundary]
    simp only [sub_self, zero_mul, zero_add]
    field_simp [hL.ne', hv.ne']
  rw [← heq]
  exact hc.tendsto.mono_left nhdsWithin_le_nhds

theorem ordering_potential_difference_is_square (k L y : ℝ) (hL : L ≠ 0)
    (hq : L ^ 2 - y ^ 2 ≠ 0) :
    orderingPotential k L y - orderingPotential 1 L y + k ^ 2 / (4 * L ^ 2) =
      (L * (k - 1) / (L ^ 2 - y ^ 2) - k / (2 * L)) ^ 2 := by
  unfold orderingPotential
  field_simp
  ring

theorem ordering_potential_frontier (k L y : ℝ) (hL : L ≠ 0)
    (hq : L ^ 2 - y ^ 2 ≠ 0) :
    orderingPotential 1 L y ≤ orderingPotential k L y + k ^ 2 / (4 * L ^ 2) := by
  have heq := ordering_potential_difference_is_square k L y hL hq
  linarith [sq_nonneg (L * (k - 1) / (L ^ 2 - y ^ 2) - k / (2 * L))]

theorem position_from_weighted_identity (L integral energy k moment : ℝ) (hL : 0 < L)
    (_henergy : 0 ≤ energy)
    (hweight : 2 * L ^ 2 * integral - 3 ≤ 2 * L * Real.sqrt energy)
    (htransfer : energy ≤ moment + k ^ 2 / (4 * L ^ 2)) :
    L ^ 4 * integral - L ^ 2 ≤
      L ^ 2 / 2 + L ^ 3 * Real.sqrt (moment + k ^ 2 / (4 * L ^ 2)) := by
  have hscaled := mul_le_mul_of_nonneg_left hweight (show 0 ≤ L ^ 2 / 2 by positivity)
  have hscale := mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt htransfer)
    (show 0 ≤ L ^ 3 by positivity)
  calc
    L ^ 4 * integral - L ^ 2 ≤ L ^ 2 / 2 + L ^ 3 * Real.sqrt energy := by
      linarith only [hscaled]
    _ ≤ _ := add_le_add_right hscale _

theorem physical_momentum_coefficient_bound (L y : ℝ) (hL : 0 < L)
    (hq : 0 ≤ L ^ 2 - y ^ 2) :
    |y| * Real.sqrt (L ^ 2 - y ^ 2) / L ^ 3 ≤ 1 / (2 * L) := by
  have hsq : (2 * (|y| * Real.sqrt (L ^ 2 - y ^ 2))) ^ 2 ≤ (L ^ 2) ^ 2 := by
    calc
      _ = 4 * y ^ 2 * (L ^ 2 - y ^ 2) := by
        rw [show (2 * (|y| * Real.sqrt (L ^ 2 - y ^ 2))) ^ 2 =
          4 * |y| ^ 2 * (Real.sqrt (L ^ 2 - y ^ 2)) ^ 2 by ring, sq_abs, Real.sq_sqrt hq]
      _ ≤ _ := by nlinarith only [sq_nonneg (L ^ 2 - 2 * y ^ 2)]
  have hprod : 2 * (|y| * Real.sqrt (L ^ 2 - y ^ 2)) ≤ L ^ 2 :=
    (sq_le_sq₀ (by positivity) (by positivity)).mp hsq
  apply (div_le_iff₀ (by positivity : 0 < L ^ 3)).mpr
  calc
    |y| * Real.sqrt (L ^ 2 - y ^ 2) ≤ L ^ 2 / 2 := by linarith
    _ = 1 / (2 * L) * L ^ 3 := by field_simp

theorem conserved_energy_controls_volume (L v k energy form xMoment pNorm : ℝ)
    (hL : 0 < L) (hv : 0 < v) (_hform : 0 ≤ form) (henergy : form ≤ energy)
    (hp : 0 ≤ pNorm)
    (hxBound : xMoment ≤ L ^ 2 / 2 + L ^ 3 * Real.sqrt (form + k ^ 2 / (4 * L ^ 2)))
    (hpBound : pNorm ≤ 2 * Real.sqrt form + |k + 3 / 2| / L) :
    (v / 4) * (xMoment + pNorm ^ 2 - 2) ≤ volumeCeiling L v k energy := by
  have hxEnergy : xMoment ≤
      L ^ 2 / 2 + L ^ 3 * Real.sqrt (energy + k ^ 2 / (4 * L ^ 2)) :=
    hxBound.trans (add_le_add_right (mul_le_mul_of_nonneg_left
      (Real.sqrt_le_sqrt (add_le_add_left henergy _)) (show 0 ≤ L ^ 3 by positivity)) _)
  have hpEnergy : pNorm ≤ 2 * Real.sqrt energy + |k + 3 / 2| / L :=
    hpBound.trans (add_le_add_left (mul_le_mul_of_nonneg_left
      (Real.sqrt_le_sqrt henergy) (by norm_num)) _)
  have hpNonneg : 0 ≤ 2 * Real.sqrt energy + |k + 3 / 2| / L := hp.trans hpEnergy
  have hpSq := (sq_le_sq₀ hp hpNonneg).mpr hpEnergy
  unfold volumeCeiling
  exact mul_le_mul_of_nonneg_left (sub_le_sub_right (add_le_add hxEnergy hpSq) _) (by positivity)

theorem uniform_volume_excludes_eternal_exponential_growth (h vStart bound : ℝ)
    (hh : 0 < h) (hv : 0 < vStart) (volume : ℝ → ℝ)
    (hbound : ∀ t, 0 ≤ t → volume t ≤ bound)
    (hgrowth : ∀ t, 0 ≤ t → vStart * Real.exp (3 * h * t) ≤ volume t) :
    False := by
  have hinit : vStart ≤ bound := by
    have hzero := (hgrowth 0 le_rfl).trans (hbound 0 le_rfl)
    simpa using hzero
  have harg : 1 ≤ bound / vStart + 1 := by
    have : 0 ≤ bound / vStart := div_nonneg (hv.le.trans hinit) hv.le
    linarith
  let t := Real.log (bound / vStart + 1) / (3 * h)
  have ht : 0 ≤ t := div_nonneg (Real.log_nonneg harg) (by positivity)
  have hlog : 3 * h * t = Real.log (bound / vStart + 1) := by
    dsimp [t]
    field_simp
  have himpossible := (hgrowth t ht).trans (hbound t ht)
  rw [hlog, Real.exp_log (by linarith)] at himpossible
  have hcancel : vStart * (bound / vStart + 1) = bound + vStart := by field_simp
  linarith

end ImaginedCosmos.Census.GftKineticCompletion
