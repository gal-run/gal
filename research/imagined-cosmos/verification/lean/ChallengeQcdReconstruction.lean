import SolutionQcdGhostFluid
import Mathlib.Analysis.Calculus.Deriv.Slope
import Mathlib.Analysis.Calculus.ContDiff.Deriv
import Mathlib.Analysis.Calculus.ContDiff.Operations
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

namespace ImaginedCosmos.Census.QcdReconstruction

open QcdGhostFluid

/-- A regular field coordinate at the de Sitter endpoint.
Its positive half follows the expanding dust branch. -/
noncomputable def regularH (A alpha beta y : ℝ) : ℝ :=
  attractor A alpha beta+y^2

noncomputable def enthalpyFactor (A alpha beta y : ℝ) : ℝ :=
  let H := regularH A alpha beta y
  (alpha+2*beta*H)*H*(A-beta)/(2*(A-beta)*H-alpha)

noncomputable def decayRate (A alpha beta y : ℝ) : ℝ :=
  let H := regularH A alpha beta y
  3*(A-beta)*H^2/(2*(2*(A-beta)*H-alpha))

noncomputable def fieldVelocity (A alpha beta y : ℝ) : ℝ :=
  -(decayRate A alpha beta y)*y

noncomputable def fieldNormalization (A alpha beta y : ℝ) : ℝ :=
  enthalpyFactor A alpha beta y/(decayRate A alpha beta y)^2

noncomputable def potential (A alpha beta y : ℝ) : ℝ :=
  density alpha beta (regularH A alpha beta y)-y^2*enthalpyFactor A alpha beta y/2

noncomputable def fieldPressure (A alpha beta y X : ℝ) : ℝ :=
  fieldNormalization A alpha beta y*X-potential A alpha beta y

noncomputable def fieldDensity (A alpha beta y X : ℝ) : ℝ :=
  2*X*deriv (fieldPressure A alpha beta y) X-fieldPressure A alpha beta y X

/-- Integrating the positive square root of the kinetic normalization
gives a canonical field coordinate. -/
noncomputable def canonicalField (A alpha beta y : ℝ) : ℝ :=
  ∫ z in 0..y, Real.sqrt (fieldNormalization A alpha beta z)

theorem canonical_field_normalization (A alpha beta : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) :
    StrictMono (canonicalField A alpha beta) ∧
      ∀ y, HasDerivAt (canonicalField A alpha beta)
        (Real.sqrt (fieldNormalization A alpha beta y)) y ∧
        0 < deriv (canonicalField A alpha beta) y ∧
        ∀ X, fieldPressure A alpha beta y X =
          (deriv (canonicalField A alpha beta) y)^2*X-potential A alpha beta y := by
  sorry

theorem regular_coordinate_conservation (A alpha beta y : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hy : 0 < y) :
    let H := regularH A alpha beta y
    let B := enthalpyFactor A alpha beta y
    let r := decayRate A alpha beta y
    let v := fieldVelocity A alpha beta y
    0 < B ∧ 0 < r ∧ v < 0 ∧
      density alpha beta H+pressure A alpha beta H = y^2*B ∧ 2*y*v = hubbleRate A alpha beta H := by
  sorry

theorem reconstructed_field_stress_and_speed (A alpha beta y : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hy : 0 < y) :
    let H := regularH A alpha beta y
    let X := (fieldVelocity A alpha beta y)^2/2
    fieldDensity A alpha beta y X = density alpha beta H ∧
      fieldPressure A alpha beta y X = pressure A alpha beta H ∧
      0 < deriv (fieldPressure A alpha beta y) X ∧
      0 < deriv (fieldDensity A alpha beta y) X ∧
      deriv (fieldPressure A alpha beta y) X/deriv (fieldDensity A alpha beta y) X = 1 := by
  sorry

theorem reconstructed_scalar_equation (A alpha beta y : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hy : 0 < y) :
    let H := regularH A alpha beta y
    let v := fieldVelocity A alpha beta y
    let K := fieldNormalization A alpha beta
    K y * (deriv (fieldVelocity A alpha beta) y * v) +
      3*H*K y*v+deriv K y*v^2/2+deriv (potential A alpha beta) y = 0 := by
  sorry

/-- Normalize the quadratic field perturbation at the stationary endpoint. -/
theorem reconstructed_de_sitter_mass (A alpha beta : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) :
    let h := attractor A alpha beta
    let S := alpha+2*beta*h
    let V := potential A alpha beta
    V 0 = A*h^2 ∧ IsLocalMin V 0 ∧ HasDerivAt V 0 0 ∧
      HasDerivAt (deriv V) S 0 ∧
      0 < fieldNormalization A alpha beta 0 ∧
      deriv (deriv V) 0/fieldNormalization A alpha beta 0 = 9*h^2/4 := by
  sorry

theorem reconstructed_additive_shift (A alpha beta Delta : ℝ)
    (ha : 0 < alpha) (hb : 0 ≤ beta) (hγ : beta < A) (hDelta : 0 ≤ Delta) :
    let h := attractor A alpha beta
    let V := potential A alpha beta
    let W := fun y => V y+Delta
    IsLocalMin W 0 ∧ HasDerivAt W 0 0 ∧
      deriv (deriv W) 0/fieldNormalization A alpha beta 0 = 9*h^2/4 ∧
      ∃ H > 0, A*H^2 = W 0 ∧ A*H^2-A*h^2 = Delta := by
  sorry

end ImaginedCosmos.Census.QcdReconstruction
