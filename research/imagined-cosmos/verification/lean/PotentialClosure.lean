import Mathlib

/-!
# A bound for the light–acceleration test

The empirical assumptions enter through the positive normalized potentials
and the identity W = A R. The results below certify the observable relation,
the least unavoidable logged deviation, and the case in which both nulls hold.
-/

namespace ImaginedCosmos.PotentialClosure

theorem logarithmic_contrast {A W R : ℝ} (hA : 0 < A) (hR : 0 < R)
    (identity : W = A * R) : Real.log W - Real.log R = Real.log A := by
  rw [identity, Real.log_mul (ne_of_gt hA) (ne_of_gt hR)]
  ring

theorem half_contrast_le_max (u v : ℝ) : |u - v| / 2 ≤ max |u| |v| := by
  have triangle : |u - v| ≤ |u| + |v| := by
    simpa only [← sub_eq_add_neg, abs_neg] using abs_add_le u (-v)
  have summed : |u| + |v| ≤ max |u| |v| + max |u| |v| :=
    add_le_add (le_max_left _ _) (le_max_right _ _)
  linarith [triangle.trans summed]

theorem largest_deviation_bound {A W R : ℝ} (hA : 0 < A) (hR : 0 < R)
    (identity : W = A * R) :
    |Real.log A| / 2 ≤ max |Real.log W| |Real.log R| := by
  rw [← logarithmic_contrast hA hR identity]
  exact half_contrast_le_max _ _

theorem bound_is_sharp (v : ℝ) : max |v / 2| |-(v / 2)| = |v| / 2 := by
  rw [abs_neg, max_self, abs_div, abs_of_pos (by norm_num : 0 < (2 : ℝ))]

theorem both_nulls_fix_acceleration {A W R : ℝ} (identity : W = A * R)
    (light : W = 1) (ratio : R = 1) : A = 1 := by
  simpa [light, ratio] using identity.symm

#print axioms logarithmic_contrast
#print axioms largest_deviation_bound
#print axioms bound_is_sharp
#print axioms both_nulls_fix_acceleration

end ImaginedCosmos.PotentialClosure
