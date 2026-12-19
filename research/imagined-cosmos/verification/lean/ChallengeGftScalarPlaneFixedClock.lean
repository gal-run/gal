import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftScalarPlaneFixedClock

theorem ladder_second_order (d x : ℝ) (h : d^2 = 1-x) :
    d-1+x/2 = -(1-d)^2/2 := by
  sorry

theorem centered_edge_expansion (m h : ℝ) :
    (m+h)^2-(m-h)^2=4*m*h := by
  sorry

theorem conjugate_quadratic_amplitude (m v dw : ℝ) :
    (m+v)*(m+v)-dw = m^2+2*m*v+v^2-dw := by
  sorry

theorem relative_det_half_turn (x y u v a b c d : ℝ) :
    (-x-a)*(-v-d)-(-y-b)*(-u-c) =
      (x+a)*(v+d)-(y+b)*(u+c) := by
  sorry

theorem transverse_translation_linear (x y u v a b c d : ℝ) :
    (x-a)*(v-d)-(y-b)*(u-c) =
      x*v-y*u-(x*d-y*c)-(a*v-b*u)+(a*d-b*c) := by
  sorry

theorem compensated_shift_even
    (f : ℝ → ℝ) (h : ∀ x, f (-x)=f x) (a : ℝ) :
    (f a+f (-a))/2-f 0 = f a-f 0 := by
  sorry

theorem determinant_scale_balance (x : ℝ) :
    x*x^7=(x^4)^2 := by
  sorry

theorem small_disk_prefactor (B t : ℝ) (h : B ≠ 0) :
    B*(t/B^2)=t/B := by
  sorry

end ImaginedCosmos.Census.GftScalarPlaneFixedClock
