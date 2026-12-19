import Mathlib
noncomputable section
namespace ColdClock

theorem velocity_gap (s e t : ℝ) (hs : s ≠ 0) :
    1-(2*s-4*e*t^2)/(2*s)=2*e*t^2/s := by field_simp;ring

theorem lapse_radicand (vmax r n : ℝ) (hn : 1+n ≠ 0) :
    (1+n)^2*(vmax-vmax*(1-r)/(1+n))=vmax*(1+n)*(r+n) := by field_simp;ring

theorem physical_branch (v r n : ℝ) (hv : 0 < v) (hn : 0 < 1+n) :
    0 ≤ v*(1+n)*(r+n) ↔ -r ≤ n := by
  rw [mul_nonneg_iff_of_pos_left (mul_pos hv hn)];constructor <;> intro h <;> linarith

theorem safe_amplitude (n r : ℝ) (h : |n| < r) : -r < n := (abs_lt.mp h).1

theorem singular_jet (v r y dy : ℝ) (hv : 0 < v) (hr : r < 1)
    (root : y^2=0) (jet : 2*y*dy=v*(1-r)) : False := by
  have h : y=0 := (sq_eq_zero_iff.mp root)
  rw [h] at jet
  have p:=mul_pos hv (sub_pos.mpr hr)
  linarith

theorem root_not_differentiable (v r : ℝ) (hv : 0 < v) (hr : r < 1)
    (g : ℝ → ℝ) (eq : ∀ x ∈ Set.Ici (-r), g x*g x=v*(1+x)*(r+x))
    (dg : DifferentiableWithinAt ℝ g (Set.Ici (-r)) (-r)) : False := by
  have z:=eq (-r) (by simp)
  have root : g (-r)=0 := by
    have zz : g (-r)*g (-r)=0 := by rw [z];ring
    exact (mul_self_eq_zero.mp zz)
  let d:=derivWithin g (Set.Ici (-r)) (-r)
  have hx : HasDerivWithinAt (fun x : ℝ => g x*g x) (d*g (-r)+g (-r)*d) (Set.Ici (-r)) (-r) :=
    dg.hasDerivWithinAt.mul dg.hasDerivWithinAt
  have hy : HasDerivAt (fun x : ℝ => v*(1+x)*(r+x)) (v*(r+ -r)+v*(1+ -r)) (-r) := by
    convert ((hasDerivAt_const (-r) v).mul ((hasDerivAt_const (-r) (1:ℝ)).add (hasDerivAt_id (-r)))).mul ((hasDerivAt_const (-r) r).add (hasDerivAt_id (-r))) using 1 <;> (try ext y) <;> simp [id]
  have polynomial : HasDerivWithinAt (fun x : ℝ => g x*g x) (v*(r+ -r)+v*(1+ -r)) (Set.Ici (-r)) (-r) :=
    hy.hasDerivWithinAt.congr eq z
  have vpos:=mul_pos hv (sub_pos.mpr hr)
  have b:= (hx.derivWithin (uniqueDiffWithinAt_Ici (-r))).symm.trans (polynomial.derivWithin (uniqueDiffWithinAt_Ici (-r)))
  rw [root] at b
  nlinarith

theorem adm_cancellation (K B C H F tr : ℝ) (base : K+3*F*B=C) :
    K+(3*H+tr)*B=C+(3*(H-F)+tr)*B := by linear_combination base

theorem lapse_taylor_second (u b2 n : ℝ) :
    (1+n)*(u*n)^2*b2=u^2*b2*n^2+u^2*b2*n^3 := by ring

theorem lapse_jet_identity (v d B2 B3 B4 : ℝ) (h3 : 2*d*B3=3*B2) (h4 : 4*d^2*B4=15*B2) :
    2*d*(-3*v^2*B2-v^3*B3)=-(6*d+3*v)*(v^2*B2) ∧
    4*d^2*(12*v^2*B2+8*v^3*B3+v^4*B4)=(48*d^2+48*d*v+15*v^2)*(v^2*B2) := by
  constructor
  · linear_combination -v^3*h3
  · linear_combination 16*d*v^3*h3+v^4*h4

theorem current_lapse_solution (D L ξ p T K J δ E a : ℝ) (h : D+3*L ≠ 0)
    (constraint : (D+3*L)*(a-ξ*p)=L*(T+K*p)-(E-δ)/J) :
    a=ξ*p+(L*(T+K*p)-(E-δ)/J)/(D+3*L) := by
  have aux : a-ξ*p=(L*(T+K*p)-(E-δ)/J)/(D+3*L) := by
    apply (eq_div_iff h).2
    linear_combination constraint
  linarith

theorem gaussian_scaling (p q L R : ℝ) : (p*L+q*R)^2=p^2*L^2+2*p*q*L*R+q^2*R^2 := by ring

theorem shear_elimination (F V U n : ℝ) (hf : F ≠ 0) (hn : F*n=V*U) :
    F*n^2/2-V*U*n=-(V*U)^2/(2*F) := by field_simp;linear_combination (F*n-V*U)*hn

theorem kinetic_demixing (D K b : ℝ) (h : D=K+3*b^2/2) :
    2*D=2*K+3*b^2 := by linarith

theorem scalar_channel_sum (A B u x : ℝ) :
    4*u^2*(A+B)^2+2*u^2*(x-1)*(-A+B*u*x+B*u-B)^2
      -2*u^2*(x+1)*(A+B*u*x-B*u+B)^2=
      4*B*u^3*(1-x^2)*(2*A+2*B-B*u) := by ring

theorem scalar_clock_vertex (A B u r : ℝ) (r0 : r≠0) (h : 2*r*A=B*(1-3*r)) :
    2*A+2*B-B*u=B*((1-r)/r-u) := by field_simp;linear_combination h

theorem mass_shell_zero (r c : ℝ) (hr : r≠0) (hc : c≠0) :
    (1-r)/r-1/c=0 ↔ c*(1-r)=r := by constructor <;> intro h <;> field_simp at * <;> linarith

theorem forward_and_backward (A x : ℝ) (h : x=1 ∨ x= -1) : A*(1-x^2)=0 := by rcases h with h|h <;> rw [h] <;> ring

theorem angular_mean (x : ℝ) : deriv (fun t : ℝ => t-t^3/3) x=1-x^2 := by
  have h : HasDerivAt (fun t : ℝ => t-t^3/3) (1-x^2) x := by
    convert (hasDerivAt_id x).sub (((hasDerivAt_id x).pow 3).div_const 3) using 1 <;> (try ext y) <;> simp [id]
  exact h.deriv

theorem graviton_helicity (x : ℝ) :
    1+((1+x)/2)^4+((1-x)/2)^4=x^4/8+3*x^2/4+9/8 := by ring

theorem tensor_projection : (1:ℝ)/20+1/2+9/4=14/5 := by norm_num

theorem invisible_quartic (a b c d x : ℝ) :
    (a*x+b*x^2+c*x^3+d*x^4)-(a*x+b*x^2+c*x^3)=d*x^4 := by ring

theorem independent_tensor_amplitudes (p E M : ℝ) (he : E≠0) (hm : M≠0) :
    ∃ w : ℝ, 9*w*E^4/M^4=p := by
  refine ⟨p*M^4/(9*E^4),?_⟩;field_simp

theorem unit_invariant (u Z G : ℝ) (hu : u≠0) (hz : Z≠0) :
    (G/u^3)^2/(Z/u^2)^3=G^2/Z^3 := by field_simp

theorem fixed_vacuum_shift (scale T : ℝ) (h : scale ≠ 0) :
    scale^2*(T/scale^2)=T := by field_simp

theorem changed_tide (H L : ℝ) (hh : 0 < H) (hl : 1 < L) :
    H^2 < (L*H)^2 := by nlinarith [mul_pos (sub_pos.mpr hl) hh,sq_nonneg (L*H-H)]

theorem bare_pressure_extension (u p f : ℝ) :
    (f-1)*u+((f-1)*(p-f*u))=(f-1)*(p+(1-f)*u) := by ring

theorem current_normal (v g k χ θ box dx : ℝ)
    (hbox : box= -χ-v*θ) (hx : dx=v*χ) :
    (k-g*box)*v-g*dx=v*k+v^2*g*θ := by rw [hbox,hx];ring

theorem current_factor (v g k H θ : ℝ) (self : v*k+3*H*(v^2*g)=0) :
    v*k+v^2*g*θ=v^2*g*(θ-3*H) := by linear_combination self

theorem positive_current_expands (J b θ H : ℝ) (hb : 0<b) (hj : 0<J)
    (h : J=b*(θ-3*H)) : 3*H<θ := by
  have p : 0<b*(θ-3*H) := h ▸ hj
  exact sub_pos.mp ((mul_pos_iff_of_pos_left hb).mp p)

theorem turnaround_incompatible (J b θ H : ℝ) (hH : 0<H) (hb : 0<b) (hj : 0<J)
    (h : J=b*(θ-3*H)) (halt : θ=0) : False := by
  have e:=positive_current_expands J b θ H hb hj h
  linarith

theorem nonlinear_clock (r χ : ℝ) (h : 1-r*χ^2≠0) :
    (1-r)/(1-r*χ^2)-1+r=r*χ^2*(1-r)/(1-r*χ^2) := by field_simp;ring

theorem nonlinear_sheet (r χ : ℝ) (hr : 0<r) (h1 : r<1) (h : r*χ^2<1) :
    0≤(1-r)/(1-r*χ^2)-1+r := by
  rw [nonlinear_clock r χ (ne_of_gt (sub_pos.mpr h))]
  exact div_nonneg (mul_nonneg (mul_nonneg hr.le (sq_nonneg χ)) (sub_pos.mpr h1).le) (sub_pos.mpr h).le

theorem sheet_linearization (r x : ℝ) (h1 : 1-r≠0) (h2 : 1-r*(1+x)^2≠0) :
    ((1-r)/(1-r*(1+x)^2)-1)-2*r*x/(1-r)=
      r*x^2*(1+3*r+2*r*x)/((1-r)*(1-r*(1+x)^2)) := by field_simp;ring

theorem threshold_before_turnaround (a m k : ℝ) (ha : 0<a) (hk : 0<k)
    (halt : a^3+m-k*a=0) : m/k<a := by
  apply (div_lt_iff₀ hk).2
  nlinarith [pow_pos ha 3]


open MeasureTheory Filter

theorem closed_region_expands {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (J b θ : X → ℝ) (H : ℝ) (positive : 0 < ∫ x, J x ∂μ)
    (weight : ∀ x, 0 ≤ b x) (sheet : ∀ x, J x=b x*(θ x-3*H)) :
    ∃ x, 3*H < θ x := by
  by_contra! every
  have nonpos : ∫ x, J x ∂μ ≤ 0 := by
    apply integral_nonpos
    intro x
    rw [sheet]
    exact mul_nonpos_of_nonneg_of_nonpos (weight x) (sub_nonpos.mpr (every x))
  linarith

theorem expelled_charge {X : Type*} [MeasurableSpace X] (μ : Measure X)
    (J b θ : X → ℝ) (H initial outward : ℝ)
    (balance : (∫ x, J x ∂μ)=initial-outward) (weight : ∀ x, 0 ≤ b x)
    (sheet : ∀ x, J x=b x*(θ x-3*H)) (slow : ∀ x, θ x≤3*H) :
    initial≤outward := by
  have upper : ∫ x, J x ∂μ ≤ 0 := by
    apply integral_nonpos
    intro x
    rw [sheet]
    exact mul_nonpos_of_nonneg_of_nonpos (weight x) (sub_nonpos.mpr (slow x))
  linarith

end ColdClock

#print axioms ColdClock.velocity_gap
#print axioms ColdClock.lapse_radicand
#print axioms ColdClock.physical_branch
#print axioms ColdClock.safe_amplitude
#print axioms ColdClock.singular_jet
#print axioms ColdClock.root_not_differentiable
#print axioms ColdClock.adm_cancellation
#print axioms ColdClock.lapse_taylor_second
#print axioms ColdClock.lapse_jet_identity
#print axioms ColdClock.current_lapse_solution
#print axioms ColdClock.gaussian_scaling
#print axioms ColdClock.shear_elimination
#print axioms ColdClock.kinetic_demixing
#print axioms ColdClock.scalar_channel_sum
#print axioms ColdClock.scalar_clock_vertex
#print axioms ColdClock.mass_shell_zero
#print axioms ColdClock.forward_and_backward
#print axioms ColdClock.angular_mean
#print axioms ColdClock.graviton_helicity
#print axioms ColdClock.tensor_projection
#print axioms ColdClock.invisible_quartic
#print axioms ColdClock.independent_tensor_amplitudes
#print axioms ColdClock.unit_invariant
#print axioms ColdClock.fixed_vacuum_shift
#print axioms ColdClock.changed_tide
#print axioms ColdClock.bare_pressure_extension
#print axioms ColdClock.current_normal
#print axioms ColdClock.current_factor
#print axioms ColdClock.positive_current_expands
#print axioms ColdClock.turnaround_incompatible
#print axioms ColdClock.nonlinear_clock
#print axioms ColdClock.nonlinear_sheet
#print axioms ColdClock.sheet_linearization
#print axioms ColdClock.threshold_before_turnaround
#print axioms ColdClock.closed_region_expands
#print axioms ColdClock.expelled_charge
