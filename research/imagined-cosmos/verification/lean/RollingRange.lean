import Mathlib

noncomputable section
open Set Filter Real
open scoped Topology
namespace RollingRange

theorem zero_current_relation (v k gx H : ℝ) (hv : v≠0)
    (current : v*k+3*H*v^2*gx=0) : k = -3*H*v*gx := by
  apply (mul_left_cancel₀ hv)
  nlinarith only [current]

theorem kinetic_gradient (z : ℝ) (hz : z≠1) (hn : z≠0) :
    (z/(1-z))/(3*z^2/(1-z)^2)=(1-z)/(3*z) := by
  have h : 1-z≠0 := sub_ne_zero.mpr hz.symm
  field_simp

theorem positive_window (z : ℝ) (g : 0<z/(1-z)) : 0<z ∧ z<1 := by
  rcases (div_pos_iff.mp g) with q|q
  · exact ⟨q.1,by linarith [q.2]⟩
  · linarith [q.1,q.2]

theorem subluminal_floor (z : ℝ) (hz : 0<z) (hs : (1-z)/(3*z)≤1) : 1/4≤z := by
  have p:=(div_le_iff₀ (by positivity : 0<3*z)).1 hs
  linarith

theorem capacity (K z : ℝ → ℝ) (a b ρ : ℝ) (hab : a<b) (hp : 0<ρ)
    (cont : ContinuousOn K (Icc a b))
    (rate : ∀ x ∈ Ioo a b, HasDerivAt K (-ρ*z x) x)
    (window : ∀ x ∈ Ioo a b, 0<z x ∧ z x<1) :
    0<K a-K b ∧ K a-K b<ρ*(b-a) := by
  obtain ⟨x,hx,h⟩:=exists_hasDerivAt_eq_slope K (fun y => -ρ*z y) hab cont rate
  have q:=(eq_div_iff (sub_ne_zero.mpr hab.ne')).1 h
  have u : 0<ρ*(b-a) := by positivity
  have w:=window x hx
  constructor <;> nlinarith [mul_pos w.1 u,mul_pos (sub_pos.mpr w.2) u]

theorem analytic_regular_origin (P Q : ℝ → ℝ) (R c t : ℝ) (hc : c≠0)
    (analyticK : AnalyticOnNhd ℝ (fun u : ℝ => P (u^2)) (Ioo (-R) R))
    (analyticG : AnalyticOnNhd ℝ (fun u : ℝ => c*u*Q (u^2)) (Ioo (-R) R))
    (ht : t∈Ioo (-R) R) (identity : (fun u : ℝ => P (u^2)) =ᶠ[𝓝 t] (fun u => c*u*Q (u^2)))
    (x : ℝ) (hx : 0<x) (hr : x<R) : P (x^2)=0 ∧ Q (x^2)=0 := by
  have h:=analyticK.eqOn_of_preconnected_of_eventuallyEq analyticG isPreconnected_Ioo ht identity
  have u:=h (show x∈Ioo (-R) R from ⟨by linarith,hr⟩)
  have v:=h (show -x∈Ioo (-R) R from ⟨by linarith,by linarith⟩)
  dsimp at u v
  rw [neg_sq] at v
  have y : c*x*Q (x^2)=0 := by nlinarith only [u,v]
  have q := (mul_eq_zero.mp y).resolve_left (mul_ne_zero hc hx.ne')
  exact ⟨by rw [u,q,mul_zero],q⟩

theorem fluid_equation (z zp W b : ℝ) (eqn : b=z*(1-z)+zp-W/2) (grad : 0<b) :
    W<1/2+2*zp := by nlinarith [sq_nonneg (z-1/2)]

theorem integrated_release (z S : ℝ → ℝ) (a b : ℝ) (hab : a<b)
    (cont : ContinuousOn (fun t => S t+2*z t+t/2) (Icc a b))
    (rate : ∀ t ∈ Ioo a b, 0<deriv (fun u => S u+2*z u+u/2) t)
    (diff : ∀ t ∈ Ioo a b, DifferentiableAt ℝ (fun u => S u+2*z u+u/2) t)
    (za : 0<z a) (zb : z b<1) : S a-S b<(b-a)/2+2 := by
  obtain ⟨t,ht,eqn⟩:=exists_deriv_eq_slope (fun u => S u+2*z u+u/2) hab cont (fun x hx => (diff x hx).differentiableWithinAt)
  have h:=rate t ht
  rw [eqn] at h
  have q:=(div_pos_iff_of_pos_right (sub_pos.mpr hab)).1 h
  linarith

theorem riccati_from_linear (u up upp z zp R : ℝ) (hu : u≠0)
    (eq : upp+up+R*u=0) (w : z= -up/u)
    (dw : zp= -(upp*u-up^2)/u^2) : zp+z*(1-z)=R := by
  rw [w,dw]
  field_simp
  nlinarith [congrArg (fun k : ℝ => k*u) eq]

theorem positive_test_derivative (z c zp cp m mp r : ℝ) (hm : 0 < m)
    (adjoint : mp=m*(1-2*c)) (critical : cp+c*(1-c)=r)
    (strict : r<zp+z*(1-z)) : 0 < mp*(z-c)+m*(zp-cp) := by
  have q : 0<zp-cp+(1-2*c)*(z-c) := by nlinarith [sq_nonneg (z-c)]
  rw [adjoint]
  nlinarith only [mul_pos hm q]

theorem sharp_exclusion (m z c : ℝ → ℝ)
    (small : ∀ e>0, ∃ t>0, m t<e)
    (mpos : ∀ t≥0, 0 < m t) (lim : ∀ t≥0, z t-c t≤1)
    (start : 0<z 0-c 0)
    (cont : ∀ t>0, ContinuousOn (fun x => m x*(z x-c x)) (Icc 0 t))
    (growth : ∀ x>0, ∃ v>0, HasDerivAt (fun y => m y*(z y-c y)) v x) : False := by
  have pos:=mul_pos (mpos 0 (by norm_num)) start
  obtain ⟨t,ht,hsmall⟩:=small _ pos
  let f:=fun x => m x*(z x-c x)
  have diff : ∀ x ∈ Ioo 0 t, DifferentiableAt ℝ f x := by
    intro x hx
    obtain ⟨v,_,h⟩:=growth x hx.1
    exact h.differentiableAt
  obtain ⟨x,hx,eqn⟩:=exists_deriv_eq_slope f ht (cont t ht) (fun x hx => (diff x hx).differentiableWithinAt)
  obtain ⟨v,hv,dx⟩:=growth x hx.1
  have positive : 0<(f t-f 0)/(t-0) := by rw [← eqn];exact dx.deriv.symm ▸ hv
  have increasing:=(div_pos_iff_of_pos_right (by linarith : 0<t-0)).1 positive
  dsimp [f] at increasing
  have bound:=mul_le_mul_of_nonneg_left (lim t ht.le) (mpos t ht.le).le
  linarith

theorem strict_profile (a d c cp r : ℝ) (ha : 0<a) (hu : a<1) (hd : 0<d) (he : d<1)
    (eqn : cp+c*(1-c)=r) :
    0< a*cp + ((1-a)*d+a*c)*(1-((1-a)*d+a*c))-a*r := by
  have p := mul_pos (sub_pos.mpr hu) (mul_pos hd (sub_pos.mpr he))
  have sq := mul_nonneg (mul_nonneg ha.le (sub_pos.mpr hu).le) (sq_nonneg (c-d))
  nlinarith [congrArg (fun k : ℝ => a*k) eqn]

theorem unchanged_rate_material (j H X k : ℝ) (hX : X≠0)
    (charge : j=(H-k)/X) (zero : j=0) : H=k := by
  rw [zero] at charge
  exact sub_eq_zero.mp ((div_eq_zero_iff.mp charge.symm).resolve_right hX)

end RollingRange

#print axioms RollingRange.zero_current_relation
#print axioms RollingRange.kinetic_gradient
#print axioms RollingRange.positive_window
#print axioms RollingRange.subluminal_floor
#print axioms RollingRange.capacity
#print axioms RollingRange.analytic_regular_origin
#print axioms RollingRange.fluid_equation
#print axioms RollingRange.integrated_release
#print axioms RollingRange.riccati_from_linear
#print axioms RollingRange.positive_test_derivative
#print axioms RollingRange.sharp_exclusion
#print axioms RollingRange.strict_profile
#print axioms RollingRange.unchanged_rate_material
