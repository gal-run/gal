import Mathlib

/-! Local focusing, independent microscopic inputs and regional entropy at a closed Einstein boundary.
The Friedmann, thermodynamic and modular-Hamiltonian inputs are explicit in the statements. -/
namespace HotBounce
noncomputable section
open Finset

theorem focusing_at_minimum (D K b g y x : ℝ) (hd : 0<D) (hx : 0≤x)
    (law : D=K*y^2-(3/2)*b*y^3-2*g*y^4-x) : (3/2)*b*y+2*g*y^2<K := by
  have h : 0<(K-(3/2)*b*y-2*g*y^2)*y^2 := by linarith only [show (K-(3/2)*b*y-2*g*y^2)*y^2=D+x by rw [law]; ring,hd,hx]
  exact sub_pos.mp (by nlinarith [pos_of_mul_pos_left h (sq_nonneg y)] : 0<K-((3/2)*b*y+2*g*y^2))

theorem closed_required (K b g y : ℝ) (hb : 0≤b) (hg : 0<g) (hy : 0<y)
    (h : 3*b*y/2+2*g*y^2<K) : 0<K := by nlinarith [mul_nonneg hb hy.le,mul_pos hg (sq_pos_of_pos hy)]

theorem optical_radius (r s d : ℝ) (hr : 0≤r) (hs : |s|≤1) (hd : d=r*|s|) : d≤r := by
  rw [hd]; nlinarith [mul_nonneg hr (sub_nonneg.mpr hs)]

theorem galaxy_baryon_floor (b y g : ℝ) (hg : 0≤g) :
    (3/2)*b*y ≤ (3/2)*b*y+2*g*y^2 := by nlinarith [mul_nonneg hg (sq_nonneg y)]

theorem entropy_production_test (f R y k : ℝ) (hf : 0<f) (hy : 0<y)
    (fixedT : R^4=f*y^4) (reach : f*y^2<k) (hk : 0<k) : f*R^4<k^2 := by
  rw [fixedT]
  have hh := mul_pos (sub_pos.mpr reach) (show 0<k+f*y^2 by positivity)
  nlinarith

theorem vacuum_focus_cancels (r p v : ℝ) : (r+v)+(p-v)=r+p := by ring

theorem acceleration_lower_bound (a v b g other : ℝ) (ha : 0<a) (ho : 0≤other)
    (law : a=v-b/2-g-other) : b/2+g<v := by linarith

theorem static_equation (a r b g : ℝ) (energy : a*r^4+r*b+g=r^2)
    (force : a*r^4=b*r/2+g) : r^2=(3/2)*b*r+2*g := by linarith

theorem charge_radius_unique (x y b c : ℝ) (hx : 0<x) (hy : 0<y) (hc : 0≤c)
    (xx : x^2=b*x+c) (yy : y^2=b*y+c) : x=y := by
  have h : (x-y)*(x*y+c)=0 := by nlinarith [congrArg (fun v : ℝ => v*y) xx, congrArg (fun v : ℝ => v*x) yy]
  rcases mul_eq_zero.mp h with h|h
  · linarith
  · nlinarith [mul_pos hx hy]

theorem static_vacuum_unique (r A D B C : ℝ) (hr : 0<r)
    (a : A*r^4=B*r/2+C) (b : D*r^4=B*r/2+C) : A=D := by
  have h : (A-D)*r^4=0 := by linarith [show (A-D)*r^4=A*r^4-D*r^4 by ring]
  rcases mul_eq_zero.mp h with h|h
  · linarith
  · exact False.elim ((pow_ne_zero 4 hr.ne') h)

theorem added_vacuum_disrupts (r A V B C : ℝ) (hr : 0<r) (hv : V≠0)
    (base : A*r^4=B*r/2+C) : (A+V)*r^4 ≠ B*r/2+C := by
  intro h; exact hv (by linarith [static_vacuum_unique r A (A+V) B C hr base h])

theorem shift_compensation (a b da dv : ℝ) (same : a+da+(b+dv)=a+b) : da= -dv := by linarith

theorem positive_saddle (r A B C : ℝ) (hr : 0<r) (ha : 0<A) (hb : 0≤B) (hc : 0≤C) :
    0<A+B/r^3+3*C/r^4 := by positivity

theorem radiation_turns (A C d : ℝ) (hA : A≠0) (hd : d^2=1-4*A*C) :
    A*((1+d)/(2*A))^2-(1+d)/(2*A)+C=0 := by field_simp; nlinarith

theorem radiation_discriminant (A C x : ℝ) (root : A*x^2-x+C=0) :
    (2*A*x-1)^2=1-4*A*C := by nlinarith [congrArg (fun t : ℝ => 4*A*t) root]

theorem no_turn_above (A C : ℝ) (h : 1<4*A*C) (x : ℝ) : A*x^2-x+C≠0 := by
  intro hit; nlinarith [radiation_discriminant A C x hit,sq_nonneg (2*A*x-1)]

theorem quantum_coupling (Q R M P : ℝ) (stat : 3*M^2=2*P*R^2)
    (volume : Q=2*P*R^4) : Q=3*M^2*R^2 := by nlinarith [congrArg (fun v : ℝ => v*R^2) stat]

theorem massless_density (P T b : ℝ) (law : P=b*T^4) : P*T = b*T^5 := by rw [law]; ring

theorem continuum_ratio (R T S A : ℝ) (ha : A≠0) (thermal : 4*R*T*S=A) :
    (4*R*T)*(S/A)=1 := by field_simp; linarith

theorem saturation_wavelength (R T S A : ℝ) (hA : A≠0) (thermal : 4*R*T*S=A) (sat : S=A) :
    R*T=1/4 := by
  rw [sat] at thermal
  have h : (4*(R*T)-1)*A=0 := by linarith [show (4*(R*T)-1)*A=4*R*T*A-A by ring]
  rcases mul_eq_zero.mp h with h|h
  · linarith
  · exact False.elim (hA h)

theorem continuum_scale (M R T P α : ℝ) (h : R*T=1/4)
    (staticLaw : 2*P*R^2=3*M^2) (blackbody : P=α*T^4) : α*P=576*M^4 := by
  have h1 : 2*P*(R*T)^2=3*M^2*T^2 := by nlinarith [congrArg (fun v : ℝ => v*T^2) staticLaw]
  rw [h,blackbody] at h1
  by_cases ht : T=0
  · rw [ht,mul_zero] at h; norm_num at h
  · have hh : (α*T^2-24*M^2)*T^2=0 := by nlinarith
    have hv := (mul_eq_zero.mp hh).resolve_right (pow_ne_zero 2 ht)
    rw [blackbody]
    nlinarith [congrArg (fun v : ℝ => v^2) (sub_eq_zero.mp hv)]

theorem scalar_relative_entropy (p q : ℝ) (hp : 0<p) (hq : 0<q) :
    p*Real.log (q/p)≤q-p := by
  have z := mul_le_mul_of_nonneg_left (Real.log_le_sub_one_of_pos (div_pos hq hp)) hp.le
  calc p*Real.log (q/p) ≤ p*(q/p-1) := z
       _ = q-p := by field_simp

theorem finite_gibbs {ι : Type*} (I : Finset ι) (p q : ι → ℝ)
    (hp : ∀ i∈I,0<p i) (hq : ∀ i∈I,0<q i) (norm : ∑ i∈I,q i = ∑ i∈I,p i) :
    ∑ i∈I, p i*Real.log (q i/p i) ≤ 0 := by
  have z := Finset.sum_le_sum (fun i hi => scalar_relative_entropy (p i) (q i) (hp i hi) (hq i hi))
  calc ∑ i∈I, p i*Real.log (q i/p i) ≤ ∑ i∈I,(q i-p i) := z
       _ = 0 := by rw [Finset.sum_sub_distrib,norm]; ring

theorem gibbs_obstruction (S U L C : ℝ) (hu : 0<U+C) (h : S≤2*U+L)
    (hL : L<2*C) : (3*S)/(16*(U+C))<3/8 := by
  apply (div_lt_iff₀ (by positivity : 0<16*(U+C))).mpr
  linarith

theorem tangent_identity (β U L C : ℝ) (h : L=β*C) : β*U+L=β*(U+C) := by rw [h]; ring

theorem offset_for_saturation (β U L S C : ℝ) (hb : 0<β)
    (gibbs : S≤β*U+L) (saturation : S=β*(U+C)) : C≤L/β := by
  apply (le_div_iff₀ hb).mpr; nlinarith

theorem log_majorant (x : ℝ) (h : x<1) : -Real.log (1-x)≤x/(1-x) := by
  have hp : 0<1-x := by linarith
  have z := Real.log_le_sub_one_of_pos (inv_pos.mpr hp)
  rw [Real.log_inv] at z
  calc -Real.log (1-x)≤(1-x)⁻¹-1 := z
       _ = x/(1-x) := by field_simp; ring

def qMax : ℝ := 11/80
def photonTail (m : ℕ) : ℝ :=
  2*qMax^m*((m^2-1)/(1-qMax)+2*m*qMax/(1-qMax)^2+qMax*(1+qMax)/(1-qMax)^3)

theorem tail_difference (m : ℕ) : photonTail m-photonTail (m+1)=2*((m:ℝ)^2-1)*qMax^m := by
  simp only [photonTail,Nat.cast_add,Nat.cast_one,pow_succ]
  unfold qMax; ring

theorem tail_positive (n : ℕ) : 0≤photonTail (n+2) := by
  have h : 0≤((n:ℝ)+2)^2-1 := by nlinarith [show 0≤(n:ℝ) by positivity,sq_nonneg (n:ℝ)]
  simp only [photonTail,Nat.cast_add,Nat.cast_ofNat]
  unfold qMax
  positivity

theorem rational_spectral_mass (N : ℕ) :
    (∑ i∈Finset.range N, 2*(((i:ℝ)+2)^2-1)*qMax^(i+2)) + photonTail (N+2)=photonTail 2 := by
  induction N with
  | zero => simp
  | succ N ih =>
    have z := tail_difference (N+2)
    push_cast at z
    rw [Finset.sum_range_succ]
    change _ + photonTail (N+2+1)=_
    linarith

theorem rational_partial_bound (N : ℕ) :
    (∑ i∈Finset.range N, 2*(((i:ℝ)+2)^2-1)*qMax^(i+2))/(1-qMax^2)<11/60 := by
  have hr := rational_spectral_mass N
  have hp := tail_positive N
  have hmax : photonTail 2/(1-qMax^2)<11/60 := by norm_num [photonTail,qMax]
  exact lt_of_le_of_lt (div_le_div_of_nonneg_right (by linarith) (by norm_num [qMax])) hmax

theorem hemisphere_geometry (M R d K A : ℝ) (hr : 0<R) (hm : 0<M)
    (modular : K=8*(Real.pi)^2*R^4*d/3) (area : A=8*(Real.pi)^2*M^2*R^2) :
    K/A=R^2*d/(3*M^2) := by rw [modular,area]; field_simp [Real.pi_ne_zero,hr.ne',hm.ne']

theorem contributed_enthalpy (rho other M R : ℝ) (ho : 0≤other)
    (ray : ((4/3)*rho+other)*R^2=2*M^2) : 2*rho*R^2≤3*M^2 := by
  nlinarith [mul_nonneg ho (sq_nonneg R)]

theorem vacuum_subtracted_half (M R ρ ρ₀ S A : ℝ) (hm : 0<M)
    (vac : 0≤ρ₀) (ray : 2*R^2*ρ≤3*M^2)
    (rel : S/A ≤ R^2*(ρ-ρ₀)/(3*M^2)) : S/A≤1/2 := by
  apply le_trans rel
  apply (div_le_iff₀ (by positivity : 0<3*M^2)).mpr
  nlinarith [mul_nonneg (sq_nonneg R) vac]

theorem smaller_cap (s c j : ℝ) (hs : 0<s) (hc : 0≤c) (hj : 0≤j) :
    (s^3/3-c*j)/s^3≤1/3 := by
  apply (div_le_iff₀ (pow_pos hs 3)).mpr
  nlinarith [mul_nonneg hc hj]

theorem surface_corrected_cap (S K E A : ℝ) (ha : 0<A) (rel : S≤K+E)
    (bulk : 2*K≤A) (edge : 4*E≤A) : S/A≤3/4 := by
  apply (div_le_iff₀ ha).mpr; linarith

theorem edge_moment_bound (n t : ℝ) (hn : 1≤n) (ht : 0≤t) : n*t≤n^3*t := by
  apply mul_le_mul_of_nonneg_right _ ht
  nlinarith [mul_nonneg (show 0≤n-1 by linarith) (show 0≤n*(n+1) by positivity)]

theorem relative_entropy_identifies_missing_surface (S K edge : ℝ) (positive : 0≤K+edge-S)
    (bulk_violation : K<S) : 0<edge := by linarith

theorem exponential_weight : Real.exp (-2) ≤ qMax := by
  have hh := Real.sum_le_exp_of_nonneg (by norm_num : 0≤(2:ℝ)) 7
  norm_num [Finset.sum_range_succ,Nat.factorial] at hh
  rw [Real.exp_neg,← one_div]
  apply (div_le_iff₀ (Real.exp_pos 2)).mpr
  unfold qMax
  linarith

def photonLog (n : ℕ) : ℝ := 2*((n:ℝ)^2-1)*(-Real.log (1-Real.exp (-2)^n))

theorem photon_log_term (i : ℕ) :
    photonLog (i+2) ≤ 2*(((i:ℝ)+2)^2-1)*qMax^(i+2)/(1-qMax^2) := by
  let x := Real.exp (-2)^(i+2)
  have x0 : 0≤x := by dsimp [x]; positivity
  have xq : x≤qMax^(i+2) := pow_le_pow_left₀ (Real.exp_pos _).le exponential_weight _
  have q2 : qMax^(i+2)≤qMax^2 := pow_le_pow_of_le_one (by norm_num [qMax]) (by norm_num [qMax]) (by omega)
  have base : 0<1-qMax^2 := by norm_num [qMax]
  have hx : x<1 := by linarith
  have hz : -Real.log (1-x) ≤ qMax^(i+2)/(1-qMax^2) := calc
    _ ≤ x/(1-x) := log_majorant x hx
    _ ≤ x/(1-qMax^2) := div_le_div_of_nonneg_left x0 base (by linarith)
    _ ≤ _ := div_le_div_of_nonneg_right xq base.le
  have factor : 0≤2*(((i:ℝ)+2)^2-1) := by nlinarith [show 0≤(i:ℝ) by positivity,sq_nonneg (i:ℝ)]
  simpa [photonLog,x,mul_div_assoc] using mul_le_mul_of_nonneg_left hz factor

theorem finite_photon_partition (n : ℕ) :
    (∑ i∈Finset.range n, photonLog (i+2))≤354675200/2062708011 := by
  have z := Finset.sum_le_sum (s:=Finset.range n) (fun i _ => photon_log_term i)
  rw [← Finset.sum_div] at z
  apply le_trans z
  have h := rational_spectral_mass n
  have hpos := tail_positive n
  have v : photonTail 2/(1-qMax^2)=354675200/2062708011 := by norm_num [photonTail,qMax]
  rw [← v]; exact div_le_div_of_nonneg_right (by linarith) (by norm_num [qMax])

theorem infinite_photon_partition (L : ℝ)
    (converges : Filter.Tendsto (fun n : ℕ => ∑ i∈Finset.range n, photonLog (i+2)) Filter.atTop (nhds L)) :
    L<2*(11/120) := by
  have h : L≤354675200/2062708011 := le_of_tendsto' converges finite_photon_partition
  linarith

theorem holographic_shape (t : ℝ) (ht : 0≤t) : 16*t^3≤(3*t^2+1)^2 := by
  nlinarith [mul_nonneg (sq_nonneg (t-1)) (show 0≤9*t^2+2*t+1 by positivity)]

theorem holographic_attainment : 16*(1:ℝ)^3=(3*1^2+1)^2 := by norm_num

theorem gravity_entropy_budget (R M ρ ρ₀ Q H : ℝ) (hm : 0<M)
    (staticEq : ((4/3)*ρ+Q)*R^2=2*M^2)
    (upper : H≤R^2*(ρ-ρ₀)/(3*M^2)) :
    H≤1/2-R^2*ρ₀/(3*M^2)-R^2*Q/(4*M^2) := by
  apply le_trans upper
  field_simp [hm.ne']
  nlinarith

open scoped Interval in
theorem hemisphere_integral : (∫ x in (0:ℝ)..Real.pi/2, (Real.sin x)^2*Real.cos x)=1/3 := by
  have deriv (x : ℝ) : HasDerivAt (fun t => (Real.sin t)^3/3) ((Real.sin x)^2*Real.cos x) x := by
    convert ((Real.hasDerivAt_sin x).pow 3).div_const 3 using 1
    ring
  have hi : Continuous (fun x : ℝ => (Real.sin x)^2*Real.cos x) := by fun_prop
  have h := intervalIntegral.integral_eq_sub_of_hasDerivAt
    (a:=(0:ℝ)) (b:=Real.pi/2) (fun x _ => deriv x)
    (hi.intervalIntegrable 0 (Real.pi/2))
  rw [h,Real.sin_pi_div_two,Real.sin_zero]
  norm_num

theorem scalar_edge_series_budget (E B E₀ : ℝ) (he : 0<E+E₀) (h₀ : 0≤E₀) (hb : B≤E) :
    (2*B/3)/(8*(E+E₀)/3)≤1/4 := by
  apply (div_le_iff₀ (by positivity : 0<8*(E+E₀)/3)).mpr
  linarith

theorem photon_log_nonnegative (i : ℕ) : 0≤photonLog (i+2) := by
  have v := exponential_weight
  have small : Real.exp (-2)^(i+2) ≤ 1 := pow_le_one₀ (Real.exp_pos _).le (by unfold qMax at v; linarith)
  have hpos : 0≤1-Real.exp (-2)^(i+2) := by linarith
  have hlog := Real.log_nonpos hpos (show 1-Real.exp (-2)^(i+2)≤1 by have := pow_nonneg (Real.exp_pos (-2)).le (i+2); linarith)
  have hfact : 0≤((i:ℝ)+2)^2-1 := by nlinarith [sq_nonneg (i:ℝ),show 0≤(i:ℝ) by positivity]
  simp only [photonLog,Nat.cast_add,Nat.cast_ofNat]
  exact mul_nonneg (by linarith : 0≤2*(((i:ℝ)+2)^2-1)) (neg_nonneg.mpr hlog)

theorem photon_series_summable : Summable (fun i : ℕ => photonLog (i+2)) :=
  summable_of_sum_range_le photon_log_nonnegative finite_photon_partition

theorem verified_photon_partition : (∑' i : ℕ, photonLog (i+2))<2*(11/120) :=
  infinite_photon_partition _ photon_series_summable.hasSum.tendsto_sum_nat

theorem physical_photon_ceiling (U S : ℝ) (hu : 0<U+11/120)
    (gibbs : S≤2*U+∑' i : ℕ, photonLog (i+2)) : 3*S/(16*(U+11/120))<3/8 :=
  gibbs_obstruction _ _ _ _ hu gibbs verified_photon_partition

theorem static_twins (r s A V B C : ℝ) (hr : 0<r) (hs : 0<s) (hc : 0≤C)
    (er : A*r^4+r*B+C=r^2) (fr : A*r^4=B*r/2+C)
    (es : (A+V)*s^4+s*B+C=s^2) (fs : (A+V)*s^4=B*s/2+C) : V=0 := by
  have eq := charge_radius_unique r s (3*B/2) (2*C) hr hs (by positivity)
    (by linarith [static_equation A r B C er fr,show 3*B/2*r=(3/2)*B*r by ring])
    (by linarith [static_equation (A+V) s B C es fs,show 3*B/2*s=(3/2)*B*s by ring])
  subst s
  linarith [static_vacuum_unique r A (A+V) B C hr fr fs]

theorem all_species_gibbs (f b v L E S : ℝ) (_hf : 0≤f) (hb : 0≤b) (hv : 0≤v)
    (positive : 0<f+b+v) (hE : 0<E+f/240+17*b/960+11*v/120)
    (partition : L≤f*((1/65)*(1+1/65)/(1-1/65)^4)+b*(4*(1/65)*(1/8)/(1-1/65)^3)
      +v*(2*(1/65)^2*(3-1/65)/((1-1/65)^3*(1-(1/65)^2))))
    (gibbs : S≤(21/5)*E+L) :
    3*S/(16*(E+f/240+17*b/960+11*v/120))<63/80 := by
  apply (div_lt_iff₀ (by positivity : 0<16*(E+f/240+17*b/960+11*v/120))).mpr
  norm_num at partition
  linarith

theorem boltzmann_species_weight : Real.exp (-(21/5))<1/65 := by
  have h := Real.sum_le_exp_of_nonneg (by norm_num : 0≤(21/5:ℝ)) 12
  norm_num [Finset.sum_range_succ,Nat.factorial] at h
  rw [Real.exp_neg,← one_div]
  apply (div_lt_iff₀ (Real.exp_pos _)).mpr; linarith

theorem sector_projection_bound (L Ls E S b c : ℝ) (subset : Ls≤L)
    (gibbs : S≤b*E+Ls) (witness : L<b*c) : S<b*(E+c) := by nlinarith

theorem finite_gibbs_thermodynamic {ι : Type*} (I : Finset ι) (p q E : ι → ℝ) (β L : ℝ)
    (hp : ∀ i∈I,0<p i) (hq : ∀ i∈I,0<q i)
    (normp : ∑ i∈I,p i=1) (normq : ∑ i∈I,q i=1)
    (weights : ∀ i∈I, Real.log (q i)= -β*E i-L) :
    (∑ i∈I,-p i*Real.log (p i)) ≤ β*(∑ i∈I,p i*E i)+L := by
  have h := finite_gibbs I p q hp hq (normq.trans normp.symm)
  have eq : (∑ i∈I, p i*Real.log (q i/p i)) =
      ∑ i∈I, (-p i*Real.log (p i) - β*(p i*E i) - p i*L) := by
    apply Finset.sum_congr rfl
    intro i hi
    rw [Real.log_div (hq i hi).ne' (hp i hi).ne', weights i hi]
    ring
  rw [eq,Finset.sum_sub_distrib,Finset.sum_sub_distrib,← Finset.mul_sum,← Finset.sum_mul,normp,one_mul] at h
  linarith

end
end HotBounce
#print axioms HotBounce.focusing_at_minimum
#print axioms HotBounce.closed_required
#print axioms HotBounce.optical_radius
#print axioms HotBounce.galaxy_baryon_floor
#print axioms HotBounce.entropy_production_test
#print axioms HotBounce.vacuum_focus_cancels
#print axioms HotBounce.acceleration_lower_bound
#print axioms HotBounce.static_equation
#print axioms HotBounce.charge_radius_unique
#print axioms HotBounce.static_vacuum_unique
#print axioms HotBounce.added_vacuum_disrupts
#print axioms HotBounce.shift_compensation
#print axioms HotBounce.positive_saddle
#print axioms HotBounce.radiation_turns
#print axioms HotBounce.radiation_discriminant
#print axioms HotBounce.no_turn_above
#print axioms HotBounce.quantum_coupling
#print axioms HotBounce.massless_density
#print axioms HotBounce.continuum_ratio
#print axioms HotBounce.saturation_wavelength
#print axioms HotBounce.continuum_scale
#print axioms HotBounce.scalar_relative_entropy
#print axioms HotBounce.finite_gibbs
#print axioms HotBounce.gibbs_obstruction
#print axioms HotBounce.tangent_identity
#print axioms HotBounce.offset_for_saturation
#print axioms HotBounce.log_majorant
#print axioms HotBounce.tail_difference
#print axioms HotBounce.tail_positive
#print axioms HotBounce.rational_spectral_mass
#print axioms HotBounce.rational_partial_bound
#print axioms HotBounce.hemisphere_geometry
#print axioms HotBounce.contributed_enthalpy
#print axioms HotBounce.vacuum_subtracted_half
#print axioms HotBounce.smaller_cap
#print axioms HotBounce.surface_corrected_cap
#print axioms HotBounce.edge_moment_bound
#print axioms HotBounce.relative_entropy_identifies_missing_surface
#print axioms HotBounce.exponential_weight
#print axioms HotBounce.photon_log_term
#print axioms HotBounce.finite_photon_partition
#print axioms HotBounce.infinite_photon_partition
#print axioms HotBounce.holographic_shape
#print axioms HotBounce.holographic_attainment
#print axioms HotBounce.gravity_entropy_budget
#print axioms HotBounce.hemisphere_integral
#print axioms HotBounce.scalar_edge_series_budget
#print axioms HotBounce.photon_log_nonnegative
#print axioms HotBounce.photon_series_summable
#print axioms HotBounce.verified_photon_partition
#print axioms HotBounce.physical_photon_ceiling
#print axioms HotBounce.static_twins
#print axioms HotBounce.all_species_gibbs
#print axioms HotBounce.boltzmann_species_weight
#print axioms HotBounce.sector_projection_bound
#print axioms HotBounce.finite_gibbs_thermodynamic
