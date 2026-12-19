import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftUniformShape

theorem coherent_cosine_bias (a b c : ℝ) (ha : a+1 ≠ 0) (hb : b+1 ≠ 0) :
    (c*(c+1)-a*(a+1)-b*(b+1))/(2*(a+1)*(b+1)) -
    ((c+1)^2-(a+1)^2-(b+1)^2)/(2*(a+1)*(b+1)) =
       (a+b-c+1)/(2*(a+1)*(b+1)) := by
  field_simp <;> ring

theorem coherent_cosine_closure (A B C dot r p : ℝ)
    (hclosure : A+B+2*dot = r-2*p+C) :
    2*(dot-(C-A-B)/2) = r-2*p := by linarith

theorem cosine_square_factor (t : ℝ) (h1 : -1 ≤ t) (h2 : t ≤ 1) :
    0 ≤ 1-t^2 ∧ 1-t^2 ≤ 1 := by
  have h := mul_nonneg (sub_nonneg.mpr h2) (by linarith : 0 ≤ 1+t)
  exact ⟨by nlinarith only [h], by nlinarith only [sq_nonneg t]⟩

theorem triangle_second_large (a b c : ℝ) (h : a ≤ b+c) :
    a/2 ≤ b ∨ a/2 ≤ c := by
  by_cases hb : a/2 ≤ b
  · exact Or.inl hb
  · exact Or.inr (by linarith [lt_of_not_ge hb])

theorem two_largest_normalized (a b c J : ℝ) (ha : a = J)
    (h : a ≤ b+c) (hbc : c ≤ b) :
    J/2 ≤ b := by linarith

theorem uniform_shape_band_errors :
    (-1 : ℚ)+(17/2)/48+9/12 = -7/96 ∧
    (-1 : ℚ)+(11/2)/48+6/12 = -37/96 := by norm_num

theorem complete_spin_shell_powers :
    (6 : ℚ)-2+3*(-2+1/12) = -7/4 ∧
    (6 : ℚ)-2+3*(-2) = -2 ∧ 1+4*(-2+1/12) = (-20/3 : ℚ) := by norm_num

theorem lower_shape_transfer_power (β : ℝ) (h : β < 2/17) :
    -1+(17/2)*β < 0 := by linarith

end ImaginedCosmos.Census.GftUniformShape
