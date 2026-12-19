import Mathlib

/-!
# Power-law k-essence in homogeneous FLRW

For a minimally coupled homogeneous scalar, the pressure is the kinetic
Lagrangian P and the density is 2X P'(X) − P(X). The quadratic kinetic and
gradient coefficients are ρ'(X) and P'(X). We use the FLRW acceleration
equation with positive Newton constant, and take the other components'
combined active mass density ρ_other + 3P_other as an explicit input.
The scalar action here is the monomial P(X) = X^p for X > 0.
-/

namespace ImaginedCosmos.Census.KessPower

noncomputable def pressure (p X : ℝ) : ℝ := X ^ p

noncomputable def gradientCoefficient (p X : ℝ) : ℝ := deriv (pressure p) X

noncomputable def density (p X : ℝ) : ℝ :=
  2 * X * gradientCoefficient p X - pressure p X

noncomputable def kineticCoefficient (p X : ℝ) : ℝ := deriv (density p) X

def QuadraticStable (p X : ℝ) : Prop :=
  0 < kineticCoefficient p X ∧ 0 ≤ gradientCoefficient p X / kineticCoefficient p X

noncomputable def flrwAcceleration (p X otherActiveMass G : ℝ) : ℝ :=
  -(4 * Real.pi * G / 3) * (density p X + 3 * pressure p X + otherActiveMass)

/-- Differentiate the pressure and energy density to obtain both coefficients. -/
theorem action_coefficients (p X : ℝ) (hX : 0 < X) :
    gradientCoefficient p X = p * X ^ (p - 1) ∧
      kineticCoefficient p X = p * (2 * p - 1) * X ^ (p - 1) ∧
      density p X = (2 * p - 1) * X ^ p := by
  sorry

/-- A quadratically stable monomial produces deceleration in the stated FLRW model. -/
theorem stable_decelerates (p X otherActiveMass G : ℝ)
    (hX : 0 < X) (hG : 0 < G) (hOther : 0 ≤ otherActiveMass)
    (hStable : QuadraticStable p X) :
    flrwAcceleration p X otherActiveMass G < 0 := by
  sorry

end ImaginedCosmos.Census.KessPower
