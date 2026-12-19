import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Analysis.SpecialFunctions.Integrability.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GluonicBubble

open Set MeasureTheory intervalIntegral

noncomputable def shellEnergy (ε x : ℝ) : ℝ := 1-(1-ε)*x^3

noncomputable def orbitalWeight (ε x : ℝ) : ℝ :=
  if ε=0 then 1 else shellEnergy ε x / Real.sqrt ((shellEnergy ε x)^2-ε^2)

noncomputable def orbitalMoment (j : ℕ) (ε : ℝ) : ℝ :=
  ∫ x in (0:ℝ)..1, x^j*orbitalWeight ε x

noncomputable def bubbleRate (M R ε : ℝ) : ℝ :=
  3*M*(1-ε)*orbitalMoment 4 ε/(2*R^2*orbitalMoment 0 ε)

noncomputable def bubbleLambda (M R ε : ℝ) : ℝ := 3*(bubbleRate M R ε)^2

noncomputable def orbitalExposure (ε x : ℝ) : ℝ :=
  ∫ t in x..1, orbitalWeight ε t

noncomputable def weakFieldKick (M R ε x : ℝ) : ℝ :=
  4*M*(1-ε)*x*orbitalExposure ε x/R

noncomputable def bubbleRateFromKick (M R ε : ℝ) : ℝ :=
  ((∫ x in (0:ℝ)..1, x^2*weakFieldKick M R ε x)/(∫ x in (0:ℝ)..1, x^2))/
    (2*R*orbitalMoment 0 ε)

private theorem orbital_weight_zero : orbitalWeight 0=(fun _ : ℝ => (1:ℝ)) := by
  funext x
  simp [orbitalWeight]

private theorem orbital_weight_measurable (ε : ℝ) : Measurable (orbitalWeight ε) := by
  unfold orbitalWeight
  by_cases hz : ε=0
  · simp [hz]
  · simp only [if_neg hz]
    unfold shellEnergy
    fun_prop

theorem shell_energy_bounds (ε x : ℝ) (hε : 0≤ε) (hε' : ε<1) (hx : x∈Ico (0:ℝ) 1) :
    ε<shellEnergy ε x ∧ shellEnergy ε x≤1 := by
  have hCube : x^3<1 := by
    simpa using pow_lt_pow_left₀ hx.2 hx.1 (show 3≠0 by decide)
  unfold shellEnergy
  constructor
  · have h := mul_pos (sub_pos.mpr hε') (sub_pos.mpr hCube)
    linarith only [h]
  · exact sub_le_self _ (mul_nonneg (sub_nonneg.mpr hε'.le) (pow_nonneg hx.1 _))

theorem orbital_weight_at_least_one (ε x : ℝ)
    (hε : 0≤ε) (hε' : ε<1) (hx : x∈Ico (0:ℝ) 1) :
    1≤orbitalWeight ε x := by
  by_cases hz : ε=0
  · simp [orbitalWeight,hz]
  have h := (shell_energy_bounds ε x hε hε' hx).1
  have hd : 0<shellEnergy ε x := hε.trans_lt h
  have hRad : 0<(shellEnergy ε x)^2-ε^2 := by
    exact sub_pos.mpr ((sq_lt_sq₀ hε hd.le).2 h)
  have hBound : Real.sqrt ((shellEnergy ε x)^2-ε^2)≤shellEnergy ε x := by
    apply (sq_le_sq₀ (Real.sqrt_nonneg _) hd.le).1
    rw [Real.sq_sqrt hRad.le]
    linarith only [sq_nonneg ε]
  rw [orbitalWeight,if_neg hz]
  apply (le_div_iff₀ (Real.sqrt_pos.2 hRad)).2
  simpa using hBound

theorem orbital_weight_monotone (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    MonotoneOn (orbitalWeight ε) (Ico (0:ℝ) 1) := by
  by_cases hz : ε=0
  · intro x hx y hy hxy
    simp [orbitalWeight,hz]
  intro x hx y hy hxy
  let A := shellEnergy ε x
  let B := shellEnergy ε y
  have hA : ε<A := (shell_energy_bounds ε x hε hε' hx).1
  have hB : ε<B := (shell_energy_bounds ε y hε hε' hy).1
  have hAp : 0<A := hε.trans_lt hA
  have hBp : 0<B := hε.trans_lt hB
  have hBA : B≤A := by
    unfold A B shellEnergy
    exact sub_le_sub_left
      (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hx.1 hxy 3) (sub_nonneg.mpr hε'.le)) 1
  have hRadA : 0<A^2-ε^2 := sub_pos.mpr ((sq_lt_sq₀ hε hAp.le).2 hA)
  have hRadB : 0<B^2-ε^2 := sub_pos.mpr ((sq_lt_sq₀ hε hBp.le).2 hB)
  have hRootA := Real.sqrt_pos.2 hRadA
  have hRootB := Real.sqrt_pos.2 hRadB
  have hSquares : (A*Real.sqrt (B^2-ε^2))^2≤(B*Real.sqrt (A^2-ε^2))^2 := by
    rw [mul_pow,mul_pow,Real.sq_sqrt hRadA.le,Real.sq_sqrt hRadB.le]
    have h := mul_le_mul_of_nonneg_right (pow_le_pow_left₀ hBp.le hBA 2) (sq_nonneg ε)
    linarith only [h]
  have hCross := (sq_le_sq₀ (mul_nonneg hAp.le hRootB.le) (mul_nonneg hBp.le hRootA.le)).1 hSquares
  simp only [orbitalWeight,if_neg hz]
  change A/Real.sqrt (A^2-ε^2)≤B/Real.sqrt (B^2-ε^2)
  exact (div_le_div_iff₀ hRootA hRootB).2 hCross

theorem orbital_weight_endpoint_envelope (ε x : ℝ) (hε : 0<ε) (hε' : ε<1)
    (hx : x∈Ico (0:ℝ) 1) :
    orbitalWeight ε x≤(Real.sqrt (2*ε*(1-ε)))⁻¹*(1-x)^(-(1/2):ℝ) := by
  let A := shellEnergy ε x
  let b := 2*ε*(1-ε)
  have hA : ε<A := (shell_energy_bounds ε x hε.le hε' hx).1
  have hA1 : A≤1 := (shell_energy_bounds ε x hε.le hε' hx).2
  have hd : 0<1-x := sub_pos.mpr hx.2
  have hb : 0<b := by unfold b; positivity
  have hSub : (1-ε)*(1-x)≤A-ε := by
    have H := mul_nonneg (mul_nonneg (sub_nonneg.mpr hε'.le) hd.le)
      (add_nonneg hx.1 (sq_nonneg x))
    unfold A shellEnergy
    linarith only [H]
  have hPlus : 2*ε≤A+ε := by linarith only [hA]
  have hRad : b*(1-x)≤A^2-ε^2 := by
    have h := mul_le_mul hSub hPlus (show 0≤2*ε by positivity) (sub_nonneg.mpr hA.le)
    unfold b
    linarith only [h]
  have hRootOrder := Real.sqrt_le_sqrt hRad
  have hRootPos : 0<Real.sqrt (b*(1-x)) := Real.sqrt_pos.2 (mul_pos hb hd)
  have hRootActual := hRootPos.trans_le hRootOrder
  rw [orbitalWeight,if_neg hε.ne']
  change A/Real.sqrt (A^2-ε^2)≤(Real.sqrt b)⁻¹*(1-x)^(-(1/2):ℝ)
  calc
    _ ≤ 1/Real.sqrt (A^2-ε^2) := div_le_div_of_nonneg_right hA1 hRootActual.le
    _ ≤ 1/Real.sqrt (b*(1-x)) := one_div_le_one_div_of_le hRootPos hRootOrder
    _ = _ := by
      rw [Real.sqrt_mul hb.le,Real.rpow_neg hd.le,←Real.sqrt_eq_rpow,one_div,mul_inv]

theorem orbital_weight_interval_integrable (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    IntervalIntegrable (orbitalWeight ε) volume 0 1 := by
  by_cases hz : ε=0
  · rw [hz,orbital_weight_zero]
    exact continuous_const.intervalIntegrable 0 1
  have hPos : 0<ε := lt_of_le_of_ne hε (Ne.symm hz)
  let b := 2*ε*(1-ε)
  have hPrimitive : IntervalIntegrable (fun x : ℝ => x^(-(1/2):ℝ)) volume 0 1 :=
    intervalIntegrable_rpow' (by norm_num)
  have hFlip : IntervalIntegrable (fun x : ℝ => (1-x)^(-(1/2):ℝ)) volume 0 1 := by
    simpa using (hPrimitive.comp_sub_left 1).symm
  have hEnvelope := hFlip.const_mul (Real.sqrt b)⁻¹
  apply hEnvelope.mono_fun' (orbital_weight_measurable ε).aestronglyMeasurable
  filter_upwards [ae_restrict_mem (μ := (volume : Measure ℝ)) (s := uIoc (0:ℝ) 1) measurableSet_uIoc]
    with x hx
  rw [uIoc_of_le (by norm_num : (0:ℝ)≤1)] at hx
  rcases lt_or_eq_of_le hx.2 with hX | hEnd
  · have h := orbital_weight_endpoint_envelope ε x hPos hε' ⟨hx.1.le,hX⟩
    have hW := orbital_weight_at_least_one ε x hε hε' ⟨hx.1.le,hX⟩
    simpa [Real.norm_eq_abs,abs_of_nonneg (zero_le_one.trans hW),b] using h
  · subst x
    have hD : shellEnergy ε 1=ε := by unfold shellEnergy; ring
    rw [orbitalWeight,if_neg hz,hD,sub_self,Real.sqrt_zero,div_zero,norm_zero]
    positivity

theorem all_orbital_moments_interval_integrable (j : ℕ) (ε : ℝ)
    (hε : 0≤ε) (hε' : ε<1) :
    IntervalIntegrable (fun x => x^j*orbitalWeight ε x) volume 0 1 := by
  have hMeas : Measurable (fun x : ℝ => x^j*orbitalWeight ε x) :=
    (continuous_id.pow _).measurable.mul (orbital_weight_measurable ε)
  apply (orbital_weight_interval_integrable ε hε hε').mono_fun hMeas.aestronglyMeasurable
  filter_upwards [ae_restrict_mem (μ := (volume : Measure ℝ)) (s := uIoc (0:ℝ) 1) measurableSet_uIoc]
    with x hx
  rw [uIoc_of_le (by norm_num : (0:ℝ)≤1)] at hx
  simp only [norm_mul,Real.norm_eq_abs,abs_of_nonneg (pow_nonneg hx.1.le j)]
  have hp : x^j≤1 := by simpa using pow_le_pow_left₀ hx.1.le hx.2 j
  simpa using mul_le_mul_of_nonneg_right hp (abs_nonneg (orbitalWeight ε x))

theorem volume_weighted_interior_exposure (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    (∫ x in (0:ℝ)..1, x^3*orbitalExposure ε x)=orbitalMoment 4 ε/4 := by
  have h01 : (0:ℝ)≤1 := by norm_num
  let w := orbitalWeight ε
  let G := orbitalExposure ε
  let F := fun x => x^4/4*G x
  have hW : IntervalIntegrable w volume 0 1 := orbital_weight_interval_integrable ε hε hε'
  have hOn : IntegrableOn w (uIcc (0:ℝ) 1) volume := by
    rw [uIcc_of_le h01]
    exact (intervalIntegrable_iff_integrableOn_Icc_of_le h01).1 hW
  have hG : ContinuousOn G (Icc (0:ℝ) 1) := by
    change ContinuousOn (fun x => ∫ t in x..1, w t) (Icc (0:ℝ) 1)
    simpa only [uIcc_of_le h01] using continuousOn_primitive_interval_left hOn
  have hP : Continuous (fun x : ℝ => x^4/4) := by fun_prop
  have hFC : ContinuousOn F (Icc (0:ℝ) 1) := hP.continuousOn.mul hG
  have hD (x : ℝ) (hx : x∈Ioo (0:ℝ) 1) :
      HasDerivAt F (x^3*G x-(x^4*w x)/4) x := by
    have hLocal : IntervalIntegrable w volume x 1 := by
      apply hW.mono_set
      rw [uIcc_of_le hx.2.le,uIcc_of_le h01]
      exact Icc_subset_Icc_left hx.1.le
    have hContW : ContinuousAt w x := by
      by_cases hz : ε=0
      · change ContinuousAt (orbitalWeight ε) x
        rw [hz,orbital_weight_zero]
        exact continuous_const.continuousAt
      have hE := (shell_energy_bounds ε x hε hε' ⟨hx.1.le,hx.2⟩).1
      have hRad : 0<(shellEnergy ε x)^2-ε^2 :=
        sub_pos.mpr ((sq_lt_sq₀ hε (hε.trans_lt hE).le).2 hE)
      have hEnergy : Continuous (shellEnergy ε) := by unfold shellEnergy; fun_prop
      have hRoot : Continuous (fun y => Real.sqrt ((shellEnergy ε y)^2-ε^2)) := by
        unfold shellEnergy
        fun_prop
      have hEq : w=shellEnergy ε/(fun y=>Real.sqrt ((shellEnergy ε y)^2-ε^2)) := by
        funext t
        simp only [w,orbitalWeight,if_neg hz,Pi.div_apply]
      rw [hEq]
      exact hEnergy.continuousAt.div hRoot.continuousAt (Real.sqrt_pos.2 hRad).ne'
    have hGDeriv : HasDerivAt G (-w x) x :=
      integral_hasDerivAt_left hLocal
        (orbital_weight_measurable ε).stronglyMeasurable.stronglyMeasurableAtFilter hContW
    have hId : HasDerivAt (fun y : ℝ => y) 1 x := hasDerivAt_id x
    have hPD : HasDerivAt (fun y : ℝ => y^4/4) (x^3) x := by
      convert ((hId.pow 4).div_const 4) using 1 <;> (try simp only [Pi.pow_apply]) <;> push_cast <;> ring
    convert hPD.mul hGDeriv using 1 <;> (try simp only [F,Pi.mul_apply]) <;> ring
  have hGL : IntervalIntegrable (fun x => x^3*G x) volume 0 1 := by
    apply ContinuousOn.intervalIntegrable
    rw [uIcc_of_le h01]
    exact (continuous_id.pow 3).continuousOn.mul hG
  have hFourth := (all_orbital_moments_interval_integrable 4 ε hε hε').div_const 4
  have h := integral_eq_sub_of_hasDerivAt_of_le h01 hFC hD (hGL.sub hFourth)
  rw [intervalIntegral.integral_sub hGL hFourth,intervalIntegral.integral_div] at h
  have hF0 : F 0=0 := by simp [F]
  have hF1 : F 1=0 := by simp [F,G,orbitalExposure]
  rw [hF0,hF1,sub_zero] at h
  change _ - orbitalMoment 4 ε/4 = 0 at h
  exact sub_eq_zero.mp h

theorem null_shell_exact_moments :
    orbitalMoment 0 0=1 ∧ orbitalMoment 4 0=1/5 := by
  constructor
  · simp [orbitalMoment,orbitalWeight]
  · unfold orbitalMoment
    simp only [orbital_weight_zero,mul_one]
    rw [integral_pow]
    norm_num

theorem moment_zero_at_least_one (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    1≤orbitalMoment 0 ε := by
  have hW := orbital_weight_interval_integrable ε hε hε'
  have hOne : IntervalIntegrable (fun _ : ℝ => (1:ℝ)) volume 0 1 :=
    continuous_const.intervalIntegrable _ _
  have h := integral_mono_on_of_le_Ioo (by norm_num : (0:ℝ)≤1) hOne hW
    (fun x hx => orbital_weight_at_least_one ε x hε hε' ⟨hx.1.le,hx.2⟩)
  simpa [orbitalMoment] using h

theorem bubble_rate_from_volume_weighted_kick (M R ε : ℝ)
    (hR : 0<R) (hε : 0≤ε) (hε' : ε<1) :
    bubbleRateFromKick M R ε=bubbleRate M R ε := by
  have hVolume : (∫ x in (0:ℝ)..1, x^2)=(1:ℝ)/3 := by
    rw [integral_pow]
    norm_num
  have hI : 0<orbitalMoment 0 ε :=
    zero_lt_one.trans_le (moment_zero_at_least_one ε hε hε')
  have hPoint (x : ℝ) :
      x^2*weakFieldKick M R ε x=(4*M*(1-ε)/R)*(x^3*orbitalExposure ε x) := by
    unfold weakFieldKick
    ring
  unfold bubbleRateFromKick
  simp_rw [hPoint]
  rw [intervalIntegral.integral_const_mul,hVolume,volume_weighted_interior_exposure ε hε hε']
  unfold bubbleRate
  field_simp [hR.ne',hI.ne'] <;> ring

theorem weighted_fourth_moment_bounds (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    1/5≤orbitalMoment 4 ε/orbitalMoment 0 ε ∧
      orbitalMoment 4 ε/orbitalMoment 0 ε≤1 := by
  have hW := orbital_weight_interval_integrable ε hε hε'
  have h4 := all_orbital_moments_interval_integrable 4 ε hε hε'
  let m := (1:ℝ)/5
  let a := Real.sqrt (Real.sqrt m)
  let w := orbitalWeight ε
  have hm : 0<m := by unfold m; norm_num
  have hmp : m<1 := by unfold m; norm_num
  have hSquare : a^2=Real.sqrt m := Real.sq_sqrt (Real.sqrt_nonneg m)
  have hPower : a^4=m := by
    calc
      _ = (a^2)^2 := by ring
      _ = m := by rw [hSquare,Real.sq_sqrt hm.le]
  have ha : a∈Ico (0:ℝ) 1 := by
    have hb : Real.sqrt m<1 := by
      have hc := (sq_lt_sq₀ (Real.sqrt_nonneg m) (show (0:ℝ)≤1 by norm_num)).1
      apply hc
      rw [Real.sq_sqrt hm.le]
      simpa using hmp
    refine ⟨Real.sqrt_nonneg _,?_⟩
    apply (sq_lt_sq₀ (Real.sqrt_nonneg _) (show (0:ℝ)≤1 by norm_num)).1
    rw [hSquare]
    simpa using hb
  have hPositive : 0<orbitalMoment 0 ε :=
    zero_lt_one.trans_le (moment_zero_at_least_one ε hε hε')
  constructor
  · apply (le_div_iff₀ hPositive).2
    let left := fun x : ℝ => x^4*w a + m*w x
    let right := fun x : ℝ => x^4*w x + m*w a
    have hPow : IntervalIntegrable (fun x : ℝ => x^4) volume 0 1 :=
      (continuous_id.pow 4).intervalIntegrable _ _
    have hConst : IntervalIntegrable (fun _ : ℝ => m*w a) volume 0 1 :=
      continuous_const.intervalIntegrable _ _
    have hLeft : IntervalIntegrable left volume 0 1 :=
      (hPow.mul_const (w a)).add (hW.const_mul m)
    have hRight : IntervalIntegrable right volume 0 1 := h4.add hConst
    have hPoint (x : ℝ) (hx : x∈Ioo (0:ℝ) 1) : left x≤right x := by
      have hx' : x∈Ico (0:ℝ) 1 := ⟨hx.1.le,hx.2⟩
      have hMono := orbital_weight_monotone ε hε hε'
      have hProduct : 0≤(x^4-m)*(w x-w a) := by
        rcases le_total x a with hxa | hax
        · have hxpow : x^4≤m := (pow_le_pow_left₀ hx'.1 hxa 4).trans_eq hPower
          exact mul_nonneg_of_nonpos_of_nonpos (sub_nonpos.mpr hxpow)
            (sub_nonpos.mpr (hMono hx' ha hxa))
        · have hxpow : m≤x^4 := hPower ▸ pow_le_pow_left₀ ha.1 hax 4
          exact mul_nonneg (sub_nonneg.mpr hxpow) (sub_nonneg.mpr (hMono ha hx' hax))
      unfold left right
      linarith only [hProduct]
    have hIntegral := integral_mono_on_of_le_Ioo (by norm_num : (0:ℝ)≤1) hLeft hRight hPoint
    unfold left right at hIntegral
    have hPlain : (∫ x in (0:ℝ)..1, x^4)=m := by
      rw [integral_pow]
      norm_num [m]
    have hConstExact : (∫ _ in (0:ℝ)..1, m*w a)=m*w a := by simp
    rw [intervalIntegral.integral_add (hPow.mul_const (w a)) (hW.const_mul m),intervalIntegral.integral_add h4 hConst,
        intervalIntegral.integral_mul_const,intervalIntegral.integral_const_mul,hPlain,hConstExact] at hIntegral
    simp only [orbitalMoment,pow_zero,one_mul]
    change m*(∫ x in (0:ℝ)..1, w x)≤∫ x in (0:ℝ)..1, x^4*w x
    linarith only [hIntegral]
  · apply (div_le_iff₀ hPositive).2
    have h := integral_mono_on_of_le_Ioo (by norm_num : (0:ℝ)≤1) h4 hW
      (fun x hx => by
        have hPow : x^4≤1 := by simpa using pow_le_pow_left₀ hx.1.le hx.2.le 4
        have hWPos := orbital_weight_at_least_one ε x hε hε' ⟨hx.1.le,hx.2⟩
        simpa using mul_le_mul_of_nonneg_right hPow (zero_le_one.trans hWPos))
    simpa [orbitalMoment] using h

private theorem shell_energy_derivative (ε x : ℝ) :
    HasDerivAt (shellEnergy ε) (-3*(1-ε)*x^2) x := by
  have hId : HasDerivAt (fun y : ℝ => y) 1 x := hasDerivAt_id x
  unfold shellEnergy
  convert ((hId.pow 3).const_mul (1-ε)).const_sub 1 using 1 <;>
    (try simp only [Pi.pow_apply]) <;> push_cast <;> ring

theorem orbital_second_moment_exact (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    orbitalMoment 2 ε=Real.sqrt (1-ε^2)/(3*(1-ε)) := by
  by_cases hz : ε=0
  · subst ε
    simp only [orbitalMoment,orbital_weight_zero,mul_one]
    rw [integral_pow]
    norm_num
  let g := fun x => Real.sqrt ((shellEnergy ε x)^2-ε^2)
  have hD (x : ℝ) (hx : x∈Ioo (0:ℝ) 1) :
      HasDerivAt g ((-3*(1-ε))*(x^2*orbitalWeight ε x)) x := by
    have hx' : x∈Ico (0:ℝ) 1 := ⟨hx.1.le,hx.2⟩
    have hE := (shell_energy_bounds ε x hε hε' hx').1
    have hPos := hε.trans_lt hE
    have hRad : 0<(shellEnergy ε x)^2-ε^2 :=
      sub_pos.mpr ((sq_lt_sq₀ hε hPos.le).2 hE)
    have hBase : HasDerivAt (fun t => (shellEnergy ε t)^2-ε^2)
        (2*shellEnergy ε x*(-3*(1-ε)*x^2)) x := by
      convert ((shell_energy_derivative ε x).pow 2).sub_const (ε^2) using 1 <;>
        simp only [Pi.pow_apply,Nat.reduceSub,pow_one] <;> push_cast <;> ring
    have hRoot := hBase.sqrt hRad.ne'
    unfold orbitalWeight
    rw [if_neg hz]
    convert hRoot using 1 <;> field_simp [(Real.sqrt_pos.2 hRad).ne'] <;> ring
  have hc : Continuous g := by
    unfold g shellEnergy
    fun_prop
  have hIntegrable := (all_orbital_moments_interval_integrable 2 ε hε hε').const_mul (-3*(1-ε))
  have hFTC := integral_eq_sub_of_hasDerivAt_of_le
    (by norm_num : (0:ℝ)≤1) hc.continuousOn hD hIntegrable
  rw [intervalIntegral.integral_const_mul] at hFTC
  have h0 : g 0=Real.sqrt (1-ε^2) := by simp [g,shellEnergy]
  have h1 : g 1=0 := by
    have hE : shellEnergy ε 1=ε := by unfold shellEnergy; ring
    simp [g,hE]
  rw [h0,h1] at hFTC
  unfold orbitalMoment
  apply (eq_div_iff (mul_ne_zero (by norm_num : (3:ℝ)≠0) (sub_pos.mpr hε').ne')).2
  linarith only [hFTC]

theorem fourth_moment_controlled_by_second (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    orbitalMoment 4 ε≤1/5+orbitalMoment 2 ε-1/3 := by
  have h2 := all_orbital_moments_interval_integrable 2 ε hε hε'
  have h4 := all_orbital_moments_interval_integrable 4 ε hε hε'
  have hPlain2 : IntervalIntegrable (fun x : ℝ => x^2) volume 0 1 :=
    (continuous_id.pow 2).intervalIntegrable _ _
  have hPlain4 : IntervalIntegrable (fun x : ℝ => x^4) volume 0 1 :=
    (continuous_id.pow 4).intervalIntegrable _ _
  have hPoint (x : ℝ) (hx : x∈Ioo (0:ℝ) 1) :
      x^4*orbitalWeight ε x+x^2≤x^2*orbitalWeight ε x+x^4 := by
    have hPow2 : x^2≤1 := by simpa using pow_le_pow_left₀ hx.1.le hx.2.le 2
    have hPow4 : x^4≤x^2 := by
      nlinarith only [mul_le_mul_of_nonneg_right hPow2 (sq_nonneg x)]
    have hPos := orbital_weight_at_least_one ε x hε hε' ⟨hx.1.le,hx.2⟩
    have hProduct := mul_nonneg (sub_nonneg.mpr hPow4) (sub_nonneg.mpr hPos)
    linarith only [hProduct]
  have h := integral_mono_on_of_le_Ioo (by norm_num : (0:ℝ)≤1)
    (h4.add hPlain2) (h2.add hPlain4) hPoint
  rw [intervalIntegral.integral_add h4 hPlain2,intervalIntegral.integral_add h2 hPlain4,integral_pow,integral_pow] at h
  norm_num at h
  unfold orbitalMoment
  linarith only [h]

theorem null_shell_rate (M R : ℝ) :
    bubbleRate M R 0=3*M/(10*R^2) := by
  unfold bubbleRate
  rw [null_shell_exact_moments.1,null_shell_exact_moments.2]
  ring

theorem bubble_finite_mass_rate_lower_bound (M R ε : ℝ)
    (hM : 0<M) (hR : 0<R) (hε : 0≤ε) (hε' : ε<1) :
    (1-ε)*bubbleRate M R 0≤bubbleRate M R ε := by
  have hI : 0<orbitalMoment 0 ε :=
    zero_lt_one.trans_le (moment_zero_at_least_one ε hε hε')
  have hRatio := (weighted_fourth_moment_bounds ε hε hε').1
  have hCoeff : 0≤3*M*(1-ε)/(2*R^2) := by
    exact div_nonneg (mul_nonneg (by positivity) (sub_nonneg.mpr hε'.le)) (by positivity)
  rw [null_shell_rate]
  unfold bubbleRate
  convert mul_le_mul_of_nonneg_left hRatio hCoeff using 1 <;>
    field_simp [hR.ne',hI.ne'] <;> ring

theorem bubble_finite_mass_rate_upper_bound (M R ε : ℝ)
    (hM : 0<M) (hR : 0<R) (hε : 0≤ε) (hε' : ε<1) :
    bubbleRate M R ε≤
      (1+2*ε/3+5*(Real.sqrt (1-ε^2)-1)/3)*bubbleRate M R 0 := by
  have hI := moment_zero_at_least_one ε hε hε'
  have hp : 0<orbitalMoment 0 ε := zero_lt_one.trans_le hI
  have hI4 : 0≤orbitalMoment 4 ε :=
    ((div_pos_iff_of_pos_right hp).1 ((by norm_num : (0:ℝ)<1/5).trans_le
      (weighted_fourth_moment_bounds ε hε hε').1)).le
  have hDiv : orbitalMoment 4 ε/orbitalMoment 0 ε≤orbitalMoment 4 ε := by
    apply (div_le_iff₀ hp).2
    exact le_mul_of_one_le_right hI4 hI
  have hT := hDiv.trans (fourth_moment_controlled_by_second ε hε hε')
  rw [orbital_second_moment_exact ε hε hε'] at hT
  have hMlt := mul_le_mul_of_nonneg_left hT
    (show 0≤5*(1-ε) from mul_nonneg (by norm_num) (sub_nonneg.mpr hε'.le))
  have hExpanded :
      5*(1-ε)*(1/5+Real.sqrt (1-ε^2)/(3*(1-ε))-1/3)=
        1+2*ε/3+5*(Real.sqrt (1-ε^2)-1)/3 := by
    field_simp [(sub_pos.mpr hε').ne'] <;> ring
  rw [hExpanded] at hMlt
  have hNullPos : 0≤bubbleRate M R 0 := by rw [null_shell_rate]; positivity
  have hRate :
      bubbleRate M R ε=bubbleRate M R 0*(5*(1-ε)*(orbitalMoment 4 ε/orbitalMoment 0 ε)) := by
    rw [null_shell_rate]
    unfold bubbleRate
    field_simp [hR.ne',hp.ne'] <;> ring
  rw [hRate,mul_comm (1+2*ε/3+5*(Real.sqrt (1-ε^2)-1)/3)]
  exact mul_le_mul_of_nonneg_left hMlt hNullPos

theorem lambda_exact_radius_scaling (M R ε q : ℝ) (hq : 0<q) :
    bubbleLambda M (q*R) ε=bubbleLambda M R ε/q^4 := by
  unfold bubbleLambda bubbleRate
  by_cases hR : R=0
  · simp [hR]
  by_cases hI : orbitalMoment 0 ε=0
  · simp [hI]
  field_simp [hq.ne',hR,hI] <;> ring

theorem bubble_radius_selects_unique_positive_lambda (M ε target : ℝ)
    (hM : 0<M) (hε : 0≤ε) (hε' : ε<1) (hTarget : 0<target) :
    ∃! R : ℝ, 0<R ∧ bubbleLambda M R ε=target := by
  let a := 3*M*(1-ε)*orbitalMoment 4 ε/(2*orbitalMoment 0 ε)
  have hI : 0<orbitalMoment 0 ε :=
    zero_lt_one.trans_le (moment_zero_at_least_one ε hε hε')
  have hM4 : 0<orbitalMoment 4 ε :=
    (div_pos_iff_of_pos_right hI).1
      ((show (0:ℝ)<1/5 by norm_num).trans_le (weighted_fourth_moment_bounds ε hε hε').1)
  have ha : 0<a := by
    unfold a
    positivity
  have hFormula (R : ℝ) (hR : 0<R) : bubbleLambda M R ε=3*(a/R^2)^2 := by
    unfold bubbleLambda bubbleRate a
    field_simp [hR.ne',hI.ne'] <;> ring
  let z := Real.sqrt (target/3)
  have hz : 0<z := by unfold z; positivity
  have hz2 : z^2=target/3 := Real.sq_sqrt (by positivity)
  let R := Real.sqrt (a/z)
  have hR : 0<R := by unfold R; positivity
  have hR2 : R^2=a/z := Real.sq_sqrt (by positivity)
  have hRate : a/R^2=z := by
    rw [hR2]
    field_simp [ha.ne',hz.ne']
  refine ⟨R,⟨hR,?_⟩,?_⟩
  · rw [hFormula R hR,hRate,hz2]
    ring
  · rintro S ⟨hS,hValue⟩
    rw [hFormula S hS] at hValue
    have hEq : (a/S^2)^2=z^2 := by linarith only [hValue,hz2]
    have hZ : a/S^2=z := by
      have hp : 0≤a/S^2 := by positivity
      apply le_antisymm
      · exact (sq_le_sq₀ hp hz.le).1 hEq.le
      · exact (sq_le_sq₀ hz.le hp).1 hEq.ge
    have hS2 : S^2=a/z := by
      have hm := (div_eq_iff (pow_ne_zero 2 hS.ne')).1 hZ
      exact (eq_div_iff hz.ne').2 (by linarith only [hm])
    have hEqual : S^2=R^2 := hS2.trans hR2.symm
    exact le_antisymm ((sq_le_sq₀ hS.le hR.le).1 hEqual.le)
      ((sq_le_sq₀ hR.le hS.le).1 hEqual.ge)

end ImaginedCosmos.Census.GluonicBubble
