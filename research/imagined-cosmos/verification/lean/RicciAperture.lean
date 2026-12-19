import Mathlib

/-! Finite exposure, reversible aperture coupling and the dust/constant zero mode.
The metric exchange and stationary patch boundary conditions are physical inputs.
-/
open Set MeasureTheory
open scoped BigOperators
noncomputable section
namespace RicciAperture

def stepAverage (x : ℝ) := 1 - (Real.sinc (x/2))^2

theorem sinc_bounded (x : ℝ) : |Real.sinc x| ≤ 1 := by
  by_cases z : x=0
  · simp [z]
  simp only [Real.sinc_apply, z, ↓reduceIte, abs_div]
  exact (div_le_one (abs_pos.mpr z)).2 Real.abs_sin_le_abs

theorem finite_mode_bounds (x : ℝ) : 0 ≤ stepAverage x ∧ stepAverage x ≤ 1 := by
  have h:=sinc_bounded (x/2)
  have hh:=abs_le.mp h
  have prod:=mul_nonneg (show 0 ≤ 1-Real.sinc (x/2) by linarith [hh.2]) (show 0 ≤ 1+Real.sinc (x/2) by linarith [hh.1])
  unfold stepAverage
  constructor <;> nlinarith [sq_nonneg (Real.sinc (x/2))]

theorem triangular_cosine (w T : ℝ) (hw : w≠0) :
    (∫ t in (0:ℝ)..T, (T-t)*Real.cos (w*t))=(1-Real.cos (w*T))/w^2 := by
  let F := fun t : ℝ => (T-t)*Real.sin (w*t)/w-Real.cos (w*t)/w^2
  have der : ∀ t : ℝ, HasDerivAt F ((T-t)*Real.cos (w*t)) t := by
    intro t
    have lin := (hasDerivAt_const t T).sub (hasDerivAt_id t)
    have arg := (hasDerivAt_id t).const_mul w
    have ds := (Real.hasDerivAt_sin (w*t)).comp t arg
    have dc := (Real.hasDerivAt_cos (w*t)).comp t arg
    convert ((lin.mul ds).div_const w).sub (dc.div_const (w^2)) using 1
    · funext t; rfl
    · dsimp; field_simp [hw]; ring
  have hi : IntervalIntegrable (fun t : ℝ => (T-t)*Real.cos (w*t)) volume 0 T :=
    (by fun_prop : Continuous (fun t : ℝ => (T-t)*Real.cos (w*t))).intervalIntegrable 0 T
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => der t) hi]
  simp [F];ring

theorem triangular_sinc_identity (v : ℝ) (hv : v≠0) :
    2*(1-Real.cos v)/v^2=(Real.sinc (v/2))^2 := by
  have h : v/2≠0 := div_ne_zero hv (by norm_num)
  simp only [Real.sinc_apply, h, ↓reduceIte]
  have z:=Real.cos_two_mul (v/2);rw [show 2*(v/2)=v by ring] at z
  rw [z];field_simp [hv];nlinarith [Real.sin_sq (v/2)]

theorem measured_triangle (w T : ℝ) (hw : 0<w) (ht : 0<T) :
    1-(2/T^2)*(∫ t in (0:ℝ)..T, (T-t)*Real.cos (w*t))=stepAverage (w*T) := by
  rw [triangular_cosine w T hw.ne'];unfold stepAverage
  rw [← triangular_sinc_identity (w*T) (mul_ne_zero hw.ne' ht.ne')]
  ring

theorem delayed_triangle (T u t : ℝ) (hT : T≠0) (hu : u<T) :
    2*(T-t)/T^2=((T-u)/T)^2*(2*((T-u)-(t-u))/(T-u)^2) := by
  field_simp [hT,sub_ne_zero.mpr hu.ne'];ring

theorem finite_spectral_bound (μ : Measure ℝ) (energy phase : ℝ → ℝ)
    (pos : ∀ᵐ x ∂μ, 0 ≤ energy x) (i : Integrable energy μ)
    (j : Integrable (fun x => energy x * stepAverage (phase x)) μ) :
    0 ≤ (∫ x, energy x * stepAverage (phase x) ∂μ) ∧
      (∫ x, energy x * stepAverage (phase x) ∂μ) ≤ ∫ x, energy x ∂μ := by
  constructor
  · apply integral_nonneg_of_ae
    filter_upwards [pos] with x hx
    exact mul_nonneg hx (finite_mode_bounds _).1
  · apply integral_mono_ae j i
    filter_upwards [pos] with x hx
    simpa using mul_le_mul_of_nonneg_left (finite_mode_bounds (phase x)).2 hx

theorem smooth_ramp_bound (μ : Measure ℝ) (m : ℝ → ℝ) (cap : ℝ) (i : Integrable m μ)
    [IsProbabilityMeasure μ] (h : ∀ᵐ u ∂μ, m u ≤ cap) : (∫ u, m u ∂μ) ≤ cap := by
  simpa using integral_mono_ae i (integrable_const (μ:=μ) cap) h

theorem paired_preparation (h a b : ℝ) : (h+a)-(h+b)=a-b := by ring

theorem finite_screening_certificate (observed err V normal threshold : ℝ) (hn : 0<normal)
    (hobs : observed-err ≤ V) (h : threshold < (observed-err)/normal) :
    threshold < V/normal := lt_of_lt_of_le h ((div_le_div_iff_of_pos_right hn).2 hobs)

theorem cross_integral {X : Type*} [MeasurableSpace X] (π : Measure (X × X))
    (u f : X → ℝ)
    (i11 : Integrable (fun x : X × X => u x.1*f x.1) π)
    (i12 : Integrable (fun x : X × X => u x.1*f x.2) π)
    (i21 : Integrable (fun x : X × X => u x.2*f x.1) π)
    (i22 : Integrable (fun x : X × X => u x.2*f x.2) π)
    (marg : (∫ x : X × X, u x.1*f x.1 ∂π)=∫ x : X × X, u x.2*f x.2 ∂π)
    (rev : (∫ x : X × X, u x.1*f x.2 ∂π)=∫ x : X × X, u x.2*f x.1 ∂π) :
    (∫ x : X × X, (u x.1-u x.2)*(f x.1-f x.2) ∂π)=
      2*((∫ x : X × X, u x.1*f x.1 ∂π)-(∫ x : X × X, u x.1*f x.2 ∂π)) := by
  have eq : (fun x : X × X => (u x.1-u x.2)*(f x.1-f x.2)) =
      (fun x : X × X => (u x.1*f x.1-u x.1*f x.2)-(u x.2*f x.1-u x.2*f x.2)) := by funext x; ring
  rw [eq]
  calc
    _ = (∫ x : X × X, u x.1*f x.1-u x.1*f x.2 ∂π)-(∫ x : X × X, u x.2*f x.1-u x.2*f x.2 ∂π) := integral_sub (i11.sub i12) (i21.sub i22)
    _ = _ := by rw [integral_sub i11 i12, integral_sub i21 i22, ←marg, ←rev]; ring

theorem coordered_cross_sign {X : Type*} [MeasurableSpace X] (π : Measure (X × X))
    (u f : X → ℝ) (d : ℝ)
    (id : (∫ x : X × X, (u x.1-u x.2)*(f x.1-f x.2) ∂π)=2*d)
    (ordered : ∀ᵐ x : X × X ∂π, 0 ≤ (u x.1-u x.2)*(f x.1-f x.2)) : 0≤d := by
  have h:=integral_nonneg_of_ae ordered;linarith

theorem finite_reversibility {ι : Type*} [Fintype ι] (P : ι → ι → ℝ)
    (u f : ι → ℝ) (rev : ∀ i j, P i j=P j i) :
    (∑ i, ∑ j, P i j*(u i*f j))=∑ i, ∑ j, P i j*(u j*f i) := by
  rw [Finset.sum_comm]; apply Finset.sum_congr rfl;intro i _
  apply Finset.sum_congr rfl;intro j _;rw [rev j i]

theorem reversible_difference {ι : Type*} [Fintype ι] (P : ι → ι → ℝ)
    (u f : ι → ℝ) (rev : ∀ i j, P i j=P j i) :
    (∑ i, ∑ j, P i j*((u i-u j)*(f i-f j)))=
    2*((∑ i, ∑ j, P i j*(u i*f i))-(∑ i, ∑ j, P i j*(u i*f j))) := by
  have flip : (∑ i, ∑ j, P i j*(u j*f j))=∑ i, ∑ j, P i j*(u i*f i) := by
    rw [Finset.sum_comm];apply Finset.sum_congr rfl;intro i _
    apply Finset.sum_congr rfl;intro j _;rw [rev j i]
  have expan : ∀ i j, P i j*((u i-u j)*(f i-f j)) =
      P i j*(u i*f i)-P i j*(u i*f j)-P i j*(u j*f i)+P i j*(u j*f j) := by intros;ring
  simp only [expan,Finset.sum_add_distrib,Finset.sum_sub_distrib]
  rw [flip,←finite_reversibility P u f rev];ring

theorem cylinder_radial (K r p q : ℝ) (hr : r≠0) :
    (1-K*r^2)*(2*p+4*r^2*q)+(1/r-4*K*r)*(2*r*p)
    =4*(1-K*r^2)*r^2*q+(4-10*K*r^2)*p := by field_simp [hr];ring

theorem radial_flux (K r p q : ℝ) (hr : r≠0) :
    (1-K*r^2)*q+(2/r-4*K*r)*p =
    ((2*r-4*K*r^3)*p+(r^2-K*r^4)*q)/r^2 := by field_simp [hr];ring

theorem ricci_budget (K Ψ dp dq lap : ℝ) :
    24*K*Ψ+2*lap+2*(dq-2*dp)=24*K*Ψ+2*(lap+2*dq-dp)-2*(dp+dq) := by ring

theorem lens_gradient_threshold (light dyn : ℝ) (hd : 0<dyn) :
    0<2*light-3*dyn ↔ 3/4<light/(2*dyn) := by
  rw [lt_div_iff₀ (by positivity : 0<2*dyn)];constructor <;> intro h <;> linarith

theorem compensated_lens (Φ Ψ h : ℝ) : (Φ+h)+(Ψ-h)=Φ+Ψ := by ring

theorem static_dust_mode (H t dH ρ : ℝ) :
    (-3*dH*ρ-3*H*t)+3*H*t= -3*dH*ρ := by ring

theorem fixed_background_under_vacuum_shift (M K vacuum shift bare : ℝ)
    (background : 3*M^2*K=bare+vacuum) :
    3*M^2*K=(bare-shift)+(vacuum+shift) := by linarith

theorem shell_rationalization (r R z : ℝ) (hr : 0<r) (hz : 0≤z)
    (geometry : z^2=1-(R/r)^2) :
    r*(1-z)=R^2/(r*(1+z)) := by
  have hr' := hr.ne'
  have hp : 0<1+z := by linarith
  field_simp [hr'] at geometry
  field_simp [hr', hp.ne']
  nlinarith

theorem outer_shell_bound (R r₀ r z₀ z : ℝ) (h₀ : 0<r₀) (hz₀ : 0≤z₀)
    (hr : r₀≤r) (hz : z₀≤z) :
    R^2/(r*(1+z)) ≤ R^2/(r₀*(1+z₀)) := by
  have p : 0<r₀*(1+z₀) := by positivity
  exact div_le_div_of_nonneg_left (sq_nonneg R) p (mul_le_mul hr (by linarith) (by linarith) (by linarith))

theorem exterior_mass_certificate (μ : Measure ℝ) (column potential : ℝ → ℝ)
    (q : ℝ) (c : Integrable column μ) (v : Integrable potential μ)
    (h : ∀ᵐ r ∂μ, column r ≤ q*potential r) :
    (∫ r, column r ∂μ) ≤ q*∫ r, potential r ∂μ := by
  rw [←integral_const_mul]
  exact integral_mono_ae c (v.const_mul q) h

theorem escape_budget (Min Mout L cap err : ℝ) (outer : Mout≤cap)
    (separation : Min+cap+err < 4*L/3) :
    Min+Mout+err < 4*L/3 := by linarith

theorem canonical_energy_and_pressure (M H ε : ℝ) :
    M^2*H^2*ε+M^2*H^2*(3-ε)=3*M^2*H^2 ∧
    M^2*H^2*ε-M^2*H^2*(3-ε)=M^2*H^2*(2*ε-3) := by constructor <;> ring

theorem canonical_equation_of_motion (H ε dε u : ℝ) (hu : u≠0)
    (slope : u^2=2*ε) :
    H^2*(-ε*u+dε/u)+3*H^2*u + H^2*(-2*ε*(3-ε)-dε)/u=0 := by
  field_simp [hu]; ring_nf; linear_combination (-H^2*ε+3*H^2)*slope

def finiteReach (C y : ℝ) := C*(1-1/y)
def openReach (C y : ℝ) := C*(y-1)

theorem null_speed_finite (C y : ℝ) (h : 0<y) :
    HasDerivAt (finiteReach C) (C/y^2) y := by
  have ider:= (hasDerivAt_id y).inv h.ne'
  convert ((hasDerivAt_const y (1:ℝ)).sub ider).const_mul C using 1
  · funext u;simp [finiteReach,one_div]
  · dsimp; field_simp [h.ne'];ring

theorem null_speed_open (C y : ℝ) : HasDerivAt (openReach C) C y := by
  convert (((hasDerivAt_id y).sub_const 1).const_mul C) using 1 <;> first | rfl | simp

theorem finite_reach_strict (C y : ℝ) (hc : 0<C) (hy : 1≤y) : finiteReach C y<C := by
  unfold finiteReach
  have pos : 0<1/y := by positivity
  nlinarith [mul_pos hc pos]

theorem finite_reach_sharp (C e : ℝ) (hc : 0<C) (he : 0<e) :
    ∃ y : ℝ, 1≤y ∧ C-e<finiteReach C y := by
  refine ⟨1+C/e, by have : 0<C/e:=div_pos hc he;linarith, ?_⟩
  unfold finiteReach
  have hp : 0<1+C/e := by positivity
  have h : C/(1+C/e)<e := by
    rw [div_lt_iff₀ hp]; field_simp [he.ne']; nlinarith
  have ident : C*(1-1/(1+C/e))=C-C/(1+C/e) := by ring
  rw [ident]; linarith

theorem open_reach_unbounded (C d : ℝ) (hc : 0<C) (hd : 0≤d) :
    ∃ y : ℝ, 1≤y ∧ d<openReach C y := by
  refine ⟨2+d/C, by have : 0≤d/C:=div_nonneg hd hc.le;linarith, ?_⟩
  unfold openReach
  field_simp [hc.ne']; nlinarith

theorem identical_past_cannot_classify_future {X : Type*} (past₁ past₂ : X)
    (same : past₁=past₂) : ¬ ∃ classify : X → Bool, classify past₁=true ∧ classify past₂=false := by
  rintro ⟨f,ha,hb⟩
  rw [same,hb] at ha
  contradiction

theorem ring_escape_mass_bound (Min Mout R P : ℝ) (h : Mout≤R*P) (hR : R≠0) :
    Min+Mout ≤ R*(Min/R+P) := by
  have id : R*(Min/R+P)=Min+R*P := by field_simp [hR]
  rw [id];linarith

theorem ring_clock_certificate (M R G Φ L : ℝ) (hG : 0<G)
    (positive_mass_bound : G*M≤R*Φ) (measured : 3*R*Φ<4*G*L) :
    M<4*L/3 := by
  have h : 3*G*M<4*G*L := by linarith
  by_contra! bad
  have m : G*(4*L/3)≤G*M := mul_le_mul_of_nonneg_left bad hG.le
  linarith

theorem circular_lens_distance_cancellation (c G D θ f : ℝ)
    (hG : G≠0) (hD : D≠0) (hθ : θ≠0) :
    8*G*(c^2*D*θ^2*f/(4*G))/(3*(D*θ))=2*c^2*θ*f/3 := by
  field_simp [hG,hD,hθ]; ring

theorem scalar_scale_family (α H M ε : ℝ) :
    M^2*(α*H)^2*(3-ε)=α^2*(M^2*H^2*(3-ε)) ∧
    (α*H)^2*(1-ε)=α^2*(H^2*(1-ε)) := by constructor <;> ring

end RicciAperture
end

#print axioms RicciAperture.sinc_bounded
#print axioms RicciAperture.finite_mode_bounds
#print axioms RicciAperture.triangular_cosine
#print axioms RicciAperture.triangular_sinc_identity
#print axioms RicciAperture.measured_triangle
#print axioms RicciAperture.delayed_triangle
#print axioms RicciAperture.finite_spectral_bound
#print axioms RicciAperture.smooth_ramp_bound
#print axioms RicciAperture.paired_preparation
#print axioms RicciAperture.finite_screening_certificate
#print axioms RicciAperture.cross_integral
#print axioms RicciAperture.coordered_cross_sign
#print axioms RicciAperture.finite_reversibility
#print axioms RicciAperture.reversible_difference
#print axioms RicciAperture.cylinder_radial
#print axioms RicciAperture.radial_flux
#print axioms RicciAperture.ricci_budget
#print axioms RicciAperture.lens_gradient_threshold
#print axioms RicciAperture.compensated_lens
#print axioms RicciAperture.static_dust_mode
#print axioms RicciAperture.fixed_background_under_vacuum_shift
#print axioms RicciAperture.shell_rationalization
#print axioms RicciAperture.outer_shell_bound
#print axioms RicciAperture.exterior_mass_certificate
#print axioms RicciAperture.escape_budget
#print axioms RicciAperture.canonical_energy_and_pressure
#print axioms RicciAperture.canonical_equation_of_motion
#print axioms RicciAperture.null_speed_finite
#print axioms RicciAperture.null_speed_open
#print axioms RicciAperture.finite_reach_strict
#print axioms RicciAperture.finite_reach_sharp
#print axioms RicciAperture.open_reach_unbounded
#print axioms RicciAperture.identical_past_cannot_classify_future

#print axioms RicciAperture.ring_escape_mass_bound
#print axioms RicciAperture.ring_clock_certificate

#print axioms RicciAperture.circular_lens_distance_cancellation
#print axioms RicciAperture.scalar_scale_family
