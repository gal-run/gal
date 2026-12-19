import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

open scoped BigOperators

namespace ImaginedCosmos.Census.GftScalarFiniteResonance

theorem adjacent_projector_variation (f : ℕ → ℝ) (n : ℕ) :
    (∑ k ∈ Finset.range n, |f (k+1)-f k|) ≤
      (∑ k ∈ Finset.range (n+1), 2*|f k|) - |f 0| - |f n| := by
  induction n with
  | zero => simp <;> linarith
  | succ n ih =>
    rw [Finset.sum_range_succ (f := fun k => |f (k+1)-f k|)]
    rw [Finset.sum_range_succ (f := fun k => 2*|f k|)]
    have h : |f (n+1)-f n| ≤ |f (n+1)|+|f n| := by
      simpa only [sub_eq_add_neg, abs_neg] using abs_add_le (f (n+1)) (-f n)
    linarith only [ih,h]

theorem axial_angle_jacobian (k s : ℝ) (hk : k ≠ 0) (hs : s ≠ 0) :
    (k/s^2)/(k/s)=1/s := by
  field_simp

theorem reflection_projector_difference (a b : ℝ) :
    (-1 : ℝ)*(b-a)=a-b := by
  ring

theorem bessel_wronskian_derivative
    (x f g df dg ddf ddg a b : ℝ)
    (hf : x*ddf+df = (a^2/x-x)*f)
    (hg : x*ddg+dg = (b^2/x-x)*g) :
    df*g-f*dg+x*(ddf*g-f*ddg) = (a^2/x-b^2/x)*f*g := by
  calc
    _ = (x*ddf+df)*g-f*(x*ddg+dg) := by ring
    _ = _ := by rw [hf,hg]; ring

theorem neighboring_order_squares (m n h : ℝ) :
    (m+h)^2-(n+h)^2=(m-n)*(m+n+2*h) := by
  ring

theorem central_reciprocal_match (s : ℝ)
    (h₁ : 2*s-1 ≠ 0) (h₂ : 2*s+1 ≠ 0) :
    (2*s-1)⁻¹-(2*s+1)⁻¹=2/((2*s-1)*(2*s+1)) := by
  field_simp
  <;> ring

theorem radial_annular_normalization (s : ℝ) :
    (2*s-1)*(2*s+1) = -4*(1/4-s^2) := by
  ring

theorem tail_rate_balance (x : ℝ) :
    (x^4)^5*(x^4)^2=(x^7)^4 := by
  ring

end ImaginedCosmos.Census.GftScalarFiniteResonance
