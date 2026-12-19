import SolutionBraidingPhase
import Mathlib.Analysis.Calculus.DSlope
import Mathlib.Analysis.Calculus.Deriv.Inverse
import Mathlib.Analysis.Calculus.Deriv.Slope
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

namespace ImaginedCosmos.Census.BraidingTime

open Filter Set
open scoped Topology
open Braiding BraidingStability BraidingThreshold BraidingPhase

noncomputable def normalizedExcess (e s : ℝ) : ℝ :=
  e * Real.exp (-s)

noncomputable def clockDensity (h e : ℝ) (z : ℝ → ℝ) (s : ℝ) : ℝ :=
  let x := normalizedExcess e s
  (1 + e - 2 * x) / (3 * h * (1 + e - x * Real.exp (-(z x))))

noncomputable def properClock (h e : ℝ) (z : ℝ → ℝ) (s : ℝ) : ℝ :=
  ∫ v in 0..s, clockDensity h e z v

def InRootBand (e : ℝ) (z : ℝ → ℝ) : Prop :=
  ∀ x ∈ Icc 0 e, z x ∈ Icc (-Real.log (1 + e - x)) 0

theorem selected_root_derivative (e x : ℝ) (z : ℝ → ℝ) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e))
    (hZero : ∀ y ∈ Icc 0 e, phaseConstraint e y (z y) = 0) (hx : x ∈ Ioo 0 e) :
    HasDerivAt z ((1 - e + 2 * x - Real.exp (-(z x))) /
      (1 + e - x * Real.exp (-(z x)))) x := by
  sorry

theorem clock_density_regular (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e)) :
    ContinuousOn (clockDensity h e z) (Ici 0) ∧
      ∀ s ∈ Ici 0, (1 - e) / (3 * h * (1 + e)) ≤ clockDensity h e z s ∧
        clockDensity h e z s ≤ (1 + e) / (3 * h) := by
  sorry

theorem clock_integral_control (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e)) :
    (∀ s > 0, HasDerivAt (properClock h e z) (clockDensity h e z s) s) ∧
      ∀ a b, 0 ≤ a → a ≤ b →
        ((1 - e) / (3 * h * (1 + e))) * (b - a) ≤ properClock h e z b - properClock h e z a ∧
        properClock h e z b - properClock h e z a ≤ ((1 + e) / (3 * h)) * (b - a) := by
  sorry

theorem clock_inverse (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e)) :
    ∃ s : ℝ → ℝ,
      ContinuousOn s (Ici 0) ∧ StrictMonoOn s (Ici 0) ∧ s 0 = 0 ∧
      (∀ t ≥ 0, 0 ≤ s t ∧ properClock h e z (s t) = t) ∧
      (∀ t > 0, HasDerivAt s (clockDensity h e z (s t))⁻¹ t) ∧
      Tendsto s atTop atTop := by
  sorry

/-- A forward history in the one-dust-fluid sector of the supplied FLRW equations. -/
theorem connecting_dust_history (h e rho : ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1) :
    let a := alpha h (h * (1 + e))
    let u0 := velocity h (h * (1 + e)) rho
    ∃ H u m : ℝ → ℝ,
      ContinuousOn H (Ici 0) ∧ ContinuousOn u (Ici 0) ∧ ContinuousOn m (Ici 0) ∧
      H 0 = h * (1 + e) ∧ u 0 = u0 ∧ m 0 = 3 * h ^ 2 * e ∧
      Tendsto H atTop (𝓝 h) ∧ Tendsto u atTop (𝓝 u0) ∧ Tendsto m atTop (𝓝 0) ∧
      ∀ t > 0, h < H t ∧ H t < h * (1 + e) ∧ 0 < u t ∧ 0 < m t ∧
        3 * (H t) ^ 2 = rho + m t - logK a 0 (u t) + (u t) * scalarCurrent a 0 h (H t) (u t) ∧
        HasDerivAt m (-3 * H t * m t) t ∧
        HasDerivAt (fun t => scalarCurrent a 0 h (H t) (u t))
          (-3 * H t * scalarCurrent a 0 h (H t) (u t)) t ∧
        ∃ dH du, HasDerivAt H dH t ∧ HasDerivAt u du t ∧
          -2 * dH = m t + (u t) * scalarCurrent a 0 h (H t) (u t) -
            2 * braidingStrength a h (u t) * du ∧
          0 < offKinetic a 0 h (H t) (u t) ∧ 0 < offGradient a 0 h (H t) (u t) du ∧
          0 < mixingFactor a h (H t) (u t) ∧ m t / (3 * (H t) ^ 2) < 1 / 3 := by
  sorry

end ImaginedCosmos.Census.BraidingTime
