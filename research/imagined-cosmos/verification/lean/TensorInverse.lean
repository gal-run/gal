import Mathlib

/-! Observable combinations of a freely propagating tensor in a spatially flat
background. All derivatives in the local inversion theorem use the same volume
coordinate. The two tensor-action coefficients remain independent physical inputs. -/
noncomputable section
open Filter Topology
namespace TensorInverse

def cov (s t u a b c d : ℝ) := s*a*c + t*(a*d+b*c) + u*b*d

theorem gram_area (s t u a b c d : ℝ) :
    cov s t u a b a b * cov s t u c d c d - (cov s t u a b c d)^2 =
      (s*u-t^2)*(a*d-b*c)^2 := by unfold cov; ring

theorem gain_area (g j a b c d : ℝ) :
    (g*a*(j*d)-g*b*(j*c))^2 = g^2*j^2*(a*d-b*c)^2 := by ring

theorem four_screen_ratio {s g₁ g₂ g₃ g₄ w₁₃ w₂₄ : ℝ} (w₁₂ w₃₄ : ℝ)
    (hs : s ≠ 0) (h₁ : g₁ ≠ 0) (h₂ : g₂ ≠ 0) (h₃ : g₃ ≠ 0)
    (h₄ : g₄ ≠ 0) (h₁₃ : w₁₃ ≠ 0) (h₂₄ : w₂₄ ≠ 0) :
    ((s*g₁^2*g₂^2*w₁₂^2)*(s*g₃^2*g₄^2*w₃₄^2)) /
      ((s*g₁^2*g₃^2*w₁₃^2)*(s*g₂^2*g₄^2*w₂₄^2)) = (w₁₂*w₃₄/(w₁₃*w₂₄))^2 := by
  field_simp

theorem projective_chart {b d : ℝ} (a c : ℝ) (hb : b ≠ 0) (hd : d ≠ 0) :
    (a/b-c/d)*(b*d)=a*d-b*c := by
  field_simp

/-- A calibrated final state can always be reproduced by pulling its covariance
back through a second invertible transfer. Instantiate the group with GL(2). -/
theorem single_screen {G : Type*} [Group G] (A B S At Bt : G) :
    B*(B⁻¹*A*S*At*Bt⁻¹)*Bt=A*S*At := by group

/-- For two quotient solutions f=z*g, these are the two product-rule residuals
of f''+P f'+Q f and its derivative. g is itself a solution. -/
theorem quotient_residuals (z s t u g v P P' Q Q' : ℝ) :
    let d := -P*v-Q*g
    let e := -(P'+Q)*v-P*d-Q'*g
    let f := z*g
    let f' := s*g+z*v
    let f'' := t*g+2*s*v+z*d
    let f''' := u*g+3*t*v+3*s*d+z*e
    (f''+P*f'+Q*f = (t+P*s)*g+2*s*v) ∧
    (f'''+P*f''+(P'+Q)*f'+Q'*f = (u+P*t+(P'-2*Q)*s)*g+(3*t-P*s)*v) := by
  dsimp
  constructor <;> ring

theorem schwarzian_cleared {g v s t u P P' Q : ℝ} (hg : g ≠ 0)
    (e₁ : (t+P*s)*g+2*s*v=0)
    (e₂ : (u+P*t+(P'-2*Q)*s)*g+(3*t-P*s)*v=0) :
    2*u*s-3*t^2=(4*Q-2*P'-P^2)*s^2 := by
  apply sub_eq_zero.mp
  apply (mul_eq_zero.mp ?_).resolve_right hg
  linear_combination 2*s*e₂-(3*t-P*s)*e₁

theorem ratio_schwarzian {g v s t u P P' Q : ℝ} (hg : g ≠ 0) (hs : s ≠ 0)
    (e₁ : (t+P*s)*g+2*s*v=0)
    (e₂ : (u+P*t+(P'-2*Q)*s)*g+(3*t-P*s)*v=0) :
    u/s-(3/2)*(t/s)^2=2*Q-P'-P^2/2 := by
  have key := schwarzian_cleared hg e₁ e₂
  field_simp
  linarith only [key]

def schwarz (P P' k optical : ℝ) := 2*k^2*optical-P'-P^2/2

theorem frequency_difference (P P' k l optical : ℝ) :
    schwarz P P' k optical - schwarz P P' l optical=2*(k^2-l^2)*optical := by
  unfold schwarz
  ring

/-- a is the scale factor and x is the dimensionless observed volume. In the
adopted units x=a^3. The inversion determines F/c_T^2 without fixing c_T. -/
theorem reconstruct_rate {x a F speed2 k l : ℝ} (P P' : ℝ)
    (hx : x ≠ 0) (ha : a ≠ 0) (hf : F ≠ 0) (hc : speed2 ≠ 0) (hk : k^2-l^2 ≠ 0) :
    let b := speed2/(9*x^2*a^2*F)
    2*(k^2-l^2)/(9*x^2*a^2*(schwarz P P' k b-schwarz P P' l b))=F/speed2 := by
  dsimp only
  rw [frequency_difference]
  field_simp

def cubic (z s t u x : ℝ) := z+s*x+t*x^2/2+u*x^3/6

theorem symmetric_four_point_jet (z s t u h : ℝ) :
    let f := cubic z s t u
    let a := f (-3*h/2)
    let b := f (-h/2)
    let c := f (h/2)
    let d := f (3*h/2)
    4*((b-a)*(d-c))-(c-a)*(d-b)=h^4*(2*s*u-3*t^2+(5/6)*u^2*h^2) ∧
    (c-a)*(d-b)=4*s^2*h^2+(7*s*u/3-t^2)*h^4+(49/144)*u^2*h^6 := by
  dsimp [cubic]
  constructor <;> ring

def strainCoefficient (x speed kinetic : ℝ) := 1/(3*x^2*speed*kinetic)
def impulseCoefficient (x a speed kinetic tensorSpeed k : ℝ) :=
  -kinetic*tensorSpeed^2*k^2*a/(3*x*speed)

theorem rescaled_generator {x speed kinetic r : ℝ} (a c k : ℝ)
    (hx : x ≠ 0) (hu : speed ≠ 0) (hq : kinetic ≠ 0) (hr : r ≠ 0) :
    strainCoefficient x (r*speed) (kinetic/r)=strainCoefficient x speed kinetic ∧
    impulseCoefficient x a (r*speed) (kinetic/r) (r*c) k=impulseCoefficient x a speed kinetic c k := by
  unfold strainCoefficient impulseCoefficient
  constructor <;> field_simp

theorem independent_proper_clock {x dt_dx u : ℝ} (hx : x ≠ 0) (hu : u ≠ 0)
    (law : dt_dx=1/(3*x*u)) : 1/(3*x*dt_dx)=u := by
  rw [law]
  field_simp

/-- The K_n are expansion kernels after refitting both bounce derivatives. -/
def kernel (n : ℕ) (x : ℝ) : ℝ :=
  x^n-(n:ℝ)*((n:ℝ)+3)*x/4+((n:ℝ)-1)*((n:ℝ)+3)/3-(n:ℝ)*((n:ℝ)-1)/(12*x^3)

theorem kernel_third_difference (n : ℕ) (x : ℝ) :
    kernel (n+3) x-3*kernel (n+2) x+3*kernel (n+1) x-kernel n x=x^n*(x-1)^3 := by
  unfold kernel
  push_cast
  simp only [pow_succ]
  ring

theorem kernel_zero_one (x : ℝ) : kernel 0 x=0 ∧ kernel 1 x=0 := by
  norm_num [kernel]

theorem kernel_two_positive {x : ℝ} (hx : 1<x) : 0<kernel 2 x := by
  have hp : 0<x := by linarith
  have e : kernel 2 x=(x-1)^3*(6*x^2+3*x+1)/(6*x^3) := by
    unfold kernel
    norm_num
    field_simp
    ring
  rw [e]
  have ht : 0<x-1 := by linarith
  positivity

def firstDiff (f : ℕ → ℝ) (n : ℕ) := f (n+1)-f n
def secondDiff (f : ℕ → ℝ) (n : ℕ) := firstDiff f (n+1)-firstDiff f n

theorem kernel_second_diff_positive {x : ℝ} (hx : 1<x) (n : ℕ) :
    0<secondDiff (fun j => kernel j x) n := by
  induction n with
  | zero =>
    have q := kernel_zero_one x
    simpa [secondDiff, firstDiff, q.1, q.2] using kernel_two_positive hx
  | succ n ih =>
    have e := kernel_third_difference n x
    change 0 < (kernel (n+3) x-kernel (n+2) x)-(kernel (n+2) x-kernel (n+1) x)
    change 0 < (kernel (n+2) x-kernel (n+1) x)-(kernel (n+1) x-kernel n x) at ih
    have hpos : 0 < x^n*(x-1)^3 := by
      have h₁ : 0<x := by linarith
      have h₂ : 0<x-1 := by linarith
      positivity
    linarith

theorem kernel_first_diff_positive {x : ℝ} (hx : 1<x) (n : ℕ) :
    0<firstDiff (fun j => kernel j x) (n+1) := by
  induction n with
  | zero =>
    have q := kernel_zero_one x
    simpa [firstDiff, q.2] using kernel_two_positive hx
  | succ n ih =>
    have e := kernel_second_diff_positive hx (n+1)
    unfold secondDiff at e
    linarith

theorem all_stabilizing_kernels_positive {x : ℝ} (hx : 1<x) (n : ℕ) :
    0<kernel (n+2) x := by
  induction n with
  | zero => exact kernel_two_positive hx
  | succ n ih =>
    have h := kernel_first_diff_positive hx (n+1)
    change 0<kernel (n+3) x-kernel (n+2) x at h
    linarith

theorem signed_rival_at_two (e : ℝ) :
    (-141*e)*kernel 2 2+(31*e)*kernel 3 2=0 := by
  norm_num [kernel]
  ring

theorem finite_sum_is_slower {ι : Type*} (s : Finset ι) {x : ℝ} (hx : 1<x)
    (e : ι → ℝ) (n : ι → ℕ) (he : ∀ i ∈ s, 0 ≤ e i) :
    0 ≤ ∑ i ∈ s, e i*kernel (n i+2) x := by
  apply Finset.sum_nonneg
  intro i hi
  exact mul_nonneg (he i hi) (all_stabilizing_kernels_positive hx (n i)).le


/-- At actual differentiable functions, differentiate the locally vanishing
quotient residual once. This supplies the third-derivative identity above. -/
theorem differential_schwarzian {x P' Q u gpp : ℝ} {P g gp zp zpp : ℝ → ℝ}
    (hp : HasDerivAt P P' x) (hg : HasDerivAt g (gp x) x)
    (hv : HasDerivAt gp gpp x) (hs : HasDerivAt zp (zpp x) x)
    (ht : HasDerivAt zpp u x) (hn : g x ≠ 0) (hz : zp x ≠ 0)
    (eg : gpp = -P x*gp x-Q*g x)
    (eqn : (fun y => (zpp y+P y*zp y)*g y+2*zp y*gp y) =ᶠ[nhds x] fun _ => 0) :
    u/zp x-(3/2)*(zpp x/zp x)^2=2*Q-P'-P x^2/2 := by
  have hd := ((ht.add (hp.mul hs)).mul hg).add (((hs.const_mul 2)).mul hv)
  have hzero : HasDerivAt (fun y => (zpp y+P y*zp y)*g y+2*zp y*gp y) 0 x :=
    (hasDerivAt_const x (0 : ℝ)).congr_of_eventuallyEq eqn
  have eid := hd.unique hzero
  apply ratio_schwarzian hn hz eqn.self_of_nhds
  rw [eg] at eid
  simp only [Pi.add_apply, Pi.mul_apply] at eid
  linear_combination eid

/-- A curvature measurement at fixed volume calibrates the remaining lapse
when an independent proper-time history is available. -/
theorem acceleration_in_volume (H Hdot a x F' : ℝ)
    (eqn : Hdot=(3/2)*x*F') (a'' : ℝ) (acc : a''=a*(H^2+Hdot)) (ha : a ≠ 0) :
    a''/a=H^2+(3/2)*x*F' := by
  rw [acc,eqn]
  field_simp


def cRefit (n : ℕ) : ℝ := ((n:ℝ)-1)*((n:ℝ)+3)/3
def dRefit (n : ℕ) : ℝ := (n:ℝ)*((n:ℝ)+3)/4

theorem lower_jet_match (n : ℕ) :
    -3*cRefit n+4*dRefit n-((n:ℝ)+3)=0 ∧
    12*cRefit n-12*dRefit n-((n:ℝ)*((n:ℝ)-1)-12)=0 := by
  unfold cRefit dRefit
  constructor <;> ring

theorem refitted_background (C D E : ℝ) (n : ℕ) (x : ℝ) :
    (C-E*cRefit n)*(1-1/x^3)-(D-E*dRefit n)*(x-1/x^3)-E*(x^n-1/x^3)
      -(C*(1-1/x^3)-D*(x-1/x^3)) = -E*kernel n x := by
  unfold cRefit dRefit kernel
  ring

theorem clock_precision_of_known_templates {t₀ t₁ σ : ℝ} (h : 0<σ) :
    3 < (t₁-t₀)/σ ↔ σ < (t₁-t₀)/3 := by
  rw [lt_div_iff₀ h, lt_div_iff₀ (by norm_num : (0:ℝ)<3)]
  constructor <;> intro he <;> linarith

end TensorInverse

#print axioms TensorInverse.gram_area
#print axioms TensorInverse.gain_area
#print axioms TensorInverse.four_screen_ratio
#print axioms TensorInverse.projective_chart
#print axioms TensorInverse.single_screen
#print axioms TensorInverse.quotient_residuals
#print axioms TensorInverse.schwarzian_cleared
#print axioms TensorInverse.ratio_schwarzian
#print axioms TensorInverse.frequency_difference
#print axioms TensorInverse.reconstruct_rate
#print axioms TensorInverse.symmetric_four_point_jet
#print axioms TensorInverse.rescaled_generator
#print axioms TensorInverse.independent_proper_clock
#print axioms TensorInverse.kernel_third_difference
#print axioms TensorInverse.kernel_zero_one
#print axioms TensorInverse.kernel_two_positive
#print axioms TensorInverse.kernel_second_diff_positive
#print axioms TensorInverse.kernel_first_diff_positive
#print axioms TensorInverse.all_stabilizing_kernels_positive
#print axioms TensorInverse.signed_rival_at_two
#print axioms TensorInverse.finite_sum_is_slower

#print axioms TensorInverse.differential_schwarzian
#print axioms TensorInverse.acceleration_in_volume

#print axioms TensorInverse.lower_jet_match
#print axioms TensorInverse.refitted_background
#print axioms TensorInverse.clock_precision_of_known_templates
