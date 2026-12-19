import Mathlib.Data.Real.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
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
  sorry

theorem cross_norm_squared (a b : Vector3) :
    normSq (cross a b) = normSq a * normSq b - (inner a b)^2 := by
  sorry

theorem sphere_cap_chord (R rho cosine : ℝ) :
    R^2 + rho^2 - 2*R*rho*cosine = (R-rho)^2 + 2*R*rho*(1-cosine) := by
  sorry

theorem projection_disk_radial_bound (a b : ℝ) (ha : 0 ≤ a) (hab : a ≤ b)
    (hb : b ≤ 1) :
    (1-a^2) - (1-b^2) ≤ 2*(b-a) := by
  sorry

theorem sorted_radius_product (a b c : ℝ) (ha : 0 ≤ a) (hab : a ≤ b)
    (hbc : b ≤ c) :
    (a*b*c)^2 ≤ (b*c)^3 := by
  sorry

theorem two_small_radius_inverse (a b : ℝ) (ha : 0 < a) :
    (max a b)⁻¹ ≤ a⁻¹ := by
  sorry

theorem axial_sinc_bound (x : ℝ) :
    |Real.sin x / x| ≤ 1 / |x| := by
  sorry

theorem chord_projection_gap (R d u v : ℝ)
    (hu : d^2+u^2 ≤ R^2) (hv : d^2+v^2 ≤ R^2) :
    (u-v)^2 ≤ 4*(R^2-d^2) := by
  sorry

end ImaginedCosmos.Census.GftSignedScalarDecay
