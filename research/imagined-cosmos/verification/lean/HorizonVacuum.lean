import Mathlib

/-! The future event horizon in flat FLRW with ρ_h=3d²M²/L², c=1. Its derivative is HL-1.
The Hubble lower bound implies a finite cap from independent radial null propagation. -/
namespace HorizonVacuum
open Set
noncomputable section

theorem local_horizon_rate (d b L H : ℝ) (h : H^2*L^2=d^2+b*L^2) :
    ((H*L-1)+1)^2=d^2+b*L^2 := by nlinarith

theorem deSitter_balance (H L d b : ℝ) (hl : H*L=1)
    (hf : H^2*L^2=d^2+b*L^2) : b=(1-d^2)*H^2 := by
  have hh : H^2*L^2=1 := by
    calc H^2*L^2 = (H*L)^2 := by ring
         _ = 1 := by rw [hl]; norm_num
  have eq : b*L^2=1-d^2 := by linarith
  calc b=b*(H^2*L^2) := by rw [hh];ring
       _=(b*L^2)*H^2 := by ring
       _=(1-d^2)*H^2 := by rw [eq]

theorem critical_excludes_constant_floor (H b : ℝ) (hb : b ≠ 0) :
    b ≠ (1-(1:ℝ)^2)*H^2 := by simpa using hb

theorem local_horizon_monotone (d h L H : ℝ) (hd : 1 ≤ d) (hh : 0 < h)
    (hl : 0 < L) (hH : 0 < H) (hf : d^2+(h*L)^2 ≤ (H*L)^2) : 0 < H*L-1 := by
  have hlh : 0 < h*L := mul_pos hh hl
  have hdh : 1 ≤ d^2 := by nlinarith [sq_nonneg (d-1)]
  have prod : 0 < H*L := mul_pos hH hl
  by_contra! hn
  have p : H*L ≤ 1 := by linarith
  have hsq := mul_self_le_mul_self prod.le p
  nlinarith [sq_pos_of_pos hlh]

theorem uniform_drift (d h L L0 H : ℝ) (hh : 0 < h)
    (h0 : 0 < L0) (hl : L0 ≤ L) (hH : 0 ≤ H)
    (hf : d^2+(h*L)^2 ≤ (H*L)^2) :
    Real.sqrt (d^2+(h*L0)^2)-1 ≤ H*L-1 := by
  have hL : 0 ≤ L := le_trans h0.le hl
  have hsq := mul_self_le_mul_self (mul_nonneg hh.le h0.le) (mul_le_mul_of_nonneg_left hl hh.le)
  have hn : d^2+(h*L0)^2 ≤ (H*L)^2 := by nlinarith [hsq]
  have := Real.sqrt_le_sqrt hn
  rw [Real.sqrt_sq (mul_nonneg hH hL)] at this
  linarith

theorem impossible_cap (L : ℝ → ℝ) (cap delta : ℝ) (hpos : 0 < delta)
    (hc : ContinuousOn L (Ici 0)) (hd : DifferentiableOn ℝ L (Ioi 0))
    (hs : ∀ t, 0 < t → delta ≤ deriv L t)
    (bounded : ∀ t, 0 ≤ t → L t ≤ cap) : False := by
  have h0 := bounded 0 le_rfl
  let T := (cap-L 0+1)/delta
  have ht : 0 ≤ T := div_nonneg (by linarith) hpos.le
  have hint : interior (Ici (0:ℝ))=Ioi 0 := interior_Ici
  have mon := (convex_Ici (0:ℝ)).mul_sub_le_image_sub_of_le_deriv hc (hint ▸ hd)
    (C:=delta) (fun t ht => hs t (by simpa using ht)) 0 (by simp) T ht ht
  have bt := bounded T ht
  have eqn : delta*T=cap-L 0+1 := by dsimp [T];field_simp
  linarith

theorem weighted_dust_invariant (y : ℝ) (hy : 0 < y) (hy1 : y < 1) :
    (2/y+1/(3*(1-y))+1/(1+y)-16/(3*(1+2*y)))*
      (y*(1-y^2)*(1+2*y)/2)=1 := by
  have h1 : 1-y ≠ 0 := by linarith
  have h2 : 1+y ≠ 0 := by linarith
  have h3 : 1+2*y ≠ 0 := by linarith
  field_simp
  ring

theorem physical_scale (B K a y H2 : ℝ)
  (hk : K*a^3*(1-y)*(1+2*y)^8=y^6*(1+y)^3)
  (hf : H2*a^3*(1-y^2)=B) :
  H2*y^6*(1+y)^4=B*K*(1+2*y)^8 := by
  calc H2*y^6*(1+y)^4=H2*(y^6*(1+y)^3)*(1+y) := by ring
       _=H2*(K*a^3*(1-y)*(1+2*y)^8)*(1+y) := by rw [hk]
       _=(H2*a^3*(1-y^2))*K*(1+2*y)^8 := by ring
       _=B*K*(1+2*y)^8 := by rw [hf]

theorem asymptotic_scale (B K H2 : ℝ) (h : H2*1^6*(1+1)^4=B*K*(1+2*1)^8) :
    H2=B*K*6561/16 := by norm_num at h ⊢;linarith

theorem cap_from_null_travel (D : ℝ → ℝ) (h T : ℝ) (hh : 0 < h) (ht : 0 ≤ T)
    (h0 : D 0=0) (d : ℝ → ℝ)
    (hd : ∀ t, HasDerivAt D (d t) t) (hk : ∀ t, 0 ≤ t → d t ≤ Real.exp (-h*t)) :
    D T ≤ 1/h := by
  let F := fun x : ℝ => (1-Real.exp (-h*x))/h-D x
  have derivF : ∀ x, HasDerivAt F (Real.exp (-h*x)-d x) x := by
    intro x
    have e := (((hasDerivAt_id x).const_mul (-h)).exp)
    convert ((((hasDerivAt_const x (1:ℝ)).sub e).div_const h).sub (hd x)) using 1
    · funext z; rfl
    · simp [id_eq,hh.ne']
  have mono : MonotoneOn F (Set.Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici (0:ℝ))
    · exact fun x _ => (derivF x).continuousAt.continuousWithinAt
    · intro x hx
      exact (derivF x).differentiableAt.differentiableWithinAt
    · intro x hx
      rw [(derivF x).deriv]
      exact sub_nonneg.mpr (hk x (by simpa using (interior_subset hx : x ∈ Set.Ici (0:ℝ))))
  have comp := mono (by simp : (0:ℝ) ∈ Set.Ici (0:ℝ)) ht ht
  have base : F 0=0 := by simp [F,h0]
  rw [base] at comp
  change 0 ≤ (1-Real.exp (-h*T))/h-D T at comp
  have pos : 0 ≤ Real.exp (-h*T)/h := by positivity
  rw [sub_div] at comp
  linarith

theorem positive_vacuum_obstruction (L H : ℝ → ℝ) (d h cap : ℝ) (hd : 1 ≤ d) (hh : 0 < h)
    (hL : ∀ t, 0 ≤ t → 0 < L t) (hH : ∀ t, 0 ≤ t → 0 < H t)
    (hf : ∀ t, 0 ≤ t → d^2+(h*L t)^2 ≤ (H t*L t)^2)
    (rate : ∀ t, 0 ≤ t → HasDerivAt L (H t*L t-1) t)
    (bounded : ∀ t, 0 ≤ t → L t ≤ cap) : False := by
  have hc : ContinuousOn L (Set.Ici 0) := fun t ht => (rate t ht).continuousAt.continuousWithinAt
  have hdif : DifferentiableOn ℝ L (Set.Ioi 0) :=
    fun t ht => (rate t (le_of_lt ht)).differentiableAt.differentiableWithinAt
  have mon : MonotoneOn L (Set.Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici (0:ℝ)) hc
    · simpa using hdif
    · intro x hx
      have hxx : 0 ≤ x := interior_subset hx
      rw [(rate x hxx).deriv]
      exact (local_horizon_monotone _ _ _ _ hd hh (hL x hxx) (hH x hxx) (hf x hxx)).le
  have hl0 := hL 0 le_rfl
  have positive : 0 < Real.sqrt (d^2+(h*L 0)^2)-1 := by
    have hh1 : 1 < d^2+(h*L 0)^2 := by nlinarith [sq_nonneg (d-1),sq_pos_of_pos (mul_pos hh hl0)]
    have := Real.sqrt_lt_sqrt (by norm_num : (0:ℝ) ≤ 1) hh1
    simpa using (sub_pos.mpr this)
  apply impossible_cap L cap _ positive hc hdif _ bounded
  intro t ht
  rw [(rate t ht.le).deriv]
  exact uniform_drift _ _ _ _ _ hh hl0 (mon (by simp : (0:ℝ) ∈ Set.Ici (0:ℝ)) ht.le ht.le) (hH t ht.le).le (hf t ht.le)

end
end HorizonVacuum

#print axioms HorizonVacuum.local_horizon_rate
#print axioms HorizonVacuum.deSitter_balance
#print axioms HorizonVacuum.critical_excludes_constant_floor
#print axioms HorizonVacuum.local_horizon_monotone
#print axioms HorizonVacuum.uniform_drift
#print axioms HorizonVacuum.impossible_cap
#print axioms HorizonVacuum.weighted_dust_invariant
#print axioms HorizonVacuum.physical_scale
#print axioms HorizonVacuum.asymptotic_scale
#print axioms HorizonVacuum.cap_from_null_travel
#print axioms HorizonVacuum.positive_vacuum_obstruction
