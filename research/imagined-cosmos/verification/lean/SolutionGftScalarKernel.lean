import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

open scoped BigOperators

namespace ImaginedCosmos.Census.GftScalarKernel

noncomputable def orientedCovariance (normalization phase : ℝ) : ℂ :=
  normalization * Complex.exp (Complex.I * (phase : ℂ))

noncomputable def orientedInverse (normalization phase : ℝ) : ℂ :=
  (1 / normalization : ℝ) * Complex.exp (-(Complex.I * (phase : ℂ)))

noncomputable def euclideanGaussian (w t : ℝ) : ℝ :=
  Real.exp (-w * t ^ 2)

noncomputable def reflectedDeterminant (w t s : ℝ) : ℝ :=
  euclideanGaussian w (2 * t) * euclideanGaussian w (2 * s) -
    euclideanGaussian w (t + s) ^ 2

noncomputable def geometryMixDensity (energy w : ℝ) : ℝ :=
  energy * Real.exp (-energy ^ 2 / (4 * w)) /
    (2 * Real.sqrt Real.pi * w * Real.sqrt w)

noncomputable def fifthVertexRescaling (root : ℝ) : ℝ :=
  (1 / root) ^ 5

theorem oriented_covariance_times_inverse (normalization phase : ℝ) (hn : normalization ≠ 0) :
    orientedCovariance normalization phase * orientedInverse normalization phase = 1 := by
  have hnc : (normalization : ℂ) ≠ 0 := by exact_mod_cast hn
  unfold orientedCovariance orientedInverse
  push_cast
  calc
    _ = ((normalization : ℂ) * (1 / (normalization : ℂ))) *
        (Complex.exp (Complex.I * (phase : ℂ)) *
          Complex.exp (-(Complex.I * (phase : ℂ)))) := by ring
    _ = 1 := by rw [← Complex.exp_add, add_neg_cancel, Complex.exp_zero]; field_simp

theorem oriented_covariance_has_constant_magnitude (normalization phase : ℝ) :
    ‖orientedCovariance normalization phase‖ = |normalization| := by
  unfold orientedCovariance
  rw [norm_mul, Complex.norm_exp]
  simp

theorem invertible_covariance_stays_nonzero_under_strict_small_error (exact approximate : ℂ)
    (herror : ‖approximate - exact‖ < ‖exact‖) :
    approximate ≠ 0 := by
  intro h
  simp [h] at herror

theorem reflected_gaussian_determinant_exact (w t s : ℝ) :
    reflectedDeterminant w t s =
      Real.exp (-2 * w * (t + s) ^ 2) *
        (Real.exp (-2 * w * (t - s) ^ 2) - 1) := by
  have hproduct :
      Real.exp (-w * (2 * t) ^ 2) * Real.exp (-w * (2 * s) ^ 2) =
        Real.exp (-2 * w * (t + s) ^ 2) * Real.exp (-2 * w * (t - s) ^ 2) := by
    calc
      _ = Real.exp (-w * (2 * t) ^ 2 + -w * (2 * s) ^ 2) := (Real.exp_add _ _).symm
      _ = Real.exp (-2 * w * (t + s) ^ 2 + -2 * w * (t - s) ^ 2) := by congr 1 <;> ring
      _ = _ := Real.exp_add _ _
  have hsquared :
      Real.exp (-w * (t + s) ^ 2) ^ 2 = Real.exp (-2 * w * (t + s) ^ 2) := by
    rw [pow_two, ← Real.exp_add]
    congr 1 <;> ring
  unfold reflectedDeterminant euclideanGaussian
  rw [hproduct, hsquared, mul_sub, mul_one]

theorem distinct_reflected_times_have_negative_determinant (w t s : ℝ)
    (hw : 0 < w) (hts : t ≠ s) :
    reflectedDeterminant w t s < 0 := by
  rw [reflected_gaussian_determinant_exact]
  have hdiff : 0 < (t - s) ^ 2 := sq_pos_of_ne_zero (sub_ne_zero.mpr hts)
  have he : Real.exp (-2 * w * (t - s) ^ 2) < 1 := by
    rw [← Real.exp_zero]
    apply Real.exp_lt_exp.mpr
    nlinarith only [mul_pos hw hdiff]
  exact mul_neg_of_pos_of_neg (Real.exp_pos _) (sub_neg.mpr he)

theorem gaussian_cusp_bound (u : ℝ) (hu : 0 ≤ u) :
    0 ≤ 1 - Real.exp (-u ^ 2) ∧
    1 - Real.exp (-u ^ 2) ≤ u ^ 2 ∧ 1 - Real.exp (-u ^ 2) ≤ u := by
  have hupper : Real.exp (-u ^ 2) ≤ 1 := by
    rw [← Real.exp_zero]
    exact Real.exp_le_exp.mpr (neg_nonpos.mpr (sq_nonneg u))
  have hquadratic : 1 - Real.exp (-u ^ 2) ≤ u ^ 2 := by
    linarith [Real.add_one_le_exp (-u ^ 2)]
  refine ⟨sub_nonneg.mpr hupper, hquadratic, ?_⟩
  by_cases h : u ≤ 1
  · exact hquadratic.trans (by nlinarith only [mul_nonneg hu (sub_nonneg.mpr h)])
  · linarith [Real.exp_pos (-u ^ 2)]

theorem exponential_clock_reflection_gram {ι : Type*} (indices : Finset ι)
    (energy : ℝ) (time test : ι → ℝ) :
    (∑ i ∈ indices, ∑ j ∈ indices,
      test i * test j * Real.exp (-energy * (time i + time j))) =
        (∑ i ∈ indices, test i * Real.exp (-energy * time i)) ^ 2 := by
  rw [pow_two, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i hi
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro j hj
  rw [show -energy * (time i + time j) =
    -energy * time i + -energy * time j by ring, Real.exp_add]
  ring

theorem momentum_gaussian_has_geometry_moment_majorant (normalization root s : ℝ)
    (hc : 0 ≤ normalization) (hr : 0 < root) :
    s * (normalization / root) * Real.exp (-s / (4 * root ^ 2)) ≤
      4 * normalization * root * Real.exp (-1) := by
  let y := s / (4 * root ^ 2)
  have hy : y ≤ Real.exp (y - 1) := by
    have h := Real.add_one_le_exp (y - 1)
    linarith
  have hweighted : y * Real.exp (-y) ≤ Real.exp (-1 : ℝ) := by
    calc
      _ ≤ Real.exp (y - 1) * Real.exp (-y) :=
        mul_le_mul_of_nonneg_right hy (Real.exp_pos _).le
      _ = _ := by rw [← Real.exp_add]; congr 1 <;> ring
  calc
    _ = (4 * normalization * root) * (y * Real.exp (-y)) := by
      dsimp [y]
      have hexp : -s / (4 * root ^ 2) = -(s / (4 * root ^ 2)) := by ring
      rw [hexp]
      field_simp <;> ring
    _ ≤ _ := mul_le_mul_of_nonneg_left hweighted (by positivity)

theorem positive_spectral_component_has_momentum_tail (s energy : ℝ)
    (he : 0 < energy) (hs : energy ^ 2 ≤ s) :
    energy ≤ s * (2 * energy / (s + energy ^ 2)) := by
  have hsum : 0 < s + energy ^ 2 :=
    add_pos_of_nonneg_of_pos ((sq_nonneg energy).trans hs) (sq_pos_of_pos he)
  rw [show s * (2 * energy / (s + energy ^ 2)) =
    (2 * s * energy) / (s + energy ^ 2) by ring]
  apply (le_div_iff₀ hsum).mpr
  nlinarith only [mul_le_mul_of_nonneg_left hs he.le]

theorem geometry_density_tail_lower_bound (energy w : ℝ)
    (he : 0 < energy) (hw : 0 < w) (hcut : energy ^ 2 / 4 ≤ w) :
    energy * Real.exp (-1) / (2 * Real.sqrt Real.pi * w * Real.sqrt w) ≤
      geometryMixDensity energy w := by
  have hw4 : 0 < 4 * w := by positivity
  have hexp : (-1 : ℝ) ≤ -energy ^ 2 / (4 * w) := by
    apply (le_div_iff₀ hw4).mpr
    linarith
  unfold geometryMixDensity
  exact div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_left (Real.exp_le_exp.mpr hexp) he.le) (by positivity)

theorem five_fresnel_half_weights_are_at_volume_threshold (root : ℝ) (hr : root ≠ 0) :
    root ^ 10 * fifthVertexRescaling root ^ 2 = 1 := by
  unfold fifthVertexRescaling
  field_simp

theorem spin_four_face_dimension_adds_a_quadratic_term (n : ℝ) :
    (2 * n / 3 + 1) * (n / 3 + 1) = (n + 1) + 2 * n ^ 2 / 9 := by
  ring

theorem fourth_derivative_positive_frequency_requires_tuned_coefficient
    (alpha w frequency : ℝ) (ha : alpha ≠ 0) (hw : w ≠ 0)
    (hf : frequency ≠ 0)
    (him : (4 - Real.pi ^ 2 / (4 * alpha ^ 2)) * frequency ^ 2 / w = 0) :
    alpha ^ 2 = Real.pi ^ 2 / 16 := by
  have hnum : (4 - Real.pi ^ 2 / (4 * alpha ^ 2)) * frequency ^ 2 = 0 :=
    (div_eq_zero_iff.mp him).resolve_right hw
  have hc : 4 - Real.pi ^ 2 / (4 * alpha ^ 2) = 0 :=
    (mul_eq_zero.mp hnum).resolve_right (pow_ne_zero 2 hf)
  field_simp at hc
  linarith

end ImaginedCosmos.Census.GftScalarKernel
