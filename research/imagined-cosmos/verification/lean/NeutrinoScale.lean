import Mathlib

/-! Local collisionless response and pressure on connected adiabatic minima.
Phase-space measure and the stationarity/response identities are explicit inputs.
-/
open MeasureTheory Set
open scoped BigOperators
noncomputable section
namespace NeutrinoScale
variable {ι : Type*} [Fintype ι]

def driftCost (s u : ι → ℝ) := ∑ i, s i*(u i)^2
def source (b u : ι → ℝ) := ∑ i, b i*u i

theorem cost_nonneg (s u : ι → ℝ) (hs : ∀ i, 0 ≤ s i) : 0 ≤ driftCost s u :=
  Finset.sum_nonneg fun i _ => mul_nonneg (hs i) (sq_nonneg _)

theorem cost_scale (s u : ι → ℝ) (a : ℝ) :
    driftCost s (fun i => u i*a) = driftCost s u*a^2 := by
  unfold driftCost; rw [Finset.sum_mul]; apply Finset.sum_congr rfl
  intro i _; ring

theorem source_scale (b u : ι → ℝ) (a : ℝ) :
    source b (fun i => u i*a) = source b u*a := by
  unfold source; rw [Finset.sum_mul]; apply Finset.sum_congr rfl
  intro i _; ring

theorem cost_zero (s u : ι → ℝ) (hs : ∀ i, 0 < s i) (hz : driftCost s u = 0) :
    ∀ i, u i = 0 := by
  have z := (Finset.sum_eq_zero_iff_of_nonneg
    (fun i (_ : i ∈ (Finset.univ : Finset ι)) => mul_nonneg (hs i).le (sq_nonneg (u i)))).mp hz
  intro i
  have h := z i (Finset.mem_univ i)
  have t := (mul_eq_zero.mp h).resolve_left (hs i).ne'
  nlinarith

/-- Any number of fields. The inverse Hessian times the compression source is w.
The response identity is the weak form of H w = B tested on w. -/
theorem any_field_necessity {V : Type*} (s b : ι → ℝ) (charge : ι → V → ℝ)
    (curvature : V → ℝ) (w : V)
    (stable : ∀ v, driftCost s (fun i => charge i v) ≤ curvature v)
    (equilibrium : curvature w = source b (fun i => charge i w)) :
    driftCost s (fun i => charge i w) ≤ source b (fun i => charge i w) := by
  exact (stable w).trans_eq equilibrium

/-- Exact converse including the zero drift. One canonical scalar suffices locally. -/
theorem local_realizability_iff (s b u : ι → ℝ) (hs : ∀ i, 0 < s i) :
    driftCost s u ≤ source b u ↔
      ∃ (q : ι → ℝ) (M : ℝ), 0 < M ∧ driftCost s q ≤ M ∧
        u = fun i => q i*(source b q/M) := by
  constructor
  · intro h
    by_cases hp : 0 < source b u
    · refine ⟨u, source b u, hp, h, ?_⟩
      funext i; simp [hp.ne']
    · have z := cost_zero s u hs (le_antisymm (h.trans (le_of_not_gt hp))
          (cost_nonneg s u fun j => (hs j).le))
      refine ⟨fun _ => 0, 1, by norm_num, ?_, ?_⟩
      · simp [driftCost]
      · funext i; simp [z i]
  · rintro ⟨q,M,hM,h,hu⟩
    rw [hu,cost_scale,source_scale]
    calc
      _ ≤ M*(source b q/M)^2 := mul_le_mul_of_nonneg_right h (sq_nonneg _)
      _ = _ := by field_simp [hM.ne']

theorem square_completion (s b u : ι → ℝ) (hs : ∀ i, s i ≠ 0) :
    driftCost s u - source b u =
      (∑ i, s i*(u i-b i/(2*s i))^2) - ∑ i, (b i)^2/(4*s i) := by
  unfold driftCost source
  rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl; intro i _
  field_simp [hs i]; ring

theorem interval_support (s b u : ι → ℝ) (hs : ∀ i, 0 < s i) :
    driftCost s u ≤ source b u ↔
      (∑ i, s i*(u i-b i/(2*s i))^2) ≤ ∑ i, (b i)^2/(4*s i) := by
  have h := square_completion s b u fun i => (hs i).ne'
  constructor <;> intro h' <;> linarith

theorem finite_rate_test (cost q norm radius k g : ℝ) (hr : 0 < radius)
    (response : cost ≤ q+(k^2+g^2)*norm)
    (gap : radius^2*norm ≤ q) :
    cost ≤ (1+(k^2+g^2)/radius^2)*q := by
  have h : norm ≤ q/radius^2 := (le_div_iff₀ (sq_pos_of_pos hr)).2 (by linarith)
  have hh := mul_le_mul_of_nonneg_left h (add_nonneg (sq_nonneg k) (sq_nonneg g))
  calc
    _ ≤ q+(k^2+g^2)*(q/radius^2) := by linarith
    _ = _ := by ring

/-- Sum-of-squares pressure certificate in the continuum, with arbitrary measure. -/
theorem phase_pressure_budget {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (A C : X → ℝ) (Q : ℝ)
    (haa : Integrable (fun x => (A x)^2) μ)
    (hcc : Integrable (fun x => (C x)^2) μ)
    (hac : Integrable (fun x => A x*C x) μ)
    (stationary : (∫ x, A x*C x ∂μ) = Q)
    (stable : (∫ x, (A x)^2 ∂μ) ≤ Q) :
    0 ≤ Q ∧ 0 ≤ (∫ x, (C x)^2 ∂μ)-Q ∧ (∫ x, (C x)^2 ∂μ)-Q ≤ ∫ x, (C x)^2 ∂μ := by
  have pos : 0 ≤ ∫ x, (A x)^2 ∂μ := integral_nonneg fun x => sq_nonneg _
  have mono := integral_mono (hac.add hac |>.sub haa) hcc
      (show ∀ x, (A x*C x + A x*C x) - (A x)^2 ≤ (C x)^2 from fun x => by nlinarith [sq_nonneg (C x-A x)])
  change (∫ x, (A x*C x+A x*C x)-(A x)^2 ∂μ) ≤ _ at mono
  rw [integral_sub (show Integrable (fun x => A x*C x+A x*C x) μ from hac.add hac) haa,integral_add hac hac,stationary] at mono
  exact ⟨le_trans pos stable, by linarith, by linarith⟩

theorem kinetic_radiation_cap {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (W v : X → ℝ) (hm : ∀ x, 0 ≤ W x) (hv : ∀ x, v x ≤ 1)
    (hi : Integrable W μ) (hj : Integrable (fun x => W x*v x) μ) :
    (∫ x, W x*v x ∂μ) ≤ ∫ x, W x ∂μ := by
  exact integral_mono hj hi fun x => by simpa using mul_le_mul_of_nonneg_left (hv x) (hm x)

/-- Interior derivative bounds and endpoint continuity imply a two-temperature theorem,
including the possibly singular empty limit by continuity. -/
theorem thermal_pressure_difference (P dP : ℝ → ℝ) (α lo hi : ℝ) (ord : lo ≤ hi)
    (hc : ContinuousOn P (Icc lo hi))
    (hd : ∀ t ∈ Ioo lo hi, HasDerivAt P (dP t) t)
    (hb : ∀ t ∈ Ioo lo hi, 0 ≤ dP t ∧ dP t ≤ 4*α*t^3) :
    0 ≤ P hi-P lo ∧ P hi-P lo ≤ α*(hi^4-lo^4) := by
  have mono := monotoneOn_of_hasDerivWithinAt_nonneg (convex_Icc lo hi) hc
    (fun t ht => (hd t (by simpa only [interior_Icc] using ht)).hasDerivWithinAt)
    (fun t ht => (hb t (by simpa only [interior_Icc] using ht)).1)
  let F := fun t : ℝ => α*t^4-P t
  have fc : ContinuousOn F (Icc lo hi) := ((continuous_const.mul (continuous_id.pow 4)).continuousOn).sub hc
  have fd : ∀ t ∈ interior (Icc lo hi), HasDerivWithinAt F (4*α*t^3-dP t) (interior (Icc lo hi)) t := by
    intro t ht
    have d := ((((hasDerivAt_id t).pow 4).const_mul α).sub (hd t (by simpa only [interior_Icc] using ht))).hasDerivWithinAt (s:=interior (Icc lo hi))
    convert d using 1
    · rfl
    · dsimp;ring
  have monoF := monotoneOn_of_hasDerivWithinAt_nonneg (convex_Icc lo hi) fc fd
    (fun t ht => sub_nonneg.mpr (hb t (by simpa only [interior_Icc] using ht)).2)
  have l : lo ∈ Icc lo hi := ⟨le_rfl,ord⟩
  have r : hi ∈ Icc lo hi := ⟨ord,le_rfl⟩
  have a := mono l r ord; have b := monoF l r ord
  dsimp [F] at b
  exact ⟨by linarith,by linarith⟩

theorem empty_branch_no_acceleration (ρ p ordinary G : ℝ) (hρ : 0 ≤ ρ)
    (hp : 0 ≤ p) (ho : 0 ≤ ordinary) (hg : 0 ≤ G) :
    -(G*(ρ+3*p+ordinary)) ≤ 0 := by nlinarith [mul_nonneg hg (show 0 ≤ ρ+3*p+ordinary by linarith)]

theorem vacuum_shift (ρ P C : ℝ) :
    (ρ+C)+3*(P-C) = ρ+3*P-2*C := by ring

theorem pole_imaginary_sign (x y weight : ℝ) (hy : 0 < y) (hw : 0 ≤ weight)
    (hz : -(2*x*y)*(1+weight)=0) : x=0 := by
  have h : 0 < 1+weight := by linarith
  have z := (mul_eq_zero.mp hz).resolve_right h.ne'
  exact (mul_eq_zero.mp (show x*y=0 by linarith)).resolve_right hy.ne'

theorem stable_schur (a b c q : ℝ) :
    a*q^2 - b^2*q^2/c = (a-b^2/c)*q^2 := by ring

theorem crossing_exists (D : ℝ → ℝ) (g : ℝ) (hg : 0 ≤ g)
    (hD : ContinuousOn D (Icc 0 g)) (h0 : D 0 < 0) (h1 : 0 < D g) :
    ∃ x ∈ Icc 0 g, D x = 0 := by
  exact intermediate_value_Icc hg hD ⟨h0.le,h1.le⟩


/-- A supporting chemical potential at finite density also supports the empty state. -/
theorem equilibrium_pressure_floor (E : ℝ → ℝ) (n μ : ℝ)
    (supporting : ∀ r : ℝ, 0 ≤ r → E n + μ*(r-n) ≤ E r) :
    -E 0 ≤ n*μ-E n := by
  have h := supporting 0 le_rfl
  nlinarith

theorem coexistence_pressure (E0 E1 n0 n1 μ p θ : ℝ)
    (h0 : E0=μ*n0-p) (h1 : E1=μ*n1-p) :
    μ*((1-θ)*n0+θ*n1)-((1-θ)*E0+θ*E1)=p := by rw [h0,h1];ring

/-- With an extensive vacuum mixture, energy above the vacuum per particle
is nondecreasing. This argument does not require a differentiable equation of state. -/
theorem dilution_secants (E : ℝ → ℝ) (a b : ℝ) (ha : 0<a) (hb : 0<b)
    (mix : E a ≤ (a/b)*E b+(1-a/b)*E 0) :
    (E a-E 0)/a ≤ (E b-E 0)/b := by
  apply (div_le_div_iff₀ ha hb).2
  have h:=mul_le_mul_of_nonneg_right mix hb.le
  field_simp [hb.ne'] at h
  nlinarith

theorem negative_pressure_energy_descent (E : ℝ → ℝ) (n μ : ℝ)
    (negative : n*μ-E n < -E 0) :
    E 0 < E n+μ*(0-n) := by nlinarith

/-- Schur complement of arbitrary finitely many paired streams, tested on all field vectors. -/
theorem stream_energy_iff {V : Type*} (a : V → ℝ) (charge : V → ι → ℝ)
    (freq : ι → ℝ) (hf : ∀ i, freq i ≠ 0) :
    (∀ v (h : ι → ℝ), 0 ≤ a v - ∑ i, (charge v i)^2 +
        ∑ i, (freq i * h i - charge v i)^2) ↔
    ∀ v, (∑ i, (charge v i)^2) ≤ a v := by
  constructor
  · intro st v
    have hh := st v (fun i => charge v i / freq i)
    have z : ∀ i, freq i * (charge v i / freq i) - charge v i = 0 := by
      intro i;field_simp [hf i];ring
    simp only [z,zero_pow,ne_eq,OfNat.ofNat_ne_zero,not_false_eq_true,Finset.sum_const_zero,add_zero] at hh
    linarith
  · intro h v p
    exact add_nonneg (sub_nonneg.mpr (h v)) (Finset.sum_nonneg fun _ _ => sq_nonneg _)

theorem response_imaginary_part (t : ℝ) (z : ℂ) :
    ((t:ℂ)/((t:ℂ)-z)).im = t*z.im/Complex.normSq ((t:ℂ)-z) := by
  rw [Complex.div_im];simp;ring

theorem susceptibility_monotone (t g₁ g₂ : ℝ) (ht : 0<t) (h : 0≤g₁) (hg : g₁≤g₂) :
    t/(t+g₂^2) ≤ t/(t+g₁^2) := by
  have hsq : g₁^2≤g₂^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr hg) (show 0≤g₂+g₁ by linarith)]
  exact div_le_div_of_nonneg_left ht.le (by positivity) (by linarith)

theorem finite_rate_realization (s b u : ι → ℝ) (F gap k g : ℝ) (hF : F≠0)
    (normalize : source b u/F^2=gap) :
    driftCost s (fun i => u i*(1/F)) ≤ gap+k^2+g^2 ↔
      driftCost s u ≤ source b u+(k^2+g^2)*F^2 := by
  rw [cost_scale,←normalize]
  have h : 0<F^2 := sq_pos_of_ne_zero hF
  calc
    _ ↔ driftCost s u / F^2 ≤ (source b u + (k^2+g^2)*F^2)/F^2 := by
      rw [show driftCost s u*(1/F)^2 = driftCost s u/F^2 by ring,
        show source b u/F^2+k^2+g^2=(source b u+(k^2+g^2)*F^2)/F^2 by field_simp [hF];ring]
    _ ↔ _ := div_le_div_iff_of_pos_right h

theorem log_force_envelope (r y : ℝ) (hr : 0<r) (hy : 1≤y) :
    (1+r)/(y*(y+r)) ≤ 1/y := by
  have hp : 0<y := by linarith
  apply (div_le_div_iff₀ (mul_pos hp (add_pos hp hr)) hp).2
  nlinarith [mul_nonneg hp.le (sub_nonneg.mpr hy)]

theorem log_potential_ceiling (r R : ℝ) (hr : 0<r) (hR : 1≤R)
    (hc : IntervalIntegrable (fun y : ℝ => (1+r)/(y*(y+r))) volume 1 R) :
    (∫ y in (1:ℝ)..R, (1+r)/(y*(y+r))) ≤ Real.log R := by
  have hi : ContinuousOn (fun y : ℝ => 1/y) (uIcc 1 R) := by
    apply continuousOn_const.div continuousOn_id
    intro x hx; rw [uIcc_of_le hR] at hx; exact ne_of_gt (lt_of_lt_of_le (by norm_num) hx.1)
  have hlog : (∫ y in (1:ℝ)..R, 1/y) = Real.log R-Real.log 1 := by
    apply intervalIntegral.integral_eq_sub_of_hasDerivAt _ hi.intervalIntegrable
    intro y hy;rw [uIcc_of_le hR] at hy
    simpa [one_div] using Real.hasDerivAt_log (ne_of_gt (lt_of_lt_of_le (by norm_num) hy.1))
  have h:=intervalIntegral.integral_mono_on hR hc hi.intervalIntegrable
     (fun y hy => log_force_envelope r y hr hy.1)
  change (∫ y in (1:ℝ)..R, (1+r)/(y*(y+r))) ≤ ∫ y in (1:ℝ)..R, 1/y at h
  rw [hlog,Real.log_one,sub_zero] at h
  exact h

theorem log_mass_bound (m M : ℝ) (hm : 0 < m) (hM : 0 < M) :
    m*Real.log (M/m) ≤ M/Real.exp 1 := by
  have h:=Real.add_one_le_exp (Real.log (M/m)-1)
  rw [Real.exp_sub,Real.exp_log (div_pos hM hm)] at h
  have hh:=mul_le_mul_of_nonneg_left h hm.le
  calc
    _ = m*((Real.log (M/m)-1)+1) := by ring
    _ ≤ m*((M/m)/Real.exp 1) := hh
    _ = _ := by field_simp [hm.ne']

theorem endpoint_beta_bound (w m : ι → ℝ) (hw : ∀ i, 0<w i) :
    (∑ i, m i)^2 ≤ (∑ i, 1/w i) * ∑ i, w i*(m i)^2 := by
  let f := fun i => (Real.sqrt (w i))⁻¹
  let g := fun i => Real.sqrt (w i)*m i
  have h:=Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset ι) f g
  have fg : ∀ i, f i*g i=m i := by
    intro i;dsimp [f,g];field_simp [(Real.sqrt_pos.2 (hw i)).ne']
  have fs : ∀ i, (f i)^2=1/w i := by
    intro i;dsimp [f];rw [inv_pow,Real.sq_sqrt (hw i).le,one_div]
  have gs : ∀ i, (g i)^2=w i*(m i)^2 := by
    intro i;dsimp [g];rw [mul_pow,Real.sq_sqrt (hw i).le]
  simpa only [fg,fs,gs] using h

theorem particle_energy_lipschitz (p m M : ℝ) (hM : 0≤M) :
    Real.sqrt (p^2+M^2)-Real.sqrt (p^2+m^2) ≤ M := by
  have a:=Real.sq_sqrt (show 0≤p^2+M^2 by positivity)
  have b:=Real.sq_sqrt (show 0≤p^2+m^2 by positivity)
  have c:=Real.sqrt_nonneg (p^2+M^2);have d:=Real.sqrt_nonneg (p^2+m^2)
  by_contra! h
  have plus : 0 < Real.sqrt (p^2+M^2)+(Real.sqrt (p^2+m^2)+M) := by linarith
  have z:=mul_pos (show 0 < Real.sqrt (p^2+M^2)-(Real.sqrt (p^2+m^2)+M) by linarith) plus
  nlinarith [sq_nonneg m,mul_nonneg d hM]

theorem trial_state_excess (K V V₀ ρ pressure ρ₀ ground : ℝ)
    (trial : ground ≤ V₀+ρ₀) :
    2*K + (ρ+pressure) - (K+pressure-V) - V₀ - ρ₀ ≤ K+V+ρ-ground := by linarith

theorem global_minimum_budget (K V V₀ ρ p ρ₀ budget : ℝ)
    (hK : 0≤K) (hp : 0≤p) (bound : ρ₀-ρ≤budget)
    (optimal : K+V+ρ ≤ V₀+ρ₀) :
    -(K+p-V)-V₀ ≤ budget := by linarith

theorem flat_coasting_means (x y near far : ℝ) (hx : 0<x) (hy : 0<y)
    (order : far/y ≤ near/x) : (near+far)/(x+y) ≤ near/x := by
  have h:=(div_le_div_iff₀ hy hx).1 order
  apply (div_le_div_iff₀ (add_pos hx hy) hx).2;nlinarith

/-- Linear occupation exclusion, with no thermal assumption. -/
theorem fermion_pointwise (p m scale f : ℝ) (hf : 0≤f) (h1 : f≤1) :
    m*p^2*f ≤ scale*p^3*f+p^2*max 0 (m-scale*p) := by
  by_cases h : m-scale*p≤0
  · rw [max_eq_left h]
    have t := mul_nonpos_of_nonpos_of_nonneg h (mul_nonneg (sq_nonneg p) hf)
    nlinarith
  · have hh : 0 ≤ m-scale*p := le_of_lt (lt_of_not_ge h)
    rw [max_eq_right hh]
    have t:=mul_nonneg (mul_nonneg (sq_nonneg p) hh) (sub_nonneg.mpr h1)
    nlinarith

theorem filled_ball_dual_integral (m scale : ℝ) (hl : 0 < scale) :
    (∫ p in (0:ℝ)..(m/scale), p^2*(m-scale*p))=m^4/(12*scale^3) := by
  let F:=fun p : ℝ => m*p^3/3-scale*p^4/4
  have deriv : ∀ p : ℝ, HasDerivAt F (p^2*(m-scale*p)) p := by
    intro p
    have d := ((((hasDerivAt_id p).pow 3).const_mul m).div_const 3).sub
       ((((hasDerivAt_id p).pow 4).const_mul scale).div_const 4)
    convert d using 1
    · rfl
    · dsimp;ring
  have hi : IntervalIntegrable (fun p : ℝ => p^2*(m-scale*p)) volume 0 (m/scale) :=
    (by fun_prop : Continuous (fun p : ℝ => p^2*(m-scale*p))).intervalIntegrable _ _
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => deriv t) hi]
  dsimp [F];field_simp [hl.ne'];ring

theorem packing_dual_at_optimum (A R scale : ℝ) (hl : 0 < scale) (cal : A=4*R*scale^4) :
    scale*R+A/(12*scale^3)=4*scale*R/3 := by
  rw [cal];field_simp [hl.ne'];ring

theorem quartic_mass_budget (c w m : ι → ℝ) (D : ℝ) (hd : 0≤D)
    (hw : ∀ i, 0≤w i) (cap : ∀ i, c i ≤ D*(w i)^2) :
    (∑ i, c i*(m i)^4) ≤ D*(∑ i, w i*(m i)^2)^2 := by
  let v:=fun i => w i*(m i)^2
  have hv : ∀ i, 0≤v i := fun i => mul_nonneg (hw i) (sq_nonneg _)
  have one : ∀ i, v i≤∑ j, v j := fun i => Finset.single_le_sum (fun j _ => hv j) (Finset.mem_univ i)
  have hsum : (∑ i, (v i)^2) ≤ (∑ i, v i)^2 := by
    calc
      _ ≤ ∑ i, v i*(∑ j, v j) := Finset.sum_le_sum fun i _ => by simpa [pow_two] using mul_le_mul_of_nonneg_left (one i) (hv i)
      _ = _ := by rw [←Finset.sum_mul,pow_two]
  calc
    _ ≤ ∑ i, D*(v i)^2 := by
      apply Finset.sum_le_sum;intro i _
      calc
        _ ≤ (D*(w i)^2)*(m i)^4 := mul_le_mul_of_nonneg_right (cap i) (by positivity)
        _ = _ := by dsimp [v];ring
    _ = D*(∑ i, (v i)^2) := (Finset.mul_sum _ _ _).symm
    _ ≤ _ := mul_le_mul_of_nonneg_left hsum hd

end NeutrinoScale

#print axioms NeutrinoScale.cost_nonneg
#print axioms NeutrinoScale.cost_scale
#print axioms NeutrinoScale.source_scale
#print axioms NeutrinoScale.cost_zero
#print axioms NeutrinoScale.any_field_necessity
#print axioms NeutrinoScale.local_realizability_iff
#print axioms NeutrinoScale.square_completion
#print axioms NeutrinoScale.interval_support
#print axioms NeutrinoScale.finite_rate_test
#print axioms NeutrinoScale.phase_pressure_budget
#print axioms NeutrinoScale.kinetic_radiation_cap
#print axioms NeutrinoScale.thermal_pressure_difference
#print axioms NeutrinoScale.empty_branch_no_acceleration
#print axioms NeutrinoScale.vacuum_shift
#print axioms NeutrinoScale.pole_imaginary_sign
#print axioms NeutrinoScale.stable_schur
#print axioms NeutrinoScale.crossing_exists
#print axioms NeutrinoScale.equilibrium_pressure_floor
#print axioms NeutrinoScale.coexistence_pressure
#print axioms NeutrinoScale.dilution_secants
#print axioms NeutrinoScale.negative_pressure_energy_descent
#print axioms NeutrinoScale.stream_energy_iff
#print axioms NeutrinoScale.response_imaginary_part
#print axioms NeutrinoScale.susceptibility_monotone
#print axioms NeutrinoScale.finite_rate_realization
#print axioms NeutrinoScale.log_force_envelope
#print axioms NeutrinoScale.log_potential_ceiling
#print axioms NeutrinoScale.log_mass_bound
#print axioms NeutrinoScale.endpoint_beta_bound
#print axioms NeutrinoScale.particle_energy_lipschitz
#print axioms NeutrinoScale.trial_state_excess
#print axioms NeutrinoScale.global_minimum_budget
#print axioms NeutrinoScale.flat_coasting_means
#print axioms NeutrinoScale.fermion_pointwise
#print axioms NeutrinoScale.filled_ball_dual_integral
#print axioms NeutrinoScale.packing_dual_at_optimum
#print axioms NeutrinoScale.quartic_mass_budget
