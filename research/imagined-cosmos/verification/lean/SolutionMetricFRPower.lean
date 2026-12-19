import SolutionMetricFR
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.MetricFR

open Filter Set
open scoped Topology

noncomputable def powerShape (n k r : ℝ) : ℝ := k*Real.exp (n*Real.log r)

noncomputable def powerAction (n q k r : ℝ) : ℝ :=
  r-q*powerShape n k r/(1+powerShape n k r)

noncomputable def publishedPowerAction (n m2 c₁ c₂ r : ℝ) : ℝ :=
  r-m2*c₁*Real.exp (n*Real.log (r/m2))/(1+c₂*Real.exp (n*Real.log (r/m2)))

noncomputable def powerFirst (n q k r : ℝ) : ℝ :=
  1-q*n*powerShape n k r/(r*(1+powerShape n k r)^2)

noncomputable def powerSecond (n q k r : ℝ) : ℝ :=
  q*n*powerShape n k r*((n+1)*(1+powerShape n k r)-2*n)/
    (r^2*(1+powerShape n k r)^3)

noncomputable def vacuumResponsePolynomial (n w : ℝ) : ℝ := 2*w^2-(n^2+3*n)*w+2*n^2

theorem published_power_action_matches (n m2 c₁ c₂ r : ℝ)
    (hm : 0<m2) (hc : c₂≠0) (hr : 0<r) :
    publishedPowerAction n m2 c₁ c₂ r =
      powerAction n (m2*c₁/c₂) (c₂/Real.exp (n*Real.log m2)) r := by
  have hExp : Real.exp (n*Real.log (r/m2))=
      Real.exp (n*Real.log r)/Real.exp (n*Real.log m2) := by
    rw [Real.log_div hr.ne' hm.ne',mul_sub,Real.exp_sub]
  unfold publishedPowerAction powerAction powerShape
  rw [hExp]
  have hx : m2*c₁/c₂*(c₂/Real.exp (n*Real.log m2)*Real.exp (n*Real.log r)) =
      m2*c₁*(Real.exp (n*Real.log r)/Real.exp (n*Real.log m2)) := by
    field_simp [hc,(Real.exp_pos _).ne'] <;> ring
  rw [hx]
  have ha : c₂/Real.exp (n*Real.log m2)*Real.exp (n*Real.log r)=
      c₂*(Real.exp (n*Real.log r)/Real.exp (n*Real.log m2)) := by ring
  rw [ha] <;> ring

theorem power_shape_derivative (n k r : ℝ) (hr : 0<r) :
    HasDerivAt (powerShape n k) (n*powerShape n k r/r) r := by
  have hi : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
  have h := (((hi.log hr.ne').const_mul n).exp).const_mul k
  convert h using 1
  · rfl
  · unfold powerShape
    ring

theorem power_action_first_derivative (n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    HasDerivAt (powerAction n q k) (powerFirst n q k r) r := by
  let y := powerShape n k r
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<1+y := by positivity
  have hi : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
  have hShape := power_shape_derivative n k r hr
  have hDen : HasDerivAt (fun x => 1+powerShape n k x) (n*y/r) r := by
    have h := (hasDerivAt_const r (1:ℝ)).add hShape
    rw [zero_add] at h
    exact h
  convert hi.sub ((hShape.const_mul q).div hDen hw.ne') using 1
  · funext x
    simp only [powerAction,Pi.sub_apply,Pi.div_apply]
  · change 1-q*n*y/(r*(1+y)^2)=1-(q*(n*y/r)*(1+y)-q*y*(n*y/r))/(1+y)^2
    field_simp [hr.ne',hw.ne'] <;> ring

theorem power_action_second_derivative (n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    HasDerivAt (powerFirst n q k) (powerSecond n q k r) r := by
  let y := powerShape n k r
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<1+y := by positivity
  have hi : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
  have hShape := power_shape_derivative n k r hr
  have hDen : HasDerivAt (fun x => 1+powerShape n k x) (n*y/r) r := by
    have h := (hasDerivAt_const r (1:ℝ)).add hShape
    rw [zero_add] at h
    exact h
  have hNonzero : ((fun x : ℝ => x)*(fun x => 1+powerShape n k x)^2) r≠0 := by
    rw [Pi.mul_apply,Pi.pow_apply]
    exact mul_ne_zero hr.ne' (pow_ne_zero 2 hw.ne')
  have h := (hasDerivAt_const r (1:ℝ)).sub ((hShape.const_mul (q*n)).div (hi.mul (hDen.pow 2)) hNonzero)
  convert h using 1
  · funext x
    simp only [powerFirst,Pi.sub_apply,Pi.div_apply,Pi.mul_apply,Pi.pow_apply,mul_assoc]
  · simp only [Pi.mul_apply,Pi.pow_apply,zero_sub]
    norm_num
    change q*n*y*((n+1)*(1+y)-2*n)/(r^2*(1+y)^3)=
      -(((q*n*(n*y/r))*(r*(1+y)^2)-(q*n*y)*((1+y)^2+r*(2*(1+y)*(n*y/r))))/(r*(1+y)^2)^2)
    field_simp [hr.ne',hw.ne'] <;> ring

theorem power_stationary_vacuum_exact (M n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    stationaryVacuum M (powerAction n q k) (powerFirst n q k) r =
      M^2/4*(r-q*powerShape n k r*(2*(1+powerShape n k r)-n)/(1+powerShape n k r)^2) := by
  let y := powerShape n k r
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<1+y := by positivity
  unfold stationaryVacuum powerAction powerFirst
  change M^2*(2*(r-q*y/(1+y))-r*(1-q*n*y/(r*(1+y)^2)))/4=
    M^2/4*(r-q*y*(2*(1+y)-n)/(1+y)^2)
  field_simp [hr.ne',hw.ne'] <;> ring

theorem power_zero_vacuum_forces_positive_denominator (M n q k r : ℝ)
    (hM : 0<M) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hV : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    0<2*(1+powerShape n k r)-n := by
  let y := powerShape n k r
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<1+y := by positivity
  rw [power_stationary_vacuum_exact M n q k r hk hr] at hV
  change M^2/4*(r-q*y*(2*(1+y)-n)/(1+y)^2)=0 at hV
  have hDiff := (mul_eq_zero.mp hV).resolve_left (by positivity : 0<M^2/4).ne'
  by_contra! hDen
  have hTerm : q*y*(2*(1+y)-n)/(1+y)^2≤0 :=
    div_nonpos_of_nonpos_of_nonneg (mul_nonpos_of_nonneg_of_nonpos (mul_nonneg hq.le hy.le) hDen) (sq_nonneg _)
  linarith only [hTerm,hDiff,hr]

theorem power_zero_vacuum_amplitude (M n q k r : ℝ)
    (hM : 0<M) (hk : 0<k) (hr : 0<r) (hDen : 0<2*(1+powerShape n k r)-n) :
    stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0 ↔
      q=r*(1+powerShape n k r)^2/(powerShape n k r*(2*(1+powerShape n k r)-n)) := by
  let y := powerShape n k r
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<1+y := by positivity
  have hd : 0<y*(2*(1+y)-n) := mul_pos hy hDen
  rw [power_stationary_vacuum_exact M n q k r hk hr]
  change M^2/4*(r-q*y*(2*(1+y)-n)/(1+y)^2)=0 ↔ q=r*(1+y)^2/(y*(2*(1+y)-n))
  rw [mul_eq_zero,or_iff_right (by positivity : 0<M^2/4).ne',sub_eq_zero,
      eq_div_iff (pow_ne_zero 2 hw.ne'),eq_div_iff hd.ne']
  constructor <;> intro h <;> linarith only [h]

theorem power_zero_vacuum_coefficients (M n q k r : ℝ)
    (hM : 0<M) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    let w := 1+powerShape n k r
    powerFirst n q k r=2*(w-n)/(2*w-n) ∧
    r*powerSecond n q k r=n*((n+1)*w-2*n)/(w*(2*w-n)) ∧
    scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r=
      vacuumResponsePolynomial n w/(w*(2*w-n)) := by
  let y := powerShape n k r
  let w := 1+y
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<w := by unfold w; positivity
  have hd : 0<2*w-n := power_zero_vacuum_forces_positive_denominator M n q k r hM hq hk hr hVac
  have hA := (power_zero_vacuum_amplitude M n q k r hM hk hr hd).1 hVac
  change q=r*w^2/(y*(2*w-n)) at hA
  have hf : powerFirst n q k r=2*(w-n)/(2*w-n) := by
    change 1-q*n*y/(r*w^2)=2*(w-n)/(2*w-n)
    have hBalance : 1-n/(2*w-n)=2*(w-n)/(2*w-n) := by
      apply (eq_div_iff hd.ne').2
      rw [sub_mul,one_mul,div_mul_cancel₀ _ hd.ne']
      ring
    rw [←hBalance,hA]
    field_simp [hr.ne',hy.ne',hw.ne',hd.ne'] <;> ring
  have hs : r*powerSecond n q k r=n*((n+1)*w-2*n)/(w*(2*w-n)) := by
    change r*(q*n*y*((n+1)*w-2*n)/(r^2*w^3))=n*((n+1)*w-2*n)/(w*(2*w-n))
    rw [hA]
    field_simp [hr.ne',hy.ne',hw.ne',hd.ne'] <;> ring
  refine ⟨hf,hs,?_⟩
  unfold scalaronNumerator vacuumResponsePolynomial
  change powerFirst n q k r - r*powerSecond n q k r=(2*w^2-(n^2+3*n)*w+2*n^2)/(w*(2*w-n))
  rw [hf,hs]
  field_simp [hw.ne',hd.ne'] <;> ring

theorem power_scalar_second_positive_on_tensor_branch (n w : ℝ)
    (hn : 0<n) (hw : 1<w) (hT : n<w) :
    0<(n+1)*w-2*n := by
  rcases le_or_gt n 1 with hle | hgt
  · have h := mul_lt_mul_of_pos_left hw (by positivity : 0<n+1)
    linarith only [h,hle]
  · have h := mul_lt_mul_of_pos_left hT (by positivity : 0<n+1)
    have hGap := mul_nonneg hn.le (sub_nonneg.mpr hgt.le)
    nlinarith only [h,hGap]

theorem power_zero_vacuum_stability_equivalence (M n q k r : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    (0<powerFirst n q k r ∧ 0<powerSecond n q k r ∧
      0<scalaronJordanMass (powerFirst n q k r) (powerSecond n q k r) r) ↔
    (n<1+powerShape n k r ∧ 0<vacuumResponsePolynomial n (1+powerShape n k r)) := by
  let y := powerShape n k r
  let w := 1+y
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 1<w := by unfold w; linarith only [hy]
  have hp : 0<w := zero_lt_one.trans hw
  have hd : 0<2*w-n := power_zero_vacuum_forces_positive_denominator M n q k r hM hq hk hr hVac
  obtain ⟨hf,hs,hq'⟩ := power_zero_vacuum_coefficients M n q k r hM hq hk hr hVac
  change powerFirst n q k r=2*(w-n)/(2*w-n) at hf
  change r*powerSecond n q k r=n*((n+1)*w-2*n)/(w*(2*w-n)) at hs
  change scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r=
    vacuumResponsePolynomial n w/(w*(2*w-n)) at hq'
  have hTensor : 0<powerFirst n q k r ↔ n<w := by
    rw [hf,div_pos_iff_of_pos_right hd]
    constructor <;> intro h <;> linarith only [h]
  have hQ : 0<scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r ↔
      0<vacuumResponsePolynomial n w := by
    rw [hq',div_pos_iff_of_pos_right (mul_pos hp hd)]
  change _ ↔ n<w ∧ 0<vacuumResponsePolynomial n w
  constructor
  · rintro ⟨hF,hS,hMass⟩
    exact ⟨hTensor.1 hF,hQ.1 ((scalaron_mass_sign _ _ _ hS).1 hMass)⟩
  · rintro ⟨hT,hPoly⟩
    have hS : 0<powerSecond n q k r := by
      have hProduct : 0<r*powerSecond n q k r := by
        rw [hs]
        exact div_pos (mul_pos hn (power_scalar_second_positive_on_tensor_branch n w hn hw hT))
          (mul_pos hp hd)
      by_contra! hNonpos
      exact (not_le_of_gt hProduct) (mul_nonpos_of_nonneg_of_nonpos hr.le hNonpos)
    exact ⟨hTensor.2 hT,hS,(scalaron_mass_sign _ _ _ hS).2 (hQ.2 hPoly)⟩

theorem vacuum_response_positive_for_small_exponents (n w : ℝ)
    (hn₀ : 0<n) (hn : n≤1) (hw : 1<w) : 0<vacuumResponsePolynomial n w := by
  have hPos : 0<2*(w-1)^2 := mul_pos (by norm_num) (sq_pos_of_pos (sub_pos.mpr hw))
  have hMid : 0≤(1-n)*(n+4)*(w-1) := mul_nonneg
    (mul_nonneg (sub_nonneg.mpr hn) (by positivity)) (sub_nonneg.mpr hw.le)
  have hConst : 0≤(1-n)*(2-n) := mul_nonneg (sub_nonneg.mpr hn) (by linarith only [hn])
  unfold vacuumResponsePolynomial
  nlinarith only [hPos,hMid,hConst]

noncomputable def vacuumResponseUpperThreshold (n : ℝ) : ℝ :=
  n*((n+3)+Real.sqrt ((n-1)*(n+7)))/4

noncomputable def vacuumResponseLowerThreshold (n : ℝ) : ℝ :=
  n*((n+3)-Real.sqrt ((n-1)*(n+7)))/4

theorem vacuum_response_factor_large_exponents (n w : ℝ) (hn : 1<n) :
    vacuumResponsePolynomial n w =
      2*(w-vacuumResponseLowerThreshold n)*(w-vacuumResponseUpperThreshold n) := by
  have hNonneg : 0≤(n-1)*(n+7) := by
    exact mul_nonneg (sub_nonneg.mpr hn.le) (by linarith only [hn])
  have hSquare := Real.sq_sqrt hNonneg
  have hScaled := congrArg (fun a : ℝ => n^2*a) hSquare
  unfold vacuumResponsePolynomial vacuumResponseLowerThreshold vacuumResponseUpperThreshold
  nlinarith only [hScaled]

theorem vacuum_response_threshold_bounds (n : ℝ) (hn : 1<n) :
    vacuumResponseLowerThreshold n<n ∧ n<vacuumResponseUpperThreshold n := by
  let a := vacuumResponseLowerThreshold n
  let b := vacuumResponseUpperThreshold n
  have hab : a≤b := by
    unfold a b vacuumResponseLowerThreshold vacuumResponseUpperThreshold
    have hN : 0≤n := by linarith only [hn]
    have hs := mul_nonneg hN (Real.sqrt_nonneg ((n-1)*(n+7)))
    linarith only [hs]
  have hp : vacuumResponsePolynomial n n<0 := by
    have h : 0<n^2 := sq_pos_of_pos (by linarith only [hn])
    have hNeg := mul_neg_of_pos_of_neg h (sub_neg.mpr hn)
    unfold vacuumResponsePolynomial
    nlinarith only [hNeg]
  rw [vacuum_response_factor_large_exponents n n hn] at hp
  change 2*(n-a)*(n-b)<0 at hp
  constructor
  · by_contra! h
    have ha' : n-a≤0 := sub_nonpos.mpr h
    have hb' : n-b≤0 := sub_nonpos.mpr (h.trans hab)
    have hProduct : 0≤2*((n-a)*(n-b)) :=
      mul_nonneg (by norm_num) (mul_nonneg_of_nonpos_of_nonpos ha' hb')
    linarith only [hp,hProduct]
  · by_contra! h
    have ha' : 0≤n-a := sub_nonneg.mpr (hab.trans h)
    have hb' : 0≤n-b := sub_nonneg.mpr h
    have hProduct : 0≤2*((n-a)*(n-b)) := mul_nonneg (by norm_num) (mul_nonneg ha' hb')
    linarith only [hp,hProduct]

theorem vacuum_response_exact_large_exponent_threshold (n w : ℝ) (hn : 1<n) (hw : n<w) :
    0<vacuumResponsePolynomial n w ↔ vacuumResponseUpperThreshold n<w := by
  have hlo := (vacuum_response_threshold_bounds n hn).1.trans hw
  have hDen : 0<2*(w-vacuumResponseLowerThreshold n) := mul_pos (by norm_num) (sub_pos.mpr hlo)
  rw [vacuum_response_factor_large_exponents n w hn]
  constructor
  · intro hp
    by_contra! h
    exact (not_le_of_gt hp) (mul_nonpos_of_nonneg_of_nonpos hDen.le (sub_nonpos.mpr h))
  · intro h
    exact mul_pos hDen (sub_pos.mpr h)

theorem power_zero_vacuum_exact_stability_classification (M n q k r : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (hr : 0<r)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0) :
    (0<powerFirst n q k r ∧ 0<powerSecond n q k r ∧
      0<scalaronJordanMass (powerFirst n q k r) (powerSecond n q k r) r) ↔
    (n≤1 ∨ (1<n ∧ vacuumResponseUpperThreshold n<1+powerShape n k r)) := by
  let w := 1+powerShape n k r
  have hy : 0<powerShape n k r := by unfold powerShape; positivity
  have hw : 1<w := by unfold w; linarith only [hy]
  rw [power_zero_vacuum_stability_equivalence M n q k r hM hn hq hk hr hVac]
  change (n<w ∧ 0<vacuumResponsePolynomial n w) ↔ n≤1 ∨ (1<n ∧ vacuumResponseUpperThreshold n<w)
  constructor
  · rintro ⟨hT,hQ⟩
    rcases le_or_gt n 1 with hle | hgt
    · exact Or.inl hle
    · exact Or.inr ⟨hgt,(vacuum_response_exact_large_exponent_threshold n w hgt hT).1 hQ⟩
  · rintro (hle | ⟨hgt,hUpper⟩)
    · exact ⟨hle.trans_lt hw,vacuum_response_positive_for_small_exponents n w hn hle hw⟩
    · have hT := (vacuum_response_threshold_bounds n hgt).2.trans hUpper
      exact ⟨hT,(vacuum_response_exact_large_exponent_threshold n w hgt hT).2 hUpper⟩

theorem published_power_derivative_jet (n m2 c₁ c₂ r : ℝ)
    (hm : 0<m2) (hc₂ : 0<c₂) (hr : 0<r) :
    let F := publishedPowerAction n m2 c₁ c₂
    let q := m2*c₁/c₂
    let k := c₂/Real.exp (n*Real.log m2)
    HasDerivAt F (powerFirst n q k r) r ∧ HasDerivAt (deriv F) (powerSecond n q k r) r := by
  let F := publishedPowerAction n m2 c₁ c₂
  let q := m2*c₁/c₂
  let k := c₂/Real.exp (n*Real.log m2)
  have hk : 0<k := div_pos hc₂ (Real.exp_pos _)
  have hFirst (x : ℝ) (hx : 0<x) : HasDerivAt F (powerFirst n q k x) x := by
    have hNear : F =ᶠ[𝓝 x] powerAction n q k := by
      filter_upwards [Ioi_mem_nhds hx] with y hy
      exact published_power_action_matches n m2 c₁ c₂ y hm hc₂.ne' hy
    exact (power_action_first_derivative n q k x hk hx).congr_of_eventuallyEq hNear
  have hNear : deriv F =ᶠ[𝓝 r] powerFirst n q k := by
    filter_upwards [Ioi_mem_nhds hr] with y hy
    exact (hFirst y hy).deriv
  exact ⟨hFirst r hr,(power_action_second_derivative n q k r hk hr).congr_of_eventuallyEq hNear⟩

theorem published_power_every_curvature_with_near_einstein_tensor (M n m2 r δ : ℝ)
    (hM : 0<M) (hn : 0<n) (hm : 0<m2) (hr : 0<r) (hδ : 0<δ) :
    ∃ c₁ c₂ : ℝ, 0<c₁ ∧ 0<c₂ ∧
      let F := publishedPowerAction n m2 c₁ c₂
      stationaryVacuum M F (deriv F) r=0 ∧
      0<deriv F r ∧ 1-δ<deriv F r ∧ deriv F r≤1 ∧
      0<deriv (deriv F) r ∧
      0<scalaronJordanMass (deriv F r) (deriv (deriv F) r) r := by
  let base := (n+1)*(n+2)
  let w := base+4+n/(2*δ)
  have hBase : n^2+3*n+2=base := by unfold base; ring
  have hHead : 0<n/(2*δ) := by positivity
  have hLarge : base+4<w := lt_add_of_pos_right _ hHead
  have hW : 1<w := by linarith only [hLarge,hBase,hn,sq_nonneg n]
  have hT : n<w := by linarith only [hLarge,hBase,hn,sq_nonneg n]
  have hPositiveW : 0<w := zero_lt_one.trans hW
  have hDen : 0<2*w-n := by linarith only [hT,hPositiveW]
  have hTmp : 0<2*w-(n^2+3*n) := by linarith only [hLarge,hBase,hn,sq_nonneg n]
  have hPoly : 0<vacuumResponsePolynomial n w := by
    have hPos := mul_pos hPositiveW hTmp
    unfold vacuumResponsePolynomial
    nlinarith only [hPos,sq_nonneg n]
  let k := (w-1)/Real.exp (n*Real.log r)
  let q := r*w^2/((w-1)*(2*w-n))
  have hk : 0<k := div_pos (sub_pos.mpr hW) (Real.exp_pos _)
  have hq : 0<q := div_pos (by positivity) (mul_pos (sub_pos.mpr hW) hDen)
  have hy : powerShape n k r=w-1 := by
    unfold powerShape k
    exact div_mul_cancel₀ _ (Real.exp_pos _).ne'
  have hw : 1+powerShape n k r=w := by rw [hy]; ring
  have hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=0 := by
    apply (power_zero_vacuum_amplitude M n q k r hM hk hr (by rw [hw]; exact hDen)).2
    rw [hw,hy]
  have hRegion := (power_zero_vacuum_stability_equivalence M n q k r hM hn hq hk hr hVac).2
    (by rw [hw]; exact ⟨hT,hPoly⟩)
  have hCoeff := (power_zero_vacuum_coefficients M n q k r hM hq hk hr hVac).1
  change powerFirst n q k r=2*((1+powerShape n k r)-n)/(2*(1+powerShape n k r)-n) at hCoeff
  rw [hw] at hCoeff
  have hNearGR : powerFirst n q k r=1-n/(2*w-n) := by
    rw [hCoeff]
    field_simp [hDen.ne'] <;> ring
  have hSuppression : n/(2*w-n)<δ := by
    have hp : 0<δ*(2*(base+4)-n) := mul_pos hδ (by linarith only [hBase,hn,sq_nonneg n])
    have hWeighted : δ*(2*w-n)=δ*(2*(base+4)-n)+n := by
      unfold w
      field_simp [hδ.ne'] <;> ring
    apply (div_lt_iff₀ hDen).2
    rw [hWeighted]
    linarith only [hp]
  let c₂ := k*Real.exp (n*Real.log m2)
  let c₁ := q*c₂/m2
  have hc₂ : 0<c₂ := mul_pos hk (Real.exp_pos _)
  have hc₁ : 0<c₁ := div_pos (mul_pos hq hc₂) hm
  have hk' : c₂/Real.exp (n*Real.log m2)=k := mul_div_cancel_right₀ _ (Real.exp_pos _).ne'
  have hq' : m2*c₁/c₂=q := by
    unfold c₁
    field_simp [hm.ne',hc₂.ne'] <;> ring
  let F := publishedPowerAction n m2 c₁ c₂
  have hAction : F r=powerAction n q k r := by
    have h := published_power_action_matches n m2 c₁ c₂ r hm hc₂.ne' hr
    simpa only [hq',hk'] using h
  obtain ⟨hFirst,hSecond⟩ := published_power_derivative_jet n m2 c₁ c₂ r hm hc₂ hr
  change HasDerivAt F (powerFirst n (m2*c₁/c₂) (c₂/Real.exp (n*Real.log m2)) r) r at hFirst
  change HasDerivAt (deriv F) (powerSecond n (m2*c₁/c₂) (c₂/Real.exp (n*Real.log m2)) r) r at hSecond
  rw [hq',hk'] at hFirst hSecond
  have hFirst' : deriv F r=powerFirst n q k r := hFirst.deriv
  have hSecond' : deriv (deriv F) r=powerSecond n q k r := hSecond.deriv
  refine ⟨c₁,c₂,hc₁,hc₂,?_,?_,?_,?_,?_,?_⟩
  · change stationaryVacuum M F (deriv F) r=0
    unfold stationaryVacuum at *
    rw [hAction,hFirst']
    exact hVac
  · exact hFirst'.symm ▸ hRegion.1
  · rw [hFirst', hNearGR]
    linarith only [hSuppression]
  · rw [hFirst',hNearGR]
    exact sub_le_self _ (div_nonneg hn.le hDen.le)
  · exact hSecond'.symm ▸ hRegion.2.1
  · rw [hFirst',hSecond']
    exact hRegion.2.2

theorem power_shape_strictly_increases (n k : ℝ) (hn : 0<n) (hk : 0<k) :
    StrictMonoOn (powerShape n k) (Ioi 0) := by
  apply strictMonoOn_of_deriv_pos (convex_Ioi _)
  · exact fun r hr => (power_shape_derivative n k r hr).continuousAt.continuousWithinAt
  · intro r hr
    have hr' : 0<r := interior_subset hr
    rw [(power_shape_derivative n k r hr').deriv]
    unfold powerShape
    positivity

noncomputable def powerResponseCorrection (n y : ℝ) : ℝ :=
  y*((n+2)*y+2-n)/(1+y)^3

theorem power_response_numerator_exact (n q k r : ℝ) (hk : 0<k) (hr : 0<r) :
    scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r =
      1-(q*n/r)*powerResponseCorrection n (powerShape n k r) := by
  let y := powerShape n k r
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<1+y := by positivity
  unfold scalaronNumerator powerFirst powerSecond powerResponseCorrection
  change 1-q*n*y/(r*(1+y)^2) -
    r*(q*n*y*((n+1)*(1+y)-2*n)/(r^2*(1+y)^3)) =
    1-q*n/r*(y*((n+2)*y+2-n)/(1+y)^3)
  field_simp [hr.ne',hw.ne'] <;> ring

theorem power_response_correction_derivative (n y : ℝ) (hy : 0<y) :
    HasDerivAt (powerResponseCorrection n) ( (-(n+2)*y^2+4*n*y+2-n)/(1+y)^4 ) y := by
  have hi : HasDerivAt (fun x : ℝ => x) 1 y := hasDerivAt_id y
  have hOne : HasDerivAt (fun x : ℝ => 1+x) 1 y := by
    have h := (hasDerivAt_const y (1:ℝ)).add hi
    rw [zero_add] at h
    exact h
  have hNumerator := hi.mul (((hi.const_mul (n+2)).add_const 2).sub_const n)
  have hDen : ((fun x : ℝ => 1+x)^3) y≠0 := by
    rw [Pi.pow_apply]
    exact pow_ne_zero 3 (show 0<1+y by positivity).ne'
  convert hNumerator.div (hOne.pow 3) hDen using 1
  · funext x
    simp only [powerResponseCorrection,Pi.div_apply,Pi.mul_apply,Pi.pow_apply]
  · simp only [Pi.pow_apply]
    norm_num
    field_simp [(show 0<1+y by positivity).ne'] <;> ring

theorem power_response_correction_nonnegative (n y : ℝ) (hn : 0<n) (hy : 4≤y) :
    0≤powerResponseCorrection n y := by
  unfold powerResponseCorrection
  have ha : 0≤(n+2)*(y-1) := mul_nonneg (by positivity) (by linarith only [hy])
  have hb : 0≤(n+2)*y+2-n := by linarith only [ha]
  exact div_nonneg (mul_nonneg (by linarith only [hy]) hb)
    (pow_nonneg (by linarith only [hy]) 3)

theorem power_response_correction_antitone (n : ℝ) (hn : 0<n) :
    AntitoneOn (powerResponseCorrection n) (Ici 4) := by
  have h (y : ℝ) (hy : y∈Ici (4:ℝ)) :
      HasDerivAt (powerResponseCorrection n) ((-(n+2)*y^2+4*n*y+2-n)/(1+y)^4) y :=
    power_response_correction_derivative n y (by have h4 : 4≤y := hy; linarith only [h4])
  apply antitoneOn_of_deriv_nonpos (convex_Ici _)
  · exact fun y hy => (h y hy).continuousAt.continuousWithinAt
  · exact fun y hy => (h y (interior_subset hy)).differentiableAt.differentiableWithinAt
  · intro y hy
    have hy' : y∈Ici (4:ℝ) := interior_subset hy
    have hy₀ : 4≤y := hy'
    have hyPos : 0<y := by linarith only [hy₀]
    have hNeg := mul_nonneg (mul_nonneg hn.le hyPos.le) (sub_nonneg.mpr hy₀)
    have hSquare := pow_le_pow_left₀ (by norm_num : (0:ℝ)≤4) hy₀ 2
    rw [(h y hy').deriv]
    exact div_nonpos_of_nonpos_of_nonneg (by nlinarith only [hNeg,hSquare,hn]) (by positivity)

theorem large_power_stationary_response_numerator_nondecreasing (n q k a r : ℝ)
    (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a) (har : a≤r)
    (hShape : 4≤powerShape n k a) :
    scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a≤
      scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r := by
  have hr : 0<r := ha.trans_le har
  have hStep := (power_shape_strictly_increases n k hn hk).monotoneOn
    (show a∈Ioi (0:ℝ) from ha) (show r∈Ioi (0:ℝ) from hr) har
  have hShapeR := hShape.trans hStep
  have hCurve := power_response_correction_antitone n hn
    (show powerShape n k a∈Ici (4:ℝ) from hShape)
    (show powerShape n k r∈Ici (4:ℝ) from hShapeR) hStep
  have hSize : q*n/r≤q*n/a := div_le_div_of_nonneg_left (by positivity) ha har
  have hProduct : (q*n/r)*powerResponseCorrection n (powerShape n k r)≤
      (q*n/a)*powerResponseCorrection n (powerShape n k a) := by
    calc
      _ ≤ (q*n/a)*powerResponseCorrection n (powerShape n k r) :=
        mul_le_mul_of_nonneg_right hSize (power_response_correction_nonnegative n _ hn hShapeR)
      _ ≤ _ := mul_le_mul_of_nonneg_left hCurve (by positivity)
  rw [power_response_numerator_exact n q k a hk ha,power_response_numerator_exact n q k r hk hr]
  linarith only [hProduct]

theorem large_power_positive_derivative_jet (n q k a r : ℝ)
    (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a) (har : a≤r)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a) :
    0<powerFirst n q k r ∧ 0<powerSecond n q k r ∧
      0<scalaronNumerator (powerFirst n q k r) (powerSecond n q k r) r ∧
      powerFirst n q k r≤1 := by
  have hr : 0<r := ha.trans_le har
  have hStep := (power_shape_strictly_increases n k hn hk).monotoneOn
    (show a∈Ioi (0:ℝ) from ha) (show r∈Ioi (0:ℝ) from hr) har
  have hShapeR := hShape.trans hStep
  have hQ' := hQ.trans_le (large_power_stationary_response_numerator_nondecreasing n q k a r hn hq hk ha har hShape)
  have hSecond : 0<powerSecond n q k r := by
    let y := powerShape n k r
    have hy : 0<y := by
      have h : 4≤y := hShapeR
      linarith only [h]
    have hb : 0<(n+1)*(y-1) := mul_pos (by positivity) (by have h : 4≤y := hShapeR; linarith only [h])
    have hb' : 0<(n+1)*(1+y)-2*n := by linarith only [hb]
    change 0<q*n*y*((n+1)*(1+y)-2*n)/(r^2*(1+y)^3)
    exact div_pos (mul_pos (by positivity) hb') (by positivity)
  have hFirst : 0<powerFirst n q k r := by
    unfold scalaronNumerator at hQ'
    linarith only [hQ',mul_pos hr hSecond]
  have hfUpper : powerFirst n q k r≤1 := by
    unfold powerFirst powerShape
    exact sub_le_self _ (by positivity)
  exact ⟨hFirst,hSecond,hQ',hfUpper⟩

theorem power_stationary_vacuum_grows_at_least_linearly (M n q k r : ℝ)
    (hn : 0<n) (hq : 0<q) (hk : 0<k) (hr : 0<r) :
    (M^2/4)*(r-2*q)≤stationaryVacuum M (powerAction n q k) (powerFirst n q k) r := by
  let y := powerShape n k r
  let w := 1+y
  have hy : 0<y := by unfold y powerShape; positivity
  have hw : 0<w := by unfold w; positivity
  have hYW : y≤w := by unfold w; linarith
  have hTerm : q*y*(2*w-n)/w^2≤2*q := by
    apply (div_le_iff₀ (sq_pos_of_pos hw)).2
    calc
      _ ≤ q*y*(2*w) :=
        mul_le_mul_of_nonneg_left (sub_le_self _ hn.le) (mul_nonneg hq.le hy.le)
      _ = (2*q*w)*y := by ring
      _ ≤ (2*q*w)*w := mul_le_mul_of_nonneg_left hYW (by positivity)
      _ = _ := by ring
  rw [power_stationary_vacuum_exact M n q k r hk hr]
  exact mul_le_mul_of_nonneg_left (sub_le_sub_left hTerm r) (by positivity)

theorem large_power_stationary_map_strict_mono (M n q k a b : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a) :
    StrictMonoOn (stationaryVacuum M (powerAction n q k) (powerFirst n q k)) (Icc a b) := by
  apply stable_branch_stationary_vacuum_strict_mono M a b (powerAction n q k)
    (powerFirst n q k) (powerSecond n q k) hM
  · exact fun r hr => power_action_first_derivative n q k r hk (ha.trans_le hr.1)
  · exact fun r hr => power_action_second_derivative n q k r hk (ha.trans_le hr.1)
  · exact fun r hr => hQ.trans_le
      (large_power_stationary_response_numerator_nondecreasing n q k a r hn hq hk ha hr.1 hShape)

theorem large_power_stationary_ray_has_unique_response (M n q k a V : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a)
    (hVac : stationaryVacuum M (powerAction n q k) (powerFirst n q k) a≤V) :
    ∃! r, a≤r ∧ stationaryVacuum M (powerAction n q k) (powerFirst n q k) r=V := by
  let F := stationaryVacuum M (powerAction n q k) (powerFirst n q k)
  let b := max a (2*q+4*V/M^2)
  have hb : a≤b := le_max_left _ _
  have hEnd : 2*q+4*V/M^2≤b := le_max_right _ _
  have hUpper : V≤F b := by
    calc
      _ = (M^2/4)*(4*V/M^2) := by field_simp [hM.ne'] <;> ring
      _ ≤ (M^2/4)*(b-2*q) :=
        mul_le_mul_of_nonneg_left (by linarith only [hEnd]) (by positivity)
      _ ≤ F b := power_stationary_vacuum_grows_at_least_linearly M n q k b hn hq hk (ha.trans_le hb)
  have hContinues : ContinuousOn F (Icc a b) := by
    intro r hr
    have ht : 0<r := ha.trans_le hr.1
    exact (stationary_vacuum_derivative M r (powerSecond n q k r) (powerAction n q k) (powerFirst n q k)
      (power_action_first_derivative n q k r hk ht)
      (power_action_second_derivative n q k r hk ht)).continuousAt.continuousWithinAt
  obtain ⟨r,hr,hEq⟩ := intermediate_value_Icc hb hContinues (show V∈Icc (F a) (F b) from ⟨hVac,hUpper⟩)
  refine ⟨r,⟨hr.1,hEq⟩,?_⟩
  rintro s ⟨hs,hEqS⟩
  have hVal : F s=V := hEqS
  have hMono : StrictMonoOn F (Icc a (max r s)) :=
    large_power_stationary_map_strict_mono M n q k a _ hM hn hq hk ha hShape hQ
  exact hMono.injOn ⟨hs,le_max_right _ _⟩ ⟨hr.1,le_max_left _ _⟩ (hVal.trans hEq.symm)

theorem large_power_positive_vacuum_shift_transmits (M n q k a b Δ : ℝ)
    (hM : 0<M) (hn : 0<n) (hq : 0<q) (hk : 0<k) (ha : 0<a) (hb : a≤b)
    (hShape : 4≤powerShape n k a)
    (hQ : 0<scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a) (hΔ : 0<Δ)
    (hShift : stationaryVacuum M (powerAction n q k) (powerFirst n q k) b -
      stationaryVacuum M (powerAction n q k) (powerFirst n q k) a=Δ) :
    a<b ∧ Δ≤einsteinDensity M b-einsteinDensity M a ∧
      einsteinDensity M b-einsteinDensity M a≤
        Δ/scalaronNumerator (powerFirst n q k a) (powerSecond n q k a) a := by
  have hOrder : a<b := by
    rcases lt_or_eq_of_le hb with h | h
    · exact h
    · rw [←h,sub_self] at hShift
      linarith only [hShift,hΔ]
  let F := powerAction n q k
  let D := powerFirst n q k
  let S := powerSecond n q k
  let Q := scalaronNumerator (D a) (S a) a
  have hQ0 : 0<Q := hQ
  have hF (r : ℝ) (hr : r∈Icc a b) : HasDerivAt F (D r) r :=
    power_action_first_derivative n q k r hk (ha.trans_le hr.1)
  have hD (r : ℝ) (hr : r∈Icc a b) : HasDerivAt D (S r) r :=
    power_action_second_derivative n q k r hk (ha.trans_le hr.1)
  have hSigns (r : ℝ) (hr : r∈Icc a b) : 0<S r ∧ D r≤1 := by
    have h := large_power_positive_derivative_jet n q k a r hn hq hk ha hr.1 hShape hQ
    exact ⟨h.2.1,h.2.2.2⟩
  have hShift' : stationaryVacuum M F D b-stationaryVacuum M F D a=Δ := hShift
  have hLow := stationary_finite_shift_no_screening M a b Δ F D S ha.le hb hF hD
    (fun r hr => (hSigns r hr).2) (fun r hr => (hSigns r hr).1.le) hShift'
  let gap := fun r => stationaryVacuum M F D r-Q*einsteinDensity M r
  have hEin (r : ℝ) : HasDerivAt (einsteinDensity M) (M^2/4) r := by
    have hi : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
    convert hi.const_mul (M^2/4) using 1
    · funext x
      unfold einsteinDensity
      ring
    · simp
  have hGap (r : ℝ) (hr : r∈Icc a b) :
      HasDerivAt gap (M^2*scalaronNumerator (D r) (S r) r/4-Q*(M^2/4)) r :=
    (stationary_vacuum_derivative M r (S r) F D (hF r hr) (hD r hr)).sub ((hEin r).const_mul Q)
  have hMono : MonotoneOn gap (Icc a b) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
    · exact fun r hr => (hGap r hr).continuousAt.continuousWithinAt
    · exact fun r hr => (hGap r (interior_subset hr)).differentiableAt.differentiableWithinAt
    · intro r hr
      have hr' : r∈Icc a b := interior_subset hr
      have hNum : Q≤scalaronNumerator (D r) (S r) r :=
        large_power_stationary_response_numerator_nondecreasing n q k a r hn hq hk ha hr'.1 hShape
      have hScaled := mul_le_mul_of_nonneg_left hNum (sq_nonneg M)
      rw [(hGap r hr').deriv]
      linarith only [hScaled]
  have hs := hMono (show a∈Icc a b from ⟨le_refl _,hb⟩) (show b∈Icc a b from ⟨hb,le_refl _⟩) hb
  unfold gap at hs
  refine ⟨hOrder,hLow,?_⟩
  change einsteinDensity M b-einsteinDensity M a≤Δ/Q
  apply (le_div_iff₀ hQ0).2
  linarith only [hs,hShift']

end ImaginedCosmos.Census.MetricFR
