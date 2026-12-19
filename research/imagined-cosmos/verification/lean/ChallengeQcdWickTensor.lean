import SolutionQcdGravitonCorrelation
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Analysis.Real.Sqrt
namespace ImaginedCosmos.Census.QcdWickTensor

open MeasureTheory Set
open scoped BigOperators

open ImaginedCosmos.Census.QcdGraviton (radialFunctional)

noncomputable def planeWeights (a b c d e f : ℝ) (i j : Fin 4) : ℝ :=
  match i.val,j.val with
  | 0,1 | 1,0 => a
  | 0,2 | 2,0 => b
  | 0,3 | 3,0 => c
  | 1,2 | 2,1 => d
  | 1,3 | 3,1 => e
  | 2,3 | 3,2 => f
  | _,_ => 0

noncomputable def indexDelta (i j : Fin 4) : ℝ :=
  if i=j then 1 else 0

noncomputable def pairCovariance (channel : Fin 4→Fin 4→ℝ) (i j k l : Fin 4) : ℝ :=
  channel i j*(indexDelta i k*indexDelta j l-indexDelta i l*indexDelta j k)

noncomputable def stressPairing (channel : Fin 4→Fin 4→ℝ) : ℝ :=
  ∑ i : Fin 4, ∑ k : Fin 4, ∑ l : Fin 4, ∑ m : Fin 4,
    (pairCovariance channel i l k m*pairCovariance channel k l i m+
      pairCovariance channel i l i m*pairCovariance channel k l k m)

noncomputable def traceStressPairing (channel : Fin 4→Fin 4→ℝ) : ℝ :=
  ∑ i : Fin 4, ∑ k : Fin 4, ∑ l : Fin 4, ∑ m : Fin 4,
    2*(pairCovariance channel i l k m)^2

noncomputable def traceFreePairing (channel : Fin 4→Fin 4→ℝ) : ℝ :=
  stressPairing channel-traceStressPairing channel/4

noncomputable def axialWeights (A P : ℝ) : Fin 4→Fin 4→ℝ :=
  planeWeights A A P A P P

noncomputable def directionalTwoPointTrace (A P : ℝ) : ℝ :=
  ∑ i : Fin 4, ∑ j : Fin 4, pairCovariance (axialWeights A P) i j i j

noncomputable def directionalRadialFunctional (L : ℝ) (A P : ℝ→ℝ) : ℝ :=
  (1/(2*L^2))*∫ r in Ioi (0:ℝ), r*traceFreePairing (axialWeights (A r) (P r))/36

set_option maxHeartbeats 1500000 in
theorem trace_free_pairing_is_sum_of_squared_incident_channels (a b c d e f : ℝ) :
    traceFreePairing (planeWeights a b c d e f)=
      (a+b+c)^2+(a+d+e)^2+(b+d+f)^2+(c+e+f)^2 := by
  sorry

theorem axial_trace_free_pairing_exact (A P : ℝ) :
    traceFreePairing (axialWeights A P)=12*(A^2+A*P+P^2) := by
  sorry

theorem isotropic_pairing_exact (A : ℝ) :
    traceFreePairing (axialWeights A A)=36*A^2 := by
  sorry

theorem directional_two_point_trace_exact (A P : ℝ) :
    directionalTwoPointTrace A P=6*(A+P) := by
  sorry

theorem trace_projection_loses_directional_difference (A P : ℝ) :
    traceFreePairing (axialWeights A P)-traceFreePairing (axialWeights ((A+P)/2) ((A+P)/2))=
      3*(A-P)^2 := by
  sorry

theorem cancellation_in_two_point_trace_leaves_positive_pairing (A : ℝ) (hA : A≠0) :
    directionalTwoPointTrace A (-A)=0 ∧
      traceFreePairing (axialWeights A (-A))=12*A^2 ∧
      0<traceFreePairing (axialWeights A (-A)) := by
  sorry

theorem directional_functional_keeps_mean_and_difference (L : ℝ) (A P : ℝ→ℝ)
    (hMean : IntegrableOn (fun r => r*((A r+P r)/2)^2) (Ioi 0))
    (hDiff : IntegrableOn (fun r => r*(A r-P r)^2) (Ioi 0)) :
    directionalRadialFunctional L A P=
      radialFunctional L (fun r => (A r+P r)/2)+(1/12)*radialFunctional L (fun r => A r-P r) := by
  sorry

theorem directional_functional_bounds_trace_replacement (L : ℝ) (A P : ℝ→ℝ)
    (hMean : IntegrableOn (fun r => r*((A r+P r)/2)^2) (Ioi 0))
    (hDiff : IntegrableOn (fun r => r*(A r-P r)^2) (Ioi 0)) :
    radialFunctional L (fun r => (A r+P r)/2)≤directionalRadialFunctional L A P := by
  sorry

theorem vanishing_two_point_trace_leaves_one_third_functional (L : ℝ) (A : ℝ→ℝ) :
    directionalRadialFunctional L A (fun r=>-A r)=radialFunctional L A/3 := by
  sorry

noncomputable def occurrenceWeight (m : ℝ) (live : Fin 2) : ℝ :=
  if live=1 then 1/m^2 else 1-1/m^2

noncomputable def relationWeight (c : ℝ) (same : Fin 2) : ℝ :=
  if same=1 then (1+c)/2 else (1-c)/2

noncomputable def pairOutcomeWeight (m c : ℝ) (live sign same : Fin 2) : ℝ :=
  occurrenceWeight m live * (1/2) * relationWeight c same

noncomputable def outcomeX (m : ℝ) (live sign : Fin 2) : ℝ :=
  if live=1 then if sign=1 then m else -m else 0

noncomputable def outcomeY (m : ℝ) (live sign same : Fin 2) : ℝ :=
  if same=1 then outcomeX m live sign else -outcomeX m live sign

noncomputable def jointMoment (m c : ℝ) (f : ℝ→ℝ→ℝ) : ℝ :=
  ∑ live : Fin 2, ∑ sign : Fin 2, ∑ same : Fin 2,
    pairOutcomeWeight m c live sign same*f (outcomeX m live sign) (outcomeY m live sign same)

noncomputable def squareCovariance (m c : ℝ) : ℝ :=
  jointMoment m c (fun x y => x^2*y^2)-
    jointMoment m c (fun x _ => x^2)*jointMoment m c (fun _ y => y^2)

noncomputable def fourthPairingResidual (m c : ℝ) : ℝ :=
  squareCovariance m c-2*(jointMoment m c (fun x y => x*y))^2

theorem finite_pair_weights_are_a_probability_law (m c : ℝ)
    (hm : 1≤m) (hc0 : -1≤c) (hc1 : c≤1) :
    (∀ i j k, 0≤pairOutcomeWeight m c i j k) ∧ jointMoment m c (fun _ _=>1)=1 := by
  sorry

theorem second_moments_do_not_depend_on_rare_amplitude (m c : ℝ) (hm : 0<m) :
    jointMoment m c (fun x _=>x)=0 ∧
    jointMoment m c (fun _ y=>y)=0 ∧
    jointMoment m c (fun x _=>x^2)=1 ∧
    jointMoment m c (fun _ y=>y^2)=1 ∧
    jointMoment m c (fun x y=>x*y)=c := by
  sorry

theorem exact_mixed_fourth_moment (m c : ℝ) (hm : 0<m) :
    jointMoment m c (fun x y=>x^2*y^2)=m^2 := by
  sorry

theorem exact_square_covariance (m c : ℝ) (hm : 0<m) :
    squareCovariance m c=m^2-1 := by
  sorry

theorem exact_fourth_pairing_residual (m c : ℝ) (hm : 0<m) :
    fourthPairingResidual m c=m^2-1-2*c^2 := by
  sorry

theorem any_nonnegative_square_covariance_with_fixed_two_point_data (c v : ℝ)
    (hc0 : -1≤c) (hc1 : c≤1) (hv : 0≤v) :
    ∃ m : ℝ, 1≤m ∧
      (∀ i j k, 0≤pairOutcomeWeight m c i j k) ∧ jointMoment m c (fun _ _=>1)=1 ∧
      jointMoment m c (fun x _=>x)=0 ∧ jointMoment m c (fun _ y=>y)=0 ∧
      jointMoment m c (fun x _=>x^2)=1 ∧ jointMoment m c (fun _ y=>y^2)=1 ∧
      jointMoment m c (fun x y=>x*y)=c ∧ squareCovariance m c=v := by
  sorry

theorem nonzero_correlation_allows_failure_of_fourth_pairing (c : ℝ)
    (hc0 : -1≤c) (hc1 : c≤1) (hc : c≠0) :
    (∀ i j k, 0≤pairOutcomeWeight 1 c i j k) ∧
    jointMoment 1 c (fun _ _=>1)=1 ∧
    jointMoment 1 c (fun x _=>x)=0 ∧ jointMoment 1 c (fun _ y=>y)=0 ∧
    jointMoment 1 c (fun x y=>x*y)=c ∧ fourthPairingResidual 1 c<0 := by
  sorry

noncomputable def singlePlaneField (x : ℝ) (i j : Fin 4) : ℝ :=
  if i=0 ∧ j=1 then x else if i=1 ∧ j=0 then -x else 0

noncomputable def fieldStress (F : Fin 4→Fin 4→ℝ) (i k : Fin 4) : ℝ :=
  ∑ l : Fin 4, F i l*F k l

noncomputable def projectedFieldStress (F : Fin 4→Fin 4→ℝ) (i k : Fin 4) : ℝ :=
  fieldStress F i k-indexDelta i k*(∑ j : Fin 4, fieldStress F j j)/4

noncomputable def actualSinglePlaneProjectedCovariance (m c : ℝ) : ℝ :=
  ∑ i : Fin 4, ∑ k : Fin 4,
    (jointMoment m c (fun x y =>
      projectedFieldStress (singlePlaneField x) i k*projectedFieldStress (singlePlaneField y) i k)
      -jointMoment m c (fun x _ => projectedFieldStress (singlePlaneField x) i k)*
        jointMoment m c (fun _ y => projectedFieldStress (singlePlaneField y) i k))

set_option maxHeartbeats 2000000 in
theorem actual_single_plane_projected_covariance (m c : ℝ) (hm : 0<m) :
    actualSinglePlaneProjectedCovariance m c=m^2-1 := by
  sorry

theorem actual_single_plane_projection_varies_at_fixed_pairing_data (m c : ℝ) (hm : 0<m) :
    actualSinglePlaneProjectedCovariance m c-traceFreePairing (planeWeights c 0 0 0 0 0)=
      m^2-1-2*c^2 := by
  sorry

end ImaginedCosmos.Census.QcdWickTensor
