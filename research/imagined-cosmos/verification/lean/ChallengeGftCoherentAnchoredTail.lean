import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
namespace ImaginedCosmos.Census.GftCoherentAnchoredTail

theorem all_anchored_sources (v u w tau J root : ℝ) :
    (v+u/J+tau*w/root) + v + (v+w/root) =
      3*v + u/J + (1+tau)*w/root := by
  sorry

theorem anchored_source_triangle {E : Type*} [NormedAddCommGroup E] (p₁ p₂ p₃ : E) :
    ‖p₂‖ ≤ ‖p₁+p₂+p₃‖ + ‖p₁‖ + ‖p₃‖ := by
  sorry

theorem at_least_one_large_source (r x y z : ℝ) (h : r ≤ x+y+z) :
    r/3 ≤ x ∨ r/3 ≤ y ∨ r/3 ≤ z := by
  sorry

theorem relative_quaternion_components (a b : ℝ) :
    Real.cos a * Real.sin b - Real.cos b * Real.sin a = Real.sin (b-a) ∧
    Real.cos a * Real.sin b + Real.cos b * Real.sin a = Real.sin (a+b) ∧
    2 * Real.sin a * Real.sin b = Real.cos (b-a) - Real.cos (a+b) := by
  sorry

theorem displacement_in_bisector_frame (r r' C S : ℝ) :
    r'*(C+S)-r*(C-S) = (r'-r)*C + (r'+r)*S := by
  sorry

theorem translated_ellipsoid_quadratic (a b c r : ℝ) :
    (a*r-b)^2-(b^2-a*c) = a*(a*r^2-2*b*r+c) := by
  sorry

theorem translated_ellipsoid_positive_ray (a b c d : ℝ)
    (ha : 0 < a) (hc : c < 0) (hd : 0 ≤ d) (hsq : d^2 = b^2-a*c) :
    0 < (b+d)/a ∧ ((b+d)/a)*a-b = d := by
  sorry

theorem anchored_shell_exponent (M delta : ℤ) :
    2 * (6-2*M)+(2*M+4*delta+9) = 21+4*delta-2*M := by
  sorry

end ImaginedCosmos.Census.GftCoherentAnchoredTail
