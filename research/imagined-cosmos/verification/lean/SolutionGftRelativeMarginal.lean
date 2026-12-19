import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftRelativeMarginal

theorem affine_shear_identity (q y a b h : ℝ) :
    (q + h * y - (b + h * a)) - (q - b) = h * (y - a) := by
  ring

theorem symmetric_shell_volume (m h : ℝ) :
    ((m + 1 / 2) * h) ^ 2 - ((m - 1 / 2) * h) ^ 2 = 2 * m * h ^ 2 := by
  ring

theorem monotone_shell_nonnegative (m a b : ℝ) (hm : 0 ≤ m) (h : b ≤ a) :
    0 ≤ m * (a - b) := by
  exact mul_nonneg hm (sub_nonneg.mpr h)

theorem alias_prefactor (s c x : ℝ) (hx : x ≠ 0) :
    (s / x) * (2 * s * c / (2 * x)) = s ^ 2 * c / x ^ 2 := by
  field_simp [hx]
  <;> ring

theorem balanced_gaussian_scale (t q : ℝ) (hq : q ≠ 0) :
    2 * q ^ 2 * (t / (4 * q)) ^ 2 = t ^ 2 / 8 := by
  field_simp [hq]
  <;> ring

theorem hyperbolic_projector_gap (y a b : ℝ) :
    (y ^ 2 - a * b) ^ 2 - (y ^ 2 - a ^ 2) * (y ^ 2 - b ^ 2) =
      y ^ 2 * (a - b) ^ 2 := by
  ring

theorem radial_hole_l2 (r b : ℝ) (hr : r ≠ 0) :
    r ^ 2 * (b / r) ^ 2 = b ^ 2 := by
  field_simp [hr]
  <;> ring

theorem real_fourier_split_powers :
    (-2 : ℝ) + 3 / 2 = -1 / 2 ∧ (3 : ℝ) - 4 = -1 := by
  norm_num

end ImaginedCosmos.Census.GftRelativeMarginal
