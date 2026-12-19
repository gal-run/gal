import Mathlib

open Set Filter
open scoped Topology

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
  have hPressure (Y : ℝ) (hY : 0 < Y) :
      HasDerivAt (pressure p) (p * Y ^ (p - 1)) Y := by
    unfold pressure
    exact Real.hasDerivAt_rpow_const (p := p) (Or.inl hY.ne')
  have hDensity (Y : ℝ) (hY : 0 < Y) : density p Y = (2 * p - 1) * pressure p Y := by
    have hPower : Y ^ p = Y ^ (p - 1) * Y := by
      rw [← Real.rpow_add_one hY.ne' (p - 1), sub_add_cancel]
    rw [density, gradientCoefficient, (hPressure Y hY).deriv, pressure, hPower]
    ring
  have hNear : density p =ᶠ[nhds X] (fun Y => (2 * p - 1) * pressure p Y) := by
    filter_upwards [Ioi_mem_nhds hX] with Y hY
    exact hDensity Y hY
  have hKinetic : HasDerivAt (density p) ((2 * p - 1) * (p * X ^ (p - 1))) X :=
    ((hPressure X hX).const_mul (2 * p - 1)).congr_of_eventuallyEq hNear
  refine ⟨(hPressure X hX).deriv, ?_, hDensity X hX⟩
  unfold kineticCoefficient
  rw [hKinetic.deriv]
  ring

/-- A quadratically stable monomial produces deceleration in the stated FLRW model. -/
theorem stable_decelerates (p X otherActiveMass G : ℝ)
    (hX : 0 < X) (hG : 0 < G) (hOther : 0 ≤ otherActiveMass)
    (hStable : QuadraticStable p X) :
    flrwAcceleration p X otherActiveMass G < 0 := by
  obtain ⟨hGradient, _, hDensity⟩ := action_coefficients p X hX
  obtain ⟨hKinetic, hSpeed⟩ := hStable
  have hGradientNonneg : 0 ≤ gradientCoefficient p X := by
    have hProduct := mul_nonneg hSpeed (le_of_lt hKinetic)
    rwa [div_mul_cancel₀ _ (ne_of_gt hKinetic)] at hProduct
  rw [hGradient] at hGradientNonneg
  have hExponent : 0 ≤ p := by
    by_contra hp
    exact (not_lt_of_ge hGradientNonneg)
      (mul_neg_of_neg_of_pos (lt_of_not_ge hp) (Real.rpow_pos_of_pos hX _))
  have hActiveMass : 0 < density p X + 3 * pressure p X + otherActiveMass := by
    calc
      0 < (2 * p + 2) * X ^ p := mul_pos (by linarith) (Real.rpow_pos_of_pos hX _)
      _ ≤ (2 * p + 2) * X ^ p + otherActiveMass := le_add_of_nonneg_right hOther
      _ = density p X + 3 * pressure p X + otherActiveMass := by
        rw [hDensity, pressure]
        ring
  have hFactor : 0 < 4 * Real.pi * G / 3 :=
    div_pos (mul_pos (mul_pos (by norm_num) Real.pi_pos) hG) (by norm_num)
  unfold flrwAcceleration
  exact mul_neg_of_neg_of_pos (neg_lt_zero.mpr hFactor) hActiveMass

end ImaginedCosmos.Census.KessPower
