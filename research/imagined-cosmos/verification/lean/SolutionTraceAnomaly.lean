import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Basic.Complex.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.TraceAnomaly

open Filter Set
open scoped Topology

noncomputable def anomalyDensity (c d H v a : ℝ) : ℝ :=
  6*c*H^4 + d*(6*H*a+18*H^2*v-3*v^2)

noncomputable def anomalyTrace (c d H v a j : ℝ) : ℝ :=
  -24*c*(H^4+H^2*v)-6*d*(j+7*H*a+4*v^2+12*H^2*v)

noncomputable def densityDerivative (c d H v a j : ℝ) : ℝ :=
  24*c*H^3*v + d*(6*H*j+36*H*v^2+18*H^2*a)

noncomputable def matterDensity (M V c d H v a : ℝ) : ℝ :=
  3*M^2*H^2-V-anomalyDensity c d H v a

noncomputable def traceResidual (M V c d w H v a j : ℝ) : ℝ :=
  M^2*(9*(1+w)*H^2+6*v)-3*(1+w)*V+anomalyTrace c d H v a j+(1-3*w)*anomalyDensity c d H v a

noncomputable def stationaryVacuum (M c x : ℝ) : ℝ := 3*M^2*x-6*c*x^2

noncomputable def discriminant (M c V : ℝ) : ℝ := M^4-(8/3)*c*V

noncomputable def lowSquaredRate (M c V : ℝ) : ℝ :=
  (M^2-Real.sqrt (discriminant M c V))/(4*c)

noncomputable def highSquaredRate (M c V : ℝ) : ℝ :=
  (M^2+Real.sqrt (discriminant M c V))/(4*c)

theorem anomaly_conservation_identity (c d H v a j : ℝ) :
    densityDerivative c d H v a j + 4*H*anomalyDensity c d H v a + H*anomalyTrace c d H v a j=0 := by
  unfold densityDerivative anomalyDensity anomalyTrace
  ring

theorem anomaly_density_time_derivative (c d t H v a j : ℝ) (F G J : ℝ→ℝ)
    (hF₀ : F t=H) (hG₀ : G t=v) (hJ₀ : J t=a)
    (hF : HasDerivAt F v t) (hG : HasDerivAt G a t) (hJ : HasDerivAt J j t) :
    HasDerivAt (fun u => anomalyDensity c d (F u) (G u) (J u)) (densityDerivative c d H v a j) t := by
  have hFirst := (hF.pow 4).const_mul (6*c)
  have hSecond := (hF.mul hJ).const_mul 6
  have hThird := ((hF.pow 2).mul hG).const_mul 18
  have hFourth := (hG.pow 2).const_mul 3
  convert hFirst.add (((hSecond.add hThird).sub hFourth).const_mul d) using 1
  · funext u
    simp only [anomalyDensity,Pi.add_apply,Pi.sub_apply,Pi.mul_apply,Pi.pow_apply]
    ring
  · simp only [densityDerivative,Pi.pow_apply,hF₀,hG₀,hJ₀]
    norm_num
    ring

theorem trace_residual_is_matter_conservation (M V c d w H v a j : ℝ) :
    H*traceResidual M V c d w H v a j =
      (6*M^2*H*v-densityDerivative c d H v a j) + 3*(1+w)*H*matterDensity M V c d H v a := by
  unfold traceResidual densityDerivative anomalyTrace matterDensity anomalyDensity
  ring

theorem stationary_friedmann_equivalence (M V c d h : ℝ) :
    (matterDensity M V c d h 0 0=0) ↔ V=stationaryVacuum M c (h^2) := by
  unfold matterDensity anomalyDensity stationaryVacuum
  constructor <;> intro hEq <;> linarith only [hEq]

theorem stationary_vacuum_response (M c x y : ℝ) :
    stationaryVacuum M c y-stationaryVacuum M c x = 3*(M^2-2*c*(x+y))*(y-x) := by
  unfold stationaryVacuum
  ring

theorem stationary_vacuum_derivative (M c x : ℝ) :
    HasDerivAt (stationaryVacuum M c) (3*(M^2-4*c*x)) x := by
  have h := ((hasDerivAt_id x).const_mul (3*M^2)).sub (((hasDerivAt_id x).pow 2).const_mul (6*c))
  convert h using 1
  · rfl
  · simp only [id_eq]
    norm_num
    ring

theorem stationary_discriminant_square (M c x : ℝ) :
    discriminant M c (stationaryVacuum M c x) = (4*c*x-M^2)^2 := by
  unfold discriminant stationaryVacuum
  ring

theorem stationary_branches_exhaustive (M c V x : ℝ) (hc : 0<c)
    (hV : V=stationaryVacuum M c x) :
    0≤discriminant M c V ∧ (x=lowSquaredRate M c V ∨ x=highSquaredRate M c V) := by
  have hD : discriminant M c V=(4*c*x-M^2)^2 := by rw [hV,stationary_discriminant_square]
  refine ⟨hD ▸ sq_nonneg _,?_⟩
  rcases le_total (4*c*x) (M^2) with hLow | hHigh
  · left
    unfold lowSquaredRate
    rw [hD,Real.sqrt_sq_eq_abs,abs_of_nonpos (sub_nonpos.mpr hLow)]
    field_simp [hc.ne']
    ring
  · right
    unfold highSquaredRate
    rw [hD,Real.sqrt_sq_eq_abs,abs_of_nonneg (sub_nonneg.mpr hHigh)]
    field_simp [hc.ne']
    ring

theorem stationary_branches_attained (M c V : ℝ) (hc : 0<c) (hD : 0≤discriminant M c V) :
    stationaryVacuum M c (lowSquaredRate M c V)=V ∧ stationaryVacuum M c (highSquaredRate M c V)=V := by
  have hLow : 4*c*lowSquaredRate M c V-M^2=-(Real.sqrt (discriminant M c V)) := by
    unfold lowSquaredRate
    field_simp [hc.ne']
    ring
  have hHigh : 4*c*highSquaredRate M c V-M^2=Real.sqrt (discriminant M c V) := by
    unfold highSquaredRate
    field_simp [hc.ne']
    ring
  have hInject : Function.Injective (discriminant M c) := by
    intro x y h
    have hDiff : (8/3)*c*(x-y)=0 := by unfold discriminant at h; linarith only [h]
    exact sub_eq_zero.mp ((mul_eq_zero.mp hDiff).resolve_left (by positivity : 0<(8/3)*c).ne')
  constructor <;> apply hInject
  · rw [stationary_discriminant_square,hLow,neg_sq,Real.sq_sqrt hD]
  · rw [stationary_discriminant_square,hHigh,Real.sq_sqrt hD]

theorem positive_branches_and_opposite_slopes (M c V : ℝ)
    (_hM : 0<M) (hc : 0<c) (hV : 0<V) (hD : 0<discriminant M c V) :
    0<lowSquaredRate M c V ∧ lowSquaredRate M c V<highSquaredRate M c V ∧
    0<M^2-4*c*lowSquaredRate M c V ∧ M^2-4*c*highSquaredRate M c V<0 := by
  have hs := Real.sqrt_pos.2 hD
  have hBelow : discriminant M c V < (M^2)^2 := by
    unfold discriminant
    have hh : 0<(8/3)*c*V := by positivity
    nlinarith only [hh]
  have hsM : Real.sqrt (discriminant M c V)<M^2 := by
    have h := Real.sqrt_lt_sqrt hD.le hBelow
    simpa only [Real.sqrt_sq_eq_abs,abs_of_nonneg (sq_nonneg M)] using h
  have hDen : 0<4*c := by positivity
  refine ⟨div_pos (sub_pos.mpr hsM) hDen,?_,?_,?_⟩
  · unfold lowSquaredRate highSquaredRate
    exact div_lt_div_of_pos_right (by linarith only [hs]) hDen
  · unfold lowSquaredRate
    rw [mul_div_cancel₀ _ hDen.ne']
    linarith only [hs]
  · unfold highSquaredRate
    rw [mul_div_cancel₀ _ hDen.ne']
    linarith only [hs]

theorem zero_bare_anomaly_branch (M c h : ℝ) (hc : 0<c) (hh : 0<h) :
    stationaryVacuum M c (h^2)=0 ↔ h^2=M^2/(2*c) := by
  have hDen : 2*c≠0 := (by positivity : 0<2*c).ne'
  have hFact : stationaryVacuum M c (h^2)=3*h^2*(M^2-2*c*h^2) := by unfold stationaryVacuum; ring
  rw [hFact]
  constructor
  · intro hz
    have hZero := (mul_eq_zero.mp hz).resolve_left (by positivity : 0<3*h^2).ne'
    apply (eq_div_iff hDen).2
    linarith only [hZero,mul_comm (h^2) (2*c)]
  · intro hx
    have hMul := (eq_div_iff hDen).1 hx
    rw [mul_comm (h^2) (2*c)] at hMul
    rw [hMul,sub_self,mul_zero]

noncomputable def slopeGap (M c h : ℝ) : ℝ := M^2-4*c*h^2

noncomputable def characteristic (M c d w h : ℝ) (z : ℂ) : ℂ :=
  (d:ℂ)*z^3 + ((d*(6+3*w)*h:ℝ):ℂ)*z^2 +
    ((9*d*(1+w)*h^2-slopeGap M c h:ℝ):ℂ)*z -
    ((3*(1+w)*h*slopeGap M c h:ℝ):ℂ)

def stableHomogeneousSpectrum (M c d w h : ℝ) : Prop :=
  ∀ z : ℂ, characteristic M c d w h z=0 → z.re<0

theorem factor_characteristic (M c d w h : ℝ) (z : ℂ) :
    characteristic M c d w h z =
      (z+((3*(1+w)*h:ℝ):ℂ))*((d:ℂ)*(z^2+3*(h:ℂ)*z)-(slopeGap M c h:ℂ)) := by
  unfold characteristic
  push_cast
  ring

theorem normalized_characteristic (M c d w h : ℝ) (z : ℂ) (hd : d≠0) :
    characteristic M c d w h z = (d:ℂ)*(z+((3*(1+w)*h:ℝ):ℂ))*
      (z^2+3*(h:ℂ)*z+((-slopeGap M c h/d:ℝ):ℂ)) := by
  have hdc : (d:ℂ)≠0 := by exact_mod_cast hd
  rw [factor_characteristic]
  push_cast
  field_simp [hdc]
  ring

theorem quadratic_modes_stable_iff (h q : ℝ) (hh : 0<h) :
    (∀ z : ℂ, z^2+3*(h:ℂ)*z+(q:ℂ)=0 → z.re<0) ↔ 0<q := by
  constructor
  · intro hStable
    by_contra! hq
    let D := 9*h^2-4*q
    have hD : 0≤D := by unfold D; nlinarith only [sq_nonneg h,hq]
    have hAbove : (3*h)^2≤D := by unfold D; nlinarith only [hq]
    have hRootAbove : 3*h≤Real.sqrt D := by
      simpa only [Real.sqrt_sq_eq_abs,abs_of_nonneg (by positivity : 0≤3*h)] using Real.sqrt_le_sqrt hAbove
    let r := (Real.sqrt D-3*h)/2
    have hr : 0≤r := div_nonneg (sub_nonneg.mpr hRootAbove) (by norm_num)
    have hrPoly : r^2+3*h*r+q=0 := by
      have hSquare := Real.sq_sqrt hD
      unfold r
      dsimp [D] at hSquare
      nlinarith only [hSquare]
    have hComplex : ((r:ℂ))^2+3*(h:ℂ)*(r:ℂ)+(q:ℂ)=0 := by exact_mod_cast hrPoly
    have hNegative := hStable (r:ℂ) hComplex
    exact (not_lt.mpr hr) (by simpa only [Complex.ofReal_re] using hNegative)
  · intro hq z hz
    have hImag := congrArg Complex.im hz
    have hReal := congrArg Complex.re hz
    norm_num [pow_two,Complex.add_im,Complex.mul_im,Complex.mul_re] at hImag
    norm_num [pow_two,Complex.add_re,Complex.mul_re,Complex.mul_im] at hReal
    by_cases hi : z.im=0
    · by_contra! hr
      have hDamping : 0≤3*h*z.re := by positivity
      rw [hi,mul_zero,sub_zero] at hReal
      nlinarith only [hReal,mul_nonneg hr hr,hDamping,hq]
    · have hProduct : z.im*(2*z.re+3*h)=0 := by nlinarith only [hImag]
      have hDecay := (mul_eq_zero.mp hProduct).resolve_left hi
      linarith only [hDecay,hh]

theorem homogeneous_spectral_criterion (M c d w h : ℝ) (hd : d≠0) (hw : -1<w) (hh : 0<h) :
    stableHomogeneousSpectrum M c d w h ↔ 0< -slopeGap M c h/d := by
  let q := -slopeGap M c h/d
  let a := 3*(1+w)*h
  have ha : 0<a := by unfold a; exact mul_pos (mul_pos (by norm_num) (by linarith only [hw])) hh
  have hdc : (d:ℂ)≠0 := by exact_mod_cast hd
  change stableHomogeneousSpectrum M c d w h ↔ 0<q
  rw [←quadratic_modes_stable_iff h q hh]
  constructor
  · intro hStable z hz
    apply hStable z
    rw [normalized_characteristic M c d w h z hd]
    change (d:ℂ)*(z+(a:ℂ))*(z^2+3*(h:ℂ)*z+(q:ℂ))=0
    rw [hz,mul_zero]
  · intro hQuad z hz
    rw [normalized_characteristic M c d w h z hd] at hz
    change (d:ℂ)*(z+(a:ℂ))*(z^2+3*(h:ℂ)*z+(q:ℂ))=0 at hz
    rcases mul_eq_zero.mp hz with hFirst | hQuadratic
    · have hFluid := (mul_eq_zero.mp hFirst).resolve_left hdc
      have hReal := congrArg Complex.re hFluid
      simp only [Complex.add_re,Complex.ofReal_re,Complex.zero_re] at hReal
      linarith only [hReal,ha]
    · exact hQuad z hQuadratic

theorem stationary_branches_have_opposite_spectral_conditions (M c d V w : ℝ)
    (hM : 0<M) (hc : 0<c) (hV : 0<V) (hD : 0<discriminant M c V) (hd : d≠0) (hw : -1<w) :
    (stableHomogeneousSpectrum M c d w (Real.sqrt (lowSquaredRate M c V)) ↔ d<0) ∧
    (stableHomogeneousSpectrum M c d w (Real.sqrt (highSquaredRate M c V)) ↔ 0<d) := by
  obtain ⟨hLow,hOrder,hGapLow,hGapHigh⟩ := positive_branches_and_opposite_slopes M c V hM hc hV hD
  have hHigh := hLow.trans hOrder
  constructor
  · rw [homogeneous_spectral_criterion _ _ _ _ _ hd hw (Real.sqrt_pos.2 hLow),slopeGap,
      Real.sq_sqrt hLow.le,div_pos_iff]
    have hNeg : -(M^2-4*c*lowSquaredRate M c V)<0 := neg_neg_of_pos hGapLow
    simp only [not_lt.mpr hNeg.le, false_and, hNeg, true_and, false_or]
  · rw [homogeneous_spectral_criterion _ _ _ _ _ hd hw (Real.sqrt_pos.2 hHigh),slopeGap,
      Real.sq_sqrt hHigh.le,div_pos_iff]
    have hPos : 0< -(M^2-4*c*highSquaredRate M c V) := neg_pos.mpr hGapHigh
    simp only [hPos, true_and, not_lt.mpr hPos.le, false_and, or_false]

theorem zero_curvature_counterterm_reduces_to_fluid_mode (M c w h : ℝ) (z : ℂ)
    (hGap : slopeGap M c h≠0) :
    characteristic M c 0 w h z=0 ↔ z=-((3*(1+w)*h:ℝ):ℂ) := by
  have hGapC : (slopeGap M c h:ℂ)≠0 := by exact_mod_cast hGap
  rw [factor_characteristic]
  simp only [Complex.ofReal_zero,zero_mul,zero_sub,mul_eq_zero,neg_eq_zero, hGapC, or_false]
  exact eq_neg_iff_add_eq_zero.symm

theorem merged_branches_have_zero_mode (M c d w h : ℝ) (hGap : slopeGap M c h=0) :
    characteristic M c d w h 0=0 := by
  rw [factor_characteristic,hGap]
  simp

theorem exact_trace_linearization (M V c d w h u v a j : ℝ) :
    HasDerivAt (fun e : ℝ => traceResidual M V c d w (h+u*e) (v*e) (a*e) (j*e))
      (-6*(d*(j+(6+3*w)*h*a+9*(1+w)*h^2*v)-slopeGap M c h*(v+3*(1+w)*h*u))) 0 := by
  have h0 : HasDerivAt (fun e : ℝ => h+u*e) u 0 := by
    have hLine : HasDerivAt (fun e : ℝ => u*e) u 0 := by
      simpa using (hasDerivAt_id (0:ℝ)).const_mul u
    have hSum := (hasDerivAt_const (0:ℝ) h).add hLine
    rw [zero_add] at hSum
    exact hSum
  have h1 : HasDerivAt (fun e : ℝ => v*e) v 0 := by
    simpa using (hasDerivAt_id (0:ℝ)).const_mul v
  have h2 : HasDerivAt (fun e : ℝ => a*e) a 0 := by
    simpa using (hasDerivAt_id (0:ℝ)).const_mul a
  have h3 : HasDerivAt (fun e : ℝ => j*e) j 0 := by
    simpa using (hasDerivAt_id (0:ℝ)).const_mul j
  have hHa := h0.mul h2
  have hHv := (h0.pow 2).mul h1
  have hVv := h1.pow 2
  have hQ := ((h0.pow 4).const_mul (6*c)).add
    ((((hHa.const_mul 6).add (hHv.const_mul 18)).sub (hVv.const_mul 3)).const_mul d)
  have hTr := (((h0.pow 4).add hHv).const_mul (-24*c)).sub
    ((((h3.add (hHa.const_mul 7)).add (hVv.const_mul 4)).add (hHv.const_mul 12)).const_mul (6*d))
  have hGeom := ((((h0.pow 2).const_mul (9*(1+w))).add (h1.const_mul 6)).const_mul (M^2)).sub
    (hasDerivAt_const (0:ℝ) (3*(1+w)*V))
  convert (hGeom.add hTr).add (hQ.const_mul (1-3*w)) using 1
  · funext e
    simp only [traceResidual,anomalyTrace,anomalyDensity,Pi.add_apply,Pi.sub_apply,Pi.mul_apply,Pi.pow_apply]
    ring
  · simp only [slopeGap,Pi.pow_apply,mul_zero,add_zero,zero_add,sub_zero]
    norm_num
    ring

theorem linearization_has_characteristic (M c d w h z : ℝ) :
    ((d*(z^3+(6+3*w)*h*z^2+9*(1+w)*h^2*z)-slopeGap M c h*(z+3*(1+w)*h):ℝ):ℂ)
      = characteristic M c d w h (z:ℂ) := by
  unfold characteristic
  push_cast
  ring

noncomputable def fieldAnomalyCoefficient (s f v : ℝ) : ℝ :=
  (s+(11/2)*f+62*v)/(360*(4*Real.pi)^2)

theorem free_field_coefficient_bound (s f v N : ℝ)
    (hs : 0≤s) (hf : 0≤f) (_hv : 0≤v) (hN : s+f+v≤N) :
    fieldAnomalyCoefficient s f v ≤ 62*N/(360*(4*Real.pi)^2) := by
  have hDen : 0<360*(4*Real.pi)^2 := by positivity
  unfold fieldAnomalyCoefficient
  apply div_le_div_of_nonneg_right _ hDen.le
  linarith only [hs,hf,hN]

theorem anomaly_species_needed_for_target (M c h N : ℝ) (hc : 0<c) (hh : 0<h)
    (hCount : c≤62*N/(360*(4*Real.pi)^2)) (hBranch : h^2=M^2/(2*c)) :
    (360*(4*Real.pi)^2)*M^2/(124*h^2) ≤ N := by
  let Q := 360*(4*Real.pi)^2
  have hQ : 0<Q := by unfold Q; positivity
  have hFirst : c*Q≤62*N := (le_div_iff₀ hQ).1 hCount
  have hSecond : h^2*(2*c)=M^2 := (eq_div_iff (by positivity : 0<2*c).ne').1 hBranch
  change Q*M^2/(124*h^2)≤N
  apply (div_le_iff₀ (by positivity : 0<124*h^2)).2
  calc
    _ = (2*h^2)*(c*Q) := by rw [←hSecond]; ring
    _ ≤ (2*h^2)*(62*N) := mul_le_mul_of_nonneg_left hFirst (by positivity)
    _ = _ := by ring

theorem high_squared_rate_lower_bound (M c V : ℝ) (hc : 0<c) :
    M^2/(4*c) ≤ highSquaredRate M c V := by
  unfold highSquaredRate
  apply div_le_div_of_nonneg_right _ (by positivity)
  exact le_add_of_nonneg_right (Real.sqrt_nonneg _)

theorem conditional_species_cutoff_bound (M c h N C cut : ℝ) (hc : 0<c)
    (hCount : c≤62*N/(360*(4*Real.pi)^2)) (hHigh : M^2≤4*c*h^2)
    (hCut : cut^2*N≤C^2*M^2) : (360*(4*Real.pi)^2)*cut^2≤248*C^2*h^2 := by
  let Q := 360*(4*Real.pi)^2
  have hQ : 0<Q := by unfold Q; positivity
  have hFirst : c*Q≤62*N := (le_div_iff₀ hQ).1 hCount
  have hLe : c*(Q*cut^2)≤c*(248*C^2*h^2) := by
    calc
      _ = (c*Q)*cut^2 := by ring
      _ ≤ (62*N)*cut^2 := mul_le_mul_of_nonneg_right hFirst (sq_nonneg _)
      _ = 62*(cut^2*N) := by ring
      _ ≤ 62*(C^2*M^2) := mul_le_mul_of_nonneg_left hCut (by norm_num)
      _ = (62*C^2)*M^2 := by ring
      _ ≤ (62*C^2)*(4*c*h^2) := mul_le_mul_of_nonneg_left hHigh (by positivity)
      _ = _ := by ring
  exact le_of_mul_le_mul_left hLe hc

theorem high_branch_above_assumed_species_cutoff (M c h N C cut : ℝ)
    (hc : 0<c) (hh : 0<h) (_hCutPos : 0<cut)
    (hCount : c≤62*N/(360*(4*Real.pi)^2)) (hHigh : M^2≤4*c*h^2)
    (hCut : cut^2*N≤C^2*M^2) (hConvention : C^2≤8*Real.pi) : cut<h := by
  let Q := 360*(4*Real.pi)^2
  have hQ : 0<Q := by unfold Q; positivity
  have hBound := conditional_species_cutoff_bound M c h N C cut hc hCount hHigh hCut
  have hConst : 248*C^2<Q := by
    have hUp := mul_le_mul_of_nonneg_left hConvention (by norm_num : (0:ℝ)≤248)
    have hPi : 1<Real.pi := by linarith only [Real.pi_gt_three]
    have hProduct : 0<Real.pi*(Real.pi-1) := mul_pos Real.pi_pos (sub_pos.mpr hPi)
    unfold Q
    nlinarith only [hUp,hProduct,Real.pi_pos]
  have hStrict : Q*cut^2<Q*h^2 := hBound.trans_lt (mul_lt_mul_of_pos_right hConst (by positivity))
  have hSquares := lt_of_mul_lt_mul_left hStrict hQ.le
  by_contra! hRev
  exact (not_le_of_gt hSquares) (pow_le_pow_left₀ hh.le hRev 2)

end ImaginedCosmos.Census.TraceAnomaly
