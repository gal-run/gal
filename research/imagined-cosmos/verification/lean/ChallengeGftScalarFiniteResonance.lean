import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
open scoped BigOperators

namespace ImaginedCosmos.Census.GftScalarFiniteResonance

theorem adjacent_projector_variation (f : ℕ → ℝ) (n : ℕ) :
    (∑ k ∈ Finset.range n, |f (k+1)-f k|) ≤
      (∑ k ∈ Finset.range (n+1), 2*|f k|) - |f 0| - |f n| := by
  sorry

theorem axial_angle_jacobian (k s : ℝ) (hk : k ≠ 0) (hs : s ≠ 0) :
    (k/s^2)/(k/s)=1/s := by
  sorry

theorem reflection_projector_difference (a b : ℝ) :
    (-1 : ℝ)*(b-a)=a-b := by
  sorry

theorem bessel_wronskian_derivative
    (x f g df dg ddf ddg a b : ℝ)
    (hf : x*ddf+df = (a^2/x-x)*f)
    (hg : x*ddg+dg = (b^2/x-x)*g) :
    df*g-f*dg+x*(ddf*g-f*ddg) = (a^2/x-b^2/x)*f*g := by
  sorry

theorem neighboring_order_squares (m n h : ℝ) :
    (m+h)^2-(n+h)^2=(m-n)*(m+n+2*h) := by
  sorry

theorem central_reciprocal_match (s : ℝ)
    (h₁ : 2*s-1 ≠ 0) (h₂ : 2*s+1 ≠ 0) :
    (2*s-1)⁻¹-(2*s+1)⁻¹=2/((2*s-1)*(2*s+1)) := by
  sorry

theorem radial_annular_normalization (s : ℝ) :
    (2*s-1)*(2*s+1) = -4*(1/4-s^2) := by
  sorry

theorem tail_rate_balance (x : ℝ) :
    (x^4)^5*(x^4)^2=(x^7)^4 := by
  sorry

end ImaginedCosmos.Census.GftScalarFiniteResonance
