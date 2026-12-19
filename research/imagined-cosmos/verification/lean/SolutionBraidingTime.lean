import SolutionBraidingPhase
import Mathlib.Analysis.Calculus.DSlope
import Mathlib.Analysis.Calculus.Deriv.Inverse
import Mathlib.Analysis.Calculus.Deriv.Slope
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.BraidingTime

open Filter Set
open scoped Topology
open Braiding BraidingStability BraidingThreshold BraidingPhase

noncomputable def normalizedExcess (e s : ℝ) : ℝ :=
  e * Real.exp (-s)

noncomputable def clockDensity (h e : ℝ) (z : ℝ → ℝ) (s : ℝ) : ℝ :=
  let x := normalizedExcess e s
  (1 + e - 2 * x) / (3 * h * (1 + e - x * Real.exp (-(z x))))

noncomputable def properClock (h e : ℝ) (z : ℝ → ℝ) (s : ℝ) : ℝ :=
  ∫ v in 0..s, clockDensity h e z v

def InRootBand (e : ℝ) (z : ℝ → ℝ) : Prop :=
  ∀ x ∈ Icc 0 e, z x ∈ Icc (-Real.log (1 + e - x)) 0


open MeasureTheory

private theorem excess_mem (e s : ℝ) (he : 0 < e) (hs : 0 ≤ s) :
    0 < normalizedExcess e s ∧ normalizedExcess e s ≤ e := by
  unfold normalizedExcess
  have hExp : Real.exp (-s) ≤ 1 := by
    rw [← Real.exp_zero]
    exact Real.exp_le_exp.mpr (neg_nonpos.mpr hs)
  exact ⟨mul_pos he (Real.exp_pos _),
    by simpa using mul_le_mul_of_nonneg_left hExp he.le⟩

private theorem momentum_cap (e x z : ℝ) (he1 : e < 1)
    (hx : x ∈ Icc 0 e) (hz : z ∈ Icc (-Real.log (1+e-x)) 0) :
    x * Real.exp (-z) ≤ e := by
  have hArg : 0 < 1+e-x := by linarith [hx.2]
  have hp : Real.exp (-z) ≤ 1+e-x := by
    calc
      _ ≤ Real.exp (Real.log (1+e-x)) := Real.exp_le_exp.mpr (by linarith [hz.1])
      _ = _ := Real.exp_log hArg
  nlinarith only [mul_le_mul_of_nonneg_left hp hx.1,
    mul_nonneg (sub_nonneg.mpr hx.2) (show 0≤1-x by linarith [hx.2])]

private theorem continuous_of_distance_bound (f : ℝ → ℝ) (K : ℝ) (hK : 0 < K)
    (hDist : ∀ a ∈ Ici 0, ∀ b ∈ Ici 0, |f b - f a| ≤ K * |b - a|) :
    ContinuousOn f (Ici 0) := by
  rw [Metric.continuousOn_iff]
  intro a ha ε hε
  refine ⟨ε/K,div_pos hε hK,?_⟩
  intro b hb hNear
  rw [Real.dist_eq] at hNear ⊢
  have hProduct := (lt_div_iff₀ hK).1 hNear
  exact (hDist a ha b hb).trans_lt (by simpa only [mul_comm] using hProduct)

private theorem abs_clock_bounds (f : ℝ → ℝ) (l L : ℝ) (hl : 0 < l)
    (h : ∀ a b, 0 ≤ a → a ≤ b → l*(b-a) ≤ f b-f a ∧ f b-f a ≤ L*(b-a))
    (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    l*|b-a| ≤ |f b-f a| ∧ |f b-f a| ≤ L*|b-a| := by
  have hAsc (v w : ℝ) (hv : 0 ≤ v) (hle : v ≤ w) :
      l*|w-v| ≤ |f w-f v| ∧ |f w-f v| ≤ L*|w-v| := by
    have hBound := h v w hv hle
    have hPos := (mul_nonneg hl.le (sub_nonneg.mpr hle)).trans hBound.1
    rw [abs_of_nonneg hPos, abs_of_nonneg (sub_nonneg.mpr hle)]
    exact hBound
  rcases le_total a b with hle | hge
  · exact hAsc a b ha hle
  · rw [abs_sub_comm b a, abs_sub_comm (f b) (f a)]
    exact hAsc b a hb hge

theorem selected_root_derivative (e x : ℝ) (z : ℝ → ℝ) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e))
    (hZero : ∀ y ∈ Icc 0 e, phaseConstraint e y (z y) = 0) (hx : x ∈ Ioo 0 e) :
    HasDerivAt z ((1 - e + 2 * x - Real.exp (-(z x))) /
      (1 + e - x * Real.exp (-(z x)))) x := by
  classical
  let p : ℝ → ℝ := fun w => Real.exp (-w)
  have hp (w : ℝ) : HasDerivAt p (-p w) w := by
    have h := (Real.hasDerivAt_exp (-w)).comp w (hasDerivAt_id w).neg
    simpa [p, Function.comp_def] using h
  have hxMem : x ∈ Icc 0 e := ⟨hx.1.le,hx.2.le⟩
  have hxNhd : Icc 0 e ∈ 𝓝 x := Icc_mem_nhds hx.1 hx.2
  have hzC := hCont.continuousAt hxNhd
  have hExp : p (z x) ≤ 1+e-x := by
    have hArg : 0 < 1+e-x := by linarith [hx.2]
    calc
      _ ≤ Real.exp (Real.log (1+e-x)) :=
        Real.exp_le_exp.mpr (by linarith [(hz x hxMem).1])
      _ = _ := Real.exp_log hArg
  have hProduct : x*p (z x) ≤ e := by
    nlinarith only [mul_le_mul_of_nonneg_left hExp hx.1.le,
      mul_nonneg (sub_nonneg.mpr hx.2.le) (show 0≤1-x by linarith [hx.2])]
  let denom : ℝ → ℝ := fun y => 1+e+x*dslope p (z x) (z y)
  let num : ℝ → ℝ := fun y => 1-e+x+y-p (z y)
  have hDenomAt : denom x = 1+e-x*p (z x) := by
    rw [show denom x = 1+e+x*dslope p (z x) (z x) from rfl, dslope_same, (hp (z x)).deriv]
    ring
  have hDenomNonzero : denom x ≠ 0 := by rw [hDenomAt]; linarith
  have hSlopeC := (continuousAt_dslope_same.mpr (hp (z x)).differentiableAt).comp hzC
  have hDenomC : ContinuousAt denom x :=
    continuousAt_const.add (continuousAt_const.mul hSlopeC)
  have hPX : ContinuousAt (fun y => p (z y)) x := (hp (z x)).continuousAt.comp hzC
  have hNumC : ContinuousAt num x := (continuousAt_const.add continuousAt_id).sub hPX
  have hContinuous := hNumC.div hDenomC hDenomNonzero
  have hDenomNear : ∀ᶠ y in 𝓝 x, denom y ≠ 0 :=
    hDenomC (isOpen_ne.mem_nhds hDenomNonzero)
  have hFormula : ∀ᶠ y in 𝓝[≠] x, slope z x y = num y / denom y := by
    filter_upwards [mem_nhdsWithin_of_mem_nhds hxNhd, self_mem_nhdsWithin,
      hDenomNear.filter_mono nhdsWithin_le_nhds] with y hy hyNe hyDen
    have hDelta : (z y-z x)*dslope p (z x) (z y) = p (z y)-p (z x) := by
      simpa only [smul_eq_mul] using sub_smul_dslope p (z x) (z y)
    have hCross : (z y-z x)*denom y = (y-x)*num y := by
      calc
        _ = (1+e)*(z y-z x)+x*((z y-z x)*dslope p (z x) (z y)) := by unfold denom; ring
        _ = (1+e)*(z y-z x)+x*(p (z y)-p (z x)) := by rw [hDelta]
        _ = _ := by
          have ht := hZero x hxMem
          have hu := hZero y hy
          change x*p (z x)+(1+e)*z x-x*(1-e+x)=0 at ht
          change y*p (z y)+(1+e)*z y-y*(1-e+y)=0 at hu
          unfold num
          nlinarith only [ht,hu]
    rw [slope_def_field]
    apply (div_eq_div_iff (sub_ne_zero.mpr hyNe) hyDen).2
    linarith only [hCross]
  apply hasDerivAt_iff_tendsto_slope.mpr
  have hFlip : ∀ᶠ y in 𝓝[≠] x, num y / denom y = slope z x y := by
    filter_upwards [hFormula] with y hy
    exact hy.symm
  have hConv : Tendsto (slope z x) (𝓝[≠] x) (𝓝 (num x/denom x)) :=
    (hContinuous.mono_left nhdsWithin_le_nhds).congr' hFlip
  have hNumAt : num x = 1-e+2*x-p (z x) := by unfold num; ring
  rw [hDenomAt,hNumAt] at hConv
  simpa [p] using hConv

theorem clock_density_regular (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e)) :
    ContinuousOn (clockDensity h e z) (Ici 0) ∧
      ∀ s ∈ Ici 0, (1 - e) / (3 * h * (1 + e)) ≤ clockDensity h e z s ∧
        clockDensity h e z s ≤ (1 + e) / (3 * h) := by
  let x := normalizedExcess e
  let p := fun s : ℝ => Real.exp (-(z (x s)))
  have hb : 0 < 1+e := by linarith
  have hx (s : ℝ) (hs : s ∈ Ici 0) : x s ∈ Icc 0 e := by
    have h := excess_mem e s he hs
    exact ⟨h.1.le,h.2⟩
  have hxC : ContinuousOn x (Ici 0) := by
    change ContinuousOn (fun s : ℝ => e * Real.exp (-s)) (Ici 0)
    apply Continuous.continuousOn
    fun_prop
  have hpC : ContinuousOn p (Ici 0) :=
    Real.continuous_exp.comp_continuousOn (hCont.comp hxC hx).neg
  have hvC : ContinuousOn (fun s => x s * p s) (Ici 0) := hxC.mul hpC
  have hFactor (s : ℝ) (hs : s ∈ Ici 0) : 1 ≤ 1+e-x s*p s := by
    have h := momentum_cap e (x s) (z (x s)) he1 (hx s hs) (hz (x s) (hx s hs))
    change x s * p s ≤ e at h
    linarith
  have hDenom (s : ℝ) (hs : s ∈ Ici 0) : 0 < 3*h*(1+e-x s*p s) :=
    mul_pos (by positivity) (lt_of_lt_of_le zero_lt_one (hFactor s hs))
  refine ⟨?_,?_⟩
  · exact (continuousOn_const.sub (continuousOn_const.mul hxC)).div
      (continuousOn_const.mul (continuousOn_const.sub hvC))
      (fun s hs => (hDenom s hs).ne')
  · intro s hs
    change (1-e)/(3*h*(1+e)) ≤ (1+e-2*x s)/(3*h*(1+e-x s*p s)) ∧
      (1+e-2*x s)/(3*h*(1+e-x s*p s)) ≤ (1+e)/(3*h)
    have hNonneg : 0 ≤ x s*p s := mul_nonneg (hx s hs).1 (Real.exp_pos _).le
    have hLeft : 1-e ≤ 1+e-2*x s := by linarith [(hx s hs).2]
    have hRight : 1+e-2*x s ≤ 1+e := by linarith [(hx s hs).1]
    constructor
    · calc
        _ ≤ (1-e)/(3*h*(1+e-x s*p s)) :=
          div_le_div_of_nonneg_left (sub_nonneg.mpr he1.le) (hDenom s hs)
            (mul_le_mul_of_nonneg_left (by linarith) (by positivity))
        _ ≤ _ := div_le_div_of_nonneg_right hLeft (hDenom s hs).le
    · calc
        _ ≤ (1+e)/(3*h*(1+e-x s*p s)) :=
          div_le_div_of_nonneg_right hRight (hDenom s hs).le
        _ ≤ _ := div_le_div_of_nonneg_left hb.le (by positivity)
          (by simpa using mul_le_mul_of_nonneg_left (hFactor s hs) (by positivity : 0 ≤ 3*h))

theorem clock_integral_control (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e)) :
    (∀ s > 0, HasDerivAt (properClock h e z) (clockDensity h e z s) s) ∧
      ∀ a b, 0 ≤ a → a ≤ b →
        ((1 - e) / (3 * h * (1 + e))) * (b - a) ≤ properClock h e z b - properClock h e z a ∧
        properClock h e z b - properClock h e z a ≤ ((1 + e) / (3 * h)) * (b - a) := by
  obtain ⟨hC,hBound⟩ := clock_density_regular h e z hh he he1 hz hCont
  have hInt (a b : ℝ) (ha : 0 ≤ a) (hab : a ≤ b) :
      IntervalIntegrable (clockDensity h e z) volume a b := by
    have hSubset : Icc a b ⊆ Ici 0 := fun _ hy => ha.trans hy.1
    exact (hC.mono hSubset).intervalIntegrable_of_Icc hab
  refine ⟨?_,?_⟩
  · intro s hs
    have hn : Ici (0 : ℝ) ∈ 𝓝 s := Ici_mem_nhds hs
    have hOpen : ContinuousOn (clockDensity h e z) (Ioi 0) :=
      hC.mono Ioi_subset_Ici_self
    exact intervalIntegral.integral_hasDerivAt_right (hInt 0 s le_rfl hs.le)
      (ContinuousOn.stronglyMeasurableAtFilter isOpen_Ioi hOpen s hs) (hC.continuousAt hn)
  · intro a b ha hab
    let l := (1-e)/(3*h*(1+e))
    let L := (1+e)/(3*h)
    let d := clockDensity h e z
    have hAB := hInt a b ha hab
    have hAdd : properClock h e z a + (∫ x in a..b, d x) = properClock h e z b :=
      intervalIntegral.integral_add_adjacent_intervals (hInt 0 a le_rfl ha) hAB
    have hLo : (∫ _ in a..b, l) ≤ ∫ x in a..b, d x :=
      intervalIntegral.integral_mono_on hab intervalIntegrable_const hAB
        (fun s hs => (hBound s (ha.trans hs.1)).1)
    have hHi : (∫ x in a..b, d x) ≤ ∫ _ in a..b, L :=
      intervalIntegral.integral_mono_on hab hAB intervalIntegrable_const
        (fun s hs => (hBound s (ha.trans hs.1)).2)
    rw [intervalIntegral.integral_const,smul_eq_mul,mul_comm (b-a)] at hLo
    rw [intervalIntegral.integral_const,smul_eq_mul,mul_comm (b-a)] at hHi
    change l*(b-a) ≤ properClock h e z b-properClock h e z a ∧
      properClock h e z b-properClock h e z a ≤ L*(b-a)
    constructor <;> linarith only [hAdd,hLo,hHi]

theorem clock_inverse (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1)
    (hz : InRootBand e z) (hCont : ContinuousOn z (Icc 0 e)) :
    ∃ s : ℝ → ℝ,
      ContinuousOn s (Ici 0) ∧ StrictMonoOn s (Ici 0) ∧ s 0 = 0 ∧
      (∀ t ≥ 0, 0 ≤ s t ∧ properClock h e z (s t) = t) ∧
      (∀ t > 0, HasDerivAt s (clockDensity h e z (s t))⁻¹ t) ∧
      Tendsto s atTop atTop := by
  classical
  let l := (1-e)/(3*h*(1+e))
  let L := (1+e)/(3*h)
  let T := properClock h e z
  have hl : 0 < l := by dsimp [l]; exact div_pos (sub_pos.mpr he1) (by positivity)
  have hL : 0 < L := by dsimp [L]; positivity
  obtain ⟨hDerivative,hBounds⟩ := clock_integral_control h e z hh he he1 hz hCont
  have hT0 : T 0 = 0 := by simp [T,properClock]
  have hTAbs (v w : ℝ) (hv : 0 ≤ v) (hw : 0 ≤ w) :
      l*|w-v| ≤ |T w-T v| ∧ |T w-T v| ≤ L*|w-v| :=
    abs_clock_bounds T l L hl hBounds v w hv hw
  have hTC : ContinuousOn T (Ici 0) :=
    continuous_of_distance_bound T L hL (fun a ha b hb => (hTAbs a b ha hb).2)
  have hTM : StrictMonoOn T (Ici 0) := by
    intro a ha b hb hab
    have hLower := (hBounds a b ha hab.le).1
    exact sub_pos.mp ((mul_pos hl (sub_pos.mpr hab)).trans_le hLower)
  have hReach (t : ℝ) (ht : 0 ≤ t) : ∃ v ∈ Ici 0, T v = t := by
    let v := t/l+1
    have hv : 0 ≤ v := by dsimp [v]; positivity
    have hLarge := (hBounds 0 v le_rfl hv).1
    change l*(v-0) ≤ T v-T 0 at hLarge
    rw [sub_zero,hT0,sub_zero] at hLarge
    have hV : l*v = t+l := by dsimp [v]; field_simp [hl.ne'] <;> ring
    have hAt : T 0 ≤ t ∧ t ≤ T v := by
      rw [hT0]
      exact ⟨ht,by linarith only [hLarge,hV,hl]⟩
    obtain ⟨w,hw,hEq⟩ := intermediate_value_Icc hv
      (hTC.mono (fun _ hs => hs.1)) (show t ∈ Icc (T 0) (T v) from hAt)
    exact ⟨w,hw.1,hEq⟩
  let S : ℝ → ℝ := fun t => if ht : 0 ≤ t then Classical.choose (hReach t ht) else 0
  have hS (t : ℝ) (ht : 0 ≤ t) : 0 ≤ S t ∧ T (S t) = t := by
    simp only [S,dite_eq_left ht]
    exact Classical.choose_spec (hReach t ht)
  have hS0 : S 0 = 0 := by
    have h := hS 0 le_rfl
    by_contra hNe
    have hGt := hTM (show (0 : ℝ) ∈ Ici 0 from by simp) (show S 0 ∈ Ici 0 from h.1)
      (lt_of_le_of_ne h.1 (Ne.symm hNe))
    linarith only [hGt,hT0,h.2]
  have hSM : StrictMonoOn S (Ici 0) := by
    intro a ha b hb hab
    by_contra! hOrder
    have hLess := hTM.monotoneOn (show S b ∈ Ici 0 from (hS b hb).1)
      (show S a ∈ Ici 0 from (hS a ha).1) hOrder
    rw [(hS b hb).2,(hS a ha).2] at hLess
    exact (not_le_of_gt hab) hLess
  have hSC : ContinuousOn S (Ici 0) := by
    apply continuous_of_distance_bound S (1/l) (by positivity)
    intro a ha b hb
    have hd := (hTAbs (S a) (S b) (hS a ha).1 (hS b hb).1).1
    rw [(hS a ha).2,(hS b hb).2] at hd
    have hEq : (1/l)*|b-a| = |b-a|/l := by ring
    rw [hEq]
    apply (le_div_iff₀ hl).2
    simpa only [mul_comm] using hd
  refine ⟨S,hSC,hSM,hS0,hS,?_,?_⟩
  · intro t ht
    have hPos : 0 < S t := by
      have h := hSM (show (0 : ℝ) ∈ Ici 0 from by simp)
        (show t ∈ Ici 0 from ht.le) ht
      rwa [hS0] at h
    have hClock := (clock_density_regular h e z hh he he1 hz hCont).2 (S t) hPos.le
    have hPositive : 0 < clockDensity h e z (S t) := hl.trans_le hClock.1
    have hLocal : ∀ᶠ y in 𝓝 t, T (S y) = y := by
      filter_upwards [Ici_mem_nhds ht] with y hy
      exact (hS y hy).2
    exact HasDerivAt.of_local_left_inverse (hSC.continuousAt (Ici_mem_nhds ht))
      (hDerivative (S t) hPos) hPositive.ne' hLocal
  · apply tendsto_atTop.2
    intro v
    filter_upwards [eventually_ge_atTop (max (L*v) 0)] with t ht
    have hNonneg : 0 ≤ t := (le_max_right _ _).trans ht
    have hUpper := (hBounds 0 (S t) le_rfl (hS t hNonneg).1).2
    change T (S t)-T 0 ≤ L*(S t-0) at hUpper
    rw [(hS t hNonneg).2,hT0,sub_zero,sub_zero] at hUpper
    have hLe : L*v ≤ L*S t := (le_max_left _ _).trans (ht.trans hUpper)
    by_contra! hGt
    exact (not_le_of_gt (mul_lt_mul_of_pos_left hGt hL)) hLe

/-- A forward history in the one-dust-fluid sector of the supplied FLRW equations. -/
theorem connecting_dust_history (h e rho : ℝ) (hh : 0 < h) (he : 0 < e) (he1 : e < 1) :
    let a := alpha h (h * (1 + e))
    let u0 := velocity h (h * (1 + e)) rho
    ∃ H u m : ℝ → ℝ,
      ContinuousOn H (Ici 0) ∧ ContinuousOn u (Ici 0) ∧ ContinuousOn m (Ici 0) ∧
      H 0 = h * (1 + e) ∧ u 0 = u0 ∧ m 0 = 3 * h ^ 2 * e ∧
      Tendsto H atTop (𝓝 h) ∧ Tendsto u atTop (𝓝 u0) ∧ Tendsto m atTop (𝓝 0) ∧
      ∀ t > 0, h < H t ∧ H t < h * (1 + e) ∧ 0 < u t ∧ 0 < m t ∧
        3 * (H t) ^ 2 = rho + m t - logK a 0 (u t) + (u t) * scalarCurrent a 0 h (H t) (u t) ∧
        HasDerivAt m (-3 * H t * m t) t ∧
        HasDerivAt (fun t => scalarCurrent a 0 h (H t) (u t))
          (-3 * H t * scalarCurrent a 0 h (H t) (u t)) t ∧
        ∃ dH du, HasDerivAt H dH t ∧ HasDerivAt u du t ∧
          -2 * dH = m t + (u t) * scalarCurrent a 0 h (H t) (u t) -
            2 * braidingStrength a h (u t) * du ∧
          0 < offKinetic a 0 h (H t) (u t) ∧ 0 < offGradient a 0 h (H t) (u t) du ∧
          0 < mixingFactor a h (H t) (u t) ∧ m t / (3 * (H t) ^ 2) < 1 / 3 := by
  dsimp only
  obtain ⟨z,hRoots,hZC,hZ0,hZE⟩ := continuous_phase_branch e he he1
  have hz : InRootBand e z := fun x hx => (hRoots x hx).1
  have hZero (x : ℝ) (hx : x ∈ Icc 0 e) : phaseConstraint e x (z x) = 0 :=
    (hRoots x hx).2
  obtain ⟨s,hSC,hSM,hS0,hS,hSD,hST⟩ := clock_inverse h e z hh he he1 hz hZC
  let a := alpha h (h*(1+e))
  let u0 := velocity h (h*(1+e)) rho
  let X := fun t => normalizedExcess e (s t)
  let Z := fun t => z (X t)
  let H := fun t => h*(1+X t)
  let u := fun t => u0*Real.exp (Z t)
  let m := fun t => phaseMatter h (X t) (Z t)
  have hu0 : 0 < u0 := Real.exp_pos _
  have hX (t : ℝ) (ht : 0 ≤ t) : 0 < X t ∧ X t ≤ e :=
    excess_mem e (s t) he (hS t ht).1
  have hXBand (t : ℝ) (ht : 0 ≤ t) : X t ∈ Icc 0 e :=
    ⟨(hX t ht).1.le,(hX t ht).2⟩
  have hXC : ContinuousOn X (Ici 0) := by
    have hc : Continuous (normalizedExcess e) := by unfold normalizedExcess; fun_prop
    exact hc.comp_continuousOn hSC
  have hZCont : ContinuousOn Z (Ici 0) := hZC.comp hXC hXBand
  have hHC : ContinuousOn H (Ici 0) := continuousOn_const.mul (continuousOn_const.add hXC)
  have hUC : ContinuousOn u (Ici 0) :=
    continuousOn_const.mul (Real.continuous_exp.comp_continuousOn hZCont)
  have hMC : ContinuousOn m (Ici 0) :=
    (continuousOn_const.mul hXC).mul (Real.continuous_exp.comp_continuousOn hZCont.neg)
  have hH0 : H 0 = h*(1+e) := by simp [H,X,normalizedExcess,hS0]
  have hU0 : u 0 = u0 := by simp [u,Z,X,normalizedExcess,hS0,hZE]
  have hM0 : m 0 = 3*h^2*e := by simp [m,phaseMatter,Z,X,normalizedExcess,hS0,hZE]
  have hXT : Tendsto X atTop (𝓝 0) := by
    have hNeg := tendsto_neg_atTop_atBot.comp hST
    have hExp := Real.tendsto_exp_atBot.comp hNeg
    have hE : Tendsto (fun _ : ℝ => e) atTop (𝓝 e) := tendsto_const_nhds
    simpa only [X,normalizedExcess,Function.comp_def,mul_zero] using hE.mul hExp
  have hZWithin : Tendsto X atTop (𝓝[Icc 0 e] 0) := by
    apply tendsto_nhdsWithin_iff.2
    refine ⟨hXT,?_⟩
    filter_upwards [eventually_ge_atTop (0:ℝ)] with t ht
    exact hXBand t ht
  have hZ0T : Tendsto z (𝓝[Icc 0 e] 0) (𝓝 (z 0)) := hZC 0 ⟨le_rfl,he.le⟩
  have hZT : Tendsto Z atTop (𝓝 0) := by
    simpa only [Z,Function.comp_def,hZ0] using hZ0T.comp hZWithin
  have hExp0 : Tendsto Real.exp (𝓝 (0:ℝ)) (𝓝 (Real.exp 0)) :=
    Real.continuous_exp.continuousAt
  have hExpZ : Tendsto (fun t => Real.exp (Z t)) atTop (𝓝 (1:ℝ)) := by
    simpa only [Function.comp_def,Real.exp_zero] using hExp0.comp hZT
  have hExpNegZ : Tendsto (fun t => Real.exp (-(Z t))) atTop (𝓝 (1:ℝ)) := by
    have hNeg : Tendsto (fun t => -(Z t)) atTop (𝓝 (0:ℝ)) := by simpa using hZT.neg
    simpa only [Function.comp_def,Real.exp_zero] using hExp0.comp hNeg
  have hHT : Tendsto H atTop (𝓝 h) := by
    have hhT : Tendsto (fun _ : ℝ => h) atTop (𝓝 h) := tendsto_const_nhds
    have h1T : Tendsto (fun _ : ℝ => 1) atTop (𝓝 (1:ℝ)) := tendsto_const_nhds
    simpa only [H,add_zero,mul_one] using hhT.mul (h1T.add hXT)
  have hUT : Tendsto u atTop (𝓝 u0) := by
    have hU : Tendsto (fun _ : ℝ => u0) atTop (𝓝 u0) := tendsto_const_nhds
    simpa only [u,mul_one] using hU.mul hExpZ
  have hMT : Tendsto m atTop (𝓝 0) := by
    have h3T : Tendsto (fun _ : ℝ => 3*h^2) atTop (𝓝 (3*h^2)) := tendsto_const_nhds
    simpa only [m,phaseMatter,mul_zero,zero_mul] using (h3T.mul hXT).mul hExpNegZ
  have hJ (t : ℝ) : scalarCurrent a 0 h (H t) (u t) = ((1+e)/u0)*m t :=
    (normalized_friedmann_and_current h e (X t) (Z t) rho hh he).2
  refine ⟨H,u,m,hHC,hUC,hMC,hH0,hU0,hM0,hHT,hUT,hMT,?_⟩
  intro t ht
  have hSTPos : 0 < s t := by
    have h := hSM (show (0 : ℝ) ∈ Ici 0 from by simp) (show t ∈ Ici 0 from ht.le) ht
    rwa [hS0] at h
  have hBelow : X t < e := by
    have hExp : Real.exp (-(s t)) < 1 := by
      rw [← Real.exp_zero]
      exact Real.exp_lt_exp.mpr (neg_lt_zero.mpr hSTPos)
    simpa only [X,normalizedExcess,mul_one] using mul_lt_mul_of_pos_left hExp he
  have hAbove := (hX t ht.le).1
  have hxBand := hXBand t ht.le
  have hzBand := hz (X t) hxBand
  have huPos : 0 < u t := mul_pos hu0 (Real.exp_pos _)
  have hmPos : 0 < m t := by dsimp [m,phaseMatter]; positivity
  let dx := excessRate h e (X t) (Z t)
  let dz := logVelocityRate h e (X t) (Z t)
  have hGap : 0 < 1+e-2*X t := by linarith
  have hPositive : 0 < 1+e-X t*Real.exp (-(Z t)) := by
    have hCap := momentum_cap e (X t) (Z t) he1 hxBand hzBand
    linarith
  have hXD : HasDerivAt X dx t := by
    have hRaw := HasDerivAt.const_mul e
      ((Real.hasDerivAt_exp (-(s t))).comp t (hSD t ht).neg)
    have hCoeff : e*(Real.exp (-(s t))* -(clockDensity h e z (s t))⁻¹) = dx := by
      dsimp only [clockDensity,dx,excessRate,X,Z]
      rw [inv_div]
      unfold normalizedExcess
      ring
    rw [hCoeff] at hRaw
    exact hRaw
  have hZD : HasDerivAt Z dz t := by
    have hRaw := (selected_root_derivative e (X t) z he he1 hz hZC hZero
      ⟨hAbove,hBelow⟩).comp t hXD
    have hCoeff : ((1-e+2*X t-Real.exp (-(Z t)))/(1+e-X t*Real.exp (-(Z t))))*dx = dz := by
      dsimp only [dx,dz,excessRate,logVelocityRate]
      field_simp [hGap.ne',hPositive.ne'] <;> ring
    rw [hCoeff] at hRaw
    exact hRaw
  have hHD : HasDerivAt H (h*dx) t := by
    convert HasDerivAt.const_mul h ((hasDerivAt_const t (1:ℝ)).add hXD) using 1 <;>
      simp [H,Pi.add_apply]
  have hUD : HasDerivAt u (u t*dz) t := by
    have hRaw := HasDerivAt.const_mul u0 ((Real.hasDerivAt_exp (Z t)).comp t hZD)
    convert hRaw using 1 <;> simp [u,Function.comp_def] <;> ring
  have hRates := phase_field_rates h e (X t) (Z t) (u t) hh he he1 hxBand hzBand huPos
  have hMD : HasDerivAt m (-3*H t*m t) t := by
    have hPD := (Real.hasDerivAt_exp (-(Z t))).comp t hZD.neg
    have hRaw := HasDerivAt.const_mul (3*h^2) (hXD.mul hPD)
    have hCoeff : 3*h^2*(dx*Real.exp (-(Z t))+X t*(Real.exp (-(Z t))* -dz)) =
        -3*H t*m t := by
      calc
        _ = 3*h^2*Real.exp (-(Z t))*(dx-X t*dz) := by ring
        _ = _ := hRates.2.1
    have hExpanded :
        HasDerivAt (fun v => 3*h^2*(X v*Real.exp (-(Z v))))
          (3*h^2*(dx*Real.exp (-(Z t))+X t*(Real.exp (-(Z t))* -dz))) t := hRaw
    rw [hCoeff] at hExpanded
    convert hExpanded using 1
    funext v
    change 3*h^2*X v*Real.exp (-(Z v)) = 3*h^2*(X v*Real.exp (-(Z v)))
    ring
  have hJD : HasDerivAt (fun v => scalarCurrent a 0 h (H v) (u v))
      (-3*H t*scalarCurrent a 0 h (H t) (u t)) t := by
    have hFn : (fun v => scalarCurrent a 0 h (H v) (u v)) =
        fun v => ((1+e)/u0)*m v := funext hJ
    rw [hFn,hJ t]
    convert HasDerivAt.const_mul ((1+e)/u0) hMD using 1 <;> ring
  have hFriedmann : 3*(H t)^2 = rho+m t-logK a 0 (u t)+(u t)*scalarCurrent a 0 h (H t) (u t) :=
    (normalized_friedmann_and_current h e (X t) (Z t) rho hh he).1.2 (hZero (X t) hxBand)
  have hSigns := phase_scalar_coefficients h e (X t) (Z t) (u t) hh he he1 hxBand hzBand huPos
  have hFraction := (phase_matter_fraction h e (X t) (Z t) hh he1 hxBand hzBand).2
  have hHAbove : h < H t := by dsimp only [H]; nlinarith only [mul_pos hh hAbove]
  have hHBelow : H t < h*(1+e) := by dsimp only [H]; nlinarith only [mul_pos hh (sub_pos.mpr hBelow)]
  exact ⟨hHAbove,hHBelow,huPos,hmPos,hFriedmann,hMD,hJD,
    h*dx,u t*dz,hHD,hUD,hRates.2.2.1,hSigns.1,hSigns.2.1,hSigns.2.2,hFraction⟩

end ImaginedCosmos.Census.BraidingTime
