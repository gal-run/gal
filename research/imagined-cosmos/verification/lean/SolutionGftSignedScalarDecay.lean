import Mathlib.Data.Real.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

namespace ImaginedCosmos.Census.GftSignedScalarDecay

abbrev Vector3 := ℝ × ℝ × ℝ

def difference (a b : Vector3) : Vector3 :=
  ⟨a.1-b.1, a.2.1-b.2.1, a.2.2-b.2.2⟩

def inner (a b : Vector3) : ℝ :=
  a.1*b.1 + a.2.1*b.2.1 + a.2.2*b.2.2

def cross (a b : Vector3) : Vector3 :=
  ⟨a.2.1*b.2.2-a.2.2*b.2.1, a.2.2*b.1-a.1*b.2.2, a.1*b.2.1-a.2.1*b.1⟩

def normSq (a : Vector3) : ℝ := inner a a

theorem translate_determinant (p a b c : Vector3) :
    inner (difference a p) (cross (difference b p) (difference c p)) =
      inner (difference a p) (cross (difference b a) (difference c a)) := by
  simp only [inner, difference, cross]
  ring

theorem cross_norm_squared (a b : Vector3) :
    normSq (cross a b) = normSq a * normSq b - (inner a b)^2 := by
  simp only [normSq, inner, cross]
  ring

theorem sphere_cap_chord (R rho cosine : ℝ) :
    R^2 + rho^2 - 2*R*rho*cosine = (R-rho)^2 + 2*R*rho*(1-cosine) := by
  ring

theorem projection_disk_radial_bound (a b : ℝ) (ha : 0 ≤ a) (hab : a ≤ b)
    (hb : b ≤ 1) :
    (1-a^2) - (1-b^2) ≤ 2*(b-a) := by
  have h := mul_nonneg (sub_nonneg.mpr hab) (show 0 ≤ 2-a-b by linarith)
  nlinarith only [h]

theorem sorted_radius_product (a b c : ℝ) (ha : 0 ≤ a) (hab : a ≤ b)
    (hbc : b ≤ c) :
    (a*b*c)^2 ≤ (b*c)^3 := by
  have haa : a*a ≤ b*c := mul_le_mul hab (hab.trans hbc) ha (ha.trans hab)
  have h := mul_le_mul_of_nonneg_right haa (sq_nonneg (b*c))
  nlinarith only [h]

theorem two_small_radius_inverse (a b : ℝ) (ha : 0 < a) :
    (max a b)⁻¹ ≤ a⁻¹ := by
  simpa only [one_div] using one_div_le_one_div_of_le ha (le_max_left a b)

theorem axial_sinc_bound (x : ℝ) :
    |Real.sin x / x| ≤ 1 / |x| := by
  rw [abs_div]
  exact div_le_div_of_nonneg_right (Real.abs_sin_le_one x) (abs_nonneg x)

theorem chord_projection_gap (R d u v : ℝ)
    (hu : d^2+u^2 ≤ R^2) (hv : d^2+v^2 ≤ R^2) :
    (u-v)^2 ≤ 4*(R^2-d^2) := by
  nlinarith only [hu, hv, sq_nonneg (u+v)]

end ImaginedCosmos.Census.GftSignedScalarDecay
