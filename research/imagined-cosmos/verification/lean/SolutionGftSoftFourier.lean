import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSoftFourier

theorem relative_fourier_planar_cross (ux uy vx vy d : ℝ) (hd : d ≠ 0) :
    (vx + ux/d) * (vy - uy/d) - (vy + uy/d) * (vx - ux/d) =
      2 * (ux*vy - uy*vx) / d := by
  field_simp
  ring

theorem quaternion_cross_character_bound (d ac p s : ℝ)
    (hd : 0 < d) (ha : 0 < ac) (hp : 0 < p)
    (hs : 0 ≤ s) (hcross : s*ac ≤ p) :
    4*s/(d*p) ≤ 4/(d*ac) := by
  apply (div_le_div_iff₀ (by positivity : 0 < d*p) (by positivity : 0 < d*ac)).mpr
  have h := mul_le_mul_of_nonneg_left hcross (by positivity : 0 ≤ 4*d)
  nlinarith only [h]

theorem planar_split_constant (P U : ℝ) (hP : 0 < P) (hU : 0 < U) :
    2*P^2*(2/(U*P)) + 2*(4/U^2)/(2/(U*P)) = 8*P/U := by
  field_simp
  ring

theorem bessel_shell_exponents (s : ℝ) (h1 : 1/2 < s) (h2 : s < 3/4) :
    0 < 2*s-1/2 ∧ 2*s-1/2 < 1 ∧
    0 < 3/2-2*s ∧ 2*(1-s)-1/2 = 3/2-2*s := by
  refine ⟨by linarith, by linarith, by linarith, by ring⟩

theorem mixed_order_two_thirds_window_power :
    (3/2 : ℝ)-2*(2/3) = 1/6 := by norm_num

theorem sharp_negative_window_layer_exponent (q : ℝ) (hq : q < 1/6) :
    0 < 1/6-q ∧ -1 < 1/6-q-1 := by constructor <;> linarith

theorem four_parallel_compact_laplace_bound (v J t : ℝ) (hJ : 0 < J) (ht : 0 < t)
    (h1 : |v| ≤ 1) (h2 : |v| ≤ J^(-(1/6 : ℝ))/t) :
    |v|^4 ≤ 1 ∧ |v|^4 ≤ (J^(-(1/6 : ℝ))/t)^4 := by
  exact ⟨by simpa using pow_le_pow_left₀ (abs_nonneg v) h1 4,
    pow_le_pow_left₀ (abs_nonneg v) h2 4⟩

theorem compact_laplace_short_and_long_integral (r : ℝ) (hr : 0 < r) :
    2*r+2*r^4/(3*r^3) = 8*r/3 := by
  field_simp
  ring

theorem soft_graph_spin_sum_exponent :
    (-4 : ℚ)-1/6 = -25/6 ∧ (-25/6 : ℚ) < -1 := by norm_num

end ImaginedCosmos.Census.GftSoftFourier
