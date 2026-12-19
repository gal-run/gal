import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.MetricFR

open Filter Set
open scoped Topology

noncomputable def stationaryVacuum (M : ℝ) (F D : ℝ→ℝ) (r : ℝ) : ℝ :=
  M^2*(2*F r-r*D r)/4

noncomputable def scalaronNumerator (D S r : ℝ) : ℝ := D-r*S

noncomputable def scalaronJordanMass (D S r : ℝ) : ℝ :=
  scalaronNumerator D S r/(3*S)

noncomputable def einsteinDensity (M r : ℝ) : ℝ := M^2*r/4

noncomputable def einsteinPotential (M V : ℝ) (F D : ℝ→ℝ) (r : ℝ) : ℝ :=
  (M^2*(r*D r-F r)+2*V)/(2*(D r)^2)

noncomputable def canonicalScalar (M : ℝ) (D : ℝ→ℝ) (r : ℝ) : ℝ :=
  Real.sqrt (3/2)*M*Real.log (D r)

theorem stationary_trace_equivalence (M V r : ℝ) (F D : ℝ→ℝ) (hM : M≠0) :
    r*D r-2*F r=-4*V/M^2 ↔ V=stationaryVacuum M F D r := by
  unfold stationaryVacuum
  constructor
  · intro h
    field_simp [hM] at h
    linarith only [h]
  · intro h
    field_simp [hM]
    linarith only [h]

theorem stationary_vacuum_derivative (M r s : ℝ) (F D : ℝ→ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D s r) :
    HasDerivAt (stationaryVacuum M F D) (M^2*scalaronNumerator (D r) s r/4) r := by
  have hVariation := ((hF.const_mul 2).sub ((hasDerivAt_id r).mul hD)).const_mul (M^2/4)
  convert hVariation using 1
  · funext x
    simp only [stationaryVacuum,Pi.sub_apply,Pi.mul_apply,id_eq]
    ring
  · unfold scalaronNumerator
    simp only [id_eq]
    ring

theorem scalaron_trace_factorization (D S r δ K : ℝ) (hS : S≠0) :
    3*S*K-scalaronNumerator D S r*δ = 3*S*(K-scalaronJordanMass D S r*δ) := by
  unfold scalaronJordanMass
  field_simp [hS]

theorem canonical_scalar_derivative (M r s : ℝ) (D : ℝ→ℝ) (hD : HasDerivAt D s r)
    (hPos : 0<D r) :
    HasDerivAt (canonicalScalar M D) (Real.sqrt (3/2)*M*s/D r) r := by
  convert (hD.log hPos.ne').const_mul (Real.sqrt (3/2)*M) using 1
  · rfl
  · ring

theorem einstein_potential_derivative (M V r s : ℝ) (F D : ℝ→ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D s r) (hPos : D r≠0) :
    HasDerivAt (einsteinPotential M V F D)
      (2*s/(D r)^3*(stationaryVacuum M F D r-V)) r := by
  have hP := (((hasDerivAt_id r).mul hD).sub hF).const_mul (M^2)
  have hNum := hP.add_const (2*V)
  have hDen := (hD.pow 2).const_mul 2
  have hNe : 2*(D^2) r≠0 := by
    rw [Pi.pow_apply]
    exact mul_ne_zero (by norm_num) (pow_ne_zero 2 hPos)
  convert hNum.div hDen hNe using 1
  · funext x
    simp [einsteinPotential,Pi.pow_apply,Pi.mul_apply,Pi.sub_apply]
  · simp only [Pi.pow_apply,id_eq]
    norm_num
    unfold stationaryVacuum
    field_simp [hPos]
    ring

theorem potential_stationary_curvature (M V r : ℝ) (F D S : ℝ→ℝ) (j : ℝ)
    (hF : HasDerivAt F (D r) r) (hD : HasDerivAt D (S r) r)
    (hS : HasDerivAt S j r) (hPos : D r≠0) (hStationary : V=stationaryVacuum M F D r) :
    HasDerivAt (fun x => 2*S x/(D x)^3*(stationaryVacuum M F D x-V))
      (M^2*S r*scalaronNumerator (D r) (S r) r/(2*(D r)^3)) r := by
  have hDen : (D^3) r≠0 := by simpa only [Pi.pow_apply] using pow_ne_zero 3 hPos
  have hCoefficient := (hS.const_mul 2).div (hD.pow 3) hDen
  have hResidual := (stationary_vacuum_derivative M r (S r) F D hF hD).sub_const V
  convert hCoefficient.mul hResidual using 1
  simp only [Pi.div_apply,Pi.pow_apply,hStationary,sub_self,mul_zero,zero_add]
  ring

theorem canonical_scalar_mass (M D S r : ℝ) (hM : 0<M) (hD : 0<D) (hS : 0<S) :
    (M^2*S*scalaronNumerator D S r/(2*D^3))/((Real.sqrt (3/2)*M*S/D)^2) =
      scalaronJordanMass D S r/D := by
  unfold scalaronJordanMass
  have hSq : (Real.sqrt (3/2))^2=(3/2:ℝ) := Real.sq_sqrt (by norm_num)
  have hN : Real.sqrt (3/2)≠0 := (Real.sqrt_pos.mpr (by norm_num : 0<(3/2:ℝ))).ne'
  field_simp [hM.ne',hD.ne',hS.ne',hN]
  rw [hSq]
  ring

theorem scalaron_mass_sign (D S r : ℝ) (hS : 0<S) :
    0<scalaronJordanMass D S r ↔ 0<scalaronNumerator D S r := by
  unfold scalaronJordanMass
  exact div_pos_iff_of_pos_right (by positivity)

theorem high_curvature_einstein_limit_bounds_derivative (a : ℝ) (D S : ℝ→ℝ)
    (hDeriv : ∀ r∈Ici a, HasDerivAt D (S r) r) (hConvex : ∀ r∈Ici a, 0≤S r)
    (hLimit : Tendsto D atTop (𝓝 1)) :
    ∀ r∈Ici a, D r≤1 := by
  have hMono : MonotoneOn D (Ici a) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici _)
    · exact fun r hr => (hDeriv r hr).continuousAt.continuousWithinAt
    · exact fun r hr => (hDeriv r (interior_subset hr)).differentiableAt.differentiableWithinAt
    · intro r hr
      have hr' : r∈Ici a := interior_subset hr
      rw [(hDeriv r hr').deriv]
      exact hConvex r hr'
  intro r hr
  apply ge_of_tendsto hLimit
  filter_upwards [eventually_ge_atTop r] with y hy
  exact hMono hr (show y∈Ici a from hr.trans hy) hy

theorem stable_branch_stationary_vacuum_strict_mono (M a b : ℝ) (F D S : ℝ→ℝ)
    (hM : 0<M) (hF : ∀ r∈Icc a b, HasDerivAt F (D r) r)
    (hD : ∀ r∈Icc a b, HasDerivAt D (S r) r)
    (hQ : ∀ r∈Icc a b, 0<scalaronNumerator (D r) (S r) r) :
    StrictMonoOn (stationaryVacuum M F D) (Icc a b) := by
  have h (r : ℝ) (hr : r∈Icc a b) := stationary_vacuum_derivative M r (S r) F D (hF r hr) (hD r hr)
  apply strictMonoOn_of_deriv_pos (convex_Icc _ _)
  · exact fun r hr => (h r hr).continuousAt.continuousWithinAt
  · intro r hr
    have hr' : r∈Icc a b := interior_subset hr
    rw [(h r hr').deriv]
    exact div_pos (mul_pos (sq_pos_of_pos hM) (hQ r hr')) (by norm_num)

theorem stationary_finite_shift_no_screening (M a b Δ : ℝ) (F D S : ℝ→ℝ)
    (ha : 0≤a) (hab : a≤b)
    (hF : ∀ r∈Icc a b, HasDerivAt F (D r) r)
    (hD : ∀ r∈Icc a b, HasDerivAt D (S r) r)
    (hTensor : ∀ r∈Icc a b, D r≤1) (hConvex : ∀ r∈Icc a b, 0≤S r)
    (hShift : stationaryVacuum M F D b-stationaryVacuum M F D a=Δ) :
    Δ≤einsteinDensity M b-einsteinDensity M a := by
  let gap := fun r => einsteinDensity M r-stationaryVacuum M F D r
  have hE (r : ℝ) : HasDerivAt (einsteinDensity M) (M^2/4) r := by
    convert (hasDerivAt_id r).const_mul (M^2/4) using 1
    · funext x
      unfold einsteinDensity
      simp only [id_eq]
      ring
    · ring
  have hG (r : ℝ) (hr : r∈Icc a b) :
      HasDerivAt gap (M^2/4-M^2*scalaronNumerator (D r) (S r) r/4) r :=
    (hE r).sub (stationary_vacuum_derivative M r (S r) F D (hF r hr) (hD r hr))
  have hMono : MonotoneOn gap (Icc a b) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
    · exact fun r hr => (hG r hr).continuousAt.continuousWithinAt
    · exact fun r hr => (hG r (interior_subset hr)).differentiableAt.differentiableWithinAt
    · intro r hr
      have hr' : r∈Icc a b := interior_subset hr
      rw [(hG r hr').deriv]
      have hQ : scalaronNumerator (D r) (S r) r≤1 := by
        unfold scalaronNumerator
        exact (sub_le_self _ (mul_nonneg (ha.trans hr'.1) (hConvex r hr'))).trans (hTensor r hr')
      have hScale := mul_le_mul_of_nonneg_left hQ (sq_nonneg M)
      linarith only [hScale]
  have h := hMono (show a∈Icc a b from ⟨le_refl _,hab⟩)
    (show b∈Icc a b from ⟨hab,le_refl _⟩) hab
  unfold gap at h
  linarith only [h,hShift]

noncomputable def hsAction (c k r : ℝ) : ℝ := r-c*r/(1+k*r)
noncomputable def hsFirst (c k r : ℝ) : ℝ := 1-c/(1+k*r)^2
noncomputable def hsSecond (c k r : ℝ) : ℝ := 2*c*k/(1+k*r)^3

theorem hs_first_derivative (c k r : ℝ) (hd : 1+k*r≠0) :
    HasDerivAt (hsAction c k) (hsFirst c k r) r := by
  have hi : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
  have hDen : HasDerivAt (fun x : ℝ => 1+k*x) k r := by
    have h := (hi.const_mul k).const_add 1
    simpa only [mul_one] using h
  have h := hi.sub ((hi.const_mul c).div hDen hd)
  convert h using 1
  · funext x
    simp only [hsAction,Pi.sub_apply,Pi.div_apply]
  · simp only [hsFirst,mul_one]
    field_simp [hd]
    ring

theorem hs_second_derivative (c k r : ℝ) (hd : 1+k*r≠0) :
    HasDerivAt (hsFirst c k) (hsSecond c k r) r := by
  have hi : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
  have hDen : HasDerivAt (fun x : ℝ => 1+k*x) k r := by
    have h := (hi.const_mul k).const_add 1
    simpa only [mul_one] using h
  have hNe : ((fun x : ℝ => 1+k*x)^2) r≠0 := by simpa only [Pi.pow_apply] using pow_ne_zero 2 hd
  have h := (hasDerivAt_const r (1:ℝ)).sub ((hasDerivAt_const r c).div (hDen.pow 2) hNe)
  convert h using 1
  · funext x
    simp only [hsFirst,Pi.sub_apply,Pi.div_apply,Pi.pow_apply]
  · simp only [hsSecond,Pi.pow_apply]
    norm_num
    field_simp [hd]

theorem hs_stationary_vacuum_exact (M c k r : ℝ) (hd : 1+k*r≠0) :
    stationaryVacuum M (hsAction c k) (hsFirst c k) r =
      M^2*r/4*(1-c*(2*(1+k*r)-1)/(1+k*r)^2) := by
  let y := 1+k*r
  have hy : y≠0 := hd
  change M^2*(2*(r-c*r/y)-r*(1-c/y^2))/4=M^2*r/4*(1-c*(2*y-1)/y^2)
  field_simp [hy]
  ring

theorem hs_mass_numerator_exact (c k r : ℝ) (hd : 1+k*r≠0) :
    scalaronNumerator (hsFirst c k r) (hsSecond c k r) r=1-c*(3*(1+k*r)-2)/(1+k*r)^3 := by
  unfold scalaronNumerator hsFirst hsSecond
  field_simp [hd]
  ring

theorem hs_zero_vacuum_branch_equation (M c k r : ℝ) (hM : 0<M) (hk : 0<k) (hr : 0<r) :
    stationaryVacuum M (hsAction c k) (hsFirst c k) r=0 ↔
      (1+k*r)^2=c*(2*(1+k*r)-1) := by
  have hy : 0<1+k*r := by positivity
  rw [hs_stationary_vacuum_exact M c k r hy.ne']
  have hHead : M^2*r/4≠0 := (show 0<M^2*r/4 by positivity).ne'
  rw [mul_eq_zero,or_iff_right hHead,sub_eq_zero,eq_comm]
  rw [div_eq_iff (pow_ne_zero 2 hy.ne'),one_mul]
  exact eq_comm

theorem hs_branch_coefficient_exceeds_one (c y : ℝ) (hy : 1<y) (hEq : y^2=c*(2*y-1)) :
    1<c := by
  have hDiff : 0<(y-1)^2 := sq_pos_of_pos (sub_pos.mpr hy)
  have hDen : 0<2*y-1 := by linarith only [hy]
  by_contra! hSmall
  have h := mul_le_mul_of_nonneg_right hSmall hDen.le
  nlinarith only [h,hDiff,hEq]

noncomputable def hsStationaryY (c : ℝ) : ℝ := c+Real.sqrt (c*(c-1))

theorem hs_y_at_stationary_root (c : ℝ) (hc : 1<c) :
    1<hsStationaryY c ∧ (hsStationaryY c)^2=c*(2*hsStationaryY c-1) := by
  have hPos : 0<c*(c-1) := mul_pos (by linarith only [hc]) (sub_pos.mpr hc)
  have hSquare := Real.sq_sqrt hPos.le
  unfold hsStationaryY
  refine ⟨lt_of_lt_of_le hc (le_add_of_nonneg_right (Real.sqrt_nonneg _)),?_⟩
  nlinarith only [hSquare]

theorem hs_stationary_y_unique (c y : ℝ) (hy : 1<y) (hEq : y^2=c*(2*y-1)) :
    y=hsStationaryY c := by
  have hc := hs_branch_coefficient_exceeds_one c y hy hEq
  have hDen : 0<2*y-1 := by linarith only [hy]
  have hHigher : 0<y-c := by
    apply sub_pos.mpr
    apply lt_of_mul_lt_mul_right _ hDen.le
    have hPos : 0<y*(y-1) := mul_pos (by linarith only [hy]) (sub_pos.mpr hy)
    nlinarith only [hEq,hPos]
  have hSq : (y-c)^2=c*(c-1) := by nlinarith only [hEq]
  have hRoot : Real.sqrt (c*(c-1))=y-c := by
    rw [←hSq,Real.sqrt_sq_eq_abs,abs_of_pos hHigher]
  unfold hsStationaryY
  linarith only [hRoot]

theorem hs_exact_de_sitter_coefficients (c k r : ℝ) (hk : 0<k) (hr : 0<r)
    (hEq : (1+k*r)^2=c*(2*(1+k*r)-1)) :
    hsFirst c k r=2*(k*r)/(1+2*k*r) ∧
    scalaronNumerator (hsFirst c k r) (hsSecond c k r) r=2*(k*r)^2/((1+k*r)*(1+2*k*r)) ∧
    scalaronJordanMass (hsFirst c k r) (hsSecond c k r) r=k*r^2/3 := by
  let y := 1+k*r
  have hy : 1<y := by
    have hProd := mul_pos hk hr
    unfold y
    linarith only [hProd]
  have hyPos : 0<y := by linarith only [hy]
  have hc := hs_branch_coefficient_exceeds_one c y hy hEq
  have hcPos : 0<c := by linarith only [hc]
  let b := 2*y-1
  have hb : b≠0 := (show 0<2*y-1 by linarith only [hy]).ne'
  have hC : c=y^2/b := (eq_div_iff hb).2 hEq.symm
  have hR : k*r=y-1 := by unfold y; ring
  have hs : hsSecond c k r=2*c*k/y^3 := rfl
  have hf : hsFirst c k r=2*(y-1)/b := by
    change 1-c/y^2=2*(y-1)/b
    rw [hC]
    field_simp [hyPos.ne',hb]
    unfold b
    ring
  have hq : scalaronNumerator (hsFirst c k r) (hsSecond c k r) r=2*(y-1)^2/(y*b) := by
    rw [hs_mass_numerator_exact c k r hyPos.ne']
    change 1-c*(3*y-2)/y^3=2*(y-1)^2/(y*b)
    rw [hC]
    field_simp [hyPos.ne',hb]
    unfold b
    ring
  have hShift : 1+2*k*r=b := by unfold b y; ring
  have hyEq : 1+k*r=y := rfl
  refine ⟨?_,?_,?_⟩
  · rw [hShift,hR,← hf]
  · rw [hShift,hyEq,hR,← hq]
  · unfold scalaronJordanMass
    rw [hq,hs,hC]
    calc
      _ = (y-1)^2/(3*k) := by field_simp [hyPos.ne',hb,hk.ne']
      _ = k*r^2/3 := by rw [←hR]; field_simp [hk.ne']

theorem hs_positive_de_sitter_unique (M c k : ℝ) (hM : 0<M) (hc : 1<c) (hk : 0<k) :
    ∃! r, 0<r ∧ stationaryVacuum M (hsAction c k) (hsFirst c k) r=0 := by
  obtain ⟨hy,hEq⟩ := hs_y_at_stationary_root c hc
  let r := (hsStationaryY c-1)/k
  have hr : 0<r := div_pos (sub_pos.mpr hy) hk
  have hPosition : 1+k*r=hsStationaryY c := by
    unfold r
    rw [mul_div_cancel₀ _ hk.ne']
    ring
  have hStationary := (hs_zero_vacuum_branch_equation M c k r hM hk hr).2 (by simpa only [hPosition] using hEq)
  refine ⟨r,⟨hr,hStationary⟩,?_⟩
  rintro s ⟨hs0,hs⟩
  have hsY : 1<1+k*s := by
    have h := mul_pos hk hs0
    linarith only [h]
  have hsEq := (hs_zero_vacuum_branch_equation M c k s hM hk hs0).1 hs
  have h := hs_stationary_y_unique c (1+k*s) hsY hsEq
  exact (mul_left_cancel₀ hk.ne') (by linarith only [h,hPosition])

theorem hs_free_crossover_realizes_every_positive_curvature (M c m2 R : ℝ)
    (hM : 0<M) (hc : 1<c) (hm : 0<m2) (hR : 0<R) :
    ∃ C : ℝ, 0<C ∧ stationaryVacuum M (hsAction c (C/m2)) (hsFirst c (C/m2)) R=0 ∧
      0<hsFirst c (C/m2) R ∧ 0<hsSecond c (C/m2) R ∧
      0<scalaronJordanMass (hsFirst c (C/m2) R) (hsSecond c (C/m2) R) R := by
  obtain ⟨hy,hEq⟩ := hs_y_at_stationary_root c hc
  let C := m2*((hsStationaryY c-1)/R)
  let k := C/m2
  have hC : 0<C := mul_pos hm (div_pos (sub_pos.mpr hy) hR)
  have hk : 0<k := div_pos hC hm
  have hPosition : 1+k*R=hsStationaryY c := by
    unfold k C
    rw [mul_comm m2 _,mul_div_cancel_right₀ _ hm.ne',div_mul_cancel₀ _ hR.ne']
    ring
  have hh : (1+k*R)^2=c*(2*(1+k*R)-1) := by simpa only [hPosition] using hEq
  obtain ⟨hf,_,hmass⟩ := hs_exact_de_sitter_coefficients c k R hk hR hh
  have hCpos : 0<c := by linarith only [hc]
  refine ⟨C,hC,(hs_zero_vacuum_branch_equation M c k R hM hk hR).2 hh,?_,?_,?_⟩
  · change 0<hsFirst c k R
    rw [hf]
    positivity
  · change 0<hsSecond c k R
    unfold hsSecond
    positivity
  · change 0<scalaronJordanMass (hsFirst c k R) (hsSecond c k R) R
    rw [hmass]
    positivity

noncomputable def hsDimensionlessSlope (c y : ℝ) : ℝ :=
  1-c*(3*y-2)/y^3

theorem hs_dimensionless_slope_derivative (c y : ℝ) (hy : y≠0) :
    HasDerivAt (hsDimensionlessSlope c) (6*c*(y-1)/y^4) y := by
  have hi : HasDerivAt (fun x : ℝ => x) 1 y := hasDerivAt_id y
  have hh := ((hi.const_mul 3).sub_const 2).const_mul c
  have hCube : ((fun x : ℝ => x)^3) y≠0 := by simpa only [Pi.pow_apply] using pow_ne_zero 3 hy
  have h := (hasDerivAt_const y (1:ℝ)).sub (hh.div (hi.pow 3) hCube)
  convert h using 1
  · funext x
    simp only [hsDimensionlessSlope,Pi.sub_apply,Pi.div_apply,Pi.pow_apply]
  · simp only [Pi.pow_apply]
    norm_num
    field_simp [hy]
    ring

theorem hs_dimensionless_slope_mono (c : ℝ) (hc : 0≤c) :
    MonotoneOn (hsDimensionlessSlope c) (Ici 1) := by
  have h (y : ℝ) (hy : y∈Ici (1:ℝ)) :
      HasDerivAt (hsDimensionlessSlope c) (6*c*(y-1)/y^4) y := by
    exact hs_dimensionless_slope_derivative c y (zero_lt_one.trans_le hy).ne'
  apply monotoneOn_of_deriv_nonneg (convex_Ici _)
  · exact fun y hy => (h y hy).continuousAt.continuousWithinAt
  · exact fun y hy => (h y (interior_subset hy)).differentiableAt.differentiableWithinAt
  · intro y hy
    have hy' : 1≤y := interior_subset hy
    rw [(h y hy').deriv]
    exact div_nonneg (mul_nonneg (mul_nonneg (by norm_num) hc) (sub_nonneg.mpr hy')) (by positivity)

theorem hs_all_rates_above_stationary_have_positive_coefficients (c k r₀ r : ℝ)
    (hk : 0<k) (hr₀ : 0<r₀) (hOrder : r₀≤r)
    (hEq : (1+k*r₀)^2=c*(2*(1+k*r₀)-1)) :
    0<hsFirst c k r ∧ 0<hsSecond c k r ∧
      0<scalaronNumerator (hsFirst c k r) (hsSecond c k r) r ∧
      hsFirst c k r≤1 := by
  have hy (s : ℝ) (hs : 0<s) : 1<1+k*s := by
    have h := mul_pos hk hs
    linarith only [h]
  have hr : 0<r := hr₀.trans_le hOrder
  have hc : 0<c := by
    have hFirst := hs_branch_coefficient_exceeds_one c (1+k*r₀) (hy r₀ hr₀) hEq
    linarith only [hFirst]
  have hExpand := mul_le_mul_of_nonneg_left hOrder hk.le
  have hY : 1+k*r₀≤1+k*r := by linarith only [hExpand]
  have hSlope := hs_dimensionless_slope_mono c hc.le (hy r₀ hr₀).le (hy r hr).le hY
  obtain ⟨_,hQ0,_⟩ := hs_exact_de_sitter_coefficients c k r₀ hk hr₀ hEq
  have hStart : 0<scalaronNumerator (hsFirst c k r₀) (hsSecond c k r₀) r₀ := by
    rw [hQ0]
    positivity
  have hEnd : 0<scalaronNumerator (hsFirst c k r) (hsSecond c k r) r := by
    rw [hs_mass_numerator_exact c k r (zero_lt_one.trans (hy r hr)).ne']
    rw [hs_mass_numerator_exact c k r₀ (zero_lt_one.trans (hy r₀ hr₀)).ne'] at hStart
    exact hStart.trans_le hSlope
  have hS : 0<hsSecond c k r := by unfold hsSecond; positivity
  have hF : 0<hsFirst c k r := by
    unfold scalaronNumerator at hEnd
    linarith only [hEnd,mul_pos hr hS]
  have hFbound : hsFirst c k r≤1 := by unfold hsFirst; exact sub_le_self _ (by positivity)
  exact ⟨hF,hS,hEnd,hFbound⟩

theorem hs_stationary_vacuum_lower_linear_bound (M c k r : ℝ) (hc : 0≤c) (hk : 0<k) (hr : 0≤r) :
    (M^2/4)*(r-2*c/k)≤stationaryVacuum M (hsAction c k) (hsFirst c k) r := by
  let y := 1+k*r
  have hY : 1≤y := by
    have h := mul_nonneg hk.le hr
    unfold y
    linarith only [h]
  have hN : y≠0 := (zero_lt_one.trans_le hY).ne'
  have hGeom : r*(2*y-1)/y^2≤2/k := by
    apply (le_div_iff₀ hk).2
    have hTerm : 0≤(3*y-1)/y^2 := div_nonneg (by linarith only [hY]) (sq_nonneg _)
    have hf : r*(2*y-1)/y^2*k=2-(3*y-1)/y^2 := by
      field_simp [hN]
      unfold y
      ring
    rw [hf]
    linarith only [hTerm]
  have hComp := mul_le_mul_of_nonneg_left hGeom hc
  rw [hs_stationary_vacuum_exact M c k r hN]
  change M^2/4*(r-2*c/k)≤M^2*r/4*(1-c*(2*y-1)/y^2)
  have hComp' : r*(c*(2*y-1)/y^2)≤2*c/k := by
    calc
      _ = c*(r*(2*y-1)/y^2) := by ring
      _ ≤ c*(2/k) := hComp
      _ = _ := by ring
  calc
    _ ≤ (M^2/4)*(r-r*(c*(2*y-1)/y^2)) :=
      mul_le_mul_of_nonneg_left (sub_le_sub_left hComp' r) (by positivity)
    _ = _ := by ring

theorem hs_positive_vacuum_requires_upper_branch (M c k r₀ r : ℝ)
    (hM : 0<M) (hc : 1<c) (hk : 0<k) (hr₀ : 0<r₀) (hr : 0<r)
    (hEq : (1+k*r₀)^2=c*(2*(1+k*r₀)-1))
    (hV : 0≤stationaryVacuum M (hsAction c k) (hsFirst c k) r) :
    r₀≤r := by
  let y₀ := 1+k*r₀
  let y := 1+k*r
  have hy₀ : 1<y₀ := by unfold y₀; linarith only [mul_pos hk hr₀]
  have hy : 1<y := by unfold y; linarith only [mul_pos hk hr]
  have hyPos : 0<y := zero_lt_one.trans hy
  have hRoot := hs_stationary_y_unique c y₀ hy₀ hEq
  have hGap : 2*c-1<y₀ := by
    rw [hRoot]
    unfold hsStationaryY
    have hProd : 0≤c*(c-1) := mul_nonneg (by linarith only [hc]) (sub_nonneg.mpr hc.le)
    have hSq := Real.sq_sqrt hProd
    have hStep : c-1<Real.sqrt (c*(c-1)) := by
      by_contra! hReverse
      have hPow := pow_le_pow_left₀ (Real.sqrt_nonneg _) hReverse 2
      nlinarith only [hPow,hSq,hc]
    linarith only [hStep]
  have hFactor : 0<y+y₀-2*c := by linarith only [hy,hGap]
  have hFold : 0≤1-c*(2*y-1)/y^2 := by
    by_contra! hNeg
    have hPos : 0<M^2*r/4 := by positivity
    rw [hs_stationary_vacuum_exact M c k r hyPos.ne'] at hV
    exact (not_le_of_gt (mul_neg_of_pos_of_neg hPos hNeg)) hV
  have hPoly : 0≤y^2-c*(2*y-1) := by
    have hNonneg := mul_nonneg (sq_nonneg y) hFold
    have hEqn : y^2*(1-c*(2*y-1)/y^2)=y^2-c*(2*y-1) := by
      field_simp [hyPos.ne']
    exact hEqn ▸ hNonneg
  have hProd : 0≤(y-y₀)*(y+y₀-2*c) := by
    change y₀^2=c*(2*y₀-1) at hEq
    nlinarith only [hPoly,hEq]
  have hOrder : y₀≤y := sub_nonneg.mp (nonneg_of_mul_nonneg_left hProd hFactor)
  apply le_of_mul_le_mul_left _ hk
  unfold y₀ y at hOrder
  linarith only [hOrder]

theorem hs_vacuum_strict_mono_above_stationary (M c k r₀ a b : ℝ)
    (hM : 0<M) (hk : 0<k) (hr₀ : 0<r₀) (ha : r₀≤a)
    (hEq : (1+k*r₀)^2=c*(2*(1+k*r₀)-1)) :
    StrictMonoOn (stationaryVacuum M (hsAction c k) (hsFirst c k)) (Icc a b) := by
  apply stable_branch_stationary_vacuum_strict_mono M a b (hsAction c k) (hsFirst c k) (hsSecond c k) hM
  · intro r hr
    have hrPos : 0<r := hr₀.trans_le (ha.trans hr.1)
    exact hs_first_derivative c k r (show 0<1+k*r by positivity).ne'
  · intro r hr
    have hrPos : 0<r := hr₀.trans_le (ha.trans hr.1)
    exact hs_second_derivative c k r (show 0<1+k*r by positivity).ne'
  · intro r hr
    exact (hs_all_rates_above_stationary_have_positive_coefficients c k r₀ r hk hr₀ (ha.trans hr.1) hEq).2.2.1

theorem hs_nonnegative_vacuum_positive_curvature_exists_unique (M c k V : ℝ)
    (hM : 0<M) (hc : 1<c) (hk : 0<k) (hV : 0≤V) :
    ∃! r, 0<r ∧ stationaryVacuum M (hsAction c k) (hsFirst c k) r=V := by
  obtain ⟨r₀,⟨hr₀,hZero⟩,_⟩ := hs_positive_de_sitter_unique M c k hM hc hk
  have hEq := (hs_zero_vacuum_branch_equation M c k r₀ hM hk hr₀).1 hZero
  let F := stationaryVacuum M (hsAction c k) (hsFirst c k)
  have hF0 : F r₀=0 := hZero
  let b := max r₀ (2*c/k+4*V/M^2)
  have hb : r₀≤b := le_max_left _ _
  have hbPos : 0<b := hr₀.trans_le hb
  have hCb : 2*c/k+4*V/M^2≤b := le_max_right _ _
  have hcPos : 0<c := by linarith only [hc]
  have hUpper : V≤F b := by
    calc
      V = (M^2/4)*(4*V/M^2) := by field_simp [hM.ne']
      _ ≤ (M^2/4)*(b-2*c/k) :=
        mul_le_mul_of_nonneg_left (by linarith only [hCb]) (by positivity)
      _ ≤ F b := hs_stationary_vacuum_lower_linear_bound M c k b hcPos.le hk hbPos.le
  have hContinues : ContinuousOn F (Icc r₀ b) := by
    intro r hr
    have hrPos : 0<r := hr₀.trans_le hr.1
    have hDen : 1+k*r≠0 := (show 0<1+k*r by positivity).ne'
    exact (stationary_vacuum_derivative M r (hsSecond c k r) (hsAction c k) (hsFirst c k)
      (hs_first_derivative c k r hDen) (hs_second_derivative c k r hDen)).continuousAt.continuousWithinAt
  obtain ⟨r,hr,hEqR⟩ := intermediate_value_Icc hb hContinues (show V∈Icc (F r₀) (F b) from
    ⟨by simpa only [hF0] using hV,hUpper⟩)
  refine ⟨r,⟨hr₀.trans_le hr.1,hEqR⟩,?_⟩
  rintro s ⟨hsPos,hEqS⟩
  have hsValue : F s=V := hEqS
  have hsNonneg : 0≤F s := hsValue.symm ▸ hV
  have hs : r₀≤s := hs_positive_vacuum_requires_upper_branch M c k r₀ s hM hc hk hr₀ hsPos hEq hsNonneg
  have hMono := hs_vacuum_strict_mono_above_stationary M c k r₀ r₀ (max r s) hM hk hr₀ (le_refl _) hEq
  exact hMono.injOn ⟨hs,le_max_right _ _⟩ ⟨hr.1,le_max_left _ _⟩ (hEqS.trans hEqR.symm)

theorem hs_fixed_action_positive_vacuum_shift (M c k a b Δ : ℝ)
    (hM : 0<M) (hc : 1<c) (hk : 0<k) (ha : 0<a) (hb : 0<b)
    (hBase : 0≤stationaryVacuum M (hsAction c k) (hsFirst c k) a)
    (hΔ : 0<Δ)
    (hShift : stationaryVacuum M (hsAction c k) (hsFirst c k) b -
      stationaryVacuum M (hsAction c k) (hsFirst c k) a=Δ) :
    a<b ∧ Δ≤einsteinDensity M b-einsteinDensity M a := by
  obtain ⟨r₀,⟨hr₀,hZero⟩,_⟩ := hs_positive_de_sitter_unique M c k hM hc hk
  have hEq := (hs_zero_vacuum_branch_equation M c k r₀ hM hk hr₀).1 hZero
  have hShifted : 0≤stationaryVacuum M (hsAction c k) (hsFirst c k) b := by
    linarith only [hBase,hShift,hΔ]
  have hRa := hs_positive_vacuum_requires_upper_branch M c k r₀ a hM hc hk hr₀ ha hEq hBase
  have hRb := hs_positive_vacuum_requires_upper_branch M c k r₀ b hM hc hk hr₀ hb hEq hShifted
  have hOrder : a<b := by
    by_contra! hn
    have hm := (hs_vacuum_strict_mono_above_stationary M c k r₀ r₀ a hM hk hr₀ (le_refl _) hEq).monotoneOn
    have hReverse := hm (show b∈Icc r₀ a from ⟨hRb,hn⟩) (show a∈Icc r₀ a from ⟨hRa,le_refl _⟩) hn
    linarith only [hReverse,hΔ,hShift]
  refine ⟨hOrder,?_⟩
  apply stationary_finite_shift_no_screening M a b Δ (hsAction c k) (hsFirst c k) (hsSecond c k) ha.le hOrder.le
  · intro x hx
    have hxPos : 0<x := ha.trans_le hx.1
    exact hs_first_derivative c k x (show 0<1+k*x by positivity).ne'
  · intro x hx
    have hxPos : 0<x := ha.trans_le hx.1
    exact hs_second_derivative c k x (show 0<1+k*x by positivity).ne'
  · intro x hx
    exact (hs_all_rates_above_stationary_have_positive_coefficients c k r₀ x hk hr₀ (hRa.trans hx.1) hEq).2.2.2
  · intro x hx
    exact (hs_all_rates_above_stationary_have_positive_coefficients c k r₀ x hk hr₀ (hRa.trans hx.1) hEq).2.1.le
  · exact hShift

end ImaginedCosmos.Census.MetricFR
