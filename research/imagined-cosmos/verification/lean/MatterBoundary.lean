import Mathlib

namespace MatterBoundary

/-- The original and reconstructed kernels differ by a total time derivative. -/
theorem nested_kernel_is_surface (T u k f fp : ℝ) :
    2*k*((2/3:ℝ)*(T-u)^3+u*(T-u)^2)*f -
      (T-u)^3*(2*k)*(f+u*fp/3) =
    -(2*k/3)*((T-u)^3*f-3*u*(T-u)^2*f+u*(T-u)^3*fp) := by ring

/-- Actual derivative of the surface term, including the varying function. -/
theorem surface_derivative (T u fp : ℝ) (f : ℝ → ℝ)
    (hf : HasDerivAt f fp u) :
    HasDerivAt (fun x => x*(T-x)^3*f x)
      ((T-u)^3*f u-3*u*(T-u)^2*f u+u*(T-u)^3*fp) u := by
  have h := (((hasDerivAt_id u).mul
    (((hasDerivAt_const u T).sub (hasDerivAt_id u)).pow 3)).mul hf)
  change HasDerivAt (fun x : ℝ => x*(T-x)^3*f x)
    ((1*(T-u)^3+u*(3*(T-u)^2*(0-1)))*f u+u*(T-u)^3*fp) u at h
  convert h using 1
  ring

theorem cone_tip_and_base (T : ℝ) (f : ℝ → ℝ) :
    T*(T-T)^3*f T - 0*(T-0)^3*f 0 = 0 := by ring

/-- A fixed phase reference cancels in the boundary pairing of a conserved current. -/
theorem flux_reference_cancels (q entry exit phi : ℝ) (hc : entry = exit) :
    q*(exit*phi-entry*phi)=0 := by rw [hc]; ring

/-- At positive fixed curvature, the radiation and matter coefficients differ. -/
theorem one_power_cannot_match_both (k c : ℝ) (hk : k ≠ 0) (hr : c=6*k) :
    c ≠ (26/3:ℝ)*k := by
  intro hm
  apply hk
  linarith

/-- A constant in a times the action coefficient is invisible to its derivative. -/
theorem bulk_integration_null_mode (grad a constant : ℝ) (ha : a ≠ 0) :
    a*(grad + constant/a) = a*grad + constant := by field_simp

/-- The discrepancy in the two leading geometric weights is one area term. -/
theorem missing_face_weight (k T u : ℝ) :
    k*((2/3:ℝ)*(T-u)^3+u*(T-u)^2) -
      k*((1/6:ℝ)*(T-u)^3+u*(T-u)^2/2) = k*T*(T-u)^2/2 := by ring

theorem positive_cold_source_cannot_reduce (density zc zb observed : ℝ)
    (h : 0 ≤ density) (h' : 0 ≤ zc) (h'' : observed < zb) :
    observed < zb + zc*density := by nlinarith [mul_nonneg h' h]

#print axioms missing_face_weight
#print axioms positive_cold_source_cannot_reduce
#print axioms nested_kernel_is_surface
#print axioms surface_derivative
#print axioms cone_tip_and_base
#print axioms flux_reference_cancels
#print axioms one_power_cannot_match_both
#print axioms bulk_integration_null_mode

end MatterBoundary
