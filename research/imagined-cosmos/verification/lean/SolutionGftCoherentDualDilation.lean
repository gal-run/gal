import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualDilation

theorem dual_chirp_invariant_on_ray (r x t c : ℝ) (hr : r ≠ 0)
    (hx : x ≠ 0) (ht : t ≠ 0) :
    r*c/(t*(r*x)) = c/(t*x) := by
  field_simp
  <;> ring

theorem dual_chirp_euler_derivatives (r ρ t c : ℝ) (hr : r ≠ 0)
    (hρ : ρ ≠ 0) (ht : t ≠ 0) :
    r*(c/(t*ρ)) + ρ*(-(r*c)/(t*ρ^2)) = 0 := by
  field_simp
  <;> ring

theorem simultaneous_derivative_identity (r ρ p q c : ℝ) :
    r*(p+ρ*c) + ρ*(-q-r*c) = r*p-ρ*q := by
  ring

theorem polar_ray_density (r x : ℝ) :
    r*(1*r-0*x) = r^2 := by
  ring

theorem competition_product_bound (σ U W L M : ℝ)
    (hW : W^2 ≤ σ*U)
    (hM : (M*σ)^2 ≤ 4)
    (hL : (L*σ)^2 ≤ W^2) :
    (L*M)^2*σ^4 ≤ 4*σ*U := by
  calc
    (L*M)^2*σ^4 = (L*σ)^2*(M*σ)^2 := by ring
    _ ≤ W^2*4 := mul_le_mul hL hM (sq_nonneg _) (sq_nonneg _)
    _ ≤ 4*σ*U := by linarith

theorem competition_relative_square (σ U L M : ℝ)
    (hσ : 0 < σ) (hU : 0 < U)
    (h : (L*M)^2*σ^4 ≤ 4*σ*U) :
    ((L*M)/(U*σ))^2 ≤ 4/(U*σ^5) := by
  have hden : 0 < U^2*σ^6 := by positivity
  have hratio := (div_le_div_iff_of_pos_right hden).2 h
  convert hratio using 1 <;> field_simp <;> ring

theorem simultaneous_derivative_gap (p q g : ℝ) (hg : 0 ≤ g)
    (hp : p ≤ -g ∨ g ≤ p) (hq : -g/2 ≤ q ∧ q ≤ g/2) :
    p-q ≤ -g/2 ∨ g/2 ≤ p-q := by
  rcases hp with hp | hp
  · exact Or.inl (by linarith [hq.1])
  · exact Or.inr (by linarith [hq.2])

theorem regular_band_power (ε β : ℝ) (hβ : β < (1/2+ε)/5) :
    0 < 1/2+ε-5*β := by
  linarith

end ImaginedCosmos.Census.GftCoherentDualDilation
