import Mathlib

open Set MeasureTheory
open scoped Real

namespace HorizonInventory
noncomputable section

def coefficient : ℝ := Real.sqrt (8 * Real.pi / 3)

theorem coefficient_squared : coefficient ^ 2 = 8 * Real.pi / 3 := by
  exact Real.sq_sqrt (by positivity)

theorem coefficient_bounds : 2.89 < coefficient ∧ coefficient < 2.90 := by
  have lo := Real.pi_gt_d4
  have hi := Real.pi_lt_d4
  have pos : 0 ≤ coefficient := Real.sqrt_nonneg _
  constructor <;> nlinarith [coefficient_squared]

/-- Flat baryon inventory, with h=H0/(100 km/s/Mpc). -/
theorem baryon_floor {b h m : ℝ} (hh : 0 < h) :
    b/h^2 ≤ m ↔ b ≤ m*h^2 := div_le_iff₀ (sq_pos_of_pos hh)

theorem matter_from_cluster {b h m Q : ℝ} (hh : 0 < h) (hm : m ≠ 0) (hQ : Q ≠ 0)
    (hb : Q=b/(Real.sqrt h*m)) : m=b/(Q*Real.sqrt h) := by
  have hs := (Real.sqrt_pos.2 hh).ne'
  field_simp [hs,hm] at hb
  field_simp [hs,hQ]
  linear_combination hb

theorem ratio_requires_excess_baryons {b h m : ℝ} (hh : 0 < h) (hm : 0 < m)
    (hb : m*h^2 < b) : 1 < b/(m*h^2) := by
  rw [lt_div_iff₀ (mul_pos hm (sq_pos_of_pos hh))]
  simpa

def futureRadius (a : ℝ → ℝ) (t : ℝ) : ℝ :=
  ∫ s in Ioi (0:ℝ), a t / a (t+s)

theorem growth_from_expansion {a H : ℝ → ℝ} {b : ℝ}
    (ha : ∀ t ≥ 0, 0 < a t) (hder : ∀ t ≥ 0, HasDerivAt a (H t*a t) t)
    (hH : ∀ t ≥ 0, b ≤ H t) {t s : ℝ} (ht : 0 ≤ t) (hs : 0 ≤ s) :
    a t * Real.exp (b*s) ≤ a (t+s) := by
  let f := fun x : ℝ => Real.log (a x) - b*x
  have df : ∀ x ≥ 0, HasDerivAt f (H x-b) x := by
    intro x hx
    have d := ((hder x hx).log (ha x hx).ne').sub ((hasDerivAt_id x).const_mul b)
    convert d using 1 <;> simp [f,Pi.sub_def,div_eq_mul_inv,(ha x hx).ne',id_eq]
  have mono : MonotoneOn f (Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0)
    · exact fun x hx => (df x hx).continuousAt.continuousWithinAt
    · exact fun x hx => (df x (interior_subset hx)).differentiableAt.differentiableWithinAt
    · intro x hx
      rw [(df x (interior_subset hx)).deriv]
      exact sub_nonneg.mpr (hH x (interior_subset hx))
  have m := mono ht (show 0 ≤ t+s by linarith) (show t ≤ t+s by linarith)
  dsimp [f] at m
  have l : Real.log (a t)+b*s ≤ Real.log (a (t+s)) := by linarith
  simpa [Real.exp_add, Real.exp_log (ha t ht), Real.exp_log (ha (t+s) (by linarith))] using Real.exp_le_exp.mpr l

theorem horizon_upper {a H : ℝ → ℝ} {b t : ℝ} (hb : 0 < b) (ht : 0 ≤ t)
    (ha : ∀ x ≥ 0, 0 < a x) (hd : ∀ x ≥ 0, HasDerivAt a (H x*a x) x)
    (h : ∀ x ≥ 0, b ≤ H x)
    (hi : IntegrableOn (fun s : ℝ => a t/a (t+s)) (Ioi 0)) :
    futureRadius a t ≤ 1/b := by
  have bound : ∀ s ∈ Ioi (0:ℝ), a t/a (t+s) ≤ Real.exp (-b*s) := by
    intro s hs
    have g := growth_from_expansion ha hd h ht (le_of_lt hs)
    rw [neg_mul,Real.exp_neg,div_le_iff₀ (ha _ (by have : 0 < s := hs; linarith))]
    calc
      a t = (Real.exp (b*s))⁻¹ * (a t*Real.exp (b*s)) := by field_simp
      _ ≤ _ := mul_le_mul_of_nonneg_left g (by positivity)
  have est := setIntegral_mono_on hi (integrableOn_exp_mul_Ioi (neg_lt_zero.mpr hb) 0) measurableSet_Ioi bound
  rw [integral_exp_mul_Ioi (a := -b) (neg_lt_zero.mpr hb)] at est
  simpa [futureRadius] using est

/-- A lower bound on every future expansion rate constrains the actual future null integral. -/
theorem inverse_radius_bound {d b : ℝ} (hd : 0 < d) (hb : 0 < b) (h : d ≤ 1/b) :
    b^2 ≤ 1/d^2 := by
  have first : b ≤ 1/d := by
    apply (le_div_iff₀ hd).2
    simpa [mul_comm] using (le_div_iff₀ hb).1 h
  calc b^2 ≤ (1/d)^2 := by exact pow_le_pow_left₀ hb.le first 2
       _ = _ := by ring

/-- Finite expansion and a positive vacuum floor require a gap in any increasing horizon law. -/
theorem nonlinear_vacuum_gap {a H F : ℝ → ℝ} {v : ℝ}
    (hF : Monotone F) (hF0 : ∀ x ≥ 0, 0 ≤ F x)
    (hv : 0 < v) (ha : ∀ t ≥ 0, 0 < a t) (he : ∀ t ≥ 0, 0 ≤ H t)
    (hd : ∀ t ≥ 0, HasDerivAt a (H t*a t) t)
    (hi : ∀ t ≥ 0, IntegrableOn (fun s : ℝ => a t/a (t+s)) (Ioi 0))
    (hr : ∀ t ≥ 0, 0 < futureRadius a t)
    (hf : ∀ t ≥ 0, v+F (1/(futureRadius a t)^2) ≤ (H t)^2) :
    ∃ b : ℝ, 0 < b ∧ (∀ t ≥ 0, b ≤ H t) ∧ v ≤ b^2-F (b^2) := by
  let S := H '' Ici (0:ℝ)
  have nonempty : S.Nonempty := ⟨H 0,0,show (0:ℝ) ≤ 0 by norm_num,rfl⟩
  have low : BddBelow S := ⟨0,by rintro _ ⟨x,hx,rfl⟩;exact he x hx⟩
  let b := sInf S
  have allb : ∀ t ≥ 0, b ≤ H t := fun t ht => csInf_le low ⟨t,ht,rfl⟩
  have bpos : 0 < b := by
    have f : Real.sqrt v ≤ b := by
      apply le_csInf nonempty
      rintro _ ⟨x,hx,rfl⟩
      exact Real.sqrt_le_iff.mpr ⟨he x hx,le_trans (le_add_of_nonneg_right (hF0 _ (by positivity))) (hf x hx)⟩
    exact lt_of_lt_of_le (Real.sqrt_pos.2 hv) f
  have R : Real.sqrt (v+F (b^2)) ≤ b := by
    apply le_csInf nonempty
    rintro _ ⟨x,hx,rfl⟩
    have D := inverse_radius_bound (hr x hx) bpos (horizon_upper bpos hx ha hd allb (hi x hx))
    exact Real.sqrt_le_iff.mpr ⟨he x hx,le_trans (add_le_add_right (hF D) v) (hf x hx)⟩
  exact ⟨b,bpos,allb,by linarith [(Real.sqrt_le_iff.mp R).2]⟩

/-- Differentiation of the de Sitter fixed point with respect to an independent vacuum. -/
theorem fixed_point_response {x F : ℝ → ℝ} {v slope response : ℝ}
    (dx : HasDerivAt x response v) (dF : HasDerivAt F slope (x v))
    (balance : ∀ z, x z=z+F (x z)) : (1-slope)*response=1 := by
  have d := (hasDerivAt_id v).add (dF.comp v dx)
  have eqf : (fun z : ℝ => z+F (x z))=x := funext fun z => (balance z).symm
  have d' : HasDerivAt x (1+slope*response) v := by
    rw [← eqf]; exact d
  linarith [dx.unique d']

theorem fixed_acceleration_fixes_vacuum (F : ℝ → ℝ) {x v₁ v₂ : ℝ}
    (h₁ : x=v₁+F x) (h₂ : x=v₂+F x) : v₁=v₂ := by linarith

theorem null_tail_vanishes (f : ℝ → ℝ) :
    Filter.Tendsto (fun t : ℝ => ∫ x in Ioi t, f x) Filter.atTop (nhds 0) :=
  tendsto_integral_Ioi_zero Filter.tendsto_id

theorem null_boundary_fixes_constant (f : ℝ → ℝ) {B : ℝ}
    (h : Filter.Tendsto (fun t : ℝ => (∫ x in Ioi t, f x)+B) Filter.atTop (nhds 0)) :
    B=0 := by
  have other := (null_tail_vanishes f).add_const B
  simpa using tendsto_nhds_unique other h

theorem power_law_null_integral {p t : ℝ} (hp : 1<p) (ht : 0<t) :
    (∫ x in Ioi t, x ^ (-p)) = t^(1-p)/(p-1) := by
  rw [integral_Ioi_rpow_of_lt (by linarith : -p < -1) ht]
  rw [show -p+1=1-p by ring,show p-1= -(1-p) by ring,div_neg,neg_div]

theorem vacuum_free_family {C : ℝ} (hC : 1<C) :
    (C/(C-1))/(C/(C-1)-1)=C := by
  field_simp [ne_of_gt (sub_pos.mpr hC)]
  ring

/-- The expansion infimum is enough. No limit, equation of state or monotonicity of H is assumed. -/
theorem vacuum_floor_bound {a H : ℝ → ℝ} {v C : ℝ}
    (hv : 0 < v) (ha : ∀ t ≥ 0, 0 < a t) (he : ∀ t ≥ 0, 0 ≤ H t)
    (hd : ∀ t ≥ 0, HasDerivAt a (H t*a t) t)
    (hi : ∀ t ≥ 0, IntegrableOn (fun s : ℝ => a t/a (t+s)) (Ioi 0))
    (hr : ∀ t ≥ 0, 0 < futureRadius a t)
    (hf : ∀ t ≥ 0, v+C^2/(futureRadius a t)^2 ≤ (H t)^2) :
    ∃ b : ℝ, 0 < b ∧ (∀ t ≥ 0, b ≤ H t) ∧ v ≤ (1-C^2)*b^2 := by
  let F := fun x : ℝ => C^2*x
  have mono : Monotone F := fun _ _ h => mul_le_mul_of_nonneg_left h (sq_nonneg C)
  obtain ⟨b,bp,hm,h⟩ := nonlinear_vacuum_gap mono (fun x hx => mul_nonneg (sq_nonneg C) hx)
      hv ha he hd hi hr (fun t ht => by simpa [F,div_eq_mul_inv] using hf t ht)
  exact ⟨b,bp,hm,by dsimp [F] at h;linarith⟩

theorem residual_vacuum_obstruction {v C b : ℝ} (hv : 0 < v) (hc : 1 ≤ C^2)
    (h : v ≤ (1-C^2)*b^2) : False := by
  linarith [mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr hc) (sq_nonneg b)]

theorem exact_future_horizon_cannot_absorb_positive_vacuum {a H : ℝ → ℝ} {v : ℝ}
    (hv : 0 < v) (ha : ∀ t ≥ 0, 0 < a t) (he : ∀ t ≥ 0, 0 ≤ H t)
    (hd : ∀ t ≥ 0, HasDerivAt a (H t*a t) t)
    (hi : ∀ t ≥ 0, IntegrableOn (fun s : ℝ => a t/a (t+s)) (Ioi 0))
    (hr : ∀ t ≥ 0, 0 < futureRadius a t)
    (hf : ∀ t ≥ 0, v+coefficient^2/(futureRadius a t)^2 ≤ (H t)^2) : False := by
  obtain ⟨b,_,_,h⟩ := vacuum_floor_bound hv ha he hd hi hr hf
  apply residual_vacuum_obstruction hv _ h
  nlinarith [coefficient_bounds.1]

theorem deSitter_future_radius {h : ℝ} (hh : 0 < h) (t : ℝ) :
    futureRadius (fun x => Real.exp (h*x)) t = 1/h := by
  unfold futureRadius
  have r (s : ℝ) : Real.exp (h*t)/Real.exp (h*(t+s))=Real.exp (-h*s) := by
    rw [← Real.exp_sub]; congr 1;ring
  simp_rw [r]
  rw [integral_exp_mul_Ioi (a := -h) (neg_lt_zero.mpr hh)]
  simp

theorem deSitter_balance {b v C : ℝ} (he : b=v+C^2*b) :
    v=(1-C^2)*b := by linarith

theorem subcritical_sharp {C v : ℝ} (hc : C^2<1) :
    v/(1-C^2)=v+C^2*(v/(1-C^2)) := by field_simp [ne_of_gt (sub_pos.mpr hc)];ring

theorem vacuum_shift_response (v₁ v₂ C : ℝ) :
    v₂/(1-C^2)-v₁/(1-C^2)=(v₂-v₁)/(1-C^2) := by ring

theorem shift_is_amplified {d C : ℝ} (hd : 0<d) (hc : 0<C^2) (hu : C^2<1) :
    d<d/(1-C^2) := by
  rw [lt_div_iff₀ (sub_pos.mpr hu)]
  nlinarith [mul_pos hd hc]

theorem local_horizon_ode_family {H : ℝ} (hH : H ≠ 0) (A t : ℝ) :
    HasDerivAt (fun x => 1/H+A*Real.exp (H*x))
     (H*(1/H+A*Real.exp (H*t))-1) t := by
  have d := (((hasDerivAt_id t).const_mul H).exp.const_mul A).const_add (1/H)
  simp only [id_eq,mul_one] at d
  convert d using 1
  field_simp
  ring

theorem two_null_primitives {d a B : ℝ} (ha : a ≠ 0) :
    (d+B*a)/a-d/a=B := by field_simp;ring

def epsFloor (x C : ℝ) := x^2*(1-x/C)

theorem horizon_epsilon_floor {e eOther x C : ℝ} (hp : 0 ≤ eOther)
    (h : e = eOther+epsFloor x C) : epsFloor x C ≤ e := by linarith

theorem epsilon_floor_monotone {x y C : ℝ} (hc : 3/2 < C)
    (hx : 0 ≤ x) (hxy : x < y) (hy : y ≤ 1) :
    epsFloor x C < epsFloor y C := by
  have hC : 0<C := by linarith
  have hxx : x^2 ≤ x := by nlinarith [mul_nonneg hx (show 0 ≤ 1-x by linarith)]
  have hyy : y^2 ≤ y := by nlinarith [mul_nonneg (show 0 ≤ y by linarith) (sub_nonneg.mpr hy)]
  have hxy1 : x*y ≤ x := by nlinarith [mul_nonneg hx (sub_nonneg.mpr hy)]
  have hxy2 : x*y ≤ y := by nlinarith [mul_nonneg (show 0 ≤ y by linarith) (show 0 ≤ 1-x by linarith)]
  have hstrict : 0 < (C-3/2)*(x+y) := mul_pos (by linarith) (by linarith)
  have f : 0<C*(x+y)-(x^2+x*y+y^2) := by nlinarith
  unfold epsFloor
  field_simp [hC.ne']
  nlinarith [mul_pos (sub_pos.mpr hxy) f]

theorem inflationary_length_bound {K cap C x : ℝ}
    (h : C/x ≤ 1/(1-cap)+K) : C/x-1/(1-cap) ≤ K := by linarith

theorem early_tensor_tilt {C : ℝ} (hc : 0<C) :
    -2*(1-1/C)/(1-(1-1/C)) = -2*(C-1) := by field_simp [hc.ne'];ring

theorem angular_power (C : ℝ) : -2*(C-1)+2*2 = 6-2*C := by ring

/-- The logarithmic integration measure changes the power by minus one. -/
theorem infrared_integrable_iff {C K : ℝ} (hK : 0 < K) :
    IntegrableOn (fun k : ℝ => k ^ (5-2*C)) (Ioo 0 K) ↔ C < 3 := by
  rw [intervalIntegral.integrableOn_Ioo_rpow_iff hK]
  constructor <;> intro h <;> linarith

theorem exact_coefficient_ir_finite {K : ℝ} (hK : 0<K) :
    IntegrableOn (fun k : ℝ => k ^ (5-2*coefficient)) (Ioo 0 K) := by
  exact (infrared_integrable_iff hK).2 (by linarith [coefficient_bounds.2])

theorem critical_ir_diverges {K : ℝ} (hK : 0<K) :
    ¬IntegrableOn (fun k : ℝ => k ^ (5-2*(3:ℝ))) (Ioo 0 K) := by
  rw [infrared_integrable_iff hK];norm_num

theorem absolute_scale_from_turnover {K k d chi : ℝ} (hk : k ≠ 0)
    (he : k*(d+chi)=K) : d=K/k-chi := by field_simp;linear_combination he

theorem dilation_preserves_turnover {k d chi s : ℝ} (hs : s≠0) :
    (k/s)*(s*d+s*chi)=k*(d+chi) := by field_simp

theorem threshold_uniqueness {d₁ d₂ k K chi : ℝ} (hk : k≠0)
    (h₁ : k*(d₁+chi)=K) (h₂ : k*(d₂+chi)=K) : d₁=d₂ := by
  have e := mul_left_cancel₀ hk (h₁.trans h₂.symm)
  linarith

#print axioms coefficient_squared
#print axioms coefficient_bounds
#print axioms baryon_floor
#print axioms matter_from_cluster
#print axioms ratio_requires_excess_baryons
#print axioms growth_from_expansion
#print axioms horizon_upper
#print axioms inverse_radius_bound
#print axioms nonlinear_vacuum_gap
#print axioms fixed_point_response
#print axioms fixed_acceleration_fixes_vacuum
#print axioms null_tail_vanishes
#print axioms null_boundary_fixes_constant
#print axioms power_law_null_integral
#print axioms vacuum_free_family
#print axioms vacuum_floor_bound
#print axioms residual_vacuum_obstruction
#print axioms exact_future_horizon_cannot_absorb_positive_vacuum
#print axioms deSitter_future_radius
#print axioms deSitter_balance
#print axioms subcritical_sharp
#print axioms vacuum_shift_response
#print axioms shift_is_amplified
#print axioms local_horizon_ode_family
#print axioms two_null_primitives
#print axioms horizon_epsilon_floor
#print axioms epsilon_floor_monotone
#print axioms inflationary_length_bound
#print axioms early_tensor_tilt
#print axioms angular_power
#print axioms infrared_integrable_iff
#print axioms exact_coefficient_ir_finite
#print axioms critical_ir_diverges
#print axioms absolute_scale_from_turnover
#print axioms dilation_preserves_turnover
#print axioms threshold_uniqueness

end
end HorizonInventory
