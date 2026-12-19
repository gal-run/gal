import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualRootCurvature

theorem directional_scale_angular_floor (x y c : ℝ) :
    x^2 ≤ x^2+c^2*y^2 := by
  nlinarith [mul_nonneg (sq_nonneg c) (sq_nonneg y)]

theorem directional_projected_gap (s p : ℝ) (hp : p^2 ≤ s^2/4) :
    3*s^2/4 ≤ s^2-p^2 := by
  linarith

theorem chirp_constant_parallel (u₁ u₂ w₁ w₂ z : ℝ) :
    (u₁+z*w₁)*w₂-(u₂+z*w₂)*w₁ = u₁*w₂-u₂*w₁ := by
  ring

theorem inverse_dilation_preserves_chirp (b₁ b₂ d₁ d₂ α γ : ℝ) (h : α*γ=1) :
    (α*b₁)*(γ*d₂)-(α*b₂)*(γ*d₁) = b₁*d₂-b₂*d₁ := by
  calc
    _ = (α*γ)*(b₁*d₂-b₂*d₁) := by ring
    _ = _ := by rw [h, one_mul]

theorem radial_detuning_exact (r x y δ : ℝ)
    (h : (r+δ)^2 = (r+x)^2+y^2) :
    δ*(2*r+δ) = 2*r*x+x^2+y^2 := by
  nlinarith

theorem inverse_dilation_curvature_gap (p q a b : ℝ)
    (ha : a ≥ 0) (hb : b ≥ 0)
    (hp : p ≥ -(a/4)) (hq : q ≥ -(b/4)) :
    (a+b)/2 ≤ (p+a)+(q+b) := by
  linarith

theorem anchor_deficit_positive (b₁ b₂ d₁ d₂ : ℝ) :
    (b₁^2+b₂^2+d₁^2+d₂^2)/2 ≤
      b₁^2+b₂^2+d₁^2+d₂^2-b₁*d₁-b₂*d₂ := by
  nlinarith [sq_nonneg (b₁-d₁),sq_nonneg (b₂-d₂)]

theorem deep_return_band_power (γ ζ : ℝ) (h : 1+ζ < 5*γ) :
    3+1+ζ-6/2-5*γ < 0 := by
  linarith

end ImaginedCosmos.Census.GftCoherentDualRootCurvature
