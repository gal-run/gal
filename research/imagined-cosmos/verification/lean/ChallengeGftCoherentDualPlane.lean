import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftCoherentDualPlane

theorem dual_chirp_sign (a u₁ u₂ w₁ w₂ : ℝ) (ha : a ≠ 0) :
    -w₁*(u₂/a)-w₂*(-u₁/a) = (u₁*w₂-u₂*w₁)/a := by
  sorry

theorem transverse_gaussian_square (a η y₁ y₂ w₁ w₂ : ℝ) :
    η^2*(y₁^2+y₂^2)+(w₁-a*y₂)^2+(w₂+a*y₁)^2 =
    (η^2+a^2)*(y₁^2+y₂^2)+w₁^2+w₂^2+2*a*(w₂*y₁-w₁*y₂) := by
  sorry

theorem dual_gaussian_real_part (a η u₁ u₂ w₁ w₂ : ℝ) :
    (a*w₂)^2+(a*w₁)^2-(η*u₁)^2-(η*u₂)^2
       -(η^2+a^2)*(w₁^2+w₂^2) = -η^2*(u₁^2+u₂^2+w₁^2+w₂^2) := by
  sorry

theorem dual_gaussian_imaginary_part (a η u₁ u₂ w₁ w₂ : ℝ) :
    2*(-a*w₂)*(-η*u₁)+2*(a*w₁)*(-η*u₂) =
      2*a*η*(u₁*w₂-u₂*w₁) := by
  sorry

theorem transverse_projected_square (σ b image axial : ℝ)
    (himage : σ^2*b^2 ≤ image^2) (haxial : axial^2 ≤ σ^2*b^2/16) :
    15*σ^2*b^2/16 ≤ image^2-axial^2 := by
  sorry

theorem two_relative_shifts_control_both_sources (p q τ : ℝ)
    (hτ : 0 ≤ τ) (hτ1 : τ ≤ 1) :
    ((1-τ)*p-τ*q)^2+(p+q)^2 ≤ 3*(p^2+q^2) := by
  sorry

theorem relative_gaussian_budget (σ b p r : ℝ)
    (hσ : 0 ≤ σ) (hb : 0 ≤ b)
    (hp : σ*b/3 ≤ p) (hr : r ≤ σ*b/12) :
    σ^2*b^2/16 ≤ (p-r)^2 := by
  sorry

theorem resonance_bernoulli_lower (x : ℝ) (hx : 0 ≤ x) (hx1 : x ≤ 1)
    (n : ℕ) : 1-(n:ℝ)*x ≤ (1-x)^n := by
  sorry

end ImaginedCosmos.Census.GftCoherentDualPlane
