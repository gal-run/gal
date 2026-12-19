import Mathlib

/-! Equivalence of photon and massive-phase integrals, its local acceleration
ambiguity and exact positivity certificates for two canonical scalar histories. -/
noncomputable section
open MeasureTheory
open scoped Interval

namespace MatterClock

def bump (y : ℝ) := y^3*(1-y)^4
def b₁ (y v : ℝ) := 3*y^2*v^4-4*y^3*v^3
def b₂ (y v : ℝ) := 6*y*v^4-24*y^2*v^3+12*y^3*v^2
def b₃ (y v : ℝ) := 6*v^4-72*y*v^3+108*y^2*v^2-24*y^3*v
def lightPrimitive (s y : ℝ) := (1+s*y)^3*b₁ y (1-y)/6
def massPrimitive (s y : ℝ) := ((1+s*y)*b₁ y (1-y)+2*s*bump y)/6
def kHom (s r y v : ℝ) := (3*s*r^2*b₁ y v+r^3*b₂ y v)/6
def dkHom (s r y v : ℝ) := (6*s^2*r*b₁ y v+6*s*r^2*b₂ y v+r^3*b₃ y v)/6
def kernel (s y : ℝ) := kHom s (1+s*y) y (1-y)
def weighted (s y : ℝ) := (3*s*b₁ y (1-y)+(1+s*y)*b₂ y (1-y))/6

theorem bump_derivative (y : ℝ) : HasDerivAt bump (b₁ y (1-y)) y := by
  have a := hasDerivAt_id y
  have b := (hasDerivAt_const y (1:ℝ)).sub a
  convert (a.pow 3).mul (b.pow 4) using 1
  · rfl
  · dsimp [b₁]
    ring

theorem b₁_derivative (y : ℝ) : HasDerivAt (fun x => b₁ x (1-x)) (b₂ y (1-y)) y := by
  have a := hasDerivAt_id y
  have b := (hasDerivAt_const y (1:ℝ)).sub a
  convert ((((a.pow 2).const_mul 3).mul (b.pow 4)).sub
    (((a.pow 3).const_mul 4).mul (b.pow 3))) using 1
  · rfl
  · dsimp [b₂]
    ring

theorem b₂_derivative (y : ℝ) : HasDerivAt (fun x => b₂ x (1-x)) (b₃ y (1-y)) y := by
  have a := hasDerivAt_id y
  have b := (hasDerivAt_const y (1:ℝ)).sub a
  convert (((a.const_mul 6).mul (b.pow 4)).sub (((a.pow 2).const_mul 24).mul (b.pow 3))).add
    (((a.pow 3).const_mul 12).mul (b.pow 2)) using 1
  · rfl
  · dsimp [b₃]
    ring

theorem light_derivative (s y : ℝ) : HasDerivAt (lightPrimitive s) (kernel s y) y := by
  have r := (hasDerivAt_const y (1:ℝ)).add ((hasDerivAt_id y).const_mul s)
  convert (((r.pow 3).mul (b₁_derivative y)).div_const 6) using 1
  · rfl
  · dsimp [kernel,kHom]
    ring

theorem mass_derivative (s y : ℝ) : HasDerivAt (massPrimitive s) (weighted s y) y := by
  have r := (hasDerivAt_const y (1:ℝ)).add ((hasDerivAt_id y).const_mul s)
  convert (((r.mul (b₁_derivative y)).add ((bump_derivative y).const_mul (2*s))).div_const 6)
    using 1
  · rfl
  · dsimp [weighted]
    ring

theorem kernel_derivative (s y : ℝ) :
    HasDerivAt (kernel s) (dkHom s (1+s*y) y (1-y)) y := by
  have r := (hasDerivAt_const y (1:ℝ)).add ((hasDerivAt_id y).const_mul s)
  convert (((((r.pow 2).const_mul (3*s)).mul (b₁_derivative y)).add
    ((r.pow 3).mul (b₂_derivative y))).div_const 6) using 1
  · rfl
  · dsimp [dkHom]
    ring

theorem integrals_vanish (s : ℝ) :
    (∫ y in (0:ℝ)..1, kernel s y)=0 ∧ (∫ y in (0:ℝ)..1, weighted s y)=0 := by
  have a : Continuous (kernel s) := by unfold kernel kHom b₁ b₂; fun_prop
  have b : Continuous (weighted s) := by unfold weighted b₁ b₂; fun_prop
  constructor
  · rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => light_derivative s y) (a.intervalIntegrable 0 1)]
    norm_num [lightPrimitive,b₁]
  · rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => mass_derivative s y) (b.intervalIntegrable 0 1)]
    norm_num [massPrimitive,bump,b₁]

theorem mass_weight (s y : ℝ) (hr : 1+s*y ≠ 0) :
    kernel s y/(1+s*y)^2=weighted s y := by
  unfold kernel kHom weighted
  field_simp

theorem phase_integral_zero {s : ℝ} (hs : 0 ≤ s) :
    (∫ y in (0:ℝ)..1, kernel s y/(1+s*y)^2)=0 := by
  apply Eq.trans _ (integrals_vanish s).2
  apply intervalIntegral.integral_congr
  intro y hy
  rw [Set.uIcc_of_le (by norm_num : (0:ℝ)≤1)] at hy
  exact mass_weight s y (by have := mul_nonneg hs hy.1; linarith)

theorem endpoints_and_local_slope (s : ℝ) :
    kernel s 0=0 ∧ kernel s 1=0 ∧ HasDerivAt (kernel s) 1 0 := by
  refine ⟨by norm_num [kernel,kHom,b₁,b₂], by norm_num [kernel,kHom,b₁,b₂], ?_⟩
  simpa [dkHom,b₁,b₂,b₃] using kernel_derivative s 0

/-- The two same-k masses enter a common canonical wave equation as
m_i^2/(9 x^2 H^2), independent of the common gradient or friction. -/
def projective (common mass2 x F : ℝ) := common+2*mass2/(9*x^2*F)

theorem calibrated_mass_inverse {m₁ m₂ x F : ℝ} (common : ℝ)
    (hm : m₂-m₁ ≠ 0) (hx : x ≠ 0) (hf : F ≠ 0) :
    2*(m₂-m₁)/(9*x^2*(projective common m₂ x F-projective common m₁ x F))=F := by
  have e : projective common m₂ x F-projective common m₁ x F=2*(m₂-m₁)/(9*x^2*F) := by
    unfold projective
    ring
  rw [e]
  field_simp

theorem free_mass_scaling {a F : ℝ} (m : ℝ) (ha : a ≠ 0) (hf : F ≠ 0) :
    (a^2*m)/(a^2*F)=m/F := by field_simp

theorem locally_calibrated_rival {F G m : ℝ} (hf : F ≠ 0) (hg : G ≠ 0) (hm : m ≠ 0)
    (same : m/F=m/G) : F=G := by
  field_simp at same
  exact same.symm

def s₀ : ℝ := 673/2000
def u (e y : ℝ) := 1-(4/5)*s₀*y+e*kernel s₀ y
def uz (e y : ℝ) := -(4/5)+e*dkHom s₀ (1+s₀*y) y (1-y)/s₀
def q (e y : ℝ) := -1-(1+s₀*y)*uz e y/u e y

theorem u_derivative (e y : ℝ) : HasDerivAt (u e) (s₀*uz e y) y := by
  have a := (hasDerivAt_const y (1:ℝ)).sub ((hasDerivAt_id y).const_mul ((4/5)*s₀))
  convert a.add ((kernel_derivative s₀ y).const_mul e) using 1
  · rfl
  · dsimp [uz,s₀]
    ring

theorem endpoint_rates (e : ℝ) : u e 0=1 ∧ u e 1=1-(4/5)*s₀ := by
  simp [u,(endpoints_and_local_slope s₀).1,(endpoints_and_local_slope s₀).2.1]

theorem opposite_acceleration : q 0 0 = -1/5 ∧ q (-9/100) 0=227/3365 := by
  norm_num [q,u,uz,kernel,kHom,dkHom,s₀,b₁,b₂,b₃]

theorem matched_light (e : ℝ) : (∫ y in (0:ℝ)..1, u e y)=(∫ y in (0:ℝ)..1, u 0 y) := by
  have hp : Continuous (fun y : ℝ => 1-(4/5)*s₀*y) := by fun_prop
  have hk : Continuous (fun y : ℝ => e*kernel s₀ y) := by unfold kernel kHom b₁ b₂; fun_prop
  unfold u
  rw [intervalIntegral.integral_add (hp.intervalIntegrable 0 1) (hk.intervalIntegrable 0 1),
      intervalIntegral.integral_const_mul, (integrals_vanish s₀).1]
  simp

theorem matched_phase (e : ℝ) :
    (∫ y in (0:ℝ)..1, u e y/(1+s₀*y)^2)=(∫ y in (0:ℝ)..1, u 0 y/(1+s₀*y)^2) := by
  have base : ContinuousOn (fun y : ℝ => (1-(4/5)*s₀*y)/(1+s₀*y)^2) (Set.uIcc 0 1) := by
    have hn : Continuous (fun y : ℝ => 1-(4/5)*s₀*y) := by fun_prop
    have hd : Continuous (fun y : ℝ => (1+s₀*y)^2) := by fun_prop
    apply hn.continuousOn.div hd.continuousOn
    intro y hy
    rw [Set.uIcc_of_le (by norm_num : (0:ℝ)≤1)] at hy
    have : 0 ≤ s₀*y := mul_nonneg (by norm_num [s₀]) hy.1
    positivity
  have wave : Continuous (fun y : ℝ => e*weighted s₀ y) := by unfold weighted b₁ b₂; fun_prop
  calc
    _ = ∫ y in (0:ℝ)..1, (1-(4/5)*s₀*y)/(1+s₀*y)^2+e*weighted s₀ y := by
      apply intervalIntegral.integral_congr
      intro y hy
      rw [Set.uIcc_of_le (by norm_num : (0:ℝ)≤1)] at hy
      have hh : 0 ≤ s₀*y := mul_nonneg (by norm_num [s₀]) hy.1
      change u e y/(1+s₀*y)^2=(1-(4/5)*s₀*y)/(1+s₀*y)^2+e*weighted s₀ y
      rw [← mass_weight s₀ y (by linarith)]
      unfold u
      ring
    _ = _ := by
      rw [intervalIntegral.integral_add base.intervalIntegrable (wave.intervalIntegrable 0 1),
          intervalIntegral.integral_const_mul, (integrals_vanish s₀).2]
      simp [u]

def energyR (e y : ℝ) := 1-(3/10)*(1+s₀*y)^3*(u e y)^2
def energyW (e y : ℝ) := -2*uz e y-(9/10)*(1+s₀*y)^2*(u e y)^3
def energyV (e y : ℝ) := 6*u e y*energyR e y-(1+s₀*y)*energyW e y

/-- A monotone density matching a cosmological constant at both endpoints is
constant everywhere between them. Applies to separately conserved nonphantom matter. -/
theorem constant_from_endpoints {a b : ℝ} (rho : ℝ → ℝ) (mono : MonotoneOn rho (Set.Icc a b))
    (hab : a ≤ b) (eqn : rho a=rho b) {z : ℝ} (hz : z ∈ Set.Icc a b) : rho z=rho a := by
  exact le_antisymm ((mono hz ⟨hab,le_rfl⟩ hz.2).trans_eq eqn.symm) (mono ⟨le_rfl,hab⟩ hz hz.1)

theorem canonical_split (r rp z : ℝ) :
    (r-(1+z)*rp/6)+(1+z)*rp/6=r ∧
    ((1+z)*rp/6-(r-(1+z)*rp/6))+r=(1+z)*rp/3 := by constructor <;> ring


def uH (e y v : ℝ) :=
  (y+v)^8-(4/5)*s₀*y*(y+v)^7+e*kHom s₀ (y+v+s₀*y) y v
def uzH (e y v : ℝ) :=
  -(4/5)*(y+v)^7+e*dkHom s₀ (y+v+s₀*y) y v/s₀
def rH (e y v : ℝ) := (y+v)^19-(3/10)*(y+v+s₀*y)^3*(uH e y v)^2
def wH (e y v : ℝ) :=
  -2*(uzH e y v)*(y+v)^19-(9/10)*(y+v+s₀*y)^2*(uH e y v)^3
def vH (e y v : ℝ) := 6*uH e y v*rH e y v-(y+v+s₀*y)*wH e y v

def certificates (e y v : ℝ) : Prop :=
  (y+v)^8/2 ≤ uH e y v ∧ (y+v)^19/2 ≤ rH e y v ∧
  (y+v)^26/4 ≤ wH e y v ∧ (y+v)^27 ≤ vH e y v

/- All coefficients of the homogenized differences in y,v are nonnegative.
The kernel checks the normalized polynomial identities and their signs. -/
set_option maxHeartbeats 16000000 in
theorem reference_certificates (y v : ℝ) (hy : 0 ≤ y) (hv : 0 ≤ v) : certificates 0 y v := by
  simp only [certificates, uH, rH, wH, vH, uzH, kHom, dkHom, b₁, b₂, b₃, s₀]
  refine ⟨?_, ?_, ?_, ?_⟩
  all_goals apply sub_nonneg.mp
  all_goals ring_nf
  all_goals positivity

set_option maxHeartbeats 16000000 in
theorem rival_certificates (y v : ℝ) (hy : 0 ≤ y) (hv : 0 ≤ v) : certificates (-9/100) y v := by
  simp only [certificates, uH, rH, wH, vH, uzH, kHom, dkHom, b₁, b₂, b₃, s₀]
  refine ⟨?_, ?_, ?_, ?_⟩
  all_goals apply sub_nonneg.mp
  all_goals ring_nf
  all_goals positivity

theorem canonical_bounds {e y : ℝ} (hy : 0 ≤ y) (hy' : y ≤ 1)
    (he : e=0 ∨ e= -9/100) :
    1/2 ≤ u e y ∧ 1/2 ≤ energyR e y ∧ 1/4 ≤ energyW e y ∧ 1 ≤ energyV e y := by
  have hv : 0 ≤ 1-y := sub_nonneg.mpr hy'
  have h : certificates e y (1-y) := by
    rcases he with rfl | rfl
    · exact reference_certificates y (1-y) hy hv
    · exact rival_certificates y (1-y) hy hv
  have ht : y+(1-y)=1 := by ring
  simpa only [certificates, energyV, energyR, energyW, vH, wH, rH, uH, uzH, u, uz,
    kernel, ht, one_pow, mul_one, neg_mul, one_mul] using h


def extra (d z : ℝ) := (13/10)*d*z/(d+z)
def extraSlope (d z : ℝ) := (13/10)*d^2/(d+z)^2
def lambdaE2 (z : ℝ) := (3/10)*(1+z)^3+7/10

theorem extra_derivative {d z : ℝ} (hd : 0<d) (hz : 0≤z) :
    HasDerivAt (extra d) (extraSlope d z) z := by
  have hn : d+z ≠ 0 := by linarith
  have a := (hasDerivAt_id z).const_mul ((13/10)*d)
  have b := (hasDerivAt_const z d).add (hasDerivAt_id z)
  convert a.div b hn using 1
  · rfl
  · dsimp [extraSlope]
    field_simp
    ring

theorem excess_bounds {d z : ℝ} (hd : 0<d) (hz : 0≤z) :
    0≤extra d z ∧ extra d z≤(13/10)*d := by
  have h : 0<d+z := by linarith
  unfold extra
  constructor
  · positivity
  · apply (div_le_iff₀ h).2
    nlinarith [sq_nonneg d]

theorem slope_bound {d z : ℝ} (hd : 0<d) (hd' : d≤1) (hz : 0≤z) :
    0<extraSlope d z ∧ (1+z)*extraSlope d z≤13/10 := by
  have hh : 0<d+z := by linarith
  have hk : 0 ≤ z*(2*d+z-d^2) := by
    apply mul_nonneg hz
    nlinarith [mul_nonneg hd.le (sub_nonneg.mpr hd')]
  unfold extraSlope
  constructor
  · positivity
  · rw [← mul_div_assoc]
    apply (div_le_iff₀ (sq_pos_of_pos hh)).2
    nlinarith

theorem transient_potential_lower {d z : ℝ} (hd : 0<d) (hd' : d≤1) (hz : 0≤z) :
    29/60≤7/10+extra d z-(1+z)*extraSlope d z/6 := by
  linarith only [(slope_bound hd hd' hz).2,(excess_bounds hd hz).1]

theorem lambda_floor {z : ℝ} (hz : 0≤z) : 1≤lambdaE2 z := by
  unfold lambdaE2
  have h : 1≤(1+z)^3 := by
    calc (1:ℝ)=1^3 := by norm_num
         _ ≤ _ := pow_le_pow_left₀ (by norm_num) (by linarith) 3
  linarith

theorem squared_rate_envelope {d z : ℝ} (hd : 0<d) (hz : 0≤z) :
    lambdaE2 z≤lambdaE2 z+extra d z ∧
    lambdaE2 z+extra d z≤(1+(13/10)*d)*lambdaE2 z := by
  obtain ⟨h₁,h₂⟩ := excess_bounds hd hz
  constructor
  · linarith
  · nlinarith [mul_nonneg hd.le (sub_nonneg.mpr (lambda_floor hz))]

theorem inverse_hubble_envelope {d z : ℝ} (hd : 0<d) (hz : 0≤z) :
    1/Real.sqrt (1+(13/10)*d)*(1/Real.sqrt (lambdaE2 z)) ≤
      1/Real.sqrt (lambdaE2 z+extra d z) ∧
    1/Real.sqrt (lambdaE2 z+extra d z) ≤ 1/Real.sqrt (lambdaE2 z) := by
  obtain ⟨a,b⟩ := squared_rate_envelope hd hz
  have h : 0<lambdaE2 z := by linarith [lambda_floor hz]
  have hh : 0<lambdaE2 z+extra d z := by linarith
  have hc : 0≤1+(13/10)*d := by linarith
  constructor
  · rw [one_div_mul_one_div, ← Real.sqrt_mul hc]
    exact one_div_le_one_div_of_le (Real.sqrt_pos.2 hh) (Real.sqrt_le_sqrt b)
  · exact one_div_le_one_div_of_le (Real.sqrt_pos.2 h) (Real.sqrt_le_sqrt a)

theorem true_acceleration_flip {d : ℝ} (hd : 0<d) :
    extra d 0=0 ∧ -1+((9/10:ℝ)+extraSlope d 0)/2=1/10 ∧
      -1+(9/10:ℝ)/2= -11/20 := by
  have hn : d≠0 := ne_of_gt hd
  have he : extraSlope d 0=13/10 := by
    unfold extraSlope
    rw [add_zero]
    field_simp
  rw [he]
  norm_num [extra]

theorem finite_measurement_width {B tol : ℝ} (hb : 0<B) (ht : 0<tol) :
    ∃ d : ℝ, 0<d ∧ d≤1 ∧ B*d<tol := by
  refine ⟨min (1/2) (tol/(2*B)), lt_min (by norm_num) (by positivity), ?_, ?_⟩
  · exact (min_le_left _ _).trans (by norm_num)
  · have h := mul_le_mul_of_nonneg_left (min_le_right (1/2:ℝ) (tol/(2*B))) hb.le
    have e : B*(tol/(2*B))=tol/2 := by field_simp
    linarith


/-- V is in M_Pl^2 H0^2 units and the field is in reduced Planck units.
The logarithmic derivative of phi_z removes the field-coordinate Jacobian. -/
theorem local_potential_curvature {d : ℝ} (hd : 0<d) :
    ((-4/d-3/d^2)-(-1/d-8/5)*(5/2+1/d))=4+1/(10*d)-2/d^2 := by
  have hn : d ≠ 0 := ne_of_gt hd
  field_simp
  ring

theorem narrow_requires_curvature {d : ℝ} (hd : 0<d) (hs : d≤1/10) :
    4+1/(10*d)-2/d^2 ≤ -1/d^2 := by
  have hn : 0<10*d^2 := by positivity
  have hnz : d ≠ 0 := ne_of_gt hd
  have a : (4+1/(10*d)-2/d^2)*(10*d^2)=40*d^2+d-20 := by field_simp; ring
  have b : (-1/d^2)*(10*d^2)= -10 := by field_simp
  apply le_of_mul_le_mul_right _ hn
  rw [a,b]
  nlinarith [mul_nonneg hd.le (sub_nonneg.mpr hs)]

theorem integrated_envelope {z lo : ℝ} (hz : 0≤z) (f g : ℝ → ℝ)
    (hf : IntervalIntegrable f volume 0 z) (hg : IntervalIntegrable g volume 0 z)
    (hyp : ∀ t ∈ Set.Icc 0 z, lo*f t≤g t ∧ g t≤f t) :
    lo*(∫ t in (0:ℝ)..z, f t)≤(∫ t in (0:ℝ)..z, g t) ∧
      (∫ t in (0:ℝ)..z, g t)≤(∫ t in (0:ℝ)..z, f t) := by
  rw [← intervalIntegral.integral_const_mul]
  exact ⟨intervalIntegral.integral_mono_on hz (hf.const_mul lo) hg (fun x hx => (hyp x hx).1),
         intervalIntegral.integral_mono_on hz hg hf (fun x hx => (hyp x hx).2)⟩


/-- u=(1+z)^3. Multiplication by u clears the inverse-volume term of the
homogeneous sextic-octic law, including a conventional dust density. -/
theorem finite_octic_span {u : ℝ} (hu : u ≠ 0) (a b c d e f : ℝ) :
    u*(a/u+b+c*u+d*u^2+e*u^3+f*u^4)=a+b*u+c*u^2+d*u^3+e*u^4+f*u^5 := by
  field_simp

def poly5 (a b c d e f x : ℝ) := a+b*x+c*x^2+d*x^3+e*x^4+f*x^5

theorem five_rate_inverse {h : ℝ} (hh : h ≠ 0) (a b c d e f : ℝ) :
    let P := poly5 a b c d e f
    (-137*P 0+300*P h-300*P (2*h)+200*P (3*h)-75*P (4*h)+12*P (5*h))/(60*h)=b := by
  dsimp [poly5]
  field_simp
  ring

theorem five_equal_rates_force_equal_slope {h a b c d e f : ℝ} (hh : h≠0)
    (zero : ∀ i : Fin 6, poly5 a b c d e f ((i:ℕ)*h)=0) : b=0 := by
  have t := five_rate_inverse hh a b c d e f
  dsimp only at t
  have z₀ := zero 0
  have z₁ := zero 1
  have z₂ := zero 2
  have z₃ := zero 3
  have z₄ := zero 4
  have z₅ := zero 5
  norm_num at z₀ z₁ z₂ z₃ z₄ z₅
  rw [z₀,z₁,z₂,z₃,z₄,z₅] at t
  simpa using t.symm

/-- Equality with a finite Laurent law on an open positive-redshift interval
would give a polynomial identity. Evaluation at the cleared pole refutes it. -/
theorem transient_outside_laurent {d a b : ℝ} (hd : 0<d) (hd' : d<1) (hab : a<b)
    (p : Polynomial ℝ) :
    ¬ ∀ z ∈ Set.Ioo a b, (d+z)*p.eval z=(13/10)*d*z*(1+z)^3 := by
  intro agreement
  let A : Polynomial ℝ := (Polynomial.C d+Polynomial.X)*p
  let B : Polynomial ℝ := Polynomial.C ((13/10)*d)*Polynomial.X*(1+Polynomial.X)^3
  have ident : A=B := by
    apply Polynomial.eq_of_infinite_eval_eq
    apply (Set.Ioo_infinite hab).mono
    intro z hz
    change A.eval z=B.eval z
    simpa [A,B] using agreement z hz
  have atPole := congrArg (Polynomial.eval (-d)) ident
  have hpos : 0 < (13/10:ℝ)*d*d*(1-d)^3 := by
    have hp : 0<1-d := by linarith
    positivity
  have h : (d+ -d)*p.eval (-d)=(13/10)*d*(-d)*(1+ -d)^3 := by
    simpa only [A,B,Polynomial.eval_mul,Polynomial.eval_C,Polynomial.eval_X,Polynomial.eval_pow,
      Polynomial.eval_add,Polynomial.eval_one] using atPole
  nlinarith only [h,hpos]

end MatterClock

#print axioms MatterClock.bump_derivative
#print axioms MatterClock.b₁_derivative
#print axioms MatterClock.b₂_derivative
#print axioms MatterClock.light_derivative
#print axioms MatterClock.mass_derivative
#print axioms MatterClock.kernel_derivative
#print axioms MatterClock.integrals_vanish
#print axioms MatterClock.mass_weight
#print axioms MatterClock.phase_integral_zero
#print axioms MatterClock.endpoints_and_local_slope
#print axioms MatterClock.calibrated_mass_inverse
#print axioms MatterClock.free_mass_scaling
#print axioms MatterClock.locally_calibrated_rival
#print axioms MatterClock.u_derivative
#print axioms MatterClock.endpoint_rates
#print axioms MatterClock.opposite_acceleration
#print axioms MatterClock.matched_light
#print axioms MatterClock.matched_phase
#print axioms MatterClock.constant_from_endpoints
#print axioms MatterClock.canonical_split

#print axioms MatterClock.reference_certificates
#print axioms MatterClock.rival_certificates
#print axioms MatterClock.canonical_bounds

#print axioms MatterClock.extra_derivative
#print axioms MatterClock.excess_bounds
#print axioms MatterClock.slope_bound
#print axioms MatterClock.transient_potential_lower
#print axioms MatterClock.lambda_floor
#print axioms MatterClock.squared_rate_envelope
#print axioms MatterClock.inverse_hubble_envelope
#print axioms MatterClock.true_acceleration_flip
#print axioms MatterClock.finite_measurement_width

#print axioms MatterClock.local_potential_curvature
#print axioms MatterClock.narrow_requires_curvature
#print axioms MatterClock.integrated_envelope

#print axioms MatterClock.finite_octic_span
#print axioms MatterClock.five_rate_inverse
#print axioms MatterClock.five_equal_rates_force_equal_slope
#print axioms MatterClock.transient_outside_laurent
