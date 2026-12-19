import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSmallFace

theorem projective_trace_bound (D base a b : ℝ) (hD : 0 < D)
    (ha : a ≤ base/D) (hb : b ≤ base/D) :
    D*((a+b)/2) ≤ base := by
  have ha' : D*a ≤ base := by
    have hh := (le_div_iff₀ hD).mp ha
    simpa [mul_comm] using hh
  have hb' : D*b ≤ base := by
    have hh := (le_div_iff₀ hD).mp hb
    simpa [mul_comm] using hh
  nlinarith only [ha',hb']

theorem angular_geometry_cancellation (r ell b u : ℝ)
    (h : 2*ell*b = r*u) :
    ell*b = (r*u)/2 := by linarith

theorem normalized_character_dimension_power (s : ℝ) :
    2*(1-s)-1 = 1-2*s := by ring

theorem trivalent_density_dimension_powers (s : ℝ) :
    (1-2*s)+7/6+5/2 = 14/3-2*s ∧
    2*(14/3-2*s) = 28/3-4*s ∧
    2*(28/3-4*s) = 56/3-8*s := by
  constructor
  · ring
  constructor <;> ring

theorem shell_pair_dimensions (A C Y N K : ℝ) (ha : A ≤ K)
    (hk : K ≤ N/4) (hn : 0 ≤ N)
    (hcy : C ≤ A+Y) (hyc : Y ≤ A+C)
    (hmax : N ≤ C ∨ N ≤ Y) :
    N/2 ≤ C ∧ N/2 ≤ Y := by
  rcases hmax with hc | hy <;> constructor <;> linarith

theorem small_dimension_shell_powers (s α : ℝ) :
    -1+6*s+α*(56/3-6*s) = -1+(56/3)*α+6*s*(1-α) ∧
    -3+8*s+α*(62/3-8*s) = -3+(62/3)*α+8*s*(1-α) := by
  constructor <;> ring

theorem subcritical_small_dimension_summability (α : ℝ)
    (ha : 0 ≤ α) (hcap : α < 3/56) :
    ∃ s : ℝ, 0 < s ∧ s < 1/2 ∧
      -1+6*s+α*(56/3-6*s) < 0 ∧
      -3+8*s+α*(62/3-8*s) < 0 := by
  let s : ℝ := (1-(56/3)*α)/12
  have hs : 0 < s := by dsimp [s]; linarith
  have hupper : s ≤ 1/12 := by dsimp [s]; linarith
  have hmul := mul_nonneg ha hs.le
  refine ⟨s, hs, by linarith, ?_, ?_⟩
  · dsimp [s] at hmul ⊢
    nlinarith
  · nlinarith

theorem explicit_one_twentieth_shell_powers :
    (-1 : ℚ)+6/128+(1/20)*(56/3-6/128) = -17/768 ∧
    (-3 : ℚ)+8/128+(1/20)*(62/3-8/128) = -1831/960 := by norm_num

end ImaginedCosmos.Census.GftSmallFace
