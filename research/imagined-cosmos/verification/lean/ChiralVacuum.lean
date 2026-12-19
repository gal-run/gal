import Mathlib

/-! Harmonic filtering in the chiral expansion and the curvature constraint in a closed FLRW family.
    Phenomenological assumptions are explicit parameters. Theorems do not assume the observed vacuum energy. -/
namespace ChiralVacuum
noncomputable section
open Set
open scoped Interval

theorem pole_convolution (z u : ℝ) (h : 1-z^2≠0) :
    2*(u*z^2/2-u*(z^4+1)/4)/(1-z^2) = -(1-z^2)*u/2 := by
  field_simp; ring

theorem seventh_coupling_mode (m z l u : ℝ) (hz : 1+z≠0) :
    -m^4*(4*z^2/(1+z)^2)*l*(-(1-z^2)*u/2) =
    2*m^4*((1-z)/(1+z))*l*(z^2*u) := by field_simp; ring

theorem logarithmic_mode (n z : ℝ) (h : n≠0) (h₁ : n-1≠0) (h₂ : n+1≠0) :
    -(1+z^2)/n+1/(n-1)+z^2/(n+1) = 1/(n*(n-1))-z^2/(n*(n+1)) := by
  field_simp; ring

theorem renormalization_scale (L a b d l K : ℝ) :
    -(a+L)/K+4*(b+L)/K-d^2*l-3*L/K=(4*b-a)/K-d^2*l := by ring

theorem historic_constant (curr mean C flux : ℝ) :
    (curr+C)-(mean+C)+flux=curr-mean+flux := by ring

theorem alignment_at_saddle (s c d R : ℝ) :
    s*(c/R)-d*c*(d*s/R)=(1-d^2)*s*c/R := by ring

theorem strange_quark_matching (f m z r : ℝ) (hf : f≠0) (hm : m≠0)
    (hz : 1+z≠0) (hr : r≠0) :
    m^2*f^2/(1+z)*z^2/(2*r) =
    m^4*(4*z^2/(1+z)^2)*(f^2*(1+z)/(8*m^2*r)) := by field_simp;ring

theorem phase_stationary_bound (s c z : ℝ) (hx : s^2+c^2=1) (hz : z^2≤1) :
    c^2 ≤ 1-z^2*s^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr hz) (sq_nonneg s)]

theorem replica_forces_shift (f g C t : ℝ) : ((f+C)-(g+C))*t=(f-g)*t := by ring

theorem virial_local {a x v : ℝ → ℝ} {H F t : ℝ}
    (ha : HasDerivAt a (H*a t) t) (hx : HasDerivAt x (v t) t)
    (hv : HasDerivAt v (-3*H*v t-F) t) :
    HasDerivAt (fun s => a s^3*x s*v s) (a t^3*(v t^2-x t*F)) t := by
  convert (((ha.pow 3).fun_mul hx).fun_mul hv) using 1
  simp only [Pi.pow_apply]
  ring

theorem virial_trace_bound (Ivv IU IX boundary vol k : ℝ) (hvol : 0<vol)
    (virial : Ivv=IX+boundary) (shape : IX≤k*IU) :
    (Ivv/4-IU)/vol ≤ ((k/4-1)*IU+boundary/4)/vol := by
  apply div_le_div_of_nonneg_right _ hvol.le
  linarith

theorem settled_well_sign (Ivv IU IX vol k : ℝ) (hvol : 0<vol) (hU : 0<IU)
    (virial : Ivv=IX) (shape : IX≤k*IU) (hk : k<4) :
    (Ivv/4-IU)/vol<0 := by
  apply div_neg_of_neg_of_pos _ hvol
  nlinarith [mul_pos (sub_pos.mpr hk) hU]

theorem perturbed_well_threshold (eta : ℝ) (h : eta<1/3) :
    2*(1+eta)/(1-eta)<4 := by
  apply (div_lt_iff₀ (by linarith : 0<1-eta)).mpr
  linarith

theorem octic_trace (C A : ℝ) : -(C-A)+3*(-C+2*A) = -4*C+7*A := by ring

theorem octic_acceleration (C A mean flux : ℝ) :
    -((C-A)+3*(-C+2*A))/2+(-4*C+7*mean)/4+flux=7*mean/4-5*A/2+flux := by ring

theorem expanding_octic_endpoint (A mean flux : ℝ) (h : mean≤A) :
    7*mean/4-5*A/2+flux ≤ flux-3*A/4 := by linarith

theorem octic_cosh_residual (R B avg flux : ℝ) (h₁ : B*avg=2*R/3)
    (h₂ : R=7/4*(B*avg)+flux) : flux = -R/6 := by linarith

theorem octic_zero_flux (R B avg : ℝ) (h₁ : B*avg=2*R/3)
    (h₂ : R=7/4*(B*avg)) : R=0 := by linarith

theorem curvature_density_identity (a v acc k : ℝ) :
    6*(a^2*acc+a*v^2+k*a) = 6*(2*a*v^2+a^2*acc)+6*(k*a-a*v^2) := by ring

theorem boundary_derivative {a v : ℝ → ℝ} {t acc : ℝ} (ha : HasDerivAt a (v t) t)
    (hv : HasDerivAt v acc t) : HasDerivAt (fun x => a x^2*v x)
    (2*a t*(v t)^2+(a t)^2*acc) t := by
  convert (ha.pow 2).fun_mul hv using 1
  simp only [Pi.pow_apply]
  ring

theorem flat_cycle_residual (M2 H2 flux : ℝ) (traceLaw : 4*flux=M2*(-6*H2)) :
    flux= -(3/2)*M2*H2 := by linarith

theorem flat_cycle_no_motion (M2 H2 : ℝ) (hM : 0<M2) (traceLaw : M2*(-6*H2)=0) :
    H2=0 := by rcases mul_eq_zero.mp traceLaw with ha|hb <;> nlinarith

theorem curvature_escape (a w e : ℝ) (h : a^2*w^2*e^2=2) :
    a^3*w^2*e^2/2=a := by linear_combination (a/2)*h

theorem nec_minimum (e u : ℝ) (he : 0<e) (hu : -1≤u) :
    3-2/e≤3+2*u/e := by
  have a := (div_le_div_iff_of_pos_right he).mpr (show -2≤2*u by linarith)
  rw [neg_div] at a
  linarith

theorem nec_lower_endpoint (e : ℝ) (he : 0<e) : 0≤3-2/e ↔ 2/3≤e := by
  rw [sub_nonneg,div_le_iff₀ he]
  constructor <;> intro h <;> linarith

def ratioNum (e : ℝ) := (3*e+1)*(2*e+1)*(1-e)*(3*e-2)
def ratioDen (e : ℝ) := (3*e-1)*(2*e-1)*(1+e)*(3*e+2)

theorem curvature_certificate (e : ℝ) :
    ratioDen e-9*ratioNum e=20*(3*e^2-e-1)^2 := by unfold ratioDen ratioNum;ring

theorem positive_denom (e : ℝ) (h : 2/3<e) : 0<ratioDen e := by
  have a : 0<3*e-1 := by linarith
  have b : 0<2*e-1 := by linarith
  have c : 0<1+e := by linarith
  have d : 0<3*e+2 := by linarith
  exact mul_pos (mul_pos (mul_pos a b) c) d

theorem curvature_ceiling (e : ℝ) (he : 2/3<e) : ratioNum e/ratioDen e ≤ 1/9 := by
  apply (div_le_iff₀ (positive_denom e he)).mpr
  nlinarith [curvature_certificate e,sq_nonneg (3*e^2-e-1)]

theorem extremum_shape_mismatch (e eta r : ℝ) (he : 2/3<e) (hη : 0≤eta) (hη' : eta<4/5)
    (bound : (1-eta)/(1+eta)≤r) : ratioNum e/ratioDen e < r := by
  apply lt_of_le_of_lt (curvature_ceiling e he)
  apply lt_of_lt_of_le _ bound
  apply (lt_div_iff₀ (by linarith : 0<1+eta)).mpr
  linarith

theorem angular_diameter_bound (v s : ℝ) (hv : v^2≤2) (hs : s^2≤1) : (v*s)^2≤2 := by
  nlinarith [mul_le_mul_of_nonneg_left hs (sq_nonneg v)]

theorem curvature_parameter_bound (v : ℝ) (h : 0<v^2) (bound : v^2≤2) :
    -(1/v^2) ≤ -(1/2:ℝ) := by
  have a : (1/2:ℝ)≤1/v^2 := (le_div_iff₀ h).mpr (by linarith)
  linarith

theorem closed_history_scale (a k U : ℝ) (ha : a≠0) (hk : k≠0) :
    U/(k*a)^2=(U/a^2)/k^2 := by field_simp

theorem discrete_memory (offset gain a b : ℝ) : (offset+gain*b)-(offset+gain*a)=gain*(b-a) := by ring

theorem separated_records (s t e : ℝ) (h : 2*e<t-s) : s+e<t-e := by linarith

theorem integrated_virial {a x v H F : ℝ → ℝ} {p q : ℝ}
    (ha : ∀ t ∈ uIcc p q, HasDerivAt a (H t*a t) t)
    (hx : ∀ t ∈ uIcc p q, HasDerivAt x (v t) t)
    (hv : ∀ t ∈ uIcc p q, HasDerivAt v (-3*H t*v t-F t) t)
    (integrable : IntervalIntegrable (fun t => a t^3*(v t^2-x t*F t)) MeasureTheory.volume p q) :
    (∫ t in p..q, a t^3*(v t^2-x t*F t))=a q^3*x q*v q-a p^3*x p*v p :=
  intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun t ht => virial_local (ha t ht) (hx t ht) (hv t ht)) integrable

theorem integrated_boundary {a v acc : ℝ → ℝ} {p q : ℝ}
    (ha : ∀ t ∈ uIcc p q, HasDerivAt a (v t) t)
    (hv : ∀ t ∈ uIcc p q, HasDerivAt v (acc t) t)
    (integrable : IntervalIntegrable (fun t => 2*a t*v t^2+a t^2*acc t) MeasureTheory.volume p q) :
    (∫ t in p..q, 2*a t*v t^2+a t^2*acc t)=a q^2*v q-a p^2*v p :=
  intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun t ht => boundary_derivative (ha t ht) (hv t ht)) integrable

theorem repeated_scale_redshift_bound (a₀ aₑ amin : ℝ) (hm : 0<amin) (he : amin≤aₑ)
    (hn : 0≤a₀) : a₀/aₑ-1 ≤ a₀/amin-1 := by
  exact sub_le_sub_right (div_le_div_of_nonneg_left hn hm he) 1

theorem distinguish_cycle_records (u v err : ℝ) (h : 2*err<v-u)
    (m : ℝ) : ¬ (|m-u|≤err ∧ |m-v|≤err) := by
  rintro ⟨a,b⟩
  obtain ⟨al,ar⟩ := abs_le.mp a
  obtain ⟨bl,br⟩ := abs_le.mp b
  linarith

theorem sharp_curvature_attained (e : ℝ) (he : 2/3<e) (root : 3*e^2-e-1=0) :
    ratioNum e/ratioDen e=1/9 := by
  apply (div_eq_iff (positive_denom e he).ne').mpr
  have h := curvature_certificate e
  rw [root] at h
  linarith

theorem fixed_phase_has_no_counter {S O : Type*} (state : ℕ → S) (observe : S → O)
    (repeats : ∀ n, state (n+1)=state n) (n : ℕ) : observe (state n)=observe (state 0) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [repeats n]; exact ih

theorem minimum_excursion (e u z : ℝ) (hu : u≤1) (he : 0≤e) (hz : 0≤z)
    (reach : (1+z)*(1-e)≤1+e*u) : z/(z+2)≤e := by
  apply (div_le_iff₀ (by linarith : 0<z+2)).mpr
  nlinarith [mul_nonneg he (sub_nonneg.mpr hu)]

theorem transverse_ratio_ceiling (r q s : ℝ) (hr : 2≤r) (hq : q≤2-r)
    (habs : q^2≤r^2) (hs : s^2≤1) : 2*(r^2-q^2)*s^2≤8*(r-1) := by
  have h : (r-2)^2≤q^2 := by
    nlinarith [mul_nonneg (show 0≤ -q-(r-2) by linarith) (show 0≤ -q+(r-2) by linarith)]
  nlinarith [mul_nonneg (sub_nonneg.mpr habs) (sub_nonneg.mpr hs)]

theorem sharp_curvature_value :
    ratioNum ((1+Real.sqrt 13)/6)/ratioDen ((1+Real.sqrt 13)/6)=1/9 := by
  have hsq := Real.sq_sqrt (by norm_num : (0:ℝ)≤13)
  have hn := Real.sqrt_nonneg (13:ℝ)
  have h : (3:ℝ)<Real.sqrt 13 := by nlinarith
  apply sharp_curvature_attained
  · linarith
  · nlinarith

theorem sine_tangent_bound (y : ℝ) (hy : 0≤y) (hpi : y≤Real.pi) :
    0≤Real.sin y-y*Real.cos y := by
  let I := Icc (0:ℝ) y
  have dm (x : ℝ) : HasDerivAt (fun t => Real.sin t-t*Real.cos t) (x*Real.sin x) x := by
    have hid : HasDerivAt (fun t : ℝ => t) 1 x := hasDerivAt_id x
    convert (Real.hasDerivAt_sin x).fun_sub (hid.fun_mul (Real.hasDerivAt_cos x)) using 1
    ring
  have mon := monotoneOn_of_deriv_nonneg (convex_Icc 0 y)
    (fun x _ => (dm x).continuousAt.continuousWithinAt)
    (fun x _ => (dm x).differentiableAt.differentiableWithinAt)
    (fun x hx => by
      have hx' : x∈I := interior_subset hx
      rw [(dm x).deriv]
      exact mul_nonneg hx'.1 (Real.sin_nonneg_of_nonneg_of_le_pi hx'.1 (hx'.2.trans hpi)))
  simpa using mon (left_mem_Icc.mpr hy) (right_mem_Icc.mpr hy) hy

theorem cosine_virial_nonneg_angle (x : ℝ) (hx : 0≤x) (hpi : x≤Real.pi) :
    x*Real.sin x≤2*(1-Real.cos x) := by
  let y := x/2
  have hy : 0≤y := by dsimp [y]; linarith
  have hp : y≤Real.pi := by dsimp [y]; linarith [Real.pi_pos]
  have h := mul_nonneg (Real.sin_nonneg_of_nonneg_of_le_pi hy hp) (sine_tangent_bound y hy hp)
  have hx' : x=2*y := by dsimp [y]; ring
  rw [hx',Real.sin_two_mul,Real.cos_two_mul]
  nlinarith [Real.sin_sq_add_cos_sq y]

theorem cosine_virial_full_well (x : ℝ) (hx : |x|≤Real.pi) :
    x*Real.sin x≤2*(1-Real.cos x) := by
  rcases le_total 0 x with h|h
  · exact cosine_virial_nonneg_angle x h ((abs_le.mp hx).2)
  · have q := cosine_virial_nonneg_angle (-x) (neg_nonneg.mpr h) (by linarith [(abs_le.mp hx).1])
    simpa using q

end
end ChiralVacuum
#print axioms ChiralVacuum.pole_convolution
#print axioms ChiralVacuum.seventh_coupling_mode
#print axioms ChiralVacuum.logarithmic_mode
#print axioms ChiralVacuum.renormalization_scale
#print axioms ChiralVacuum.historic_constant
#print axioms ChiralVacuum.alignment_at_saddle
#print axioms ChiralVacuum.strange_quark_matching
#print axioms ChiralVacuum.phase_stationary_bound
#print axioms ChiralVacuum.replica_forces_shift
#print axioms ChiralVacuum.virial_local
#print axioms ChiralVacuum.virial_trace_bound
#print axioms ChiralVacuum.settled_well_sign
#print axioms ChiralVacuum.perturbed_well_threshold
#print axioms ChiralVacuum.octic_trace
#print axioms ChiralVacuum.octic_acceleration
#print axioms ChiralVacuum.expanding_octic_endpoint
#print axioms ChiralVacuum.octic_cosh_residual
#print axioms ChiralVacuum.octic_zero_flux
#print axioms ChiralVacuum.curvature_density_identity
#print axioms ChiralVacuum.boundary_derivative
#print axioms ChiralVacuum.flat_cycle_residual
#print axioms ChiralVacuum.flat_cycle_no_motion
#print axioms ChiralVacuum.curvature_escape
#print axioms ChiralVacuum.nec_minimum
#print axioms ChiralVacuum.nec_lower_endpoint
#print axioms ChiralVacuum.curvature_certificate
#print axioms ChiralVacuum.positive_denom
#print axioms ChiralVacuum.curvature_ceiling
#print axioms ChiralVacuum.extremum_shape_mismatch
#print axioms ChiralVacuum.angular_diameter_bound
#print axioms ChiralVacuum.curvature_parameter_bound
#print axioms ChiralVacuum.closed_history_scale
#print axioms ChiralVacuum.discrete_memory
#print axioms ChiralVacuum.separated_records
#print axioms ChiralVacuum.integrated_virial
#print axioms ChiralVacuum.integrated_boundary
#print axioms ChiralVacuum.repeated_scale_redshift_bound
#print axioms ChiralVacuum.distinguish_cycle_records
#print axioms ChiralVacuum.sharp_curvature_attained
#print axioms ChiralVacuum.fixed_phase_has_no_counter
#print axioms ChiralVacuum.minimum_excursion
#print axioms ChiralVacuum.transverse_ratio_ceiling
#print axioms ChiralVacuum.sharp_curvature_value
#print axioms ChiralVacuum.sine_tangent_bound
#print axioms ChiralVacuum.cosine_virial_nonneg_angle
#print axioms ChiralVacuum.cosine_virial_full_well
