import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.Abel
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentAnchoredTail

theorem all_anchored_sources (v u w tau J root : ℝ) :
    (v+u/J+tau*w/root) + v + (v+w/root) =
      3*v + u/J + (1+tau)*w/root := by
  ring

theorem anchored_source_triangle {E : Type*} [NormedAddCommGroup E] (p₁ p₂ p₃ : E) :
    ‖p₂‖ ≤ ‖p₁+p₂+p₃‖ + ‖p₁‖ + ‖p₃‖ := by
  have h : p₂ = (p₁+p₂+p₃) + (-p₁) + (-p₃) := by abel
  calc
    ‖p₂‖ = ‖(p₁+p₂+p₃) + (-p₁) + (-p₃)‖ :=
      congrArg (fun x : E => ‖x‖) h
    _ ≤ ‖(p₁+p₂+p₃) + (-p₁)‖ + ‖-p₃‖ := norm_add_le _ _
    _ ≤ ‖p₁+p₂+p₃‖ + ‖p₁‖ + ‖p₃‖ := by
      simpa using add_le_add_right (norm_add_le (p₁+p₂+p₃) (-p₁)) ‖-p₃‖

theorem at_least_one_large_source (r x y z : ℝ) (h : r ≤ x+y+z) :
    r/3 ≤ x ∨ r/3 ≤ y ∨ r/3 ≤ z := by
  by_cases hx : r/3 ≤ x
  · exact Or.inl hx
  by_cases hy : r/3 ≤ y
  · exact Or.inr (Or.inl hy)
  have hz : r/3 ≤ z := by linarith
  exact Or.inr (Or.inr hz)

theorem relative_quaternion_components (a b : ℝ) :
    Real.cos a * Real.sin b - Real.cos b * Real.sin a = Real.sin (b-a) ∧
    Real.cos a * Real.sin b + Real.cos b * Real.sin a = Real.sin (a+b) ∧
    2 * Real.sin a * Real.sin b = Real.cos (b-a) - Real.cos (a+b) := by
  rw [Real.sin_sub, Real.sin_add, Real.cos_sub, Real.cos_add]
  constructor
  · ring
  constructor <;> ring

theorem displacement_in_bisector_frame (r r' C S : ℝ) :
    r'*(C+S)-r*(C-S) = (r'-r)*C + (r'+r)*S := by
  ring

theorem translated_ellipsoid_quadratic (a b c r : ℝ) :
    (a*r-b)^2-(b^2-a*c) = a*(a*r^2-2*b*r+c) := by
  ring

theorem translated_ellipsoid_positive_ray (a b c d : ℝ)
    (ha : 0 < a) (hc : c < 0) (hd : 0 ≤ d) (hsq : d^2 = b^2-a*c) :
    0 < (b+d)/a ∧ ((b+d)/a)*a-b = d := by
  have hp : a*c<0 := mul_neg_of_pos_of_neg ha hc
  have hsum : 0 < b+d := by
    by_contra! hn
    have hprod := mul_nonneg (show 0 ≤ -(b+d) by linarith)
      (show 0 ≤ d-b by linarith)
    nlinarith
  exact ⟨div_pos hsum ha, by rw [div_mul_cancel₀ _ (ne_of_gt ha)]; ring⟩

theorem anchored_shell_exponent (M delta : ℤ) :
    2 * (6-2*M)+(2*M+4*delta+9) = 21+4*delta-2*M := by
  ring

end ImaginedCosmos.Census.GftCoherentAnchoredTail
