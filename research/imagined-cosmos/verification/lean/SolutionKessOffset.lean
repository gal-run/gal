import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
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
  have hGradient (Y : ℝ) :
      gradientCoefficient (vacuumShift P C) Y = gradientCoefficient P Y := by
    unfold gradientCoefficient vacuumShift
    exact deriv_sub_const C
  have hDensity : density (vacuumShift P C) = fun Y => density P Y + C := by
    funext Y
    unfold density
    rw [hGradient Y]
    unfold vacuumShift
    ring
  have hKinetic : kineticCoefficient (vacuumShift P C) X = kineticCoefficient P X := by
    unfold kineticCoefficient
    rw [hDensity, deriv_add_const]
  have hDensityAt := congrFun hDensity X
  refine ⟨hGradient X, hKinetic, ?_, hDensityAt, ?_⟩
  · simp only [soundSpeedSq, hGradient X, hKinetic]
  · rw [hDensityAt]
    unfold vacuumShift
    ring

/-- Every positive squared Hubble rate has exactly one offset at a fixed stationary shape. -/
theorem arbitrary_de_sitter_scale (P : ℝ → ℝ) (X Hsq : ℝ) (hX : 0 < X)
    (hH : 0 < Hsq) (hStationary : gradientCoefficient P X = 0)
    (hKinetic : 0 < kineticCoefficient P X) :
    ∃! C : ℝ, deSitterAt (vacuumShift P C) X Hsq ∧
      0 < kineticCoefficient (vacuumShift P C) X ∧
      soundSpeedSq (vacuumShift P C) X = 0 := by
  have hBaseDensity : density P X = -P X := by simp [density, hStationary]
  refine ⟨3 * Hsq + P X, ?_, ?_⟩
  · obtain ⟨_, hCoeff, hSpeed, hRho, hEnthalpy⟩ := vacuum_shift_invariants P (3 * Hsq + P X) X
    refine ⟨⟨hX, hH, ?_, ?_⟩, ?_, ?_⟩
    · rw [hRho, hBaseDensity]
      ring
    · rw [hEnthalpy, hBaseDensity]
      ring
    · rwa [hCoeff]
    · rw [hSpeed]
      simp [soundSpeedSq, hStationary]
  · intro C hC
    obtain ⟨⟨_, _, hFriedmann, _⟩, _, _⟩ := hC
    obtain ⟨_, _, _, hRho, _⟩ := vacuum_shift_invariants P C X
    rw [hRho, hBaseDensity] at hFriedmann
    linarith

/-- The named quadratic has a positive time-kinetic coefficient and zero sound speed at X₀. -/
theorem scherrer_stationary_branch (B X₀ C : ℝ) (hB : 0 < B) (hX₀ : 0 < X₀) :
    gradientCoefficient (vacuumShift (scherrerShape B X₀) C) X₀ = 0 ∧
      kineticCoefficient (vacuumShift (scherrerShape B X₀) C) X₀ = 4 * B * X₀ ∧
      0 < kineticCoefficient (vacuumShift (scherrerShape B X₀) C) X₀ ∧
      soundSpeedSq (vacuumShift (scherrerShape B X₀) C) X₀ = 0 ∧
      ∀ Hsq : ℝ, deSitterAt (vacuumShift (scherrerShape B X₀) C) X₀ Hsq ↔
        0 < C ∧ 3 * Hsq = C := by
  have hShape (Y : ℝ) : HasDerivAt (scherrerShape B X₀) (2 * B * (Y - X₀)) Y := by
    have hShift : HasDerivAt (fun t : ℝ => t - X₀) 1 Y :=
      HasDerivAt.sub_const X₀ (hasDerivAt_id' Y)
    have h := HasDerivAt.const_mul B (HasDerivAt.pow hShift 2)
    change HasDerivAt (fun t : ℝ => B * (t - X₀) ^ 2)
      (B * (((2 : ℕ) : ℝ) * (Y - X₀) ^ (2 - 1 : ℕ) * 1)) Y at h
    change HasDerivAt (fun t : ℝ => B * (t - X₀) ^ 2) (2 * B * (Y - X₀)) Y
    simpa [mul_comm, mul_left_comm] using h
  have hGradient (Y : ℝ) :
      gradientCoefficient (scherrerShape B X₀) Y = 2 * B * (Y - X₀) := (hShape Y).deriv
  have hDensityExpr : density (scherrerShape B X₀) =
      fun Y => 2 * Y * (2 * B * (Y - X₀)) - scherrerShape B X₀ Y := by
    funext Y
    unfold density
    rw [hGradient]
  have hLinear : HasDerivAt (fun Y : ℝ => 2 * B * (Y - X₀)) (2 * B) X₀ := by
    simpa only [mul_one] using
      HasDerivAt.const_mul (2 * B) (HasDerivAt.sub_const X₀ (hasDerivAt_id' X₀))
  have hDouble : HasDerivAt (fun Y : ℝ => 2 * Y) 2 X₀ := by
    exact hasDerivAt_const_mul 2
  have hKinetic : kineticCoefficient (scherrerShape B X₀) X₀ = 4 * B * X₀ := by
    unfold kineticCoefficient
    have hDerivative := (HasDerivAt.sub (HasDerivAt.mul hDouble hLinear) (hShape X₀)).deriv
    change deriv (fun Y : ℝ => 2 * Y * (2 * B * (Y - X₀)) - scherrerShape B X₀ Y) X₀ =
      2 * (2 * B * (X₀ - X₀)) + (2 * X₀) * (2 * B) - 2 * B * (X₀ - X₀) at hDerivative
    rw [hDensityExpr, hDerivative]
    ring
  have hStationary : gradientCoefficient (scherrerShape B X₀) X₀ = 0 := by
    rw [hGradient, sub_self, mul_zero]
  have hRho0 : density (scherrerShape B X₀) X₀ = 0 := by simp [density, hStationary, scherrerShape]
  have hPressure : vacuumShift (scherrerShape B X₀) C X₀ = -C := by simp [vacuumShift, scherrerShape]
  obtain ⟨hShiftGradient, hShiftKinetic, _, hShiftDensity, _⟩ :=
    vacuum_shift_invariants (scherrerShape B X₀) C X₀
  rw [hStationary] at hShiftGradient
  rw [hKinetic] at hShiftKinetic
  rw [hRho0, zero_add] at hShiftDensity
  refine ⟨hShiftGradient, hShiftKinetic, ?_, ?_, ?_⟩
  · rw [hShiftKinetic]
    exact mul_pos (mul_pos (by norm_num) hB) hX₀
  · simp [soundSpeedSq, hShiftGradient]
  · intro Hsq
    constructor
    · rintro ⟨_, hH, hFriedmann, _⟩
      rw [hShiftDensity] at hFriedmann
      exact ⟨by linarith, hFriedmann⟩
    · rintro ⟨_, hFriedmann⟩
      refine ⟨hX₀, by linarith, hFriedmann.trans hShiftDensity.symm, ?_⟩
      rw [hShiftDensity, hPressure]
      ring

end ImaginedCosmos.Census.KessOffset
