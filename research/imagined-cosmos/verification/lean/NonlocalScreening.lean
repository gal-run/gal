import Mathlib.Tactic

/-!
Screening test of Deser and Woodard's 2019 nonlocal model (COSMOS-NONLOCAL-SCREENING-20261209).
`sign_stays`: a positive cosmological value of `Y` stays positive under a static correction smaller in size
(the hypothesis `0 < Y`, as registered, is implied by the second one and is not used).
`gamma_lt_one`: the PPN parameter `(F + 4V)/(F + 8V)` is below one whenever `F` and `V` are positive.
`matter_kernel`: in matter domination the homogeneous kernel `(η³ - η'³)/(3ηη')` is the light-cone part
`η - η'` plus the tail `(η - η')³/(3ηη')`.
-/

namespace NonlocalScreening

theorem sign_stays (Y d : ℝ) (_h0 : 0 < Y) (h1 : |d| < Y) : 0 < Y + d := by
  have h2 := neg_abs_le d
  linarith

theorem gamma_lt_one (F V : ℝ) (hF : 0 < F) (hV : 0 < V) : (F + 4 * V) / (F + 8 * V) < 1 := by
  have hpos : 0 < F + 8 * V := by linarith
  rw [div_lt_one hpos]
  linarith

theorem matter_kernel (t s : ℝ) (ht : 0 < t) (hs : 0 < s) :
    (t ^ 3 - s ^ 3) / (3 * t * s) = (t - s) + (t - s) ^ 3 / (3 * t * s) := by
  have ht' : t ≠ 0 := ht.ne'
  have hs' : s ≠ 0 := hs.ne'
  field_simp
  ring

end NonlocalScreening
