import SolutionQcdWickTensor
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
namespace ImaginedCosmos.Census.QcdWickUV

open Set MeasureTheory intervalIntegral
open ImaginedCosmos.Census.QcdWickTensor (traceFreePairing axialWeights
  axial_trace_free_pairing_exact directionalTwoPointTrace directional_two_point_trace_exact)

noncomputable def treeScalar (C s : ℝ) : ℝ := C/s^2

noncomputable def treeParallel (C r : ℝ) : ℝ := treeScalar C (r^2)

noncomputable def treePerpendicular (C r : ℝ) : ℝ :=
  treeScalar C (r^2)+r^2*deriv (treeScalar C) (r^2)

noncomputable def cutoffDirectional (L lower upper : ℝ) (A P : ℝ→ℝ) : ℝ :=
  (1/(2*L^2))*∫ r in lower..upper, r*traceFreePairing (axialWeights (A r) (P r))/36

theorem straight_line_tree_scalar_derivative (C s : ℝ) (hs : 0<s) :
    HasDerivAt (treeScalar C) (-2*C/s^3) s := by
  sorry

theorem tree_directional_correlations_exact (C r : ℝ) (hr : 0<r) :
    treeParallel C r=C/r^4 ∧ treePerpendicular C r= -C/r^4 := by
  sorry

theorem exact_tree_trace_cancellation_keeps_projected_pairing (C r : ℝ)
    (hr : 0<r) (hC : C≠0) :
    directionalTwoPointTrace (treeParallel C r) (treePerpendicular C r)=0 ∧
      traceFreePairing (axialWeights (treeParallel C r) (treePerpendicular C r))=
        12*C^2/r^8 ∧
      0<traceFreePairing (axialWeights (treeParallel C r) (treePerpendicular C r)) := by
  sorry

theorem inverse_seventh_power_cutoff_exact (lower upper : ℝ)
    (hLower : 0<lower) (hOrder : lower≤upper) :
    (∫ r in lower..upper, r^(-7:ℤ))=(lower^(-6:ℤ)-upper^(-6:ℤ))/6 := by
  sorry

theorem directional_fourth_power_cutoff_exact (L lower upper a p : ℝ)
    (hL : 0<L) (hLower : 0<lower) (hOrder : lower≤upper) :
    cutoffDirectional L lower upper (fun r=>a/r^4) (fun r=>p/r^4)=
      ((a^2+a*p+p^2)/(36*L^2))*(lower^(-6:ℤ)-upper^(-6:ℤ)) := by
  sorry

theorem tree_fourth_power_cutoff_exact (C L lower upper : ℝ)
    (hL : 0<L) (hLower : 0<lower) (hOrder : lower≤upper) :
    cutoffDirectional L lower upper (treeParallel C) (treePerpendicular C)=
      (C^2/(36*L^2))*(lower^(-6:ℤ)-upper^(-6:ℤ)) := by
  sorry

theorem nonzero_leading_channel_has_unbounded_cutoff (L upper a p bound : ℝ)
    (hL : 0<L) (hU : 0<upper) (hB : 0≤bound) (hNonzero : a≠0 ∨ p≠0) :
    ∃ lower, 0<lower ∧ lower<upper ∧
      bound<cutoffDirectional L lower upper (fun r=>a/r^4) (fun r=>p/r^4) := by
  sorry

theorem arbitrarily_small_opposite_leakage_is_unbounded (L upper tolerance bound : ℝ)
    (hL : 0<L) (hU : 0<upper) (hTol : 0<tolerance) (hB : 0≤bound) :
    ∃ a lower : ℝ, 0<a ∧ a<tolerance ∧ 0<lower ∧ lower<upper ∧
      bound<cutoffDirectional L lower upper (fun r=>a/r^4) (fun r=>(-a)/r^4) := by
  sorry

theorem locally_controlled_residual_cutoff_bound (L ε B : ℝ) (k : ℕ) (A P : ℝ→ℝ)
    (hL : 0<L) (hε : 0≤ε) (hB : 0≤B)
    (hAc : ContinuousOn A (Icc (0:ℝ) ε)) (hPc : ContinuousOn P (Icc (0:ℝ) ε))
    (hBound : ∀ r∈Icc (0:ℝ) ε, |A r|≤B*r^k ∧ |P r|≤B*r^k) :
    0≤cutoffDirectional L 0 ε A P ∧
      cutoffDirectional L 0 ε A P≤ B^2*ε^(2*k+2)/(4*L^2*((k:ℝ)+1)) := by
  sorry

end ImaginedCosmos.Census.QcdWickUV
