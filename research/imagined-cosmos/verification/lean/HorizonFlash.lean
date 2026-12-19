import Mathlib
open Filter Set
noncomputable section
namespace HorizonFlash

/-- Flat FLRW, with time in H0^-1 and lengths in c/H0. Spatial slices are R^3. -/
def scale (t : ℝ) := (1+t/2)^2
def hubble (t : ℝ) := 2/(2+t)
def reach (t : ℝ) := 2*t/(2+t)
def properRay (x t : ℝ) := scale t * (x-reach t)
def flash (t : ℝ) := 3/2+t/2-t^2/8

theorem scale_positive {t : ℝ} (h : 0 ≤ t) : 0 < scale t := by unfold scale;positivity

theorem expansion_law (t : ℝ) (ht : 0 ≤ t) :
    HasDerivAt scale (hubble t * scale t) t := by
  have hp : 2+t≠0 := by linarith
  have h : HasDerivAt (fun z : ℝ => 1+z/2) (0+1/2) t :=
    (hasDerivAt_const t (1:ℝ)).add ((hasDerivAt_id t).div_const 2)
  have dh : hubble t * scale t = 2*(1+t/2)^(2-1)*(0+1/2) := by
    unfold hubble scale;norm_num;field_simp [hp]
  rw [dh]
  exact h.pow 2

theorem positive_scale_acceleration (t : ℝ) :
    HasDerivAt (fun z : ℝ => 1+z/2) (1/2) t ∧ (0:ℝ)<1/2 := by
  constructor
  · have h : HasDerivAt (fun z : ℝ => 1+z/2) (0+1/2) t :=
      (hasDerivAt_const t (1:ℝ)).add ((hasDerivAt_id t).div_const 2)
    simpa only [zero_add] using h
  · norm_num

theorem optical_speed {t : ℝ} (ht : 0≤t) : HasDerivAt reach (1/scale t) t := by
  have hp : 2+t≠0 := by linarith
  have hN : HasDerivAt (fun z : ℝ => 2*z) (0*t+2*1) t :=
    (hasDerivAt_const t (2:ℝ)).mul (hasDerivAt_id t)
  have hD : HasDerivAt (fun z : ℝ => 2+z) (0+1) t :=
    (hasDerivAt_const t (2:ℝ)).add (hasDerivAt_id t)
  have he : 1/scale t=((0*t+2*1)*(2+t)-(2*t)*(0+1))/(2+t)^2 := by
    unfold scale;field_simp [hp,show 1+t/2≠0 by linarith];ring
  rw [he]
  exact hN.div hD hp

theorem local_inward_speed {t x : ℝ} (ht : 0≤t) :
    HasDerivAt (fun z => x-reach z) (-(1/scale t)) t := by
  have h : HasDerivAt (fun z => x-reach z) (0-(1/scale t)) t :=
    (hasDerivAt_const t x).sub (optical_speed ht)
  simpa only [zero_sub] using h

theorem hubble_term_for_incoming_light {t x : ℝ} (ht : 0≤t) :
    HasDerivAt (properRay x) (hubble t * properRay x t-1) t := by
  have hs : scale t≠0 := (scale_positive ht).ne'
  have he : hubble t * properRay x t-1 =
      (hubble t*scale t)*(x-reach t)+scale t*(-(1/scale t)) := by
    unfold properRay;field_simp [hs];ring
  rw [he]
  exact (expansion_law t ht).mul (local_inward_speed (x:=x) ht)

theorem horizon_gap {t : ℝ} (ht : 0≤t) : 2-reach t=4/(2+t) := by
  unfold reach;field_simp [show 2+t≠0 by linarith];ring

theorem all_finite_reaches_below_horizon {t : ℝ} (ht : 0≤t) : reach t<2 := by
  have h:=horizon_gap ht
  linarith [show 0<4/(2+t) by positivity]

theorem horizon_approached {ε : ℝ} (he : 0<ε) :
    ∃ T : ℝ, 0≤T ∧ ∀ t≥T, 0<2-reach t ∧ 2-reach t<ε := by
  refine ⟨4/ε,by positivity,?_⟩
  intro t ht
  have ht0 : 0≤t := le_trans (by positivity : 0≤4/ε) ht
  have hp : 0<2+t := by linarith
  rw [horizon_gap ht0]
  refine ⟨by positivity, (div_lt_iff₀ hp).2 ?_⟩
  have h4 : 4≤t*ε := (div_le_iff₀ he).1 ht
  nlinarith

theorem arrival_before_horizon (x : ℝ) (hx : 0≤x) (hu : x<2) :
    ∃ t : ℝ, 0≤t ∧ reach t=x ∧ properRay x t=0 := by
  let t := 2*x/(2-x)
  have hd : 0<2-x := by linarith
  have ht : 0≤t := div_nonneg (by positivity) hd.le
  have z : 2+t≠0 := by linarith
  have hr : reach t=x := by
    unfold reach;apply (div_eq_iff z).2
    dsimp [t];field_simp [hd.ne'];ring
  exact ⟨t,ht,hr,by simp [properRay,hr]⟩

theorem flash_identity {t : ℝ} (ht : 0≤t) : properRay (3/2) t=flash t := by
  unfold properRay scale reach flash
  field_simp [show 2+t≠0 by linarith];ring

theorem emission_is_superluminal : 1<hubble 0*properRay (3/2) 0 := by
  norm_num [hubble,properRay,scale,reach]

theorem flash_derivative (t : ℝ) : HasDerivAt flash (1/2-t/4) t := by
  have h1 : HasDerivAt (fun z : ℝ => 3/2+z/2) (0+1/2) t :=
    (hasDerivAt_const t ((3:ℝ)/2)).add ((hasDerivAt_id t).div_const 2)
  have h2 : HasDerivAt (fun z : ℝ => z^2/8) ((2:ℝ)*t^(2-1)*1/8) t :=
    ((hasDerivAt_id t).pow 2).div_const 8
  rw [show 1/2-t/4=(0+1/2)-((2:ℝ)*t^(2-1)*1/8) by norm_num;ring]
  exact h1.sub h2

theorem turning_point_bound (t : ℝ) : 2-flash t=(t-2)^2/8 := by unfold flash;ring

theorem maximum_and_arrival : flash 0=3/2 ∧ flash 2=2 ∧ flash 6=0 ∧ reach 6=3/2 := by
  norm_num [flash,reach]

theorem general_reception_condition (x : ℝ) (hx : 0≤x) :
    (∃ t : ℝ, 0≤t ∧ properRay x t=0) ↔ x<2 := by
  constructor
  · rintro ⟨t,ht,hr⟩
    have hh:=mul_eq_zero.mp hr
    rcases hh with h|h
    · exact False.elim ((scale_positive ht).ne' h)
    · have hx' : x=reach t := sub_eq_zero.mp h
      rw [hx'];exact all_finite_reaches_below_horizon ht
  · intro hu
    obtain ⟨t,ht,_,h⟩:=arrival_before_horizon x hx hu
    exact ⟨t,ht,h⟩

end HorizonFlash

#print axioms HorizonFlash.scale_positive
#print axioms HorizonFlash.expansion_law
#print axioms HorizonFlash.positive_scale_acceleration
#print axioms HorizonFlash.optical_speed
#print axioms HorizonFlash.local_inward_speed
#print axioms HorizonFlash.hubble_term_for_incoming_light
#print axioms HorizonFlash.horizon_gap
#print axioms HorizonFlash.all_finite_reaches_below_horizon
#print axioms HorizonFlash.horizon_approached
#print axioms HorizonFlash.arrival_before_horizon
#print axioms HorizonFlash.flash_identity
#print axioms HorizonFlash.emission_is_superluminal
#print axioms HorizonFlash.flash_derivative
#print axioms HorizonFlash.turning_point_bound
#print axioms HorizonFlash.maximum_and_arrival
#print axioms HorizonFlash.general_reception_condition
