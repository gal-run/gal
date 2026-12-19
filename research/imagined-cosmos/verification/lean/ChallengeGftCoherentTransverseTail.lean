import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftCoherentTransverseTail

theorem transverse_displacement_radius_dot
    (v₁ v₂ v₃ a₁ a₂ a₃ d₁ d₂ d₃ : ℝ) (hd : v₁*d₁+v₂*d₂+v₃*d₃=0) :
    (v₁+a₁)*d₁+(v₂+a₂)*d₂+(v₃+a₃)*d₃ = a₁*d₁+a₂*d₂+a₃*d₃ := by
  sorry

theorem projected_source_stays_transverse
    (y₁ y₂ y₃ e₁ e₂ e₃ s : ℝ) :
    e₁*(y₂*(e₃-s*y₃)-y₃*(e₂-s*y₂)) +
      e₂*(y₃*(e₁-s*y₁)-y₁*(e₃-s*y₃)) +
      e₃*(y₁*(e₂-s*y₂)-y₂*(e₁-s*y₁))=0 := by
  sorry

theorem transverse_projection_floor (x : ℝ) (h : |x| ≤ 1/2) :
    3/4 ≤ 1-x^2 := by
  sorry

theorem bounded_cells_little_displacement (L h r : ℝ) :
    L^2 * h*r*(r*h)*h^4 = L^2*h^6*r^2 := by
  sorry

theorem large_cells_little_displacement (L h r : ℝ) (hr : r ≠ 0) :
    L^2*h*r/(r^4) = L^2*h/(r^3) := by
  sorry

theorem normalized_spatial_tail_factor (L R : ℝ)
    (hL : 0 ≤ L) (hR : 0 < R) (hLR : L ≤ R) :
    L^2/(R^3) ≤ 1/R := by
  sorry

theorem damped_shell_weight (r sigma : ℝ)
    (hr : 0 < r) (hs : 0 < sigma) (hw : r*sigma ≤ 1) :
    r*sigma^5/(sigma^4) ≤ 1 := by
  sorry

theorem mixed_transverse_power_budget (p q : ℤ) (h : 2 ≤ p+q) :
    2-2*p-q ≤ -p := by
  sorry

end ImaginedCosmos.Census.GftCoherentTransverseTail
