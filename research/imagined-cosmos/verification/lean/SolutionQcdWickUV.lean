import SolutionQcdWickTensor
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  have hId : HasDerivAt (fun t : ℝ => t) 1 s := hasDerivAt_id s
  have hConst : HasDerivAt (fun _ : ℝ => C) 0 s := hasDerivAt_const s C
  have hPow : HasDerivAt (fun t : ℝ => t^2) (2*s) s := by
    convert hId.pow 2 using 1 <;> (try simp only [Pi.pow_apply]) <;> push_cast <;> ring
  unfold treeScalar
  convert hConst.div hPow (pow_ne_zero 2 hs.ne') using 1 <;> field_simp [hs.ne'] <;> ring

theorem tree_directional_correlations_exact (C r : ℝ) (hr : 0<r) :
    treeParallel C r=C/r^4 ∧ treePerpendicular C r= -C/r^4 := by
  have hD := (straight_line_tree_scalar_derivative C (r^2) (sq_pos_of_pos hr)).deriv
  unfold treeParallel treePerpendicular
  rw [hD]
  unfold treeScalar
  constructor <;> field_simp [hr.ne'] <;> ring

theorem exact_tree_trace_cancellation_keeps_projected_pairing (C r : ℝ)
    (hr : 0<r) (hC : C≠0) :
    directionalTwoPointTrace (treeParallel C r) (treePerpendicular C r)=0 ∧
      traceFreePairing (axialWeights (treeParallel C r) (treePerpendicular C r))=
        12*C^2/r^8 ∧
      0<traceFreePairing (axialWeights (treeParallel C r) (treePerpendicular C r)) := by
  obtain ⟨hA,hP⟩ := tree_directional_correlations_exact C r hr
  rw [hA,hP,directional_two_point_trace_exact,axial_trace_free_pairing_exact]
  constructor
  · ring
  · have hExact : 12*((C/r^4)^2+C/r^4*(-C/r^4)+(-C/r^4)^2)=12*C^2/r^8 := by
      field_simp [hr.ne'] <;> ring
    refine ⟨hExact,?_⟩
    rw [hExact]
    exact div_pos (mul_pos (by norm_num) (sq_pos_of_ne_zero hC)) (pow_pos hr _)

theorem inverse_seventh_power_cutoff_exact (lower upper : ℝ)
    (hLower : 0<lower) (hOrder : lower≤upper) :
    (∫ r in lower..upper, r^(-7:ℤ))=(lower^(-6:ℤ)-upper^(-6:ℤ))/6 := by
  have hZero : (0:ℝ)∉uIcc lower upper := by
    rw [uIcc_of_le hOrder]
    intro h
    exact (not_le_of_gt hLower) h.1
  have h := integral_zpow (a:=lower) (b:=upper) (n:=(-7:ℤ)) (Or.inr ⟨by norm_num,hZero⟩)
  norm_num at h ⊢
  linarith only [h]

theorem directional_fourth_power_cutoff_exact (L lower upper a p : ℝ)
    (hL : 0<L) (hLower : 0<lower) (hOrder : lower≤upper) :
    cutoffDirectional L lower upper (fun r=>a/r^4) (fun r=>p/r^4)=
      ((a^2+a*p+p^2)/(36*L^2))*(lower^(-6:ℤ)-upper^(-6:ℤ)) := by
  have hPoint :
      EqOn (fun r => r*traceFreePairing (axialWeights (a/r^4) (p/r^4))/36)
        (fun r => ((a^2+a*p+p^2)/3)*r^(-7:ℤ)) (uIcc lower upper) := by
    intro r hr
    have hR : 0<r := by
      rw [uIcc_of_le hOrder] at hr
      exact hLower.trans_le hr.1
    dsimp only
    rw [axial_trace_free_pairing_exact]
    norm_num [zpow_neg, zpow_natCast]
    field_simp [hR.ne'] <;> ring
  unfold cutoffDirectional
  rw [intervalIntegral.integral_congr hPoint,intervalIntegral.integral_const_mul,
      inverse_seventh_power_cutoff_exact lower upper hLower hOrder]
  field_simp [hL.ne'] <;> ring

theorem tree_fourth_power_cutoff_exact (C L lower upper : ℝ)
    (hL : 0<L) (hLower : 0<lower) (hOrder : lower≤upper) :
    cutoffDirectional L lower upper (treeParallel C) (treePerpendicular C)=
      (C^2/(36*L^2))*(lower^(-6:ℤ)-upper^(-6:ℤ)) := by
  have hCong :
      EqOn (fun r => r*traceFreePairing (axialWeights (treeParallel C r) (treePerpendicular C r))/36)
        (fun r => r*traceFreePairing (axialWeights (C/r^4) (-C/r^4))/36) (uIcc lower upper) := by
    intro r hr
    have hR : 0<r := by
      rw [uIcc_of_le hOrder] at hr
      exact hLower.trans_le hr.1
    obtain ⟨hA,hP⟩ := tree_directional_correlations_exact C r hR
    dsimp only
    rw [hA,hP]
  calc
    _ = cutoffDirectional L lower upper (fun r=>C/r^4) (fun r=>(-C)/r^4) := by
      unfold cutoffDirectional
      rw [intervalIntegral.integral_congr hCong]
    _ = _ := by
      rw [directional_fourth_power_cutoff_exact L lower upper C (-C) hL hLower hOrder]
      ring

theorem nonzero_leading_channel_has_unbounded_cutoff (L upper a p bound : ℝ)
    (hL : 0<L) (hU : 0<upper) (hB : 0≤bound) (hNonzero : a≠0 ∨ p≠0) :
    ∃ lower, 0<lower ∧ lower<upper ∧
      bound<cutoffDirectional L lower upper (fun r=>a/r^4) (fun r=>p/r^4) := by
  have hC : 0<a^2+a*p+p^2 := by
    by_cases hp : p=0
    · have ha : a≠0 := hNonzero.resolve_right (not_ne_iff.mpr hp)
      simpa [hp] using sq_pos_of_ne_zero ha
    · nlinarith only [sq_nonneg (a+p/2),sq_pos_of_ne_zero hp]
  let K := (a^2+a*p+p^2)/(36*L^2)
  have hK : 0<K := div_pos hC (by positivity)
  let t := 2+upper^6*bound/K
  have hGain : 0≤upper^6*bound/K :=
    div_nonneg (mul_nonneg (pow_nonneg hU.le _) hB) hK.le
  have hT : 1<t := by unfold t; linarith only [hGain]
  have hTP : 0<t := zero_lt_one.trans hT
  let lower := upper/t
  have hLower : 0<lower := div_pos hU hTP
  have hOrder : lower<upper := by
    apply (div_lt_iff₀ hTP).2
    exact lt_mul_of_one_lt_right hU hT
  refine ⟨lower,hLower,hOrder,?_⟩
  have hIdentity : lower^(-6:ℤ)-upper^(-6:ℤ)=(t^6-1)/upper^6 := by
    unfold lower
    norm_num [zpow_neg,zpow_natCast]
    field_simp [hU.ne',hTP.ne'] <;> ring
  rw [directional_fourth_power_cutoff_exact L lower upper a p hL hLower hOrder.le,hIdentity]
  change bound<K*((t^6-1)/upper^6)
  have hPow5 : 1≤t^5 := by
    simpa using pow_le_pow_left₀ (show (0:ℝ)≤1 by norm_num) hT.le 5
  have hPow6 : t≤t^6 := by
    have h := mul_le_mul_of_nonneg_left hPow5 hTP.le
    simpa [pow_succ',mul_one] using h
  have hPositive := pow_pos hU 6
  have hTExact : K*(t-1)=K+upper^6*bound := by
    unfold t
    field_simp [hK.ne'] <;> ring
  have hBase : bound<K*((t-1)/upper^6) := by
    rw [←mul_div_assoc,hTExact]
    apply (lt_div_iff₀ hPositive).2
    linarith only [hK]
  exact hBase.trans_le (mul_le_mul_of_nonneg_left
    (div_le_div_of_nonneg_right (sub_le_sub_right hPow6 1) hPositive.le) hK.le)

theorem arbitrarily_small_opposite_leakage_is_unbounded (L upper tolerance bound : ℝ)
    (hL : 0<L) (hU : 0<upper) (hTol : 0<tolerance) (hB : 0≤bound) :
    ∃ a lower : ℝ, 0<a ∧ a<tolerance ∧ 0<lower ∧ lower<upper ∧
      bound<cutoffDirectional L lower upper (fun r=>a/r^4) (fun r=>(-a)/r^4) := by
  let a := tolerance/2
  have ha : 0<a := by unfold a; positivity
  obtain ⟨lower,hLower,hOrder,hBound⟩ :=
    nonzero_leading_channel_has_unbounded_cutoff L upper a (-a) bound hL hU hB (Or.inl ha.ne')
  exact ⟨a,lower,ha,by unfold a; linarith only [hTol],hLower,hOrder,hBound⟩

theorem locally_controlled_residual_cutoff_bound (L ε B : ℝ) (k : ℕ) (A P : ℝ→ℝ)
    (hL : 0<L) (hε : 0≤ε) (hB : 0≤B)
    (hAc : ContinuousOn A (Icc (0:ℝ) ε)) (hPc : ContinuousOn P (Icc (0:ℝ) ε))
    (hBound : ∀ r∈Icc (0:ℝ) ε, |A r|≤B*r^k ∧ |P r|≤B*r^k) :
    0≤cutoffDirectional L 0 ε A P ∧
      cutoffDirectional L 0 ε A P≤ B^2*ε^(2*k+2)/(4*L^2*((k:ℝ)+1)) := by
  let f : ℝ→ℝ := fun r => r*(A r^2+A r*P r+P r^2)/3
  let envelope : ℝ→ℝ := fun r => B^2*r^(2*k+1)
  have hPoint (r : ℝ) : r*traceFreePairing (axialWeights (A r) (P r))/36=f r := by
    rw [axial_trace_free_pairing_exact]
    unfold f
    ring
  have hAc2 := hAc.pow 2
  have hPc2 := hPc.pow 2
  have hF : IntervalIntegrable f volume 0 ε := by
    apply ContinuousOn.intervalIntegrable
    rw [uIcc_of_le hε]
    unfold f
    exact ((continuous_id.continuousOn.mul ((hAc2.add (hAc.mul hPc)).add hPc2))).div_const 3
  have hEnv : IntervalIntegrable envelope volume 0 ε := by
    apply Continuous.intervalIntegrable
    unfold envelope
    fun_prop
  have hPos (r : ℝ) (hr : r∈Icc (0:ℝ) ε) : 0≤f r := by
    have hQuadratic : 0≤A r^2+A r*P r+P r^2 := by
      nlinarith only [sq_nonneg (A r+P r/2),sq_nonneg (P r)]
    exact div_nonneg (mul_nonneg hr.1 hQuadratic) (by norm_num)
  have hUpper (r : ℝ) (hr : r∈Icc (0:ℝ) ε) : f r≤envelope r := by
    obtain ⟨hA,hP⟩ := hBound r hr
    have hBoundPos : 0≤B*r^k := mul_nonneg hB (pow_nonneg hr.1 _)
    have hASq : A r^2≤(B*r^k)^2 := by
      simpa using (sq_le_sq₀ (abs_nonneg (A r)) hBoundPos).2 hA
    have hPSq : P r^2≤(B*r^k)^2 := by
      simpa using (sq_le_sq₀ (abs_nonneg (P r)) hBoundPos).2 hP
    have hQ : A r^2+A r*P r+P r^2≤3*(B*r^k)^2 := by
      nlinarith only [hASq,hPSq,sq_nonneg (A r-P r)]
    have hFactor : r*(B*r^k)^2=envelope r := by
      unfold envelope
      rw [pow_succ r (2*k),mul_pow,←pow_mul,mul_comm k 2]
      ring
    calc
      _ ≤ r*(3*(B*r^k)^2)/3 :=
        div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left hQ hr.1) (by norm_num)
      _ = r*(B*r^k)^2 := by ring
      _ = _ := hFactor
  have hC : 0≤(1:ℝ)/(2*L^2) := by positivity
  unfold cutoffDirectional
  simp_rw [hPoint]
  constructor
  · exact mul_nonneg hC (intervalIntegral.integral_nonneg hε hPos)
  · have hInt := intervalIntegral.integral_mono_on hε hF hEnv hUpper
    have hActual :
        (1/(2*L^2))*(∫ r in (0:ℝ)..ε, envelope r)=
          B^2*ε^(2*k+2)/(4*L^2*((k:ℝ)+1)) := by
      unfold envelope
      rw [intervalIntegral.integral_const_mul,integral_pow]
      have hExp : 2*k+1+1=2*k+2 := by omega
      rw [hExp,zero_pow (show 2*k+2≠0 by omega),sub_zero]
      push_cast
      field_simp [hL.ne',show (k:ℝ)+1≠0 by positivity] <;> ring
    rw [←hActual]
    exact mul_le_mul_of_nonneg_left hInt hC

end ImaginedCosmos.Census.QcdWickUV
