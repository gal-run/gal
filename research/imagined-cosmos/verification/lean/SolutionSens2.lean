import Mathlib

namespace ImaginedCosmos.Census.Sens2

noncomputable def transmuteScale (M c g : ℝ) : ℝ := M * Real.exp (-c / g ^ 2)

theorem deriv_log_transmuteScale (M c g : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) :
    deriv (fun x => Real.log (transmuteScale M c x)) g = 2 * c / g ^ 3 := by
  have heq : (fun x => Real.log (transmuteScale M c x))
      =ᶠ[nhds g] (fun x => Real.log M - c * (x ^ 2)⁻¹) := by
    filter_upwards [eventually_ne_nhds (ne_of_gt hg)] with x hx
    unfold transmuteScale
    rw [Real.log_mul (ne_of_gt hM) (ne_of_gt (Real.exp_pos _)), Real.log_exp,
      neg_div, div_eq_mul_inv]
    ring
  have h1 : HasDerivAt (fun x : ℝ => (x ^ 2)⁻¹) (-(2 * g) / (g ^ 2) ^ 2) g := by
    have h := (hasDerivAt_pow 2 g).inv (pow_ne_zero 2 (ne_of_gt hg))
    convert h using 1
    norm_num
  have h2 : HasDerivAt (fun x : ℝ => Real.log M - c * (x ^ 2)⁻¹)
      (0 - c * (-(2 * g) / (g ^ 2) ^ 2)) g :=
    (hasDerivAt_const g (Real.log M)).sub (h1.const_mul c)
  have h3 : (0:ℝ) - c * (-(2 * g) / (g ^ 2) ^ 2) = 2 * c / g ^ 3 := by
    field_simp [ne_of_gt hg]
    ring
  rw [heq.deriv_eq, ← h3]
  exact h2.deriv

theorem deriv_log_relative (M c g : ℝ) (hM : 0 < M) (hc : 0 < c) (hg : 0 < g) :
    deriv (fun x => Real.log (transmuteScale M c x)) g * g = 2 * (c / g ^ 2) := by
  rw [deriv_log_transmuteScale M c g hM hc hg]
  field_simp [ne_of_gt hg]

end ImaginedCosmos.Census.Sens2
