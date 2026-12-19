import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# Additive vacuum term in purely kinetic k-essence

We take the homogeneous, minimally coupled scalar-fluid formulas as inputs.
For kinetic pressure `P`, density is `2X P′ − P` and the quadratic coefficients
are `ρ′` and `P′`. A constant vacuum term contributes `−C` to pressure. The
scalar-only flat FLRW background uses units with reduced Planck mass one.
Here `deSitterAt` encodes its Friedmann constraint and zero enthalpy, with
positive kinetic background and positive squared Hubble rate.
-/

namespace ImaginedCosmos.Census.KessOffset

noncomputable def vacuumShift (P : ℝ → ℝ) (C : ℝ) : ℝ → ℝ := fun X => P X - C

noncomputable def gradientCoefficient (P : ℝ → ℝ) (X : ℝ) : ℝ := deriv P X

noncomputable def density (P : ℝ → ℝ) (X : ℝ) : ℝ :=
  2 * X * gradientCoefficient P X - P X

noncomputable def kineticCoefficient (P : ℝ → ℝ) (X : ℝ) : ℝ := deriv (density P) X

noncomputable def soundSpeedSq (P : ℝ → ℝ) (X : ℝ) : ℝ :=
  gradientCoefficient P X / kineticCoefficient P X

def deSitterAt (P : ℝ → ℝ) (X Hsq : ℝ) : Prop :=
  0 < X ∧ 0 < Hsq ∧ 3 * Hsq = density P X ∧ density P X + P X = 0

noncomputable def scherrerShape (B X₀ : ℝ) : ℝ → ℝ := fun X => B * (X - X₀) ^ 2

/-- A constant changes the density exactly while preserving enthalpy and both coefficients. -/
theorem vacuum_shift_invariants (P : ℝ → ℝ) (C X : ℝ) :
    gradientCoefficient (vacuumShift P C) X = gradientCoefficient P X ∧
      kineticCoefficient (vacuumShift P C) X = kineticCoefficient P X ∧
      soundSpeedSq (vacuumShift P C) X = soundSpeedSq P X ∧
      density (vacuumShift P C) X = density P X + C ∧
      density (vacuumShift P C) X + vacuumShift P C X = density P X + P X := by
  sorry

/-- Every positive squared Hubble rate has exactly one offset at a fixed stationary shape. -/
theorem arbitrary_de_sitter_scale (P : ℝ → ℝ) (X Hsq : ℝ) (hX : 0 < X)
    (hH : 0 < Hsq) (hStationary : gradientCoefficient P X = 0)
    (hKinetic : 0 < kineticCoefficient P X) :
    ∃! C : ℝ, deSitterAt (vacuumShift P C) X Hsq ∧
      0 < kineticCoefficient (vacuumShift P C) X ∧
      soundSpeedSq (vacuumShift P C) X = 0 := by
  sorry

/-- The named quadratic has a positive time-kinetic coefficient and zero sound speed at X₀. -/
theorem scherrer_stationary_branch (B X₀ C : ℝ) (hB : 0 < B) (hX₀ : 0 < X₀) :
    gradientCoefficient (vacuumShift (scherrerShape B X₀) C) X₀ = 0 ∧
      kineticCoefficient (vacuumShift (scherrerShape B X₀) C) X₀ = 4 * B * X₀ ∧
      0 < kineticCoefficient (vacuumShift (scherrerShape B X₀) C) X₀ ∧
      soundSpeedSq (vacuumShift (scherrerShape B X₀) C) X₀ = 0 ∧
      ∀ Hsq : ℝ, deSitterAt (vacuumShift (scherrerShape B X₀) C) X₀ Hsq ↔
        0 < C ∧ 3 * Hsq = C := by
  sorry

end ImaginedCosmos.Census.KessOffset
