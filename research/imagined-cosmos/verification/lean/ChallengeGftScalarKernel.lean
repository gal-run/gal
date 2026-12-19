import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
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
  sorry

theorem oriented_covariance_has_constant_magnitude (normalization phase : ℝ) :
    ‖orientedCovariance normalization phase‖ = |normalization| := by
  sorry

theorem invertible_covariance_stays_nonzero_under_strict_small_error (exact approximate : ℂ)
    (herror : ‖approximate - exact‖ < ‖exact‖) :
    approximate ≠ 0 := by
  sorry

theorem reflected_gaussian_determinant_exact (w t s : ℝ) :
    reflectedDeterminant w t s =
      Real.exp (-2 * w * (t + s) ^ 2) *
        (Real.exp (-2 * w * (t - s) ^ 2) - 1) := by
  sorry

theorem distinct_reflected_times_have_negative_determinant (w t s : ℝ)
    (hw : 0 < w) (hts : t ≠ s) :
    reflectedDeterminant w t s < 0 := by
  sorry

theorem gaussian_cusp_bound (u : ℝ) (hu : 0 ≤ u) :
    0 ≤ 1 - Real.exp (-u ^ 2) ∧
    1 - Real.exp (-u ^ 2) ≤ u ^ 2 ∧ 1 - Real.exp (-u ^ 2) ≤ u := by
  sorry

theorem exponential_clock_reflection_gram {ι : Type*} (indices : Finset ι)
    (energy : ℝ) (time test : ι → ℝ) :
    (∑ i ∈ indices, ∑ j ∈ indices,
      test i * test j * Real.exp (-energy * (time i + time j))) =
        (∑ i ∈ indices, test i * Real.exp (-energy * time i)) ^ 2 := by
  sorry

theorem momentum_gaussian_has_geometry_moment_majorant (normalization root s : ℝ)
    (hc : 0 ≤ normalization) (hr : 0 < root) :
    s * (normalization / root) * Real.exp (-s / (4 * root ^ 2)) ≤
      4 * normalization * root * Real.exp (-1) := by
  sorry

theorem positive_spectral_component_has_momentum_tail (s energy : ℝ)
    (he : 0 < energy) (hs : energy ^ 2 ≤ s) :
    energy ≤ s * (2 * energy / (s + energy ^ 2)) := by
  sorry

theorem geometry_density_tail_lower_bound (energy w : ℝ)
    (he : 0 < energy) (hw : 0 < w) (hcut : energy ^ 2 / 4 ≤ w) :
    energy * Real.exp (-1) / (2 * Real.sqrt Real.pi * w * Real.sqrt w) ≤
      geometryMixDensity energy w := by
  sorry

theorem five_fresnel_half_weights_are_at_volume_threshold (root : ℝ) (hr : root ≠ 0) :
    root ^ 10 * fifthVertexRescaling root ^ 2 = 1 := by
  sorry

theorem spin_four_face_dimension_adds_a_quadratic_term (n : ℝ) :
    (2 * n / 3 + 1) * (n / 3 + 1) = (n + 1) + 2 * n ^ 2 / 9 := by
  sorry

theorem fourth_derivative_positive_frequency_requires_tuned_coefficient
    (alpha w frequency : ℝ) (ha : alpha ≠ 0) (hw : w ≠ 0)
    (hf : frequency ≠ 0)
    (him : (4 - Real.pi ^ 2 / (4 * alpha ^ 2)) * frequency ^ 2 / w = 0) :
    alpha ^ 2 = Real.pi ^ 2 / 16 := by
  sorry

end ImaginedCosmos.Census.GftScalarKernel
