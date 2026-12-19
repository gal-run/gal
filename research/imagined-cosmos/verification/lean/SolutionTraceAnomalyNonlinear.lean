import SolutionTraceAnomaly
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic.LinearCombination
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Basic.Complex.Basic
import Mathlib.Topology.Order.Compact
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FunProp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.TraceAnomaly

open Filter Set
open scoped Topology

noncomputable def homogeneousPotential (M V c d x : ℝ) : ℝ :=
  (-(3/2)*M^2*x^2 - V/(2*x^2)+c*x^6)/(12*d)

noncomputable def potentialForce (M V c d x : ℝ) : ℝ :=
  (-3*M^2*x+V/x^3+6*c*x^5)/(12*d)

noncomputable def homogeneousEnergy (M V c d k x v ρ : ℝ) : ℝ :=
  v^2/2+homogeneousPotential M V c d x+(k-1/(24*d*x^2))*ρ

theorem sqrt_hubble_nonlinear_equation (M V c d x v a ρ : ℝ)
    (hd : d≠0) (hx : x≠0) (hF : matterDensity M V c d (x^2) (2*x*v) (2*v^2+2*x*a)=ρ) :
    a+3*x^2*v+potentialForce M V c d x+ρ/(12*d*x^3)=0 := by
  unfold matterDensity anomalyDensity at hF
  unfold potentialForce
  field_simp [hd,hx]
  linarith only [hF]

theorem potential_derivative (M V c d x : ℝ) (hx : x≠0) :
    HasDerivAt (homogeneousPotential M V c d) (potentialForce M V c d x) x := by
  have hId := hasDerivAt_id x
  have hSq := hId.pow 2
  have hInvSq := hSq.inv (pow_ne_zero 2 hx)
  have hSix := hId.pow 6
  have hd := ((hSq.const_mul (-(3/2)*M^2)).sub (hInvSq.const_mul (V/2))).add (hSix.const_mul c)
  convert hd.div_const (12*d) using 1
  · funext y
    unfold homogeneousPotential
    simp only [Pi.add_apply,Pi.sub_apply,Pi.pow_apply,Pi.inv_apply,id_eq]
    ring
  · unfold potentialForce
    simp only [Pi.pow_apply,id_eq]
    norm_num
    field_simp [hx]
    ring

theorem stationary_potential_curvature (M V c d x : ℝ) (hx : x≠0)
    (hV : V=stationaryVacuum M c (x^4)) :
    HasDerivAt (potentialForce M V c d) (-slopeGap M c (x^2)/d) x := by
  have hId := hasDerivAt_id x
  have hInvCube := (hId.pow 3).inv (pow_ne_zero 3 hx)
  have hFive := hId.pow 5
  have hd := ((hId.const_mul (-3*M^2)).add (hInvCube.const_mul V)).add (hFive.const_mul (6*c))
  convert hd.div_const (12*d) using 1
  · funext y
    unfold potentialForce
    simp only [Pi.add_apply,Pi.pow_apply,Pi.inv_apply,id_eq]
    ring
  · unfold slopeGap stationaryVacuum at *
    rw [hV]
    simp only [Pi.pow_apply,id_eq]
    norm_num
    by_cases hdZero : d=0
    · simp [hdZero]
    · field_simp [hx,hdZero]
      ring

theorem nonlinear_energy_balance (M V c d w k t x v a ρ : ℝ) (X U R : ℝ→ℝ)
    (hd : d≠0) (hx : x≠0)
    (hX₀ : X t=x) (hU₀ : U t=v) (hR₀ : R t=ρ)
    (hX : HasDerivAt X v t) (hU : HasDerivAt U a t)
    (hR : HasDerivAt R (-3*(1+w)*x^2*ρ) t)
    (hF : matterDensity M V c d (x^2) (2*x*v) (2*v^2+2*x*a)=ρ) :
    HasDerivAt (fun u => homogeneousEnergy M V c d k (X u) (U u) (R u))
      (-3*x^2*v^2-3*(1+w)*x^2*(k-1/(24*d*x^2))*ρ) t := by
  have hRecipDen : (24*d)*(X t)^2≠0 := by
    rw [hX₀]
    exact mul_ne_zero (mul_ne_zero (by norm_num) hd) (pow_ne_zero 2 hx)
  have hRecip := ((hX.pow 2).const_mul (24*d)).inv hRecipDen
  have hCoefficient := (hasDerivAt_const t k).sub hRecip
  have hActual := potential_derivative M V c d (X t) (hX₀.symm ▸ hx)
  have hPotential := hActual.comp t hX
  have hEnergy := (((hU.pow 2).div_const 2).add hPotential).add (hCoefficient.mul hR)
  convert hEnergy using 1
  · funext u
    unfold homogeneousEnergy
    simp [Function.comp_def,Pi.pow_apply,div_eq_mul_inv]
  · have hEq := sqrt_hubble_nonlinear_equation M V c d x v a ρ hd hx hF
    simp only [Pi.sub_apply,Pi.inv_apply,Pi.pow_apply,hX₀,hU₀,hR₀,zero_sub]
    have hTerms : -( (24*d)*(2*x*v)) / ((24*d)*x^2)^2 = -v/(12*d*x^3) := by
      field_simp [hd,hx]
      ring
    norm_num at hTerms ⊢
    rw [hTerms]
    linear_combination -v*hEq

theorem nonlinear_energy_dissipation_bound (d w k x v ρ : ℝ) (hw : -1≤w)
    (hρ : 0≤ρ) (hk : 0≤k-1/(24*d*x^2)) :
    -3*x^2*v^2-3*(1+w)*x^2*(k-1/(24*d*x^2))*ρ≤0 := by
  have hFirst : 0≤3*x^2*v^2 := by positivity
  have hSecond : 0≤3*(1+w)*x^2*(k-1/(24*d*x^2))*ρ := by
    exact mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg (by norm_num) (by linarith only [hw]))
      (sq_nonneg x)) hk) hρ
  linarith only [hFirst,hSecond]

theorem stationary_potential_difference (M V c d x y : ℝ) (hd : d≠0) (_hx : x≠0) (hy : y≠0)
    (hV : V=stationaryVacuum M c (x^4)) :
    homogeneousPotential M V c d y-homogeneousPotential M V c d x =
      (y^2-x^2)^2/(12*y^2)*((-(3/2)*M^2+c*(y^4+2*x^2*y^2+3*x^4))/d) := by
  unfold homogeneousPotential stationaryVacuum at *
  rw [hV]
  field_simp [hd,_hx,hy]
  ring

theorem stable_branch_strict_local_potential_minimum (M V c d x : ℝ)
    (hd : d≠0) (hx : 0<x) (hV : V=stationaryVacuum M c (x^4))
    (hGap : 0< -slopeGap M c (x^2)/d) :
    ∀ᶠ y in 𝓝 x, y≠x → homogeneousPotential M V c d x<homogeneousPotential M V c d y := by
  let b := fun y : ℝ => (-(3/2)*M^2+c*(y^4+2*x^2*y^2+3*x^4))/d
  have hContinuous : Continuous b := by
    unfold b
    fun_prop
  have hb : 0<b x := by
    have hEq : b x=(3/2)*(-slopeGap M c (x^2)/d) := by
      unfold b slopeGap
      ring
    rw [hEq]
    exact mul_pos (by norm_num) hGap
  have hNear : ∀ᶠ y in 𝓝 x, 0<b y := hContinuous.continuousAt (Ioi_mem_nhds hb)
  filter_upwards [Ioi_mem_nhds hx,hNear] with y hy hby hNe
  have hy' : 0<y := hy
  have hNeSq : y^2-x^2≠0 := by
    intro hEq
    have hProduct : (y-x)*(y+x)=0 := by nlinarith only [hEq]
    exact hNe (sub_eq_zero.mp ((mul_eq_zero.mp hProduct).resolve_right (add_pos hy' hx).ne'))
  have hDiff := stationary_potential_difference M V c d x y hd hx.ne' hy'.ne' hV
  have hPos : 0<homogeneousPotential M V c d y-homogeneousPotential M V c d x := by
    rw [hDiff]
    exact mul_pos (div_pos (sq_pos_of_ne_zero hNeSq) (by positivity)) hby
  exact sub_pos.mp hPos

theorem total_energy_dominates_potential (M V c d k x v ρ : ℝ)
    (hρ : 0≤ρ) (hk : 0≤k-1/(24*d*x^2)) :
    homogeneousPotential M V c d x≤homogeneousEnergy M V c d k x v ρ := by
  unfold homogeneousEnergy
  have hK : 0≤(k-1/(24*d*x^2))*ρ := mul_nonneg hk hρ
  linarith only [sq_nonneg v,hK]

theorem positive_interval_admits_matter_energy_coefficient (d L : ℝ) (hd : d≠0) (hL : 0<L) :
    ∃ k, ∀ x≥L, 0≤k-1/(24*d*x^2) := by
  let k := max 0 (1/(24*d*L^2))
  refine ⟨k,?_⟩
  intro x hx
  apply sub_nonneg.2
  rcases lt_or_gt_of_ne hd with hn | hp
  · apply le_trans _ (le_max_left _ _)
    exact div_nonpos_of_nonneg_of_nonpos (by norm_num)
      (mul_nonpos_of_nonpos_of_nonneg (mul_nonpos_of_nonneg_of_nonpos (by norm_num) hn.le) (sq_nonneg x))
  · apply le_trans _ (le_max_right _ _)
    have hD : 0<24*d*L^2 := by positivity
    have hOrder : 24*d*L^2≤24*d*x^2 :=
      mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hL.le hx 2) (by positivity)
    exact one_div_le_one_div_of_le hD hOrder

theorem stable_branch_admits_energy_barrier (M V c d x : ℝ)
    (hd : d≠0) (hx : 0<x) (hV : V=stationaryVacuum M c (x^4))
    (hGap : 0< -slopeGap M c (x^2)/d) :
    ∃ L U k : ℝ, 0<L ∧ x∈Ioo L U ∧
      homogeneousPotential M V c d x<homogeneousPotential M V c d L ∧
      homogeneousPotential M V c d x<homogeneousPotential M V c d U ∧
      (∀ y∈Icc L U, 0≤k-1/(24*d*y^2)) := by
  have hNear := stable_branch_strict_local_potential_minimum M V c d x hd hx hV hGap
  obtain ⟨ε,hε,hBall⟩ := Metric.eventually_nhds_iff.1 hNear
  let r := min ε x/2
  have hr : 0<r := div_pos (lt_min hε hx) (by norm_num)
  have hrε : r<ε := by
    have hm := min_le_left ε x
    unfold r
    linarith only [hm,hε]
  have hrx : r<x := by
    have hm := min_le_right ε x
    unfold r
    linarith only [hm,hx]
  have hLeft : 0<x-r := sub_pos.mpr hrx
  obtain ⟨k,hk⟩ := positive_interval_admits_matter_energy_coefficient d (x-r) hd hLeft
  refine ⟨x-r,x+r,k,hLeft,⟨sub_lt_self _ hr,lt_add_of_pos_right _ hr⟩,?_,?_,?_⟩
  · have hp : dist (x-r) x < ε := by
      rw [Real.dist_eq,show x-r-x= -r by ring,abs_neg,abs_of_pos hr]
      exact hrε
    exact hBall hp (ne_of_lt (sub_lt_self _ hr))
  · have hp : dist (x+r) x < ε := by
      rw [Real.dist_eq,show x+r-x=r by ring,abs_of_pos hr]
      exact hrε
    exact hBall hp (ne_of_gt (lt_add_of_pos_right _ hr))
  · exact fun y hy => hk y hy.1

theorem energy_barrier_traps_state (X E : ℝ→ℝ) (L U t₀ : ℝ)
    (hX : Continuous X) (hInitial : X t₀∈Ioo L U)
    (hReg : ∀ t, X t∈Icc L U → DifferentiableAt ℝ E t)
    (hDecay : ∀ t, X t∈Ioo L U → deriv E t≤0)
    (hEdge : ∀ t, (X t=L ∨ X t=U) → E t₀<E t) :
    ∀ t≥t₀, X t∈Ioo L U := by
  have findEdge (s : ℝ) (hs : t₀≤s) (hOutside : X s∉Ioo L U) :
      ∃ r∈Icc t₀ s, X r=L ∨ X r=U := by
    by_cases hLeft : L<X s
    · have hRight : U≤X s := le_of_not_gt (fun h => hOutside ⟨hLeft,h⟩)
      obtain ⟨r,hr,hru⟩ := intermediate_value_Icc hs hX.continuousOn
        (show U∈Icc (X t₀) (X s) from ⟨hInitial.2.le,hRight⟩)
      exact ⟨r,hr,Or.inr hru⟩
    · have hLeft' : X s≤L := le_of_not_gt hLeft
      obtain ⟨r,hr,hrl⟩ := intermediate_value_Icc' hs hX.continuousOn
        (show L∈Icc (X s) (X t₀) from ⟨hLeft',hInitial.1.le⟩)
      exact ⟨r,hr,Or.inl hrl⟩
  intro t ht
  by_contra hOutside
  let edge : Set ℝ := {L,U}
  let hit : Set ℝ := Icc t₀ t ∩ X ⁻¹' edge
  have hEdgeClosed : IsClosed edge := by
    have hEq : edge=({L}:Set ℝ) ∪ {U} := by ext s; simp [edge,or_comm]
    rw [hEq]
    exact isClosed_singleton.union isClosed_singleton
  have hCompact : IsCompact hit := isCompact_Icc.inter_right (hEdgeClosed.preimage hX)
  have hNonempty : hit.Nonempty := by
    obtain ⟨r,hr,hrEdge⟩ := findEdge t ht hOutside
    exact ⟨r,hr,by simpa only [Set.mem_preimage,edge,Set.mem_insert_iff,Set.mem_singleton_iff] using hrEdge⟩
  obtain ⟨b,hb,hMinimum⟩ := hCompact.exists_isMinOn hNonempty continuous_id.continuousOn
  have hbTime : b∈Icc t₀ t := hb.1
  have hbEdge : X b=L ∨ X b=U := by
    simpa only [Set.mem_preimage,edge,Set.mem_insert_iff,Set.mem_singleton_iff] using hb.2
  have hBefore (s : ℝ) (hs₀ : t₀≤s) (hsb : s<b) : X s∈Ioo L U := by
    by_contra hOutside'
    obtain ⟨r,hr,hrEdge⟩ := findEdge s hs₀ hOutside'
    have hrHit : r∈hit := ⟨⟨hr.1,hr.2.trans (hsb.le.trans hbTime.2)⟩,
      by simpa only [Set.mem_preimage,edge,Set.mem_insert_iff,Set.mem_singleton_iff] using hrEdge⟩
    have hbMin : b≤r := hMinimum hrHit
    exact (not_lt_of_ge hbMin) (hr.2.trans_lt hsb)
  have hClosedRange (s : ℝ) (hs : s∈Icc t₀ b) : X s∈Icc L U := by
    rcases lt_or_eq_of_le hs.2 with hlt | rfl
    · have h := hBefore s hs.1 hlt
      exact ⟨h.1.le,h.2.le⟩
    · rcases hbEdge with h | h
      · rw [h]
        exact ⟨le_refl _,hInitial.1.le.trans hInitial.2.le⟩
      · rw [h]
        exact ⟨hInitial.1.le.trans hInitial.2.le,le_refl _⟩
  have hE : AntitoneOn E (Icc t₀ b) := by
    apply antitoneOn_of_deriv_nonpos (convex_Icc _ _)
    · exact fun s hs => (hReg s (hClosedRange s hs)).continuousAt.continuousWithinAt
    · exact fun s hs => (hReg s (hClosedRange s (interior_subset hs))).differentiableWithinAt
    · intro s hs
      rw [interior_Icc] at hs
      exact hDecay s (hBefore s hs.1.le hs.2)
  have hReverse : E b≤E t₀ := hE ⟨le_refl _,hbTime.1⟩ ⟨hbTime.1,le_refl _⟩ hbTime.1
  exact (not_lt_of_ge hReverse) (hEdge b hbEdge)

theorem anomaly_homogeneous_energy_trapping (M V c d w k L U t₀ : ℝ) (X S A R : ℝ→ℝ)
    (hd : d≠0) (hw : -1≤w) (hL : 0<L) (hInitial : X t₀∈Ioo L U)
    (hX : ∀ t, HasDerivAt X (S t) t) (hS : ∀ t, HasDerivAt S (A t) t)
    (hR : ∀ t, HasDerivAt R (-3*(1+w)*(X t)^2*R t) t)
    (hρ : ∀ t, 0≤R t) (hk : ∀ x∈Icc L U, 0≤k-1/(24*d*x^2))
    (hF : ∀ t, matterDensity M V c d ((X t)^2) (2*X t*S t)
      (2*(S t)^2+2*X t*A t)=R t)
    (hStartL : homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d L)
    (hStartU : homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d U) :
    ∀ t≥t₀, X t∈Ioo L U := by
  let E := fun t => homogeneousEnergy M V c d k (X t) (S t) (R t)
  have hXc : Continuous X := continuous_iff_continuousAt.2 (fun t => (hX t).continuousAt)
  have hLU : L≤U := hInitial.1.le.trans hInitial.2.le
  have hE (t : ℝ) (ht : X t∈Icc L U) : HasDerivAt E
      (-3*(X t)^2*(S t)^2-3*(1+w)*(X t)^2*(k-1/(24*d*(X t)^2))*R t) t :=
    nonlinear_energy_balance M V c d w k t (X t) (S t) (A t) (R t) X S R hd
      (hL.trans_le ht.1).ne' rfl rfl rfl (hX t) (hS t) (hR t) (hF t)
  apply energy_barrier_traps_state X E L U t₀ hXc hInitial
  · exact fun t ht => (hE t ht).differentiableAt
  · intro t ht
    have htClosed : X t∈Icc L U := ⟨ht.1.le,ht.2.le⟩
    rw [(hE t htClosed).deriv]
    exact nonlinear_energy_dissipation_bound d w k _ _ _ hw (hρ t) (hk _ htClosed)
  · intro t ht
    have htClosed : X t∈Icc L U := by
      rcases ht with h | h
      · rw [h]
        exact ⟨le_refl _,hLU⟩
      · rw [h]
        exact ⟨hLU,le_refl _⟩
    have hLower := total_energy_dominates_potential M V c d k (X t) (S t) (R t) (hρ t) (hk _ htClosed)
    rcases ht with h | h
    · rw [h] at hLower
      exact hStartL.trans_le (by simpa only [E,h] using hLower)
    · rw [h] at hLower
      exact hStartU.trans_le (by simpa only [E,h] using hLower)

noncomputable def dampingPrimitive (z x : ℝ) : ℝ :=
  (3/4)*x^4-z*x^3+z^4/4

noncomputable def nonlinearLyapunov (M V c d k z ε x v ρ : ℝ) : ℝ :=
  homogeneousEnergy M V c d k x v ρ-homogeneousPotential M V c d z+
    ε*((x-z)*v+dampingPrimitive z x)

noncomputable def nonlinearLyapunovRate (M V c d w k z ε x v ρ : ℝ) : ℝ :=
  -(3*x^2-ε)*v^2-ε*(x-z)*potentialForce M V c d x-
    (3*(1+w)*x^2*(k-1/(24*d*x^2))+ε*(x-z)/(12*d*x^3))*ρ

noncomputable def homogeneousDeviation (z x v ρ : ℝ) : ℝ :=
  (x-z)^2+v^2+ρ

noncomputable def potentialQuotient (M c d z x : ℝ) : ℝ :=
  ((x+z)^2/(12*x^2))*((-(3/2)*M^2+c*(x^4+2*z^2*x^2+3*z^4))/d)

noncomputable def forceQuotient (M c d z x : ℝ) : ℝ :=
  (x+z)*(x^2+z^2)*(-3*M^2+6*c*(x^4+z^4))/(12*d*x^3)

theorem damping_primitive_factor (z x : ℝ) :
    dampingPrimitive z x=(x-z)^2*((3*x^2+2*x*z+z^2)/4) := by
  unfold dampingPrimitive
  ring

theorem damping_primitive_derivative (z x : ℝ) :
    HasDerivAt (dampingPrimitive z) (3*x^2*(x-z)) x := by
  have hId : HasDerivAt (id : ℝ→ℝ) 1 x := hasDerivAt_id x
  have hPolynomial := (((hId.pow 4).const_mul (3/4)).sub ((hId.pow 3).const_mul z)).add_const (z^4/4)
  convert hPolynomial using 1
  · funext y
    simp only [dampingPrimitive,Pi.sub_apply,Pi.pow_apply,id_eq]
  · norm_num [id_eq]
    ring

theorem stationary_potential_quadratic_factor (M V c d z x : ℝ)
    (hd : d≠0) (hz : z≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4)) :
    homogeneousPotential M V c d x-homogeneousPotential M V c d z =
      (x-z)^2*potentialQuotient M c d z x := by
  rw [stationary_potential_difference M V c d z x hd hz hx hV]
  unfold potentialQuotient
  have hSq : (x^2-z^2)^2=(x-z)^2*(x+z)^2 := by ring
  rw [hSq]
  ring

theorem stationary_force_linear_factor (M V c d z x : ℝ)
    (hd : d≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4)) :
    potentialForce M V c d x=(x-z)*forceQuotient M c d z x := by
  unfold potentialForce forceQuotient
  rw [hV]
  unfold stationaryVacuum
  field_simp [hd,hx]
  ring

theorem stationary_energy_quotients_at_equilibrium (M c d z : ℝ) (hd : d≠0) (hz : z≠0) :
    potentialQuotient M c d z z=(-slopeGap M c (z^2)/d)/2 ∧
    forceQuotient M c d z z=-slopeGap M c (z^2)/d := by
  unfold potentialQuotient forceQuotient slopeGap
  constructor <;> field_simp [hd,hz] <;> ring

theorem nonlinear_lyapunov_balance (M V c d w k z ε t : ℝ) (X S A R : ℝ→ℝ)
    (hd : d≠0) (hx : X t≠0)
    (hX : HasDerivAt X (S t) t) (hS : HasDerivAt S (A t) t)
    (hR : HasDerivAt R (-3*(1+w)*(X t)^2*R t) t)
    (hF : matterDensity M V c d ((X t)^2) (2*X t*S t)
      (2*(S t)^2+2*X t*A t)=R t) :
    HasDerivAt (fun u => nonlinearLyapunov M V c d k z ε (X u) (S u) (R u))
      (nonlinearLyapunovRate M V c d w k z ε (X t) (S t) (R t)) t := by
  have hE := nonlinear_energy_balance M V c d w k t (X t) (S t) (A t) (R t) X S R
    hd hx rfl rfl rfl hX hS hR hF
  have hPrim := (damping_primitive_derivative z (X t)).comp t hX
  have hCross := (hX.sub_const z).mul hS
  have hRest := (hCross.add hPrim).const_mul ε
  convert (hE.sub_const (homogeneousPotential M V c d z)).add hRest using 1
  · funext u
    simp only [nonlinearLyapunov,Pi.add_apply,Pi.mul_apply,Function.comp_apply]
  · have hEq := sqrt_hubble_nonlinear_equation M V c d (X t) (S t) (A t) (R t) hd hx hF
    simp only [nonlinearLyapunovRate]
    linear_combination -ε*(X t-z)*hEq

theorem energy_exponential_comparison (E G : ℝ→ℝ) (decay t₀ : ℝ)
    (hDeriv : ∀ t≥t₀, HasDerivAt E (G t) t)
    (hDissipates : ∀ t≥t₀, G t≤-decay*E t) :
    ∀ t≥t₀, E t≤E t₀*Real.exp (-decay*(t-t₀)) := by
  let weight := fun t : ℝ => Real.exp (decay*(t-t₀))
  have hw (t : ℝ) : HasDerivAt weight (decay*weight t) t := by
    have hl := ((hasDerivAt_id t).sub_const t₀).const_mul decay
    simpa only [weight,id_eq,mul_one,mul_comm] using hl.exp
  have hF (t : ℝ) (ht : t₀≤t) :
      HasDerivAt (fun u => weight u*E u) (weight t*(decay*E t+G t)) t := by
    convert (hw t).mul (hDeriv t ht) using 1
    ring
  have hAntitone : AntitoneOn (fun u => weight u*E u) (Ici t₀) := by
    apply antitoneOn_of_deriv_nonpos (convex_Ici _)
    · exact fun t ht => (hF t ht).continuousAt.continuousWithinAt
    · exact fun t ht => (hF t (interior_subset ht)).differentiableAt.differentiableWithinAt
    · intro t ht
      have ht' : t₀≤t := interior_subset ht
      rw [(hF t ht').deriv]
      exact mul_nonpos_of_nonneg_of_nonpos (Real.exp_pos _).le (by linarith only [hDissipates t ht'])
  intro t ht
  have hBound := hAntitone ((Set.mem_Ici).2 (le_refl t₀)) ((Set.mem_Ici).2 ht) ht
  have hOne : weight t₀=1 := by simp [weight]
  change weight t*E t≤weight t₀*E t₀ at hBound
  rw [hOne,one_mul] at hBound
  have hPositive : 0<weight t := Real.exp_pos _
  have hDiv : E t≤E t₀/weight t := (le_div_iff₀ hPositive).2 (by simpa [mul_comm] using hBound)
  simpa only [weight,div_eq_mul_inv,←Real.exp_neg,neg_mul] using hDiv

theorem nonlinear_lyapunov_coercivity (M V c d k z ε x v ρ p P D C : ℝ)
    (hd : d≠0) (hz : z≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4))
    (hρ : 0≤ρ) (hε : 0≤ε) (hεp : ε≤p) (hεhalf : ε≤1/2)
    (hPotLower : p≤potentialQuotient M c d z x) (hPotUpper : potentialQuotient M c d z x≤P)
    (hDampLower : 0≤(3*x^2+2*x*z+z^2)/4) (hDampUpper : (3*x^2+2*x*z+z^2)/4≤D)
    (hMatterLower : 1≤k-1/(24*d*x^2)) (hMatterUpper : k-1/(24*d*x^2)≤C) :
    min (p/2) (1/4)*homogeneousDeviation z x v ρ≤nonlinearLyapunov M V c d k z ε x v ρ ∧
    nonlinearLyapunov M V c d k z ε x v ρ≤
      max (P+ε*(1/2+D)) (max (1/2+ε/2) C)*homogeneousDeviation z x v ρ := by
  let y := x-z
  let A : ℝ := min (p/2) (1/4)
  let B : ℝ := max (P+ε*(1/2+D)) (max (1/2+ε/2) C)
  let PQ := potentialQuotient M c d z x
  let DC := (3*x^2+2*x*z+z^2)/4
  let MC := k-1/(24*d*x^2)
  have hValue : nonlinearLyapunov M V c d k z ε x v ρ =
      v^2/2+y^2*PQ+MC*ρ+ε*(y*v+y^2*DC) := by
    have hPot := stationary_potential_quadratic_factor M V c d z x hd hz hx hV
    unfold nonlinearLyapunov homogeneousEnergy y PQ MC DC
    rw [damping_primitive_factor]
    linarith only [hPot]
  have hUpperMix : y*v≤(y^2+v^2)/2 := by nlinarith only [sq_nonneg (y-v)]
  have hLowerMix : -(y^2+v^2)/2≤y*v := by nlinarith only [sq_nonneg (y+v)]
  have hCorrectionUpper : ε*(y*v+y^2*DC)≤ε*((y^2+v^2)/2+y^2*D) := by
    apply mul_le_mul_of_nonneg_left _ hε
    exact add_le_add hUpperMix (mul_le_mul_of_nonneg_left hDampUpper (sq_nonneg y))
  have hCorrectionLower : ε*(-(y^2+v^2)/2)≤ε*(y*v+y^2*DC) := by
    apply mul_le_mul_of_nonneg_left _ hε
    exact hLowerMix.trans (le_add_of_nonneg_right (mul_nonneg (sq_nonneg y) hDampLower))
  have hAY : A≤p/2 := min_le_left _ _
  have hAV : A≤1/4 := min_le_right _ _
  have hAR : A≤1 := hAV.trans (by norm_num)
  have hBY : P+ε*(1/2+D)≤B := le_max_left _ _
  have hBV : 1/2+ε/2≤B := (le_max_left _ _).trans (le_max_right _ _)
  have hBR : C≤B := (le_max_right _ _).trans (le_max_right _ _)
  rw [hValue]
  change A*(y^2+v^2+ρ)≤_ ∧ _≤B*(y^2+v^2+ρ)
  constructor
  · calc
      A*(y^2+v^2+ρ) = A*y^2+A*v^2+A*ρ := by ring
      _ ≤ (p/2)*y^2+(1/4)*v^2+1*ρ := by
        exact add_le_add (add_le_add (mul_le_mul_of_nonneg_right hAY (sq_nonneg y))
          (mul_le_mul_of_nonneg_right hAV (sq_nonneg v))) (mul_le_mul_of_nonneg_right hAR hρ)
      _ ≤ _ := by
        have hY := mul_le_mul_of_nonneg_right (show p≤PQ from hPotLower) (sq_nonneg y)
        have hR := mul_le_mul_of_nonneg_right (show 1≤MC from hMatterLower) hρ
        have heY := mul_le_mul_of_nonneg_right hεp (sq_nonneg y)
        have heV := mul_le_mul_of_nonneg_right hεhalf (sq_nonneg v)
        linarith only [hY,hR,heY,heV,hCorrectionLower]
  · calc
      _ ≤ (P+ε*(1/2+D))*y^2+(1/2+ε/2)*v^2+C*ρ := by
        have hY := mul_le_mul_of_nonneg_right (show PQ≤P from hPotUpper) (sq_nonneg y)
        have hR := mul_le_mul_of_nonneg_right (show MC≤C from hMatterUpper) hρ
        linarith only [hY,hR,hCorrectionUpper]
      _ ≤ B*y^2+B*v^2+B*ρ :=
        add_le_add (add_le_add (mul_le_mul_of_nonneg_right hBY (sq_nonneg y))
          (mul_le_mul_of_nonneg_right hBV (sq_nonneg v))) (mul_le_mul_of_nonneg_right hBR hρ)
      _ = B*(y^2+v^2+ρ) := by ring

theorem nonlinear_lyapunov_dissipation (M V c d w k z ε x v ρ a m f : ℝ)
    (hd : d≠0) (hx : x≠0) (hV : V=stationaryVacuum M c (z^4)) (hρ : 0≤ρ)
    (hε : 0≤ε) (_ha : 0≤a) (hm : 0≤m) (hεa : ε≤a/2) (hεm : ε≤m/2)
    (hDamp : a≤3*x^2) (hDilute : m≤3*(1+w)*x^2) (hForce : f≤forceQuotient M c d z x)
    (hMatter : 1≤k-1/(24*d*x^2)) (hSource : -1≤(x-z)/(12*d*x^3)) :
    nonlinearLyapunovRate M V c d w k z ε x v ρ≤
      -min (a/2) (min (ε*f) (m/2))*homogeneousDeviation z x v ρ := by
  let y := x-z
  let G := min (a/2) (min (ε*f) (m/2))
  have hAcceleration : a/2≤3*x^2-ε := by linarith only [hεa,hDamp]
  have hVelo := mul_le_mul_of_nonneg_right hAcceleration (sq_nonneg v)
  have hRestore : ε*f*y^2≤ε*y*potentialForce M V c d x := by
    rw [stationary_force_linear_factor M V c d z x hd hx hV]
    change ε*f*y^2≤ε*y*(y*forceQuotient M c d z x)
    calc
      _ = (ε*y^2)*f := by ring
      _ ≤ (ε*y^2)*forceQuotient M c d z x :=
        mul_le_mul_of_nonneg_left hForce (mul_nonneg hε (sq_nonneg y))
      _ = _ := by ring
  have hMatterFirst : m≤3*(1+w)*x^2*(k-1/(24*d*x^2)) := by
    calc
      m ≤ 3*(1+w)*x^2 := hDilute
      _ = 3*(1+w)*x^2*1 := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_left hMatter (hm.trans hDilute)
  have hMatterSecond : -ε≤ε*y/(12*d*x^3) := by
    have h := mul_le_mul_of_nonneg_left hSource hε
    simpa only [y,mul_neg,mul_one,div_eq_mul_inv,mul_assoc] using h
  have hMatterCoeff : m/2≤3*(1+w)*x^2*(k-1/(24*d*x^2))+ε*y/(12*d*x^3) := by
    linarith only [hMatterFirst,hMatterSecond,hεm]
  have hDens := mul_le_mul_of_nonneg_right hMatterCoeff hρ
  have hGV : G≤a/2 := min_le_left _ _
  have hGX : G≤ε*f := (min_le_right _ _).trans (min_le_left _ _)
  have hGR : G≤m/2 := (min_le_right _ _).trans (min_le_right _ _)
  have hSum : G*(y^2+v^2+ρ)≤(ε*f)*y^2+(a/2)*v^2+(m/2)*ρ := by
    rw [mul_add,mul_add]
    exact add_le_add (add_le_add (mul_le_mul_of_nonneg_right hGX (sq_nonneg y))
      (mul_le_mul_of_nonneg_right hGV (sq_nonneg v))) (mul_le_mul_of_nonneg_right hGR hρ)
  unfold nonlinearLyapunovRate homogeneousDeviation
  change -(3*x^2-ε)*v^2-ε*y*potentialForce M V c d x-
    (3*(1+w)*x^2*(k-1/(24*d*x^2))+ε*y/(12*d*x^3))*ρ ≤ -G*(y^2+v^2+ρ)
  linarith only [hVelo,hRestore,hDens,hSum]

set_option maxHeartbeats 1000000 in
theorem stable_branch_has_strict_lyapunov_neighborhood (M V c d w z : ℝ)
    (hd : d≠0) (hw : -1<w) (hz : 0<z) (hV : V=stationaryVacuum M c (z^4))
    (hGap : 0< -slopeGap M c (z^2)/d) :
    ∃ L U k ε α β γ : ℝ, 0<L ∧ z∈Ioo L U ∧ 0<ε ∧ 0<α ∧ 0<β ∧ 0<γ ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d L ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d U ∧
      (∀ x∈Icc L U, 0≤k-1/(24*d*x^2)) ∧
      ∀ x∈Icc L U, ∀ v ρ, 0≤ρ →
        α*homogeneousDeviation z x v ρ≤nonlinearLyapunov M V c d k z ε x v ρ ∧
        nonlinearLyapunov M V c d k z ε x v ρ≤β*homogeneousDeviation z x v ρ ∧
        nonlinearLyapunovRate M V c d w k z ε x v ρ≤-γ*homogeneousDeviation z x v ρ := by
  let q := -slopeGap M c (z^2)/d
  have hq : 0<q := hGap
  let a : ℝ := 3*(z/2)^2
  let m : ℝ := 3*(1+w)*(z/2)^2
  let ε : ℝ := min (q/4) (min (1/2) (min (a/2) (m/2)))
  have hW : 0<1+w := by linarith only [hw]
  have ha : 0<a := by unfold a; positivity
  have hm : 0<m := by unfold m; positivity
  have hε : 0<ε := lt_min (by positivity) (lt_min (by norm_num) (lt_min (by positivity) (by positivity)))
  have hεq : ε≤q/4 := min_le_left _ _
  have hε1 : ε≤1/2 := (min_le_right _ _).trans (min_le_left _ _)
  have hεa : ε≤a/2 := (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _))
  have hεm : ε≤m/2 := (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _))
  obtain ⟨k₀,hk₀⟩ := positive_interval_admits_matter_energy_coefficient d (z/2) hd (by positivity)
  let k := k₀+1
  have hMatter (x : ℝ) (hx : z/2≤x) : 1≤k-1/(24*d*x^2) := by
    unfold k
    linarith only [hk₀ x hx]
  let DC := fun x : ℝ => (3*x^2+2*x*z+z^2)/4
  let MC := fun x : ℝ => k-1/(24*d*x^2)
  let source := fun x : ℝ => (x-z)/(12*d*x^3)
  let D := DC z+1
  let C := MC z+1
  have hPC : ContinuousAt (potentialQuotient M c d z) z := by
    unfold potentialQuotient
    have hNum : ContinuousAt (fun x : ℝ => (x+z)^2) z := by fun_prop
    have hDen : ContinuousAt (fun x : ℝ => 12*x^2) z := by fun_prop
    have hRest : ContinuousAt (fun x : ℝ => (-(3/2)*M^2+c*(x^4+2*z^2*x^2+3*z^4))/d) z := by fun_prop
    exact (hNum.div hDen (by positivity)).mul hRest
  have hDenC : ContinuousAt (fun x : ℝ => 12*d*x^3) z := by fun_prop
  have hDen : 12*d*z^3≠0 := mul_ne_zero (mul_ne_zero (by norm_num) hd) (pow_ne_zero 3 hz.ne')
  have hFC : ContinuousAt (forceQuotient M c d z) z := by
    unfold forceQuotient
    have hNum : ContinuousAt (fun x : ℝ => (x+z)*(x^2+z^2)*(-3*M^2+6*c*(x^4+z^4))) z := by fun_prop
    exact hNum.div hDenC hDen
  have hSC : ContinuousAt source z := by
    unfold source
    have hNum : ContinuousAt (fun x : ℝ => x-z) z := by fun_prop
    exact hNum.div hDenC hDen
  have hDC : ContinuousAt DC z := by unfold DC; fun_prop
  have hMC : ContinuousAt MC z := by
    unfold MC
    have hD : ContinuousAt (fun x : ℝ => 24*d*x^2) z := by fun_prop
    have hNe : 24*d*z^2≠0 := mul_ne_zero (mul_ne_zero (by norm_num) hd) (pow_ne_zero 2 hz.ne')
    exact continuousAt_const.sub (continuousAt_const.div hD hNe)
  obtain ⟨hPz,hFz⟩ := stationary_energy_quotients_at_equilibrium M c d z hd hz.ne'
  have hp : potentialQuotient M c d z z∈Ioo (q/4) q := by
    change q/4<potentialQuotient M c d z z ∧ potentialQuotient M c d z z<q
    change potentialQuotient M c d z z=q/2 at hPz
    rw [hPz]
    exact ⟨by linarith only [hq],by linarith only [hq]⟩
  have hf : forceQuotient M c d z z∈Ioi (q/2) := by
    change forceQuotient M c d z z=q at hFz
    change q/2<forceQuotient M c d z z
    rw [hFz]
    linarith only [hq]
  have hs : -1<source z := by simp [source]
  have hDcenter : DC z<D := by unfold D; exact lt_add_of_pos_right _ one_pos
  have hCcenter : MC z<C := by unfold C; exact lt_add_of_pos_right _ one_pos
  have hNear : ∀ᶠ x in 𝓝 z, (q/4<potentialQuotient M c d z x ∧ potentialQuotient M c d z x<q) ∧
      q/2<forceQuotient M c d z x ∧ -1<source x ∧ DC x<D ∧ MC x<C := by
    filter_upwards [hPC (Ioo_mem_nhds hp.1 hp.2),hFC (Ioi_mem_nhds hf),
      hSC (Ioi_mem_nhds hs),hDC (Iio_mem_nhds hDcenter),hMC (Iio_mem_nhds hCcenter)]
      with x hpx hfx hsx hdx hcx
    exact ⟨hpx,hfx,hsx,hdx,hcx⟩
  obtain ⟨δ,hδ,hBall⟩ := Metric.eventually_nhds_iff.1 hNear
  let r := min δ z/4
  let L := z-r
  let U := z+r
  have hr : 0<r := div_pos (lt_min hδ hz) (by norm_num)
  have hrδ : r<δ := by
    have h := min_le_left δ z
    unfold r
    linarith only [h,hδ]
  have hrz : r<z/2 := by
    have h := min_le_right δ z
    unfold r
    linarith only [h,hz]
  have hL : 0<L := by unfold L; linarith only [hrz,hz]
  have hzI : z∈Ioo L U := ⟨sub_lt_self _ hr,lt_add_of_pos_right _ hr⟩
  have hRange (x : ℝ) (hx : x∈Icc L U) : z/2≤x ∧ x∈Metric.ball z δ := by
    have hLow : z-r≤x := hx.1
    have hHigh : x≤z+r := hx.2
    refine ⟨by linarith only [hLow,hrz],?_⟩
    rw [Metric.mem_ball,Real.dist_eq,abs_lt]
    exact ⟨by linarith only [hLow,hrδ],by linarith only [hHigh,hrδ]⟩
  have hLowerEnergy (x : ℝ) (hx : x∈Icc L U) (hne : x≠z) :
      homogeneousPotential M V c d z<homogeneousPotential M V c d x := by
    obtain ⟨hxLower,hxBall⟩ := hRange x hx
    have hxPos : 0<x := (half_pos hz).trans_le hxLower
    have hqx : 0<potentialQuotient M c d z x := (by positivity : 0<q/4).trans (hBall hxBall).1.1
    apply sub_pos.mp
    rw [stationary_potential_quadratic_factor M V c d z x hd hz.ne' hxPos.ne' hV]
    exact mul_pos (sq_pos_of_ne_zero (sub_ne_zero.mpr hne)) hqx
  let α : ℝ := min ((q/4)/2) (1/4)
  let β : ℝ := max (q+ε*(1/2+D)) (max (1/2+ε/2) C)
  let γ : ℝ := min (a/2) (min (ε*(q/2)) (m/2))
  have hα : 0<α := lt_min (by positivity) (by norm_num)
  have hβ : 0<β := (show 0<1/2+ε/2 by positivity).trans_le
    ((le_max_left _ _).trans (le_max_right _ _))
  have hγ : 0<γ := lt_min (by positivity) (lt_min (by positivity) (by positivity))
  have hLU : L≤U := hzI.1.le.trans hzI.2.le
  refine ⟨L,U,k,ε,α,β,γ,hL,hzI,hε,hα,hβ,hγ,
      hLowerEnergy L ⟨le_refl _,hLU⟩ hzI.1.ne,
      hLowerEnergy U ⟨hLU,le_refl _⟩ hzI.2.ne',?_,?_⟩
  · intro x hx
    exact (by norm_num : (0:ℝ)≤1).trans (hMatter x (hRange x hx).1)
  · intro x hx v ρ hρ
    obtain ⟨hxLower,hxBall⟩ := hRange x hx
    obtain ⟨hPot,hForce,hSource,hDampUpper,hMatterUpper⟩ := hBall hxBall
    have hxPos : 0<x := (half_pos hz).trans_le hxLower
    have hSq := pow_le_pow_left₀ (half_pos hz).le hxLower 2
    have haBound : a≤3*x^2 := mul_le_mul_of_nonneg_left hSq (by norm_num)
    have hmBound : m≤3*(1+w)*x^2 := mul_le_mul_of_nonneg_left hSq (by positivity)
    have hDampLower : 0≤(3*x^2+2*x*z+z^2)/4 := by positivity
    have hMatterLower := hMatter x hxLower
    have hSize := nonlinear_lyapunov_coercivity M V c d k z ε x v ρ (q/4) q D C
      hd hz.ne' hxPos.ne' hV hρ hε.le hεq hε1 hPot.1.le hPot.2.le hDampLower hDampUpper.le
      hMatterLower hMatterUpper.le
    have hRate := nonlinear_lyapunov_dissipation M V c d w k z ε x v ρ a m (q/2)
      hd hxPos.ne' hV hρ hε.le ha.le hm.le hεa hεm haBound hmBound hForce.le
      hMatterLower hSource.le
    exact ⟨hSize.1,hSize.2,hRate⟩

theorem nonlinear_homogeneous_exponential_stability (M V c d w z : ℝ)
    (hd : d≠0) (hw : -1<w) (hz : 0<z) (hV : V=stationaryVacuum M c (z^4))
    (hGap : 0< -slopeGap M c (z^2)/d) :
    ∃ L U k α β decay : ℝ, 0<L ∧ z∈Ioo L U ∧ 0<α ∧ 0<β ∧ 0<decay ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d L ∧
      homogeneousPotential M V c d z<homogeneousPotential M V c d U ∧
      ∀ (t₀ : ℝ) (X S A R : ℝ→ℝ),
        X t₀∈Ioo L U →
        (∀ t, HasDerivAt X (S t) t) →
        (∀ t, HasDerivAt S (A t) t) →
        (∀ t, HasDerivAt R (-3*(1+w)*(X t)^2*R t) t) →
        (∀ t, 0≤R t) →
        (∀ t, matterDensity M V c d ((X t)^2) (2*X t*S t) (2*(S t)^2+2*X t*A t)=R t) →
        homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d L →
        homogeneousEnergy M V c d k (X t₀) (S t₀) (R t₀)<homogeneousPotential M V c d U →
        ∀ t≥t₀, X t∈Ioo L U ∧
          α*homogeneousDeviation z (X t) (S t) (R t)≤
            β*homogeneousDeviation z (X t₀) (S t₀) (R t₀)*Real.exp (-decay*(t-t₀)) := by
  obtain ⟨L,U,k,ε,α,β,γ,hL,hzI,_,hα,hβ,hγ,hEdgeL,hEdgeU,hk,hLocal⟩ :=
    stable_branch_has_strict_lyapunov_neighborhood M V c d w z hd hw hz hV hGap
  let decay := γ/β
  have hDecayPos : 0<decay := div_pos hγ hβ
  have hDecayMul : decay*β=γ := div_mul_cancel₀ _ hβ.ne'
  refine ⟨L,U,k,α,β,decay,hL,hzI,hα,hβ,hDecayPos,hEdgeL,hEdgeU,?_⟩
  intro t₀ X S A R hInitial hX hS hR hρ hF hStartL hStartU
  have hTrap := anomaly_homogeneous_energy_trapping M V c d w k L U t₀ X S A R hd hw.le hL
    hInitial hX hS hR hρ hk hF hStartL hStartU
  let E := fun t => nonlinearLyapunov M V c d k z ε (X t) (S t) (R t)
  let G := fun t => nonlinearLyapunovRate M V c d w k z ε (X t) (S t) (R t)
  let N := fun t => homogeneousDeviation z (X t) (S t) (R t)
  have hInside (t : ℝ) (ht : t₀≤t) : X t∈Icc L U := ⟨(hTrap t ht).1.le,(hTrap t ht).2.le⟩
  have hLocalAt (t : ℝ) (ht : t₀≤t) :
      α*N t≤E t ∧ E t≤β*N t ∧ G t≤-γ*N t :=
    hLocal (X t) (hInside t ht) (S t) (R t) (hρ t)
  have hDeriv (t : ℝ) (ht : t₀≤t) : HasDerivAt E (G t) t :=
    nonlinear_lyapunov_balance M V c d w k z ε t X S A R hd (hL.trans (hTrap t ht).1).ne'
      (hX t) (hS t) (hR t) (hF t)
  have hDissipate (t : ℝ) (ht : t₀≤t) : G t≤-decay*E t := by
    obtain ⟨_,hUpper,hRate⟩ := hLocalAt t ht
    calc
      G t ≤ -γ*N t := hRate
      _ = -(decay*(β*N t)) := by rw [←mul_assoc,hDecayMul,neg_mul]
      _ ≤ -decay*E t := by
        rw [neg_mul]
        exact neg_le_neg (mul_le_mul_of_nonneg_left hUpper hDecayPos.le)
  intro t ht
  refine ⟨hTrap t ht,?_⟩
  change α*N t≤β*N t₀*Real.exp (-decay*(t-t₀))
  calc
    α*N t ≤ E t := (hLocalAt t ht).1
    _ ≤ E t₀*Real.exp (-decay*(t-t₀)) := energy_exponential_comparison E G decay t₀ hDeriv hDissipate t ht
    _ ≤ β*N t₀*Real.exp (-decay*(t-t₀)) :=
      mul_le_mul_of_nonneg_right (hLocalAt t₀ (le_refl _)).2.1 (Real.exp_pos _).le

end ImaginedCosmos.Census.TraceAnomaly
