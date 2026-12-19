import SolutionQcdWickUV
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.QcdWickNLO

open Set MeasureTheory intervalIntegral Real
open ImaginedCosmos.Census.QcdWickTensor
  (traceFreePairing axialWeights axial_trace_free_pairing_exact
   directionalTwoPointTrace directional_two_point_trace_exact)
open ImaginedCosmos.Census.QcdWickUV (cutoffDirectional)

noncomputable def logAffineScalar (σ b₀ b₁ s : ℝ) : ℝ :=
  (b₀+b₁*log (σ*s))/s^2

noncomputable def loopAxialA (σ d₀ d₁ e₀ e₁ r : ℝ) : ℝ :=
  logAffineScalar σ d₀ d₁ (r^2)+logAffineScalar σ e₀ e₁ (r^2)

noncomputable def loopAxialP (σ d₀ d₁ e₀ e₁ r : ℝ) : ℝ :=
  loopAxialA σ d₀ d₁ e₀ e₁ r+r^2*deriv (logAffineScalar σ e₀ e₁) (r^2)

noncomputable def axialQuadraticConstant (d₀ e₀ e₁ : ℝ) : ℝ :=
  (d₀+e₀)^2+(d₀+e₀)*(d₀-e₀+e₁)+(d₀-e₀+e₁)^2

noncomputable def axialQuadraticLinear (d₀ d₁ e₀ e₁ : ℝ) : ℝ :=
  2*(d₀+e₀)*(d₁+e₁)+(d₀+e₀)*(d₁-e₁)+(d₁+e₁)*(d₀-e₀+e₁)+2*(d₀-e₀+e₁)*(d₁-e₁)

noncomputable def radialLogPrimitive (σ q₀ q₁ q₂ r : ℝ) : ℝ :=
  let ℓ := log (σ*r^2)
  (-(q₀+q₁*(ℓ+1/3)+q₂*(ℓ^2+2*ℓ/3+2/9)))/(6*r^6)

private theorem hasDerivAt_scaled_log (σ s : ℝ) (hσ : 0<σ) (hs : 0<s) :
    HasDerivAt (fun t : ℝ => log (σ*t)) (1/s) s := by
  have h : HasDerivAt (fun t : ℝ => σ*t) σ s := by
    simpa using (hasDerivAt_id s).const_mul σ
  convert h.log (mul_pos hσ hs).ne' using 1
  field_simp [hσ.ne',hs.ne']

theorem log_affine_scalar_derivative (σ b₀ b₁ s : ℝ) (hσ : 0<σ) (hs : 0<s) :
    HasDerivAt (logAffineScalar σ b₀ b₁)
      ((b₁-2*(b₀+b₁*log (σ*s)))/s^3) s := by
  have hPow : HasDerivAt (fun t : ℝ => t^2) (2*s) s := by
    convert (hasDerivAt_id s).pow 2 using 1 <;> (try rfl) <;> norm_num <;> ring
  have hAffine := ((hasDerivAt_scaled_log σ s hσ hs).const_mul b₁).const_add b₀
  unfold logAffineScalar
  convert hAffine.div hPow (pow_ne_zero 2 hs.ne') using 1 <;> (try rfl) <;> field_simp [hs.ne'] <;> ring

theorem loop_axial_projections (σ d₀ d₁ e₀ e₁ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    let ℓ := log (σ*r^2)
    loopAxialA σ d₀ d₁ e₀ e₁ r=(d₀+e₀+(d₁+e₁)*ℓ)/r^4 ∧
      loopAxialP σ d₀ d₁ e₀ e₁ r=(d₀-e₀+e₁+(d₁-e₁)*ℓ)/r^4 := by
  dsimp only
  have hD := (log_affine_scalar_derivative σ e₀ e₁ (r^2) hσ (sq_pos_of_pos hr)).deriv
  unfold loopAxialP loopAxialA
  rw [hD]
  unfold logAffineScalar
  constructor <;> field_simp [hr.ne'] <;> ring

theorem loop_two_point_trace (σ d₀ d₁ e₀ e₁ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    directionalTwoPointTrace (loopAxialA σ d₀ d₁ e₀ e₁ r) (loopAxialP σ d₀ d₁ e₀ e₁ r)=
      6*(2*d₀+e₁+2*d₁*log (σ*r^2))/r^4 := by
  obtain ⟨hA,hP⟩ := loop_axial_projections σ d₀ d₁ e₀ e₁ r hσ hr
  rw [directional_two_point_trace_exact,hA,hP]
  field_simp [hr.ne'] <;> ring

theorem loop_axial_paired_polynomial (σ d₀ d₁ e₀ e₁ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    let ℓ := log (σ*r^2)
    traceFreePairing (axialWeights (loopAxialA σ d₀ d₁ e₀ e₁ r) (loopAxialP σ d₀ d₁ e₀ e₁ r))=
      12*(axialQuadraticConstant d₀ e₀ e₁+axialQuadraticLinear d₀ d₁ e₀ e₁*ℓ+
        (3*d₁^2+e₁^2)*ℓ^2)/r^8 := by
  dsimp only
  obtain ⟨hA,hP⟩ := loop_axial_projections σ d₀ d₁ e₀ e₁ r hσ hr
  rw [axial_trace_free_pairing_exact,hA,hP]
  unfold axialQuadraticConstant axialQuadraticLinear
  field_simp [hr.ne'] <;> ring

theorem positive_paired_log_coefficient (weight e₁ : ℝ) (hWeight : weight≠0) :
    0<3*(-weight/4)^2+e₁^2 := by
  nlinarith only [sq_pos_of_ne_zero hWeight,sq_nonneg e₁]

private theorem hasDerivAt_radial_log (σ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    HasDerivAt (fun t : ℝ => log (σ*t^2)) (2/r) r := by
  have hPow : HasDerivAt (fun t : ℝ => t^2) (2*r) r := by
    convert (hasDerivAt_id r).pow 2 using 1 <;> (try rfl) <;> norm_num <;> ring
  have hScale := hPow.const_mul σ
  convert hScale.log (mul_pos hσ (sq_pos_of_pos hr)).ne' using 1
  field_simp [hσ.ne',hr.ne'] <;> ring

theorem radial_log_primitive_derivative (σ q₀ q₁ q₂ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    let ℓ := log (σ*r^2)
    HasDerivAt (radialLogPrimitive σ q₀ q₁ q₂) ((q₀+q₁*ℓ+q₂*ℓ^2)/r^7) r := by
  dsimp only
  have hLog := hasDerivAt_radial_log σ r hσ hr
  have h₁ := (hLog.add_const (1/3)).const_mul q₁
  have h₂ := (((hLog.pow 2).add ((hLog.const_mul 2).div_const 3)).add_const (2/9)).const_mul q₂
  have hNum := ((h₁.const_add q₀).add h₂).neg
  have hR6 : HasDerivAt (fun t : ℝ => t^6) (6*r^5) r := by
    convert (hasDerivAt_id r).pow 6 using 1 <;> (try rfl) <;> norm_num <;> ring
  have hDen := hR6.const_mul 6
  unfold radialLogPrimitive
  convert hNum.div hDen (mul_ne_zero (by norm_num) (pow_ne_zero 6 hr.ne')) using 1 <;>
    (try rfl) <;> (try simp only [Pi.neg_apply,Pi.add_apply,Pi.pow_apply,Pi.div_apply]) <;>
    field_simp [hr.ne'] <;> ring

theorem loop_axial_exact_cutoff (L σ lower upper d₀ d₁ e₀ e₁ : ℝ)
    (hL : 0<L) (hσ : 0<σ) (hLower : 0<lower) (hOrder : lower≤upper) :
    let n := radialLogPrimitive σ (axialQuadraticConstant d₀ e₀ e₁)
      (axialQuadraticLinear d₀ d₁ e₀ e₁) (3*d₁^2+e₁^2)
    cutoffDirectional L lower upper (loopAxialA σ d₀ d₁ e₀ e₁) (loopAxialP σ d₀ d₁ e₀ e₁)=
      (n upper-n lower)/(6*L^2) := by
  dsimp only
  let q₀ := axialQuadraticConstant d₀ e₀ e₁
  let q₁ := axialQuadraticLinear d₀ d₁ e₀ e₁
  let q₂ := 3*d₁^2+e₁^2
  let F := radialLogPrimitive σ q₀ q₁ q₂
  let f : ℝ→ℝ := fun r =>
    (q₀+q₁*log (σ*r^2)+q₂*(log (σ*r^2))^2)/r^7
  have hPos (r : ℝ) (hr : r∈uIcc lower upper) : 0<r := by
    rw [uIcc_of_le hOrder] at hr
    exact hLower.trans_le hr.1
  have hDer (r : ℝ) (hr : r∈uIcc lower upper) : HasDerivAt F (f r) r :=
    radial_log_primitive_derivative σ q₀ q₁ q₂ r hσ (hPos r hr)
  have hInt : IntervalIntegrable f volume lower upper := by
    apply ContinuousOn.intervalIntegrable
    intro r hr
    have hLog := (hasDerivAt_radial_log σ r hσ (hPos r hr)).continuousAt
    have hPow : ContinuousAt (fun t : ℝ => t^7) r := (continuous_id.pow 7).continuousAt
    have hDen : r^7≠0 := pow_ne_zero 7 (hPos r hr).ne'
    unfold f
    fun_prop
  have hIntegral := intervalIntegral.integral_eq_sub_of_hasDerivAt hDer hInt
  have hEq :
      EqOn (fun r =>
        r*traceFreePairing (axialWeights (loopAxialA σ d₀ d₁ e₀ e₁ r)
          (loopAxialP σ d₀ d₁ e₀ e₁ r))/36)
        (fun r => (1/3)*f r) (uIcc lower upper) := by
    intro r hr
    dsimp only
    rw [loop_axial_paired_polynomial σ d₀ d₁ e₀ e₁ r hσ (hPos r hr)]
    dsimp [f,q₀,q₁,q₂]
    field_simp [(hPos r hr).ne'] <;> ring
  unfold cutoffDirectional
  rw [intervalIntegral.integral_congr hEq,intervalIntegral.integral_const_mul,hIntegral]
  change (1/(2*L^2))*((1/3)*(F upper-F lower))=(F upper-F lower)/(6*L^2)
  field_simp [hL.ne'] <;> ring

end ImaginedCosmos.Census.QcdWickNLO
