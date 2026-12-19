import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic

/-! Exact statements behind the test of the diffusion estimate of Perez and Sudarsky
(arXiv:1711.05183): the normalized spin average, the integral of the letter's eq. 14 with its
cut, the place of that cut, the prefactor of eq. 13, and the mean-field trace of the Higgs
sector below the electroweak crossover. -/
noncomputable section
open MeasureTheory
open scoped Interval

namespace DiffusionEstimate

def negHalfSq (u : ℝ) : ℝ := -1/2*u^2
def halfSq (u : ℝ) : ℝ := 1/2*u^2
def cutPrimitive (u : ℝ) : ℝ := u^3 - 6/5*u^5 + 3/7*u^7

theorem negHalfSq_derivative (u : ℝ) : HasDerivAt negHalfSq (-u) u := by
  have a := hasDerivAt_id u
  convert (a.pow 2).const_mul (-1/2 : ℝ) using 1
  · rfl
  · dsimp
    ring

theorem halfSq_derivative (u : ℝ) : HasDerivAt halfSq u u := by
  have a := hasDerivAt_id u
  convert (a.pow 2).const_mul (1/2 : ℝ) using 1
  · rfl
  · dsimp
    ring

/-- (a) An isotropic rest-frame spin has `cos θ` uniform on `[-1, 1]`; the mean of `|cos θ|`
is 1/2. This is the normalized spin average of the letter's eq. 7. -/
theorem spin_average : (∫ u in (-1:ℝ)..1, |u|)/2 = 1/2 := by
  have hc : Continuous (fun u : ℝ => |u|) := continuous_abs
  have hneg : Continuous (fun u : ℝ => -u) := by fun_prop
  have hid : Continuous (fun u : ℝ => u) := by fun_prop
  have split : (∫ u in (-1:ℝ)..0, |u|) + (∫ u in (0:ℝ)..1, |u|) = ∫ u in (-1:ℝ)..1, |u| :=
    intervalIntegral.integral_add_adjacent_intervals
      (hc.intervalIntegrable (-1) 0) (hc.intervalIntegrable 0 1)
  have left : (∫ u in (-1:ℝ)..0, |u|) = ∫ u in (-1:ℝ)..0, -u := by
    apply intervalIntegral.integral_congr
    intro u hu
    rw [Set.uIcc_of_le (by norm_num : (-1:ℝ) ≤ 0)] at hu
    exact abs_of_nonpos hu.2
  have right : (∫ u in (0:ℝ)..1, |u|) = ∫ u in (0:ℝ)..1, u := by
    apply intervalIntegral.integral_congr
    intro u hu
    rw [Set.uIcc_of_le (by norm_num : (0:ℝ) ≤ 1)] at hu
    exact abs_of_nonneg hu.1
  rw [← split, left, right,
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => negHalfSq_derivative u)
      (hneg.intervalIntegrable (-1) 0),
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => halfSq_derivative u)
      (hid.intervalIntegrable 0 1)]
  norm_num [negHalfSq, halfSq]

theorem cutPrimitive_derivative (u : ℝ) :
    HasDerivAt cutPrimitive (3*((1-u^2)^2*u^2)) u := by
  have a := hasDerivAt_id u
  convert ((a.pow 3).sub ((a.pow 5).const_mul (6/5 : ℝ))).add ((a.pow 7).const_mul (3/7 : ℝ))
    using 1
  · rfl
  · dsimp
    ring

/-- (b) The letter's `ε` (eq. 14) with `u = T/T_ew` and the cut at `x = T_end/T_ew`. -/
theorem cut_integral (x : ℝ) :
    (∫ u in x..1, 3*((1-u^2)^2*u^2)) = 8/35 - x^3 + 6/5*x^5 - 3/7*x^7 := by
  have hc : Continuous (fun u : ℝ => 3*((1-u^2)^2*u^2)) := by fun_prop
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => cutPrimitive_derivative u)
    (hc.intervalIntegrable x 1)]
  unfold cutPrimitive
  ring

/-- (b) Without the cut `ε = 8/35`. -/
theorem uncut_value : (∫ u in (0:ℝ)..1, 3*((1-u^2)^2*u^2)) = 8/35 := by
  rw [cut_integral]
  norm_num

/-- (c) With `m_t(T)² = m²(1 - T²/T_ew²)` and `T_end = x T_ew`, the letter's cut
`2 m_t(T_end) = T_end`, squared, holds exactly when `x² = 4m²/(T_ew² + 4m²)`. -/
theorem cut_location (m Tew x : ℝ) (hT : 0 < Tew) :
    4*(m^2*(1 - (x*Tew)^2/Tew^2)) = (x*Tew)^2 ↔ x^2 = 4*m^2/(Tew^2 + 4*m^2) := by
  have hT' : Tew ≠ 0 := hT.ne'
  have hden : Tew^2 + 4*m^2 ≠ 0 := (by nlinarith [pow_pos hT 2, sq_nonneg m] : 0 < Tew^2 + 4*m^2).ne'
  have e : (x*Tew)^2/Tew^2 = x^2 := by
    rw [mul_pow, mul_div_assoc, div_self (pow_ne_zero 2 hT'), mul_one]
  rw [e, eq_div_iff hden]
  constructor <;> intro h <;> linear_combination (-1 : ℝ) * h

/-- (d) The prefactor of the letter's eq. 13: `2π·(8π)²/4` over the expansion rate
`√(4π³g/45)` is `48 √(5π³/g)`, three times the printed 16 because `ε` carries a factor 3. -/
theorem prefactor (g : ℝ) (hg : 0 < g) :
    32*Real.pi^3*Real.sqrt (45/(4*Real.pi^3*g)) = 48*Real.sqrt (5*Real.pi^3/g) := by
  have hpi : Real.pi ≠ 0 := Real.pi_ne_zero
  have hg' : g ≠ 0 := hg.ne'
  have e : 5*Real.pi^3/g = (2*Real.pi^3/3)^2*(45/(4*Real.pi^3*g)) := by
    field_simp
    ring
  have hnn : 0 ≤ 2*Real.pi^3/3 :=
    div_nonneg (mul_nonneg (by norm_num) (pow_pos Real.pi_pos 3).le) (by norm_num)
  rw [e, Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq hnn]
  ring

/-- (e) Mean field. Potential `(lam/4)(φ² - v0²)²` plus the thermal term `D T² φ²` with
`2D = lam v0²/T0²`: the field sits where `φ² = v0²(1 - T²/T0²)`. -/
theorem mean_field_minimum (lam v0 T0 T φ : ℝ) (hφ : φ^2 = v0^2*(1 - T^2/T0^2)) :
    lam*v0^2/T0^2*T^2*φ + lam*φ*(φ^2 - v0^2) = 0 := by
  linear_combination (lam*φ) * hφ

/-- (e) The trace of the gas alone, `2 D T² v²`, vanishes at `T = T0`. -/
theorem mean_field_gas_trace (lam v0 T0 T : ℝ) :
    lam*v0^2/T0^2*T^2*(v0^2*(1 - T^2/T0^2)) = lam*v0^4*(T^2/T0^2)*(1 - T^2/T0^2) := by
  ring

/-- (e) Adding four times the potential energy of the field, the total trace is
`lam v0⁴ T²/T0²`, which does not vanish at `T = T0`. -/
theorem mean_field_total_trace (lam v0 T0 T : ℝ) :
    lam*v0^2/T0^2*T^2*(v0^2*(1 - T^2/T0^2)) + 4*(lam/4*(v0^2*(1 - T^2/T0^2) - v0^2)^2)
      = lam*v0^4*T^2/T0^2 := by
  ring

end DiffusionEstimate
