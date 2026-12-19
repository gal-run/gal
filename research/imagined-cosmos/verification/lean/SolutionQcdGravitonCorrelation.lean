import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Gaussian.GaussianIntegral
import Mathlib.MeasureTheory.Integral.Gamma
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.QcdGraviton

open Filter Set MeasureTheory
open scoped Topology

noncomputable def radialFunctional (L : ℝ) (D : ℝ→ℝ) : ℝ :=
  (1/(2*L^2)) * ∫ r in Ioi (0:ℝ), r*(D r)^2

noncomputable def decayProfile (p c r : ℝ) : ℝ := Real.exp (-c*r^p)

noncomputable def weightedMoment (p c : ℝ) : ℝ :=
  ∫ r in Ioi (0:ℝ), r*decayProfile p c r

theorem radial_kernel_moment (p c : ℝ) (hp : 0<p) (hc : 0<c) :
    IntegrableOn (fun r => r*decayProfile p c r) (Ioi 0) ∧
    weightedMoment p c=c^(-(2:ℝ)/p)*(1/p)*Real.Gamma (2/p) := by
  constructor
  · simpa only [decayProfile,Real.rpow_one] using
      integrableOn_rpow_mul_exp_neg_mul_rpow (p := p) (s := 1) (b := c)
        (by norm_num) hp hc
  · have h := integral_rpow_mul_exp_neg_mul_rpow (p := p) (q := 1) (b := c)
      hp (by norm_num) hc
    have hOne : (1:ℝ)+1=2 := by norm_num
    simpa only [weightedMoment,decayProfile,Real.rpow_one,hOne] using h

theorem difference_profile_radial_functional (L p a b : ℝ)
    (hp : 0<p) (ha : 0<a) (hb : 0<b) :
    radialFunctional L (fun r => decayProfile p a r-decayProfile p b r)=
      (1/(2*L^2))*(weightedMoment p (2*a)+weightedMoment p (2*b)-2*weightedMoment p (a+b)) := by
  let g := fun c r => r*decayProfile p c r
  have hAt (r : ℝ) :
      r*(decayProfile p a r-decayProfile p b r)^2 =
        g (2*a) r+g (2*b) r-2*g (a+b) r := by
    have hSq (c : ℝ) : (decayProfile p c r)^2=decayProfile p (2*c) r := by
      unfold decayProfile
      rw [pow_two,←Real.exp_add]
      congr 1
      ring
    have hMul : decayProfile p a r*decayProfile p b r=decayProfile p (a+b) r := by
      unfold decayProfile
      rw [←Real.exp_add]
      congr 1
      ring
    unfold g
    rw [sub_sq,hSq a,hSq b]
    have hCross : 2*decayProfile p a r*decayProfile p b r=2*decayProfile p (a+b) r := by
      rw [mul_assoc,hMul]
    rw [hCross]
    ring
  have h2a : IntegrableOn (g (2*a)) (Ioi 0) := (radial_kernel_moment p (2*a) hp (by positivity)).1
  have h2b : IntegrableOn (g (2*b)) (Ioi 0) := (radial_kernel_moment p (2*b) hp (by positivity)).1
  have hAB : IntegrableOn (g (a+b)) (Ioi 0) := (radial_kernel_moment p (a+b) hp (by positivity)).1
  unfold radialFunctional
  simp_rw [hAt]
  change (1/(2*L^2))*(∫ r in Ioi (0:ℝ), (g (2*a)+g (2*b)) r-2*g (a+b) r)=_
  rw [MeasureTheory.integral_sub (h2a.add h2b) (hAB.const_mul 2)]
  simp only [Pi.add_apply]
  rw [MeasureTheory.integral_add h2a h2b,MeasureTheory.integral_const_mul] <;> rfl

theorem weighted_exponential_moment (c : ℝ) (hc : 0<c) :
    weightedMoment 1 c=1/c^2 := by
  rw [(radial_kernel_moment 1 c zero_lt_one hc).2]
  norm_num [Real.rpow_neg, hc.le, Real.rpow_two,one_div,pow_two]

theorem weighted_gaussian_moment (c : ℝ) (hc : 0<c) :
    weightedMoment 2 c=1/(2*c) := by
  rw [(radial_kernel_moment 2 c (by norm_num) hc).2]
  norm_num [Real.rpow_neg,hc.le,Real.rpow_one,one_div]

theorem exponential_profile_width_formula (L a b : ℝ)
    (hL : 0<L) (ha : 0<a) (hb : 0<b) :
    radialFunctional L (fun r => Real.exp (-r/a)-Real.exp (-r/b))=
      (a-b)^2*(a^2+4*a*b+b^2)/(8*L^2*(a+b)^2) := by
  have hF : (fun r => Real.exp (-r/a)-Real.exp (-r/b))=
      (fun r => decayProfile 1 (1/a) r-decayProfile 1 (1/b) r) := by
    funext r
    unfold decayProfile
    rw [Real.rpow_one]
    congr 1 <;> congr 1 <;> ring
  rw [hF,difference_profile_radial_functional L 1 (1/a) (1/b) zero_lt_one
      (one_div_pos.mpr ha) (one_div_pos.mpr hb)]
  rw [weighted_exponential_moment _ (by positivity),weighted_exponential_moment _ (by positivity),
      weighted_exponential_moment _ (by positivity)]
  have hsum : 1/a+1/b=(a+b)/(a*b) := by field_simp [ha.ne',hb.ne'] <;> ring
  rw [hsum]
  field_simp [hL.ne',ha.ne',hb.ne',(add_pos ha hb).ne'] <;> ring

theorem gaussian_profile_width_formula (L a b : ℝ)
    (hL : 0<L) (ha : 0<a) (hb : 0<b) :
    radialFunctional L (fun r => Real.exp (-(r/a)^2)-Real.exp (-(r/b)^2))=
      (a^2-b^2)^2/(8*L^2*(a^2+b^2)) := by
  have hF : (fun r => Real.exp (-(r/a)^2)-Real.exp (-(r/b)^2))=
      (fun r => decayProfile 2 (1/a^2) r-decayProfile 2 (1/b^2) r) := by
    funext r
    unfold decayProfile
    rw [Real.rpow_two,div_pow,div_pow]
    congr 1 <;> congr 1 <;> ring
  rw [hF,difference_profile_radial_functional L 2 (1/a^2) (1/b^2) (by norm_num)
      (by positivity) (by positivity)]
  rw [weighted_gaussian_moment _ (by positivity),weighted_gaussian_moment _ (by positivity),
      weighted_gaussian_moment _ (by positivity)]
  have hsum : 1/a^2+1/b^2=(a^2+b^2)/(a^2*b^2) := by field_simp [ha.ne',hb.ne'] <;> ring
  rw [hsum]
  field_simp [hL.ne',ha.ne',hb.ne',(show 0<a^2+b^2 by positivity).ne'] <;> ring

theorem equal_profile_width_inputs_do_not_fix_radial_functional :
    radialFunctional 1 (fun r => Real.exp (-r/1)-Real.exp (-r/2)) ≠
      radialFunctional 1 (fun r => Real.exp (-(r/1)^2)-Real.exp (-(r/2)^2)) := by
  rw [exponential_profile_width_formula 1 1 2 (by norm_num) (by norm_num) (by norm_num),
      gaussian_profile_width_formula 1 1 2 (by norm_num) (by norm_num) (by norm_num)]
  norm_num

noncomputable def slowProfile (L r : ℝ) : ℝ := Real.exp (-r/L)

noncomputable def referenceMixture (L r : ℝ) : ℝ :=
  (slowProfile L r+(slowProfile L r)^2+(slowProfile L r)^3)/3

noncomputable def shiftedMixture (L t r : ℝ) : ℝ :=
  let E := slowProfile L r
  (1/3+t)*E+(1/3-2*t)*E^2+(1/3+t)*E^3

noncomputable def mixtureDifferenceShape (L r : ℝ) : ℝ :=
  slowProfile L r*(1-slowProfile L r)^2

theorem mixture_unit_normalization_and_positive_weights (L t : ℝ) (ht : |t|<1/6) :
    referenceMixture L 0=1 ∧ shiftedMixture L t 0=1 ∧
      0<1/3+t ∧ 0<1/3-2*t := by
  have ht' := abs_lt.mp ht
  refine ⟨?_,?_,by linarith only [ht'.1],by linarith only [ht'.2]⟩
  · norm_num [referenceMixture,slowProfile]
  · simp [shiftedMixture,slowProfile]
    ring

theorem exact_mixture_difference (L t r : ℝ) :
    referenceMixture L r-shiftedMixture L t r = -t*mixtureDifferenceShape L r := by
  unfold referenceMixture shiftedMixture mixtureDifferenceShape
  ring

theorem normalized_mixture_energies_vary_quadratically (L t : ℝ) :
    radialFunctional L (fun r => referenceMixture L r-shiftedMixture L t r)=
      t^2*radialFunctional L (mixtureDifferenceShape L) := by
  unfold radialFunctional
  have hAt (r : ℝ) : r*(referenceMixture L r-shiftedMixture L t r)^2=
      t^2*(r*(mixtureDifferenceShape L r)^2) := by
    rw [exact_mixture_difference]
    ring
  simp_rw [hAt,MeasureTheory.integral_const_mul]
  ring

theorem matched_mixture_exact_functional (L : ℝ) (hL : 0<L) :
    radialFunctional L (mixtureDifferenceShape L)=29/1200 := by
  let g := fun (n : ℕ) r => r*decayProfile 1 ((n:ℝ)/L) r
  have hPow (n : ℕ) (r : ℝ) : (slowProfile L r)^n=decayProfile 1 ((n:ℝ)/L) r := by
    unfold slowProfile decayProfile
    rw [Real.rpow_one,←Real.exp_nat_mul]
    congr 1
    ring
  have hAt (r : ℝ) :
      r*(mixtureDifferenceShape L r)^2=g 2 r-4*g 3 r+6*g 4 r-4*g 5 r+g 6 r := by
    unfold g mixtureDifferenceShape
    simp_rw [←hPow]
    ring
  have hg (n : ℕ) (hn : 0<n) : IntegrableOn (g n) (Ioi 0) :=
    (radial_kernel_moment 1 ((n:ℝ)/L) zero_lt_one (div_pos (by exact_mod_cast hn) hL)).1
  have h2 := hg 2 (by decide)
  have h3 := (hg 3 (by decide)).const_mul 4
  have h4 := (hg 4 (by decide)).const_mul 6
  have h5 := (hg 5 (by decide)).const_mul 4
  have h6 := hg 6 (by decide)
  unfold radialFunctional
  simp_rw [hAt]
  change (1/(2*L^2))*(∫ r in Ioi (0:ℝ),
    (((g 2-(fun x => 4*g 3 x))+(fun x => 6*g 4 x))-(fun x => 4*g 5 x)) r+g 6 r)=_
  rw [MeasureTheory.integral_add (((h2.sub h3).add h4).sub h5) h6]
  simp only [Pi.sub_apply]
  rw [MeasureTheory.integral_sub ((h2.sub h3).add h4) h5]
  simp only [Pi.add_apply]
  rw [MeasureTheory.integral_add (h2.sub h3) h4]
  simp only [Pi.sub_apply]
  rw [MeasureTheory.integral_sub h2 h3]
  simp_rw [MeasureTheory.integral_const_mul]
  have hVal (n : ℕ) (hn : 0<n) : (∫ r in Ioi (0:ℝ), g n r)=1/((n:ℝ)/L)^2 :=
    weighted_exponential_moment ((n:ℝ)/L) (div_pos (by exact_mod_cast hn) hL)
  rw [hVal 2 (by decide),hVal 3 (by decide),hVal 4 (by decide),hVal 5 (by decide),hVal 6 (by decide)]
  field_simp [hL.ne'] <;> norm_num <;> ring

private theorem slow_profile_derivative (L r : ℝ) :
    HasDerivAt (slowProfile L) ((-1/L)*slowProfile L r) r := by
  have hId : HasDerivAt (fun x : ℝ => x) 1 r := hasDerivAt_id r
  have h := ((hId.const_mul (-1/L)).exp)
  unfold slowProfile
  convert h using 1
  · funext x
    congr 1
    ring
  · have hArg : (-1/L)*r=-r/L := by ring
    rw [hArg,mul_one]
    ring

theorem normalized_mixtures_share_initial_slope (L t : ℝ) :
    HasDerivAt (referenceMixture L) (-2/L) 0 ∧
      HasDerivAt (shiftedMixture L t) (-2/L) 0 := by
  have hs := slow_profile_derivative L 0
  have hone : slowProfile L 0=1 := by simp [slowProfile]
  constructor
  · unfold referenceMixture
    convert ((hs.add (hs.pow 2)).add (hs.pow 3)).div_const 3 using 1 <;>
      (try simp only [Pi.pow_apply,hone,Nat.reduceSub,pow_one,one_pow,mul_one]) <;> push_cast <;> ring
  · unfold shiftedMixture
    convert (((hs.const_mul (1/3+t)).add ((hs.pow 2).const_mul (1/3-2*t))).add
      ((hs.pow 3).const_mul (1/3+t))) using 1 <;>
      (try simp only [Pi.pow_apply,hone,Nat.reduceSub,pow_one,one_pow,mul_one]) <;> push_cast <;> ring

theorem normalized_mixtures_share_longest_decay_scale (L t : ℝ) (hL : 0<L) :
    Tendsto (fun r => referenceMixture L r/slowProfile L r) atTop (𝓝 (1/3)) ∧
      Tendsto (fun r => shiftedMixture L t r/slowProfile L r) atTop (𝓝 (1/3+t)) := by
  have hScale := (tendsto_const_mul_atTop_of_pos (one_div_pos.mpr hL)).2
    (tendsto_id : Tendsto (id : ℝ→ℝ) atTop atTop)
  have hLimit : Tendsto (slowProfile L) atTop (𝓝 0) := by
    have h := Real.tendsto_exp_atBot.comp (tendsto_neg_atTop_atBot.comp hScale)
    have hF : slowProfile L=(fun r => Real.exp (-((1/L)*r))) := by
      funext r
      unfold slowProfile
      congr 1
      ring
    rw [hF]
    exact h
  have hA : (fun r=>referenceMixture L r/slowProfile L r)=
      fun r=>(1+slowProfile L r+(slowProfile L r)^2)/3 := by
    funext r
    unfold referenceMixture
    have hP : 0<slowProfile L r := Real.exp_pos _
    field_simp [hP.ne'] <;> ring
  have hB : (fun r=>shiftedMixture L t r/slowProfile L r)=
      fun r=>(1/3+t)+(1/3-2*t)*slowProfile L r+(1/3+t)*(slowProfile L r)^2 := by
    funext r
    unfold shiftedMixture
    have hP : 0<slowProfile L r := Real.exp_pos _
    field_simp [hP.ne'] <;> ring
  constructor
  · rw [hA]
    have hOne : Tendsto (fun _ : ℝ => (1:ℝ)) atTop (𝓝 1) := tendsto_const_nhds
    simpa using ((hOne.add hLimit).add (hLimit.pow 2)).div_const 3
  · rw [hB]
    have hConst : Tendsto (fun _ : ℝ => (1/3+t:ℝ)) atTop (𝓝 (1/3+t)) := tendsto_const_nhds
    simpa using (hConst.add (hLimit.const_mul (1/3-2*t))).add ((hLimit.pow 2).const_mul (1/3+t))

theorem matched_mixture_shape_integrable_positive (L : ℝ) (hL : 0<L) :
    IntegrableOn (fun r => r*(mixtureDifferenceShape L r)^2) (Ioi 0) ∧
      0<radialFunctional L (mixtureDifferenceShape L) := by
  let f := fun r => r*(mixtureDifferenceShape L r)^2
  let g := fun r => r*decayProfile 1 (2/L) r
  have hG : IntegrableOn g (Ioi 0) := (radial_kernel_moment 1 (2/L) zero_lt_one (by positivity)).1
  have hE (r : ℝ) (hr : 0<r) : 0<slowProfile L r ∧ slowProfile L r<1 := by
    unfold slowProfile
    exact ⟨Real.exp_pos _,Real.exp_lt_one_iff.2 (div_neg_of_neg_of_pos (neg_neg_of_pos hr) hL)⟩
  have hF (r : ℝ) (hr : 0<r) : 0<f r := by
    unfold f mixtureDifferenceShape
    exact mul_pos hr (sq_pos_of_pos (mul_pos (hE r hr).1 (sq_pos_of_pos (sub_pos.mpr (hE r hr).2))))
  have hMeas : Measurable f := by
    unfold f mixtureDifferenceShape slowProfile
    fun_prop
  have hDom (r : ℝ) (hr : 0<r) : ‖f r‖≤g r := by
    rw [Real.norm_eq_abs,abs_of_pos (hF r hr)]
    have hPow : (1-slowProfile L r)^4≤1 := by
      simpa using pow_le_pow_left₀ (sub_nonneg.mpr (hE r hr).2.le)
        (sub_le_self 1 (hE r hr).1.le) 4
    have hIdentity : (slowProfile L r)^2=decayProfile 1 (2/L) r := by
      unfold slowProfile decayProfile
      rw [Real.rpow_one,pow_two,←Real.exp_add]
      congr 1
      ring
    calc
      _ = (r*(slowProfile L r)^2)*(1-slowProfile L r)^4 := by
        unfold f mixtureDifferenceShape
        ring
      _ ≤ r*(slowProfile L r)^2 := by
        simpa using mul_le_mul_of_nonneg_left hPow (mul_nonneg hr.le (sq_nonneg _))
      _ = g r := by unfold g; rw [hIdentity]
  have hI : IntegrableOn f (Ioi 0) := by
    apply hG.mono' hMeas.aestronglyMeasurable
    filter_upwards [ae_restrict_mem (μ := (volume : Measure ℝ)) (s := Ioi 0) measurableSet_Ioi]
      with r hr
    exact hDom r hr
  exact ⟨hI,by rw [matched_mixture_exact_functional L hL]; norm_num⟩

theorem every_positive_value_below_matched_mixture_bound (L ρ : ℝ)
    (hL : 0<L) (hρ : 0<ρ) (hUpper : ρ<radialFunctional L (mixtureDifferenceShape L)/36) :
    ∃! t : ℝ, 0<t ∧ t<1/6 ∧
      radialFunctional L (fun r => referenceMixture L r-shiftedMixture L t r)=ρ := by
  let F := radialFunctional L (mixtureDifferenceShape L)
  have hF : 0<F := (matched_mixture_shape_integrable_positive L hL).2
  let t := Real.sqrt (ρ/F)
  have ht : 0<t := Real.sqrt_pos.2 (div_pos hρ hF)
  have hSq : t^2=ρ/F := Real.sq_sqrt (by positivity)
  have htU : t<1/6 := by
    apply (sq_lt_sq₀ ht.le (by norm_num : (0:ℝ)≤1/6)).1
    rw [hSq]
    apply (div_lt_iff₀ hF).2
    change ρ < (1/6:ℝ)^2*F
    linarith only [hUpper]
  refine ⟨t,⟨ht,htU,?_⟩,?_⟩
  · rw [normalized_mixture_energies_vary_quadratically]
    change t^2*F=ρ
    rw [hSq,div_mul_cancel₀ _ hF.ne']
  · rintro s ⟨hs,_,hValue⟩
    rw [normalized_mixture_energies_vary_quadratically] at hValue
    have hS : s^2=ρ/F := (eq_div_iff hF.ne').2 hValue
    have hSame := hS.trans hSq.symm
    exact le_antisymm ((sq_le_sq₀ hs.le ht.le).1 hSame.le) ((sq_le_sq₀ ht.le hs.le).1 hSame.ge)

end ImaginedCosmos.Census.QcdGraviton
