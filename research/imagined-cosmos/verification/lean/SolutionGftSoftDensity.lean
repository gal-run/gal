import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSoftDensity

theorem sine_square_difference (x y : ℝ) :
    Real.sin x ^ 2 - Real.sin y ^ 2 = Real.sin (x+y) * Real.sin (x-y) := by
  have hx : Real.cos x ^ 2 = 1-Real.sin x ^ 2 := by linarith [Real.sin_sq_add_cos_sq x]
  have hy : Real.cos y ^ 2 = 1-Real.sin y ^ 2 := by linarith [Real.sin_sq_add_cos_sq y]
  calc
    _ = Real.sin x ^ 2 * (1-Real.sin y ^ 2) -
        (1-Real.sin x ^ 2) * Real.sin y ^ 2 := by ring
    _ = _ := by rw [←hx, ←hy, Real.sin_add, Real.sin_sub]; ring

theorem radial_sheet_separation (a b n m p : ℝ) (hp : 0 < p) (h : m+2 ≤ n)
    (ha : 2*p*n ≤ a) (hb : b ≤ 2*p*(m+1)) :
    p*(n-m) ≤ a-b := by
  have hgap := mul_nonneg hp.le (sub_nonneg.mpr h)
  nlinarith only [hp, hgap, ha, hb]

theorem shifted_harmonic_difference (n h : ℝ)
    (hn : n ≠ 0) (hh : h ≠ 0) (hnn : n+h ≠ 0) :
    (1/n-1/(n+h))/h = 1/(n*(n+h)) := by
  field_simp
  ring

theorem angular_annulus_exponents (s : ℝ) (hs : 0 < s) (hhalf : s < 1/2) :
    0 < 1/2-s ∧ s-1/2 < 0 ∧ (1/2-s)+(s-1/2) = 0 ∧ -1 < s := by
  refine ⟨by linarith, by linarith, by ring, by linarith⟩

theorem square_integrable_cutoff_exponents :
    (1/2+1/16 : ℚ)/8+(1/16-1/2)*(7/32) = -13/512 ∧
    (-2 : ℚ)+5/8+(11/2)*(7/32) = -11/64 := by norm_num

theorem bounded_rate_and_contact_exponents :
    4*3-1/2 = (23/2 : ℚ) ∧
    (23/2 : ℚ)-1-11 = -1/2 ∧
    (23/2 : ℚ)-1-12 = -3/2 ∧
    (-4 : ℚ)+8*(1/16) = -7/2 := by norm_num

theorem radial_rate_integral_factor (D : ℝ) :
    D / (23/2) = 2*D/23 ∧ D/(1/2) = 2*D := by
  constructor <;> ring

theorem graph_clock_spin_exponent :
    (-4 : ℚ)-1/6 = -25/6 ∧ (-25/6 : ℚ) < -1 := by norm_num

end ImaginedCosmos.Census.GftSoftDensity
