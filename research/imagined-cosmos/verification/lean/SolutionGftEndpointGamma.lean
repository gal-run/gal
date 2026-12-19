import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace ImaginedCosmos.Census.GftEndpointGamma

def gramDet (a b c d e f : ℝ) : ℝ :=
  1 + 2*d*e*f - d^2 - e^2 - f^2
    - a*(a*(1-f^2) - d*(b-f*c) + e*(b*f-c))
    + b*(a*(d-f*e) - (b-f*c) + e*(b*e-d*c))
    - c*(a*(d*f-e) - (b*f-c) + d*(b*e-d*c))

def gramQuadratic (a b c d e f : ℝ) : ℝ :=
  a^2 + b^2 + c^2 + d^2 + e^2 + f^2

def gramCubic (a b c d e f : ℝ) : ℝ :=
  2*(a*b*d + a*c*e + b*c*f + d*e*f)

def gramQuartic (a b c d e f : ℝ) : ℝ :=
  a^2*f^2 + b^2*e^2 + c^2*d^2 - 2*(a*b*e*f + a*c*d*f + b*c*d*e)

theorem scaled_gram_determinant (a b c d e f s : ℝ) :
    gramDet (s*a) (s*b) (s*c) (s*d) (s*e) (s*f) =
    1 - s^2 * gramQuadratic a b c d e f + s^3 * gramCubic a b c d e f +
      s^4 * gramQuartic a b c d e f := by
  unfold gramDet gramQuadratic gramCubic gramQuartic
  ring

theorem endpoint_deficit_factor (a b c d e f rho : ℝ)
    (h : rho^2 = gramDet a b c d e f) :
    (1 - rho) * (1 + rho) =
      gramQuadratic a b c d e f - gramCubic a b c d e f -
        gramQuartic a b c d e f := by
  calc
    _ = 1 - rho^2 := by ring
    _ = 1 - gramDet a b c d e f := by rw [h]
    _ = _ := by unfold gramDet gramQuadratic gramCubic gramQuartic; ring

theorem augmented_pair_bilinear (x y p q dx dy : ℝ) :
    (p*q + (x+dx)*(y+dy)) - (p*q + x*y) - (dx*y + x*dy) = dx*dy := by
  ring

theorem saddle_deficit (s x : ℝ) :
    2*s - s*(3*x-x^3) = s*(x-1)^2*(x+2) := by
  ring

theorem saddle_global_maximum (s x : ℝ) (hs : 0 ≤ s) (hx : 0 ≤ x) :
    s*(3*x-x^3) ≤ 2*s := by
  have h : 0 ≤ s*(x-1)^2*(x+2) :=
    mul_nonneg (mul_nonneg hs (sq_nonneg (x-1))) (by linarith)
  linarith only [h, saddle_deficit s x]

theorem saddle_curvature (s u : ℝ) :
    s*(3*(1+u)-(1+u)^3) = 2*s - 3*s*u^2 - s*u^3 := by
  ring

theorem watson_phase (pi : ℝ) :
    -pi/3 - (5/2 : ℝ)*pi/3 = -7*pi/6 := by
  ring

theorem gamma_power_bookkeeping (s : ℝ) :
    -2*(7/6 : ℝ)*s + ((1/2 : ℝ) - 7/6 + 1/2)*s = -(5/2)*s := by
  ring

end ImaginedCosmos.Census.GftEndpointGamma
