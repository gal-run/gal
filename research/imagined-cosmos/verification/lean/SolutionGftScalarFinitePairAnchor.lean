import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftScalarFinitePairAnchor

theorem shifted_radius_quadratic (a r c s : ℝ) (h : c^2+s^2=1) :
    (r*c-a)^2+(r*s)^2 = r^2-2*r*c*a+a^2 := by
  calc
    _ = r^2*(c^2+s^2)-2*r*c*a+a^2 := by ring
    _ = _ := by rw [h]; ring

theorem inverse_angle_radius (e c q d : ℝ)
    (hq : q^2 = 1-e^2*(1-c^2)) (hd : d=q-e*c) :
    d^2+2*e*d*c+e^2=1 := by
  calc
    _ = (d+e*c)^2 + e^2*(1-c^2) := by ring
    _ = q^2+e^2*(1-c^2) := by rw [hd]; ring
    _ = _ := by rw [hq]; ring

theorem anchored_determinant_expansion (x y u v a b c d : ℝ) :
    (x-a)*(v-d)-(y-b)*(u-c) =
      x*v-y*u - (x*d-y*c) - (a*v-b*u) + (a*d-b*c) := by
  ring

theorem moment_product_difference (a b c d : ℝ) :
    a*b-c*d=(a-c)*d+c*(b-d)+(a-c)*(b-d) := by
  ring

theorem reciprocal_window (B d : ℝ) (hB : 0 < B) (hd : B⁻¹ ≤ d) :
    1 ≤ B*d := by
  have h := mul_le_mul_of_nonneg_left hd (le_of_lt hB)
  rwa [mul_inv_cancel₀ hB.ne'] at h

theorem dyadic_rescale (a h t : ℝ) (hh : h ≠ 0) :
    (h*t)*(a/h)=a*t := by
  field_simp
  <;> ring

theorem paired_positive_moment (r s : ℝ) (n : ℕ) :
    (r*s)^n=r^n*s^n := by
  exact mul_pow r s n

theorem Fourier_balance_exponents (x : ℝ) :
    x^3*x=(x^2)^2 := by
  ring

end ImaginedCosmos.Census.GftScalarFinitePairAnchor
