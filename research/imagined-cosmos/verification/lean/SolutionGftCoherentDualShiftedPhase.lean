import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualShiftedPhase

theorem endpoint_phase_numerator (a b p x y : ℝ) :
    (-p*a+y)*a-(p*b+x)*b =
      -p*(a^2+b^2)+y*a-x*b := by
  ring

theorem endpoint_weighted_gradient (a k p q r : ℝ) :
    a*(-p+q)+k*(-p+r) = -(a+k)*p+a*q+k*r := by
  ring

theorem transported_source_difference (b d tau u : ℝ) (h : b = u+tau*d) :
    b-tau*d = u := by
  linarith

theorem weak_stabilizer_planar_balance (a b c t j : ℝ)
    (hb : b = -t*j) (hc : c = t*j) (ha : -b+a+c=0) :
    a = -2*t*j := by
  linarith

theorem aligned_area_vanishes (a b x y : ℝ) :
    (a*x)*(b*y)-(a*y)*(b*x)=0 := by
  ring

theorem radial_phase_gap (a b : ℝ) (ha : 0 < a)
    (hb : -(a/2) ≤ b ∧ b ≤ a/2) :
    a/2 ≤ a+b ∧ a/2 ≤ a-b := by
  constructor <;> linarith [hb.1,hb.2]

theorem improved_sinc_floor_budget (epsilon beta : ℝ)
    (h : 4*beta < 1/2+epsilon) :
    0 < 1/2+epsilon-4*beta := by
  linarith

theorem dyadic_radial_derivative_scale (L rho p z : ℝ)
    (h : p = rho*z/L) :
    L*p = rho*z ∨ L=0 := by
  by_cases hL : L=0
  · exact Or.inr hL
  · left
    rw [h, mul_comm L]
    exact div_mul_cancel₀ (rho*z) hL

end ImaginedCosmos.Census.GftCoherentDualShiftedPhase
