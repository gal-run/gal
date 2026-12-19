import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualSmallArea

theorem relative_radial_square (m x y gap : ℝ)
    (h : (m+x)^2+y^2=m^2+gap) : x*(2*m+x)=gap-y^2 := by
  calc
    _ = (m+x)^2+y^2-m^2-y^2 := by ring
    _ = _ := by rw [h]; ring

theorem differentiated_radial_square (m x c xPrime : ℝ)
    (h : (m+x)*xPrime=c*m*x) :
    (m+x)*(xPrime-c*x) = -c*x^2 := by
  calc
    _ = (m+x)*xPrime-c*m*x-c*x^2 := by ring
    _ = _ := by rw [h]; ring

theorem area_factorization (x y u w h j : ℝ)
    (hx : x=y*h) (hu : u=w*j) :
    x*w-y*u=y*w*(h-j) := by
  rw [hx, hu]
  ring

theorem nonpolar_chirp_defect (x y u w xTerm uTerm c xPrime uPrime : ℝ)
    (hx : xPrime=c*x-c*xTerm) (hu : uPrime=c*u-c*uTerm) :
    xPrime*w-y*uPrime-c*(x*w-y*u) = -c*(xTerm*w-y*uTerm) := by
  rw [hx, hu]
  ring

theorem protected_spatial_phase_gap (linear chirp : ℝ)
    (bound : -(linear/2) ≤ chirp ∧ chirp ≤ linear/2) :
    linear/2 ≤ linear-chirp ∧ linear/2 ≤ linear+chirp := by
  constructor <;> linarith [bound.1,bound.2]

theorem centered_area_perturbation (x y u w dx dy du dw : ℝ) :
    (x+dx)*(w+dw)-(y+dy)*(u+du)-(x*w-y*u) =
      x*dw+dx*w+dx*dw-y*du-dy*u-dy*du := by
  ring

theorem constrained_return_mass (D T R K : ℝ) :
    (D^7*T)*(K*D^2) + (D^7*T^2)*(D*R) = K*D^9*T+R*D^8*T^2 := by
  ring

theorem every_positive_translation_power (gamma delta zeta : ℝ)
    (h : 0 < gamma) (_hd : 0 ≤ delta) (hz : 0 ≤ zeta)
    (margin : 9*delta+4*zeta < gamma) :
    8*delta+zeta < 2*gamma ∧ 9*delta+3*zeta < gamma := by
  constructor <;> linarith

end ImaginedCosmos.Census.GftCoherentDualSmallArea
