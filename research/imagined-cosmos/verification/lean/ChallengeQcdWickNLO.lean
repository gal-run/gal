import SolutionQcdWickUV
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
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

theorem log_affine_scalar_derivative (σ b₀ b₁ s : ℝ) (hσ : 0<σ) (hs : 0<s) :
    HasDerivAt (logAffineScalar σ b₀ b₁)
      ((b₁-2*(b₀+b₁*log (σ*s)))/s^3) s := by
  sorry

theorem loop_axial_projections (σ d₀ d₁ e₀ e₁ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    let ℓ := log (σ*r^2)
    loopAxialA σ d₀ d₁ e₀ e₁ r=(d₀+e₀+(d₁+e₁)*ℓ)/r^4 ∧
      loopAxialP σ d₀ d₁ e₀ e₁ r=(d₀-e₀+e₁+(d₁-e₁)*ℓ)/r^4 := by
  sorry

theorem loop_two_point_trace (σ d₀ d₁ e₀ e₁ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    directionalTwoPointTrace (loopAxialA σ d₀ d₁ e₀ e₁ r) (loopAxialP σ d₀ d₁ e₀ e₁ r)=
      6*(2*d₀+e₁+2*d₁*log (σ*r^2))/r^4 := by
  sorry

theorem loop_axial_paired_polynomial (σ d₀ d₁ e₀ e₁ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    let ℓ := log (σ*r^2)
    traceFreePairing (axialWeights (loopAxialA σ d₀ d₁ e₀ e₁ r) (loopAxialP σ d₀ d₁ e₀ e₁ r))=
      12*(axialQuadraticConstant d₀ e₀ e₁+axialQuadraticLinear d₀ d₁ e₀ e₁*ℓ+
        (3*d₁^2+e₁^2)*ℓ^2)/r^8 := by
  sorry

theorem positive_paired_log_coefficient (weight e₁ : ℝ) (hWeight : weight≠0) :
    0<3*(-weight/4)^2+e₁^2 := by
  sorry

theorem radial_log_primitive_derivative (σ q₀ q₁ q₂ r : ℝ) (hσ : 0<σ) (hr : 0<r) :
    let ℓ := log (σ*r^2)
    HasDerivAt (radialLogPrimitive σ q₀ q₁ q₂) ((q₀+q₁*ℓ+q₂*ℓ^2)/r^7) r := by
  sorry

theorem loop_axial_exact_cutoff (L σ lower upper d₀ d₁ e₀ e₁ : ℝ)
    (hL : 0<L) (hσ : 0<σ) (hLower : 0<lower) (hOrder : lower≤upper) :
    let n := radialLogPrimitive σ (axialQuadraticConstant d₀ e₀ e₁)
      (axialQuadraticLinear d₀ d₁ e₀ e₁) (3*d₁^2+e₁^2)
    cutoffDirectional L lower upper (loopAxialA σ d₀ d₁ e₀ e₁) (loopAxialP σ d₀ d₁ e₀ e₁)=
      (n upper-n lower)/(6*L^2) := by
  sorry

end ImaginedCosmos.Census.QcdWickNLO
