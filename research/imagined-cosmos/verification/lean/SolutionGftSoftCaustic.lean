import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSoftCaustic

theorem phase_support_parabola (x Q c : ℝ) (hx : 0 ≤ x) (hQ : 0 ≤ Q)
    (hlobe : x*c ≤ 2) (hsupport : x ≤ Q*c) :
    x^2 ≤ 2*Q := by
  calc
    x^2 = x*x := by ring
    _ ≤ x*(Q*c) := mul_le_mul_of_nonneg_left hsupport hx
    _ = Q*(x*c) := by ring
    _ ≤ 2*Q := by simpa [mul_comm] using mul_le_mul_of_nonneg_left hlobe hQ

theorem stationary_log_curvature (x cotv csc2 : ℝ) (hx : x ≠ 0)
    (htrig : csc2 = 1+cotv^2) (hcrit : cotv = 4/x) :
    -2/x^2+csc2/4 = 1/4+2/x^2 := by
  rw [htrig, hcrit]
  field_simp <;> ring

theorem later_lobes_separated (p x Q Qfirst : ℝ) (hp : 0 < p) (hx : 4*p ≤ x)
    (hQ : x^2/2 ≤ Q) (hfirst : Qfirst ≤ 9*p^2/2) :
    Qfirst < Q := by
  have hfactor := mul_nonneg (sub_nonneg.mpr hx) (by linarith : 0 ≤ x+4*p)
  nlinarith only [hfactor, hQ, hfirst, mul_pos hp hp]

theorem squared_radial_change (Q L s : ℝ) :
    (L^2+(Q^2-L^2)*s)-L^2 = (Q^2-L^2)*s ∧
    Q^2-(L^2+(Q^2-L^2)*s) = (Q^2-L^2)*(1-s) := by
  constructor <;> ring

theorem scalar_density_fourier_orders (a b : ℝ) (ha : a < 3/4) (hb : b < 1/2) :
    -7/4+a < -1 ∧ 2*(-7/4)+2+b < -1 := by
  constructor <;> linarith

theorem size_of_growing_cutoff_errors :
    (-2 : ℚ)+5/4 = -3/4 ∧
    (-2 : ℚ)+5*(1/4+1/8) = -1/8 := by norm_num

theorem growing_sharp_interval_exponents :
    (17/6 : ℚ)/100-(1/6)/4 = -1/75 ∧
    (-2 : ℚ)+5*(1/100+1/4) = -7/10 ∧
    (-4 : ℚ)+10*(1/100+1/4) = -7/5 := by norm_num

end ImaginedCosmos.Census.GftSoftCaustic
