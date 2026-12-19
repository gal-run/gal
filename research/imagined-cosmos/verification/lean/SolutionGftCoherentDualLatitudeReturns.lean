import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualLatitudeReturns

theorem radial_detuning_transformation (m mNew scale x y : ℝ)
    (h : mNew * scale = m) :
    2 * mNew * (scale*x) + (scale*x)^2 + y^2 =
      (2*m*x+x^2+y^2) + (scale^2-1)*x^2 := by
  calc
    _ = 2 * (mNew * scale) * x + (scale*x)^2 + y^2 := by ring
    _ = _ := by rw [h]; ring

theorem anchor_detuning_transformation (m mNew scale x p y q : ℝ)
    (h : mNew * scale = m) :
    6 * mNew * (scale*x+scale*p) + (scale*x+scale*p)^2 + (y+q)^2 =
      6*m*(x+p)+(x+p)^2+(y+q)^2+(scale^2-1)*(x+p)^2 := by
  calc
    _ = 6*(mNew*scale)*(x+p)+(scale*(x+p))^2+(y+q)^2 := by ring
    _ = _ := by rw [h]; ring

theorem planar_area_transformation (scale x y p q : ℝ) :
    (scale*x)*q-y*(scale*p) = scale*(x*q-y*p) := by
  ring

theorem chirp_cross_product_invariant (scale area rho : ℝ) :
    (scale*area)*rho = area*(scale*rho) := by
  ring

theorem latitude_phase_derivative_numerator (z : ℝ) :
    (1-z^2)+z*z = 1 := by ring

theorem latitude_gradient_dominates (phaseGap den normalizedGap : ℝ)
    (hPositive : 0 ≤ normalizedGap) (hDen : den ≤ 1)
    (hGap : phaseGap = den*normalizedGap) :
    phaseGap ≤ normalizedGap := by
  calc
    phaseGap = den*normalizedGap := hGap
    _ ≤ 1*normalizedGap := mul_le_mul_of_nonneg_right hDen hPositive
    _ = normalizedGap := one_mul _

theorem nonpolar_return_mass_expansion (D T R : ℝ) :
    D^6*T^2*(D+T^2*R)*(D+T^4*R^3) =
      D^8*T^2+D^7*T^4*R+D^7*T^6*R^3+D^6*T^8*R^4 := by
  ring

theorem eighth_power_threshold (gamma : ℝ) (h : 1/8 < gamma) :
    0 < 2*gamma ∧ 0 < 4*gamma-1/2 ∧
      0 < 6*gamma-1/2 ∧ 0 < 8*gamma-1 := by
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

end ImaginedCosmos.Census.GftCoherentDualLatitudeReturns
