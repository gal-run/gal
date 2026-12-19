import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace ImaginedCosmos.Census.GftScalarPlaneConditional

theorem conditional_area_affine (a b x y u v : ℝ) :
    (x-a)*(v-b) - (y-b)*(u-a) =
      x*(v-b)-y*(u-a) + b*u-a*v := by
  ring

theorem reciprocal_tail_cancellation (x a : ℝ)
    (h₁ : x-a ≠ 0) (h₂ : x+a ≠ 0) :
    (x-a)⁻¹-(x+a)⁻¹=2*a/((x-a)*(x+a)) := by
  field_simp
  <;> ring

theorem abel_weighted_prefix (q : ℝ) (v : ℕ → ℝ) (n : ℕ) :
    (1-q) * (∑ k ∈ Finset.range (n+1), q^k * v k) =
      v 0 - q^(n+1) * v n +
        ∑ k ∈ Finset.range n, q^(k+1) * (v (k+1)-v k) := by
  induction n with
  | zero =>
    simp
    ring
  | succ n ih =>
    rw [Finset.sum_range_succ (f := fun k => q^k * v k)]
    rw [Finset.sum_range_succ (f := fun k => q^(k+1) * (v (k+1)-v k))]
    rw [mul_add, ih, pow_succ q (n+1)]
    ring

theorem radius_lobe_reciprocal_shift (x h : ℝ)
    (hx : x ≠ 0) (hy : x+h ≠ 0) :
    x⁻¹-(x+h)⁻¹=h/(x*(x+h)) := by
  field_simp
  <;> ring

theorem fold_trim_balance (e r : ℝ) (hr : r ≠ 0) (he : e=r^2) :
    r+e/r=2*r := by
  rw [he]
  field_simp
  <;> ring

theorem frequency_power_balance (x : ℝ) :
    (x^5)^3*x=(x^8)^2 := by
  ring

theorem lobe_boundary_phase (m n z : ℝ) :
    2*((m+n)/2-z)=m+n-2*z := by
  ring

theorem lobe_spatial_rescaling (a h x s : ℝ)
    (ha : a ≠ 0) (hh : a+h ≠ 0) (hx : a+h+x ≠ 0) :
    a * (s/(a+h+x)) = (a/(a+h)) * ((a+h)*s/(a+h+x)) := by
  field_simp
  <;> ring

end ImaginedCosmos.Census.GftScalarPlaneConditional
