import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic

/-! Dimensionless radius, velocity, dust density and proper-time observables of the
negative-vacuum FLRW fixed point. Time s obeys dt = R ds. -/
namespace ScreenedRinging
noncomputable section
def force (A r v m : ℝ) := -3*v - A*r*(r^2-1) + m*r^3/2
def energy (A r v : ℝ) := v^2/2 + A*(r^2-1)^2/4
def barrier (A M r v : ℝ) := energy A r v - 3*r^2/2 - M*r^4/8
def loss (r v m : ℝ) := -3*v^2 + m*r^3*v/2
def drift (M r v m : ℝ) := -3*v*(v+r) + (m-M)*r^3*v/2

theorem proper_restoring_scale (c b K : ℝ) (h : (1-c/6)*K=b) :
    2*(c/3-2)*K = -4*b := by rw [←h];ring

theorem linear_dust_solution (A d : ℝ) (h : A ≠ 0) :
    9*(d/(4*A)) + 3*(-3*(d/(4*A))) + 2*A*(d/(4*A)) = d/2 := by
  field_simp;ring

theorem proper_frequency (b K : ℝ) :
    (-4*b - 9*K/4) + 9*K/4 = -4*b := by ring

theorem energy_deriv {r v : ℝ → ℝ} {A m s : ℝ}
    (hr : HasDerivAt r (v s) s) (hv : HasDerivAt v (force A (r s) (v s) m) s) :
    HasDerivAt (fun x => energy A (r x) (v x)) (loss (r s) (v s) m) s := by
  unfold energy loss
  convert ((hv.pow 2).div_const 2).add
    (((((hr.pow 2).sub_const 1).pow 2).const_mul A).div_const 4) using 1;
    simp [force]; ring

theorem barrier_deriv {r v : ℝ → ℝ} {A M m s : ℝ}
    (hr : HasDerivAt r (v s) s) (hv : HasDerivAt v (force A (r s) (v s) m) s) :
    HasDerivAt (fun x => barrier A M (r x) (v x)) (drift M (r s) (v s) m) s := by
  unfold barrier drift
  convert (((energy_deriv hr hv).sub (((hr.pow 2).const_mul 3).div_const 2)).sub
    (((hr.pow 4).const_mul M).div_const 8)) using 1; simp [loss]; ring

theorem barrier_increases (M r v m : ℝ) (hr : 0 ≤ r) (hv : v ≤ 0) (he : 0 ≤ v+r)
    (hm : m ≤ M) : 0 ≤ drift M r v m := by
  have h₁ := mul_nonneg (by linarith : 0 ≤ -3*v) he
  have h₂ := mul_nonneg_of_nonpos_of_nonpos
    (mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr hm) (pow_nonneg hr 3)) hv
  unfold drift
  linarith

theorem energy_decreases (r v m : ℝ) (hr : 0 ≤ r) (hv : v ≤ 0) (hm : 0 ≤ m) :
    loss r v m ≤ 0 := by
  have hh := mul_nonpos_of_nonneg_of_nonpos (mul_nonneg hm (pow_nonneg hr 3)) hv
  unfold loss
  nlinarith only [hh, sq_nonneg v]

theorem descent_endpoints (A M start stop : ℝ) (hs : start ≤ stop) (r v m : ℝ → ℝ)
    (ode₁ : ∀ t ∈ Set.Icc start stop, HasDerivAt r (v t) t)
    (ode₂ : ∀ t ∈ Set.Icc start stop, HasDerivAt v (force A (r t) (v t) (m t)) t)
    (region : ∀ t ∈ Set.Icc start stop, 0 ≤ r t ∧ v t ≤ 0 ∧ 0 ≤ v t + r t ∧
       0 ≤ m t ∧ m t ≤ M) :
    barrier A M (r start) (v start) ≤ barrier A M (r stop) (v stop) ∧
    energy A (r stop) (v stop) ≤ energy A (r start) (v start) := by
  have b t ht := @barrier_deriv r v A M (m t) t (ode₁ t ht) (ode₂ t ht)
  have e t ht := energy_deriv (ode₁ t ht) (ode₂ t ht)
  have bs := monotoneOn_of_deriv_nonneg (convex_Icc start stop)
    (fun t ht => (b t ht).continuousAt.continuousWithinAt)
    (fun t ht => (b t (interior_subset ht)).differentiableAt.differentiableWithinAt) (by
      intro t ht
      have hi := interior_subset ht
      rw [(b t hi).deriv]
      obtain ⟨h₁,h₂,h₃,_,h₅⟩ := region t hi
      exact barrier_increases M _ _ _ h₁ h₂ h₃ h₅)
  have es := antitoneOn_of_deriv_nonpos (convex_Icc start stop)
    (fun t ht => (e t ht).continuousAt.continuousWithinAt)
    (fun t ht => (e t (interior_subset ht)).differentiableAt.differentiableWithinAt) (by
      intro t ht
      have hi := interior_subset ht
      rw [(e t hi).deriv]
      obtain ⟨h₁,h₂,_,h₄,_⟩ := region t hi
      exact energy_decreases _ _ _ h₁ h₂ h₄)
  exact ⟨bs ⟨le_rfl,hs⟩ ⟨hs,le_rfl⟩ hs, es ⟨le_rfl,hs⟩ ⟨hs,le_rfl⟩ hs⟩

theorem crossing_speed (v : ℝ) (h : -1 ≤ v) (hd : v ≤ 0) : v^2 ≤ 1 := by
  nlinarith only [mul_nonneg (show 0 ≤ 1+v by linarith) (show 0 ≤ 1-v by linarith)]

theorem upper_amplitude (A M rp vc : ℝ) (hv : vc^2 ≤ 1)
    (h : barrier A M rp 0 ≤ barrier A M 1 vc) :
    A*(rp^2-1)^2/4 ≤ 1/2+3*(rp^2-1)/2+M*(2*(rp^2-1)+(rp^2-1)^2)/8 := by
  unfold barrier energy at h
  nlinarith only [h,hv]

theorem lower_amplitude (A rn vc : ℝ) (hv : vc^2 ≤ 1)
    (h : energy A rn 0 ≤ energy A 1 vc) : A*(1-rn^2)^2/4 ≤ 1/2 := by
  unfold energy at h
  nlinarith only [h,hv]

theorem upper_coupling (A M w : ℝ) (hw : 0 < w)
    (h : A*w^2/4 ≤ 1/2 + 3*w/2 + M*(2*w+w^2)/8) :
    A ≤ 2/w^2 + (6+M)/w + M/2 := by
  rw [show 2/w^2 + (6+M)/w + M/2 = (2+(6+M)*w+M*w^2/2)/w^2 by
    field_simp [hw.ne']]
  apply (le_div_iff₀ (sq_pos_of_pos hw)).2
  nlinarith only [h]

theorem lower_coupling (A h : ℝ) (hp : 0 < h) (hh : A*h^2/4 ≤ 1/2) :
    A ≤ 2/h^2 := by
  apply (le_div_iff₀ (sq_pos_of_pos hp)).2
  linarith

theorem light_distance (a R R0 : ℝ) (ha : a ≠ 0) (phi phi0 : ℝ)
    (he : R=a*phi) (ho : R0=phi0) : phi-phi0 = (1/a)*R-R0 := by
  rw [he,ho];field_simp

/-- The peak, crossing and trough inequalities follow from the same solution
of the radial equation on the combined interval, with a shared crossing. -/
theorem expanding_complete_stroke (A M t0 t1 t2 : ℝ) (h01 : t0 ≤ t1) (h12 : t1 ≤ t2)
    (r v m : ℝ → ℝ)
    (ode₁ : ∀ t ∈ Set.Icc t0 t2, HasDerivAt r (v t) t)
    (ode₂ : ∀ t ∈ Set.Icc t0 t2, HasDerivAt v (force A (r t) (v t) (m t)) t)
    (region : ∀ t ∈ Set.Icc t0 t2, 0 ≤ r t ∧ v t ≤ 0 ∧ 0 ≤ v t + r t ∧ 0 ≤ m t ∧ m t ≤ M)
    (vp : v t0 = 0) (vn : v t2 = 0) (rc : r t1 = 1) :
    A*(r t0^2-1)^2/4 ≤ 1/2+3*(r t0^2-1)/2+M*(2*(r t0^2-1)+(r t0^2-1)^2)/8 ∧
    A*(1-r t2^2)^2/4 ≤ 1/2 := by
  have up {t : ℝ} (ht : t ∈ Set.Icc t0 t1) : t ∈ Set.Icc t0 t2 := ⟨ht.1,ht.2.trans h12⟩
  have lo {t : ℝ} (ht : t ∈ Set.Icc t1 t2) : t ∈ Set.Icc t0 t2 := ⟨h01.trans ht.1,ht.2⟩
  have hupper := (descent_endpoints A M t0 t1 h01 r v m
    (fun t ht => ode₁ t (up ht)) (fun t ht => ode₂ t (up ht)) (fun t ht => region t (up ht))).1
  have hlower := (descent_endpoints A M t1 t2 h12 r v m
    (fun t ht => ode₁ t (lo ht)) (fun t ht => ode₂ t (lo ht)) (fun t ht => region t (lo ht))).2
  obtain ⟨_,hdown,hexpand,_,_⟩ := region t1 ⟨h01,h12⟩
  rw [rc] at hexpand hupper hlower
  rw [vp] at hupper
  rw [vn] at hlower
  have speed := crossing_speed (v t1) (by linarith) hdown
  exact ⟨upper_amplitude A M (r t0) (v t1) speed hupper,
         lower_amplitude A (r t2) (v t1) speed hlower⟩

/-- For each low/high source pair, decreasing the common observer radius maximizes
the ratio whenever the upper low source still lies below the lower high source. -/
theorem shared_observer_extremum (a b x l : ℝ) (hab : a ≤ b) (hl : l ≤ x) (hb : x < b) :
    (a-x)/(b-x) ≤ (a-l)/(b-l) := by
  apply (div_le_div_iff₀ (by linarith) (by linarith)).2
  nlinarith only [mul_nonneg (sub_nonneg.mpr hab) (sub_nonneg.mpr hl)]

theorem extremal_distance_shape (z e : ℝ) (hz : z ≠ 0) :
    ((1+z)*(1+e)-(1-e))/z = 1+e*(1+2/z) ∧ ((1+z)*(1-e)-(1-e))/z = 1-e := by
  constructor <;> field_simp <;> ring

end
end ScreenedRinging
#print axioms ScreenedRinging.proper_restoring_scale
#print axioms ScreenedRinging.linear_dust_solution
#print axioms ScreenedRinging.proper_frequency
#print axioms ScreenedRinging.energy_deriv
#print axioms ScreenedRinging.barrier_deriv
#print axioms ScreenedRinging.barrier_increases
#print axioms ScreenedRinging.energy_decreases
#print axioms ScreenedRinging.descent_endpoints
#print axioms ScreenedRinging.crossing_speed
#print axioms ScreenedRinging.upper_amplitude
#print axioms ScreenedRinging.lower_amplitude
#print axioms ScreenedRinging.upper_coupling
#print axioms ScreenedRinging.lower_coupling
#print axioms ScreenedRinging.light_distance
#print axioms ScreenedRinging.expanding_complete_stroke
#print axioms ScreenedRinging.shared_observer_extremum
#print axioms ScreenedRinging.extremal_distance_shape
