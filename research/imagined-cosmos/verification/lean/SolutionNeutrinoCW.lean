import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.DerivativeTest
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.NeutrinoCW

open Filter Set
open scoped Topology

noncomputable def normalPotential (δ x : ℝ) : ℝ :=
  (x-1+δ)^2/δ-x^4*Real.log (x^2)

noncomputable def normalFirst (δ x : ℝ) : ℝ :=
  2*(x-1+δ)/δ-x^3*(4*Real.log (x^2)+2)

noncomputable def normalSecond (δ x : ℝ) : ℝ :=
  2/δ-x^2*(12*Real.log (x^2)+14)

noncomputable def publishedPotential (C m2 y v0 v φ : ℝ) : ℝ :=
  C+m2*(φ-v0)^2/2-(y*φ)^4*Real.log ((φ/v)^2)/(32*Real.pi^2)

noncomputable def loopNormalization (y v : ℝ) : ℝ :=
  (y*v)^4/(32*Real.pi^2)

noncomputable def loopMassScale (y v : ℝ) : ℝ :=
  y^4*v^2/(16*Real.pi^2)

private theorem log_square_derivative (x : ℝ) (hx : 0<x) :
    HasDerivAt (fun z : ℝ => Real.log (z^2)) (2/x) x := by
  have hId : HasDerivAt (fun z : ℝ => z) 1 x := hasDerivAt_id x
  have hLog := (hId.pow 2).log (pow_ne_zero 2 hx.ne')
  convert hLog using 1
  simp only [Pi.pow_apply]
  push_cast
  field_simp [hx.ne'] <;> ring

theorem normal_potential_first_derivative (δ x : ℝ) (hx : 0<x) :
    HasDerivAt (normalPotential δ) (normalFirst δ x) x := by
  have hId : HasDerivAt (fun z : ℝ => z) 1 x := hasDerivAt_id x
  have hAffine := (hId.sub_const 1).add_const δ
  have hTree := (hAffine.pow 2).div_const δ
  have hLoop := (hId.pow 4).mul (log_square_derivative x hx)
  unfold normalPotential normalFirst
  convert hTree.sub hLoop using 1
  simp only [Pi.pow_apply]
  push_cast
  field_simp [hx.ne'] <;> ring

theorem normal_potential_second_derivative (δ x : ℝ) (hx : 0<x) :
    HasDerivAt (normalFirst δ) (normalSecond δ x) x := by
  have hId : HasDerivAt (fun z : ℝ => z) 1 x := hasDerivAt_id x
  have hAffine := (hId.sub_const 1).add_const δ
  have hTree := (hAffine.const_mul 2).div_const δ
  have hBracket := ((log_square_derivative x hx).const_mul 4).add_const 2
  have hLoop := (hId.pow 3).mul hBracket
  unfold normalFirst normalSecond
  convert hTree.sub hLoop using 1
  simp only [Pi.pow_apply]
  push_cast
  field_simp [hx.ne'] <;> ring

theorem normal_potential_third_derivative (δ x : ℝ) (hx : 0<x) :
    HasDerivAt (normalSecond δ) (-x*(24*Real.log (x^2)+52)) x := by
  have hId : HasDerivAt (fun z : ℝ => z) 1 x := hasDerivAt_id x
  have hTree : HasDerivAt (fun _ : ℝ => 2/δ) 0 x := hasDerivAt_const x (2/δ)
  have hBracket := ((log_square_derivative x hx).const_mul 12).add_const 14
  have hLoop := (hId.pow 2).mul hBracket
  unfold normalSecond
  convert hTree.sub hLoop using 1
  simp only [Pi.pow_apply]
  push_cast
  field_simp [hx.ne'] <;> ring

theorem normal_stationary_jet (δ : ℝ) (hδ : 0<δ) :
    normalPotential δ 1=δ ∧
    HasDerivAt (normalPotential δ) 0 1 ∧
    HasDerivAt (deriv (normalPotential δ)) (2/δ-14) 1 ∧
    HasDerivAt (deriv (deriv (normalPotential δ))) (-52) 1 := by
  have hN : ∀ᶠ x in 𝓝 (1:ℝ), 0<x :=
    Ioi_mem_nhds (by norm_num : (0:ℝ)<1)
  have h1 : deriv (normalPotential δ) =ᶠ[𝓝 1] normalFirst δ :=
    hN.mono (fun x hx => (normal_potential_first_derivative δ x hx).deriv)
  have h2 : deriv (deriv (normalPotential δ)) =ᶠ[𝓝 1] normalSecond δ := by
    filter_upwards [Ioo_mem_nhds (show (0:ℝ)<1 by norm_num) (show (1:ℝ)<2 by norm_num)] with x hx
    have hEq : deriv (normalPotential δ) =ᶠ[𝓝 x] normalFirst δ := by
      filter_upwards [Ioi_mem_nhds hx.1] with z hz
      exact (normal_potential_first_derivative δ z hz).deriv
    exact ((normal_potential_second_derivative δ x hx.1).congr_of_eventuallyEq hEq).deriv
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold normalPotential
    simp
    field_simp [hδ.ne'] <;> ring
  · have hZero : normalFirst δ 1=0 := by
      simp only [normalFirst,sub_self,zero_add,one_pow,Real.log_one,mul_zero,zero_add,one_mul]
      field_simp [hδ.ne'] <;> ring
    simpa only [hZero] using normal_potential_first_derivative δ 1 (by norm_num)
  · simpa [normalSecond] using (normal_potential_second_derivative δ 1 (by norm_num)).congr_of_eventuallyEq h1
  · simpa using (normal_potential_third_derivative δ 1 (by norm_num)).congr_of_eventuallyEq h2

theorem normalized_positive_curvature_iff (δ : ℝ) (hδ : 0<δ) :
    0<normalSecond δ 1 ↔ δ<1/7 := by
  simp only [normalSecond, one_pow, Real.log_one, mul_zero, zero_add, one_mul]
  rw [sub_pos, lt_div_iff₀ hδ]
  constructor <;> intro h <;> linarith

theorem normalized_no_minimum_above_threshold (δ : ℝ) (hδ : 0<δ) (hBound : 1/7≤δ) :
    ¬IsLocalMin (normalPotential δ) 1 := by
  have hTree : 2/δ≤14 := by
    apply (div_le_iff₀ hδ).2
    linarith
  have hConcave : StrictAntiOn (normalFirst δ) (Ici 1) := by
    apply strictAntiOn_of_deriv_neg (convex_Ici _)
    · intro x hx
      have hx' : 1≤x := hx
      exact (normal_potential_second_derivative δ x (zero_lt_one.trans_le hx')).continuousAt.continuousWithinAt
    · intro x hx
      rw [interior_Ici] at hx
      have hx' : 1<x := hx
      have hx_pos : 0<x := zero_lt_one.trans hx'
      have hSquare : 1<x^2 := by nlinarith only [hx',sq_nonneg (x-1)]
      have hLog : 0<Real.log (x^2) := Real.log_pos hSquare
      have hLoop : 14<x^2*(12*Real.log (x^2)+14) := by
        calc
          14 < x^2*14 := by linarith only [hSquare]
          _ ≤ _ := mul_le_mul_of_nonneg_left (by linarith only [hLog]) (sq_nonneg x)
      rw [(normal_potential_second_derivative δ x hx_pos).deriv]
      change 2/δ-x^2*(12*Real.log (x^2)+14)<0
      exact sub_neg.mpr (hTree.trans_lt hLoop)
  have hZero : normalFirst δ 1=0 := by
    have hFirst := (normal_potential_first_derivative δ 1 (by norm_num)).deriv
    rw [(normal_stationary_jet δ hδ).2.1.deriv] at hFirst
    exact hFirst.symm
  have hFalling : StrictAntiOn (normalPotential δ) (Ici 1) := by
    apply strictAntiOn_of_deriv_neg (convex_Ici _)
    · intro x hx
      have hx' : 1≤x := hx
      exact (normal_potential_first_derivative δ x (zero_lt_one.trans_le hx')).continuousAt.continuousWithinAt
    · intro x hx
      rw [interior_Ici] at hx
      have hx' : 1<x := hx
      rw [(normal_potential_first_derivative δ x (zero_lt_one.trans hx')).deriv, ←hZero]
      exact hConcave (show (1:ℝ)∈Ici 1 by simp) (show x∈Ici (1:ℝ) from hx'.le) hx'
  intro hLocal
  have hNear : ∀ᶠ x in 𝓝[>] (1:ℝ), normalPotential δ 1≤normalPotential δ x :=
    nhdsWithin_le_nhds hLocal
  have hRight : ∀ᶠ x in 𝓝[>] (1:ℝ), x∈Ioi (1:ℝ) := self_mem_nhdsWithin
  obtain ⟨x,hx,hx₀⟩ := (hRight.and hNear).exists
  have hx' : 1<x := hx
  exact (not_le_of_gt (hFalling (show (1:ℝ)∈Ici 1 by simp)
    (show x∈Ici (1:ℝ) from hx'.le) hx')) hx₀

theorem cold_neutrino_interval_stiffness (δ x : ℝ)
    (hδ : 0<δ) (hStable : δ<1/7) (hx : x∈Icc (1-δ) 1) :
    0<2/δ-14 ∧ 2/δ-14≤normalSecond δ x := by
  have hPositiveX : 0<x := by have he := hx.1; linarith only [he,hStable]
  have hSq : x^2≤1 := by simpa using pow_le_pow_left₀ hPositiveX.le hx.2 2
  have hLog := Real.log_nonpos (sq_nonneg x) hSq
  have hUpper : x^2*(12*Real.log (x^2)+14)≤14 := by
    calc
      _ ≤ x^2*14 := mul_le_mul_of_nonneg_left (by linarith only [hLog]) (sq_nonneg x)
      _ ≤ _ := by linarith only [hSq]
  constructor
  · apply sub_pos.mpr
    apply (lt_div_iff₀ hδ).2
    linarith only [hStable]
  · unfold normalSecond
    linarith only [hUpper]

theorem cold_neutrino_load_capacity_positive (δ : ℝ)
    (hδ : 0<δ) (hStable : δ<1/7) :
    0< -normalFirst δ (1-δ) := by
  have hp : 0<1-δ := by linarith only [hStable]
  have hinv : (1-δ)⁻¹≤(7:ℝ)/6 := by
    rw [←one_div]
    apply (div_le_iff₀ hp).2
    linarith only [hStable]
  have hl := Real.one_sub_inv_le_log_of_pos hp
  have hFactor : 0<4*Real.log ((1-δ)^2)+2 := by
    rw [Real.log_pow]
    norm_num
    linarith only [hl,hinv]
  unfold normalFirst
  have hZero : 1-δ-1+δ=0 := by ring
  rw [hZero, mul_zero, zero_div, zero_sub, neg_neg]
  exact mul_pos (pow_pos hp _) hFactor

theorem cold_neutrino_source_has_unique_stationary_response (δ ℓ : ℝ)
    (hδ : 0<δ) (hStable : δ<1/7) (hℓ : 0≤ℓ) (hCap : ℓ≤ -normalFirst δ (1-δ)) :
    ∃! x : ℝ, x∈Icc (1-δ) 1 ∧ HasDerivAt (fun y => normalPotential δ y+ℓ*y) 0 x ∧
      (2/δ-14)*(1-x)≤ℓ := by
  let I := Icc (1-δ) 1
  have hLeft : 1-δ≤1 := by linarith only [hδ]
  have hRight : (1:ℝ)∈I := ⟨hLeft,le_rfl⟩
  have hp (x : ℝ) (hx : x∈I) : 0<x := by have ht := hx.1; linarith only [ht,hStable]
  have hF (x : ℝ) (hx : x∈I) : HasDerivAt (normalFirst δ) (normalSecond δ x) x :=
    normal_potential_second_derivative δ x (hp x hx)
  have hAtOne : normalFirst δ 1=0 := by
    have h := (normal_potential_first_derivative δ 1 (by norm_num)).deriv
    rw [(normal_stationary_jet δ hδ).2.1.deriv] at h
    exact h.symm
  have hContin : ContinuousOn (normalFirst δ) I :=
    fun x hx => (hF x hx).continuousAt.continuousWithinAt
  have hStrict : StrictMonoOn (normalFirst δ) I := by
    apply strictMonoOn_of_deriv_pos (convex_Icc _ _) hContin
    intro x hx
    have hIn : x∈I := interior_subset hx
    rw [(hF x hIn).deriv]
    obtain ⟨hS,hB⟩ := cold_neutrino_interval_stiffness δ x hδ hStable hIn
    exact hS.trans_le hB
  have hBetween : -ℓ∈Icc (normalFirst δ (1-δ)) (normalFirst δ 1) := by
    rw [hAtOne]
    exact ⟨by linarith only [hCap],neg_nonpos.mpr hℓ⟩
  obtain ⟨x,hx,hEquation⟩ := intermediate_value_Icc hLeft hContin hBetween
  have hAffine (z : ℝ) : HasDerivAt (fun y => ℓ*y) ℓ z := by
    simpa using (hasDerivAt_id z).const_mul ℓ
  have hPerturbed (z : ℝ) (hz : z∈I) :
      HasDerivAt (fun y => normalPotential δ y+ℓ*y) (normalFirst δ z+ℓ) z :=
    (normal_potential_first_derivative δ z (hp z hz)).add (hAffine z)
  let f := fun t => normalFirst δ t-(2/δ-14)*t
  have hSlope (z : ℝ) (hz : z∈I) :
      HasDerivAt f (normalSecond δ z-(2/δ-14)) z := by
    have hId : HasDerivAt (fun t : ℝ => t) 1 z := hasDerivAt_id z
    have hLin : HasDerivAt (fun t => (2/δ-14)*t) (2/δ-14) z := by
      simpa only [mul_one] using hId.const_mul (2/δ-14)
    have hSame : f=normalFirst δ-(fun t => (2/δ-14)*t) := by
      funext t
      rfl
    rw [hSame]
    exact (hF z hz).sub hLin
  have hSlopeBound : MonotoneOn f I := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
    · exact fun z hz => (hSlope z hz).continuousAt.continuousWithinAt
    · exact fun z hz => (hSlope z (interior_subset hz)).differentiableAt.differentiableWithinAt
    · intro z hz
      have hIn : z∈I := interior_subset hz
      rw [(hSlope z hIn).deriv]
      exact sub_nonneg.mpr (cold_neutrino_interval_stiffness δ z hδ hStable hIn).2
  have hBound := hSlopeBound hx hRight hx.2
  change normalFirst δ x-(2/δ-14)*x≤normalFirst δ 1-(2/δ-14)*1 at hBound
  rw [hEquation,hAtOne] at hBound
  refine ⟨x,⟨hx,?_,by linarith only [hBound]⟩,?_⟩
  · simpa [hEquation] using hPerturbed x hx
  · rintro z ⟨hz,hStationary,_⟩
    have hBoth := (hPerturbed z hz).unique hStationary
    have hEq : normalFirst δ z= -ℓ := by linarith only [hBoth]
    exact hStrict.injOn hz hx (hEq.trans hEquation.symm)

theorem published_potential_normalization (C y v δ φ : ℝ)
    (hv : 0<v) (hδ : 0<δ) :
    publishedPotential C (loopMassScale y v/δ) y ((1-δ)*v) v φ =
      C+loopNormalization y v*normalPotential δ (φ/v) := by
  unfold publishedPotential loopMassScale loopNormalization normalPotential
  field_simp [Real.pi_ne_zero, hv.ne', hδ.ne'] <;> ring

theorem physical_potential_derivative_jet (C y v δ : ℝ)
    (hv : 0<v) (hδ : 0<δ) :
    let V := publishedPotential C (loopMassScale y v/δ) y ((1-δ)*v) v
    V v=C+loopNormalization y v*δ ∧
    HasDerivAt V 0 v ∧
    HasDerivAt (deriv V) (loopMassScale y v/δ*(1-7*δ)) v := by
  dsimp only
  have hFun := funext (fun φ => published_potential_normalization C y v δ φ hv hδ)
  rw [hFun]
  have hFirst (φ : ℝ) (hφ : 0<φ) :
      HasDerivAt (fun x => C+loopNormalization y v*normalPotential δ (x/v))
        (loopNormalization y v*(normalFirst δ (φ/v)*(1/v))) φ := by
    have hId : HasDerivAt (fun z : ℝ => z) 1 φ := hasDerivAt_id φ
    have hd := (normal_potential_first_derivative δ (φ/v) (div_pos hφ hv)).comp φ (hId.div_const v)
    exact (hd.const_mul (loopNormalization y v)).const_add C
  have hEq :
      deriv (fun x => C+loopNormalization y v*normalPotential δ (x/v)) =ᶠ[𝓝 v]
        (fun x => loopNormalization y v*(normalFirst δ (x/v)*(1/v))) := by
    filter_upwards [Ioi_mem_nhds hv] with x hx
    exact (hFirst x hx).deriv
  have hId : HasDerivAt (fun z : ℝ => z) 1 v := hasDerivAt_id v
  have hComp : HasDerivAt (fun x : ℝ => normalFirst δ (x/v))
      (normalSecond δ (v/v)*(1/v)) v :=
    (normal_potential_second_derivative δ (v/v) (div_pos hv hv)).comp_of_eq v (hId.div_const v) rfl
  have hSecond := ((hComp.mul_const (1/v)).const_mul (loopNormalization y v)).congr_of_eventuallyEq hEq
  refine ⟨?_, ?_, ?_⟩
  · change C+loopNormalization y v*normalPotential δ (v/v)=C+loopNormalization y v*δ
    rw [div_self hv.ne', (normal_stationary_jet δ hδ).1]
  · have hZero : normalFirst δ 1=0 := by
      have h := (normal_potential_first_derivative δ 1 (by norm_num)).deriv
      rw [(normal_stationary_jet δ hδ).2.1.deriv] at h
      exact h.symm
    simpa only [div_self hv.ne',hZero,zero_mul,mul_zero] using hFirst v hv
  · convert hSecond using 1
    rw [div_self hv.ne']
    unfold loopMassScale loopNormalization normalSecond
    simp only [one_pow,Real.log_one,mul_zero,zero_add,one_mul]
    field_simp [Real.pi_ne_zero,hv.ne',hδ.ne'] <;> ring

theorem positive_physical_curvature_region (y v δ : ℝ)
    (hy : 0<y) (hv : 0<v) (hδ : 0<δ) :
    0<loopMassScale y v/δ*(1-7*δ) ↔ δ<1/7 := by
  have hscale : 0<loopMassScale y v/δ := by
    unfold loopMassScale
    positivity
  rw [mul_pos_iff_of_pos_left hscale, sub_pos]
  constructor <;> intro h <;> linarith

theorem positive_physical_curvature_gives_local_minimum (C y v δ : ℝ)
    (hy : 0<y) (hv : 0<v) (hδ : 0<δ) (hStable : δ<1/7) :
    IsLocalMin (publishedPotential C (loopMassScale y v/δ) y ((1-δ)*v) v) v := by
  obtain ⟨_, hFirst, hSecond⟩ := physical_potential_derivative_jet C y v δ hv hδ
  apply isLocalMin_of_deriv_deriv_pos _ hFirst.deriv hFirst.continuousAt
  rw [hSecond.deriv]
  exact (positive_physical_curvature_region y v δ hy hv hδ).2 hStable

theorem physical_curvature_exact_density (y v δ : ℝ) (hy : 0<y) (hv : 0<v) (hδ : 0<δ) :
    let κ := loopMassScale y v/δ*(1-7*δ)
    loopNormalization y v*δ =
      y^2*(y*v)^6/(512*Real.pi^4*(κ+7*loopMassScale y v)) := by
  dsimp only
  have hMass : 0<loopMassScale y v := by unfold loopMassScale; positivity
  have hDen : loopMassScale y v/δ*(1-7*δ)+7*loopMassScale y v = loopMassScale y v/δ := by
    field_simp [hδ.ne'] <;> ring
  rw [hDen]
  unfold loopNormalization loopMassScale
  field_simp [Real.pi_ne_zero, hy.ne', hv.ne', hδ.ne'] <;> ring

theorem physical_mass_approximation_overestimate (y v δ : ℝ) (hy : 0<y) (hv : 0<v)
    (hδ : 0<δ) (hStable : δ<1/7) :
    let κ := loopMassScale y v/δ*(1-7*δ)
    y^2*(y*v)^6/(512*Real.pi^4*κ) =
      loopNormalization y v*δ/(1-7*δ) := by
  dsimp only
  have hFactor : 0<1-7*δ := by linarith
  unfold loopMassScale loopNormalization
  field_simp [Real.pi_ne_zero, hy.ne', hv.ne', hδ.ne', hFactor.ne'] <;> ring

theorem fixed_neutrino_mass_admits_every_stable_density (y v ρ : ℝ)
    (hy : 0<y) (hv : 0<v) (hρ : 0<ρ) (hUpper : ρ<loopNormalization y v/7) :
    ∃ δ, 0<δ ∧ δ<1/7 ∧
      let V := publishedPotential 0 (loopMassScale y v/δ) y ((1-δ)*v) v
      V v=ρ ∧ HasDerivAt V 0 v ∧
      HasDerivAt (deriv V) (loopMassScale y v/δ*(1-7*δ)) v ∧
      0<loopMassScale y v/δ*(1-7*δ) := by
  have hN : 0<loopNormalization y v := by unfold loopNormalization; positivity
  let δ := ρ/loopNormalization y v
  have hδ : 0<δ := div_pos hρ hN
  have hStable : δ<1/7 := by
    dsimp [δ]
    rw [div_lt_iff₀ hN]
    linarith
  obtain ⟨hVal, hFirst, hSecond⟩ := physical_potential_derivative_jet 0 y v δ hv hδ
  refine ⟨δ, hδ, hStable, ?_, hFirst, hSecond, (positive_physical_curvature_region y v δ hy hv hδ).2 hStable⟩
  rw [hVal,zero_add]
  dsimp only [δ]
  field_simp [hN.ne'] <;> ring

theorem finite_constant_transmits_to_stationary_curvature (C D m2 y v0 v M H J : ℝ)
    (hV : 3*M^2*H^2=publishedPotential C m2 y v0 v v)
    (hW : 3*M^2*J^2=publishedPotential (C+D) m2 y v0 v v) :
    3*M^2*J^2-3*M^2*H^2=D ∧
    deriv (publishedPotential (C+D) m2 y v0 v)=deriv (publishedPotential C m2 y v0 v) := by
  have hFun : publishedPotential (C+D) m2 y v0 v =
      fun φ => publishedPotential C m2 y v0 v φ+D := by
    funext φ
    unfold publishedPotential
    ring
  rw [hFun] at hW
  refine ⟨by linarith, ?_⟩
  rw [hFun]
  funext φ
  exact deriv_add_const D

noncomputable def massCalibratedScalePotential (δ s x : ℝ) : ℝ :=
  (1-4*s)*(x-1+δ)^2/δ-x^4*Real.log ((x/Real.exp s)^2)

noncomputable def scalePotentialCorrection (δ s x : ℝ) : ℝ :=
  2*s*x^4-4*s*(x-1+δ)^2/δ

private theorem logarithmic_scale_shift (s x : ℝ) (hx : x≠0) :
    Real.log ((x/Real.exp s)^2)=Real.log (x^2)-2*s := by
  rw [Real.log_pow (x/Real.exp s) 2,Real.log_pow x 2,
      Real.log_div hx (Real.exp_pos _).ne',Real.log_exp]
  push_cast
  ring

theorem mass_calibration_leaves_quartic_scale_shift (δ s x : ℝ) (hx : x≠0) :
    massCalibratedScalePotential δ s x=normalPotential δ x+scalePotentialCorrection δ s x := by
  unfold massCalibratedScalePotential normalPotential scalePotentialCorrection
  rw [logarithmic_scale_shift s x hx]
  ring

theorem quartic_running_cancels_explicit_scale_dependence (δ s x : ℝ) (hx : x≠0) :
    (x-1+δ)^2/δ-x^4*(Real.log ((x/Real.exp s)^2)+2*s)=normalPotential δ x := by
  unfold normalPotential
  rw [logarithmic_scale_shift s x hx]
  ring

theorem mass_calibrated_scale_changes_energy_and_curvature (δ s : ℝ) (hδ : 0<δ) :
    massCalibratedScalePotential δ s 1=δ+2*s*(1-2*δ) ∧
    HasDerivAt (massCalibratedScalePotential δ s) 0 1 ∧
    HasDerivAt (deriv (massCalibratedScalePotential δ s))
      (2/δ-14+8*s*(3-1/δ)) 1 := by
  let P := fun x => normalPotential δ x+scalePotentialCorrection δ s x
  have hN (x : ℝ) (hx : 0<x) : massCalibratedScalePotential δ s =ᶠ[𝓝 x] P := by
    filter_upwards [Ioi_mem_nhds hx] with z hz
    exact mass_calibration_leaves_quartic_scale_shift δ s z hz.ne'
  have hCorrection (x : ℝ) :
      HasDerivAt (scalePotentialCorrection δ s)
        (8*s*x^3-8*s*(x-1+δ)/δ) x := by
    have hi : HasDerivAt (fun y : ℝ => y) 1 x := hasDerivAt_id x
    have ha := (hi.sub_const 1).add_const δ
    unfold scalePotentialCorrection
    convert ((hi.pow 4).const_mul (2*s)).sub (((ha.pow 2).const_mul (4*s)).div_const δ) using 1
    push_cast
    ring
  let Q := fun x => 8*s*x^3-8*s*(x-1+δ)/δ
  have hCorrectionSecond :
      HasDerivAt Q (8*s*(3-1/δ)) 1 := by
    have hi : HasDerivAt (fun y : ℝ => y) 1 1 := hasDerivAt_id 1
    have ha := (hi.sub_const 1).add_const δ
    unfold Q
    convert ((hi.pow 3).const_mul (8*s)).sub ((ha.const_mul (8*s)).div_const δ) using 1
    push_cast
    ring
  have hFun : deriv (massCalibratedScalePotential δ s) =ᶠ[𝓝 (1:ℝ)] (fun x => normalFirst δ x+Q x) := by
    filter_upwards [Ioi_mem_nhds (by norm_num : (0:ℝ)<1)] with x hx
    exact (((normal_potential_first_derivative δ x hx).add (hCorrection x)).congr_of_eventuallyEq (hN x hx)).deriv
  obtain ⟨hV,hFirst,_,_⟩ := normal_stationary_jet δ hδ
  have hQ0 : Q 1=0 := by
    unfold Q
    rw [show (1:ℝ)-1+δ=δ by ring]
    field_simp [hδ.ne'] <;> ring
  have hCorrZero : HasDerivAt (scalePotentialCorrection δ s) 0 1 := by
    rw [←hQ0]
    exact hCorrection 1
  refine ⟨?_,?_,?_⟩
  · rw [mass_calibration_leaves_quartic_scale_shift δ s 1 one_ne_zero,hV]
    unfold scalePotentialCorrection
    field_simp [hδ.ne'] <;> ring
  · simpa using (hFirst.add hCorrZero).congr_of_eventuallyEq (hN 1 (by norm_num))
  · have h2 : HasDerivAt (normalFirst δ) (2/δ-14) 1 := by
      simpa [normalSecond] using normal_potential_second_derivative δ 1 (by norm_num)
    exact (h2.add hCorrectionSecond).congr_of_eventuallyEq hFun

end ImaginedCosmos.Census.NeutrinoCW
