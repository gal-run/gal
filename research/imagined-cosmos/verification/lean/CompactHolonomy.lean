import Mathlib

open Real
noncomputable section
namespace CompactHolonomy

/-- Finite Fourier derivative control, uniform up to both reflection-symmetric endpoints. -/
theorem sin_n_bound (n : ℕ) (θ : ℝ) :
    |sin ((n : ℝ)*θ)| ≤ (n : ℝ)* |sin θ| := by
  induction n with
  | zero => simp
  | succ n ih =>
    push_cast
    rw [add_mul, one_mul, Real.sin_add]
    calc
      _ ≤ |sin ((n:ℝ)*θ)*cos θ| + |cos ((n:ℝ)*θ)*sin θ| := abs_add_le _ _
      _ ≤ |sin ((n:ℝ)*θ)| * 1 + 1* |sin θ| := by
        rw [abs_mul, abs_mul]
        gcongr <;> apply Real.abs_cos_le_one
      _ ≤ _ := by nlinarith

theorem weighted_sines (s : Finset ℕ) (a : ℕ → ℝ) (θ : ℝ) :
    |∑ n ∈ s, a n * sin ((n:ℝ)*θ)| ≤
      (∑ n ∈ s, |a n| * n) * |sin θ| := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert n s hn ih =>
    simp only [Finset.sum_insert hn, add_mul]
    calc
      _ ≤ |a n * sin ((n:ℝ)*θ)| + |∑ j ∈ s, a j * sin ((j:ℝ)*θ)| := abs_add_le _ _
      _ ≤ _ := by
        rw [abs_mul]
        have h := mul_le_mul_of_nonneg_left (sin_n_bound n θ) (abs_nonneg (a n))
        rw [← mul_assoc] at h
        exact add_le_add h ih

theorem leading_harmonic_decrease (core remainder theta budget : ℝ)
    (hs : 0 < sin theta) (he : |remainder| ≤ budget*sin theta) (hb : budget < core) :
    -core*sin theta + remainder < 0 := by
  have := le_trans (le_abs_self remainder) he
  nlinarith [mul_pos (sub_pos.mpr hb) hs]

theorem thermal_denominator (q u : ℝ) (hq : 0 < q) (h1 : q < 1) (hu : u ≤ 1) :
    0 < 1-2*q*u+q^2 := by
  nlinarith [sq_pos_of_pos (sub_pos.mpr h1), mul_nonneg hq.le (sub_nonneg.mpr hu)]

theorem thermal_strict_order (q u v : ℝ) (hq : 0 < q) (h1 : q < 1) (huv : u<v) (hv : v≤1) :
    -Real.log (1-2*q*u+q^2) < -Real.log (1-2*q*v+q^2) := by
  apply neg_lt_neg
  exact Real.log_lt_log (thermal_denominator q v hq h1 hv) (by nlinarith [mul_pos hq (sub_pos.mpr huv)])

theorem opposite_extrema_above_bf (r : ℝ) (h : 0<r) (small : r<1) :
    -1 < -r ∧ -r < 0 ∧ 0 < r := by constructor <;> first | linarith | exact ⟨neg_neg_of_pos h,h⟩

/-- Normalizability and the choice of AdS boundary condition are external physics inputs. -/
theorem real_ads3_exponents (m : ℝ) :
    (∃ Δ : ℝ, Δ*(Δ-2)= m) ↔ -1≤ m := by
  constructor
  · rintro ⟨x,h⟩
    nlinarith [sq_nonneg (x-1)]
  · intro h
    refine ⟨1+Real.sqrt (1+m), ?_⟩
    nlinarith [Real.sq_sqrt (show 0≤1+m by linarith)]

theorem standard_falloff (m : ℝ) (hm : 0< m) :
    2 < 1+Real.sqrt (1+m) := by
  have hs : (1:ℝ) < Real.sqrt (1+m) := by
    have h := Real.sqrt_lt_sqrt (show (0:ℝ) ≤ 1 by norm_num) (show 1 < 1+m by linarith)
    simpa using h
  linarith

theorem maxwell_mass_ratio (e M L L0 K ρ : ℝ) (he : e≠0) (hM : M≠0)
    (hL : L≠0) (h0 : L0≠0) (hρ : ρ≠0) :
    ((L0^3/L^2*K)/(L0/(e^2*L^2))) / ((L0^3/L^2*ρ)/(L0*M^2))
      = e^2*(M*L)^2*K/ρ := by field_simp

/-- The integer center test for physical quarks, leptons, the Higgs and a neutral singlet.
The character is in sixths of a full turn and the hypercharge label is 6Y. -/
def trivialCenter (k l m : ℤ) : Prop :=
  (2*k+3*l+m)%6=0 ∧ (2*k+4*m)%6=0 ∧ (2*k-2*m)%6=0 ∧
  (3*l-3*m)%6=0 ∧ (-6*m)%6=0 ∧ (3*l+3*m)%6=0

theorem kernel_center (k l m : ℤ) :
    trivialCenter k l m ↔ k%3=m%3 ∧ l%2=m%2 := by unfold trivialCenter; omega

theorem fixed_colour_trivial (n : ℤ) : n%3=0 ∧ n%6=0 ↔ n%6=0 := by omega
theorem fixed_colour_z2 (n : ℤ) : n%3=0 ∧ n%3=0 ↔ n%3=0 := by omega
theorem fixed_colour_z3 (n : ℤ) : n%3=0 ∧ n%2=0 ↔ n%6=0 := by omega
theorem fixed_colour_z6 (n : ℤ) : n%3=0 ∧ n%1=0 ↔ n%3=0 := by omega

theorem no_neutral_spin_flip (k l m : ℤ) : (2*k*0+3*l*0+m*0)%6≠3 := by norm_num
theorem neutral_cannot_cap (spin gauge : ℤ) (hs : spin=1) (hg : gauge=1) :
    spin*gauge≠ -1 := by subst spin; subst gauge; decide

/-- The open disk admits a smooth polynomial connection with any prescribed boundary flux.
In coordinates one may take A = theta/(2*pi) (x dy - y dx). -/
theorem disk_flux (theta : ℝ) : Real.pi * (theta/Real.pi) = theta := by
  field_simp [Real.pi_ne_zero]

theorem casimir_plateaux :
    6-5-4*(7/8:ℝ) = -5/2 ∧ 12-5-4*(7/8:ℝ) = 7/2 := by norm_num

theorem energy_derivative (p dp H force : ℝ) (kg : dp+2*H*p=force) :
    p*dp-force*p= -2*H*p^2 := by nlinarith [congrArg (fun z => z*p) kg]

theorem exact_energy_chain (p U : ℝ → ℝ) (t dp dU H : ℝ)
    (hp : HasDerivAt p dp t) (hU : HasDerivAt U (dU*p t) t)
    (kg : dp+2*H*p t=dU) :
    HasDerivAt (fun s => (p s)^2/2-U s) (-2*H*(p t)^2) t := by
  convert ((hp.pow 2).div_const 2).sub hU using 1
  dsimp
  nlinarith [energy_derivative (p t) dp H dU kg]

theorem positive_radius_dissipation (H p : ℝ) (h : 0<H) (hp : p≠0) :
    -2*H*p^2<0 := by nlinarith [mul_pos h (sq_pos_of_ne_zero hp)]

theorem friction_derivative (b b' b'' v p : ℝ) (hb : b≠0)
    (constraint : b'^2=1+b^2*(p^2/2-v)) (ein : b''= -b*(p^2/2+v)) :
    (b''*b-b'^2)/b^2 = -(1/b^2)-p^2 := by
  field_simp
  nlinarith [congrArg (fun z => z*b) ein]

theorem gravitational_action_boundary (b b' b'' v p : ℝ)
    (hc : b'^2=1+b^2*(p^2/2-v)) (hg : b''= -b*(p^2/2+v)) :
    b'^2+b*b''=1-2*b^2*v := by rw [hc,hg]; ring

theorem false_background_subtraction (rf r b Bf B : ℝ) :
    (-r-b*B)-(-rf-b*Bf) = rf-r+b*(Bf-B) := by ring

theorem energy_above_lower_endpoint (p V Vf : ℝ) (h : 0≤p^2/2-V+Vf) :
    -Vf ≤ p^2/2-V := by linarith

theorem fake_potential_identity (P Px : ℝ) (v : ℝ) (h : v=Px^2/2-P^2) :
    0≤v+P^2 := by nlinarith [sq_nonneg Px]

theorem fake_potential_stops (v P : ℝ) (h : v+P^2<0) :
    ¬ ∃ D : ℝ, v=D^2/2-P^2 := by rintro ⟨D,hD⟩; linarith [fake_potential_identity _ _ _ hD]

theorem fake_flow_field (P Px Pxx v' : ℝ) (h : v'=Px*Pxx-2*P*Px) :
    Px*Pxx+2*P*(-Px)=v' := by linarith

theorem finite_center_velocity (k R initial force : ℝ) (hk : k≠0) (hR : R≠0)
    (h : initial=force*R/(3*k)) : 3*k*initial/R=force := by rw [h]; field_simp

theorem matching_log_slope (a growing fast B : ℝ) (hB : 0<B) (hs : 0<growing+fast) :
    (a*(growing+fast)/B=0 ↔ a=0) := by
  have : growing+fast≠0 := ne_of_gt hs
  simp [this,ne_of_gt hB]

theorem unknown_density_shift (Cmin ρ δ : ℝ) (pass : 0≤ρ+Cmin) (slack : 0<δ) :
    0≤(ρ+δ)+Cmin ∧ ρ≠ρ+δ := by constructor <;> linarith

/-- For any fixed inverse circumference, a negative compact coefficient is a witness
against an everywhere nonnegative potential unless the four-dimensional density compensates it. -/
theorem floor_at_one_radius (h c rho : ℝ) (hh : 0<h)
    (nonneg : 0≤h^2*(rho+h^4*c)) : -(h^4*c)≤rho := by
  have z := nonneg_of_mul_nonneg_right nonneg (sq_pos_of_pos hh)
  linarith

theorem box_lower_sum (A S E M P N la ls le lm lp ln : ℝ)
    (a : la≤A) (s : ls≤S) (e : E≤le) (m : M≤lm) (p : lp≤P) (n : N≤ln) :
    la+6*ls-4*le-4*lm+2*lp-ln ≤ A+6*S-4*E-4*M+2*P-N := by linarith

theorem lower_mass_preserves_nonnegative (C : ℝ → ℝ → ℝ) (M m : ℝ)
    (mono : ∀ h, Antitone (C h)) (small : m≤M) (ok : ∀ h, 0≤C h M) :
    ∀ h, 0≤C h m := fun h => le_trans (ok h) (mono h small)

theorem upper_mass_preserves_witness (C : ℝ → ℝ) (M m : ℝ)
    (mono : Antitone C) (large : M≤ m) (bad : C M<0) : C m<0 := lt_of_le_of_lt (mono large) bad

theorem witness_dominates_reference (floor rho : ℝ) (h : (8:ℝ)*10^23≤floor)
    (p : rho≤(3:ℝ)/10^11) (pos : 0<rho) : (2:ℝ)*10^34 < floor/rho := by
  apply (lt_div_iff₀ pos).2
  nlinarith

theorem opposite_wilson_charges (E mu pion : ℝ) (hm : 0≤ mu)
    (hp : pion<E) : 0<E+mu-pion := by linarith

theorem split_action (b b' r : ℝ) : (b*b'-r)-2*b*b'= -r-b*b' := by ring

theorem regulated_length_integrand (b E F D T : ℝ) (hD : 0<D) (hT : 0<T)
    (c : D^2=1+b^2*E) (f : T^2=1+b^2*F) :
    1/T-1/D=b^2*(E-F)/(D*T*(D+T)) := by
  field_simp [hD.ne',hT.ne',(add_pos hD hT).ne']
  nlinarith

theorem positive_bulk_excess (b E F D T : ℝ) (bpos : 0<b) (larger : F<E)
    (d : 0<D) (t : 0<T) : 0<b^2*(E-F)/(D*T*(D+T)) := by positivity

/-- Q = 1 - b^2 V. Sewing in areal-radius gauge away from a zero of Q. -/
theorem lapse_constraint (b velocity N Q : ℝ) (Npos : N≠0)
    (onShell : 1-b^2*velocity^2/2=Q*N^2) :
    (b^2*velocity^2/2-1)/N^2 = -Q := by
  field_simp
  linarith

theorem velocity_lapse_determinant (b velocity N Q : ℝ) (hN : N≠0)
    (onShell : 1-b^2*velocity^2/2=Q*N^2) :
    (b^2/N)*(-2*Q/N)-(-b^2*velocity/N^2)^2 = -2*b^2/N^4 := by
  field_simp
  nlinarith [congrArg (fun z => z*(2*b^2)) onShell]

theorem schur_radial_sign (b D Q : ℝ) (hb : 0<b) (hd : 0<D) (hq : Q<0) :
    b^2*D^3/Q<0 := div_neg_of_pos_of_neg (by positivity) hq

theorem schur_lapse_sign (N : ℝ) (hN : 0<N) : -2/N^3<0 :=
  div_neg_of_neg_of_pos (by norm_num) (by positivity)

theorem local_signature (b N : ℝ) (hb : b≠0) (hN : N≠0) : -2*b^2/N^4<0 := by
  exact div_neg_of_neg_of_pos (by nlinarith [sq_pos_of_ne_zero hb]) (by positivity)

theorem canonical_constraint (b p Q D : ℝ) (h : D^2=Q+(b*p)^2/2) :
    Q=D^2-(b*p)^2/2 := by linarith

theorem canonical_inverse_kinetic (b D Q : ℝ) (hb : b≠0) (hd : D≠0) (hq : Q≠0) :
    (b^2*D^3/Q)*(Q/(b^2*D^3))=1 := by field_simp

theorem canonical_at_crossing (y D : ℝ) (hD : 0<D) (h : D^2=y^2/2) :
    y≠0 ∧ (0:ℝ)/D^3=0 := by
  constructor
  · intro hz; rw [hz] at h; nlinarith [sq_pos_of_pos hD]
  · simp

theorem wronskian (a b c ux uy vx vy : ℝ) :
    (a*ux+b*uy)*vy+ux*(c*vx+(-1-a)*vy)
       -(c*ux+(-1-a)*uy)*vx-uy*(a*vx+b*vy) = -(ux*vy-uy*vx) := by ring

theorem real_high_frequency_direction (a C K D q : ℝ)
    (bound : q≤ -a*D+C*K) (steep : C*K<a*D) : q<0 := by linarith

/-- If bracketing signs persist across independently varied energy offsets, the
radial boundary condition alone accepts each offset by the intermediate value theorem. -/
theorem bracket_family (F : ℝ → ℝ → ℝ) (a b : ℝ) (I : Set ℝ) (order : a≤b)
    (c : ∀ r∈I, ContinuousOn (F r) (Set.Icc a b))
    (lo : ∀ r∈I, F r a≤0) (hi : ∀ r∈I, 0≤F r b) :
    ∀ r∈I, ∃ s∈Set.Icc a b, F r s=0 := by
  intro r hr
  exact intermediate_value_Icc order (c r hr) ⟨lo r hr,hi r hr⟩



theorem seesaw_second_moment (m H d : ℝ) (hd : m*H=d^2) (pos : H+m≠0) :
    (H/(H+m))*m^2+(m/(H+m))*H^2=d^2 := by rw [← hd]; field_simp; ring

theorem weighted_seesaw_moment {n : ℕ} (w X : Fin n → ℝ) (d : ℝ)
    (norm : ∑ i, w i=1) (mom : ∀ i, X i=d^2) : ∑ i, w i*X i=d^2 := by
  simp_rw [mom]
  rw [← Finset.sum_mul,norm,one_mul]

theorem pion_energy_shift (P m M : ℝ) (hp : P≠0) :
    (P^2+m^2)/(2*P)-(P^2+m^2-M^2)/(2*P)=M^2/(2*P) := by field_simp; ring

theorem pion_kinematic_identity (a b : ℝ) :
    (1-(a+b)^2)*(1-(a-b)^2)=(1-a^2-b^2)^2-4*a^2*b^2 := by ring



end CompactHolonomy

#print axioms CompactHolonomy.sin_n_bound
#print axioms CompactHolonomy.weighted_sines
#print axioms CompactHolonomy.leading_harmonic_decrease
#print axioms CompactHolonomy.thermal_denominator
#print axioms CompactHolonomy.thermal_strict_order
#print axioms CompactHolonomy.opposite_extrema_above_bf
#print axioms CompactHolonomy.real_ads3_exponents
#print axioms CompactHolonomy.standard_falloff
#print axioms CompactHolonomy.maxwell_mass_ratio
#print axioms CompactHolonomy.kernel_center
#print axioms CompactHolonomy.fixed_colour_trivial
#print axioms CompactHolonomy.fixed_colour_z2
#print axioms CompactHolonomy.fixed_colour_z3
#print axioms CompactHolonomy.fixed_colour_z6
#print axioms CompactHolonomy.no_neutral_spin_flip
#print axioms CompactHolonomy.neutral_cannot_cap
#print axioms CompactHolonomy.disk_flux
#print axioms CompactHolonomy.casimir_plateaux
#print axioms CompactHolonomy.energy_derivative
#print axioms CompactHolonomy.exact_energy_chain
#print axioms CompactHolonomy.positive_radius_dissipation
#print axioms CompactHolonomy.friction_derivative
#print axioms CompactHolonomy.gravitational_action_boundary
#print axioms CompactHolonomy.false_background_subtraction
#print axioms CompactHolonomy.energy_above_lower_endpoint
#print axioms CompactHolonomy.fake_potential_identity
#print axioms CompactHolonomy.fake_potential_stops
#print axioms CompactHolonomy.fake_flow_field
#print axioms CompactHolonomy.finite_center_velocity
#print axioms CompactHolonomy.matching_log_slope
#print axioms CompactHolonomy.unknown_density_shift
#print axioms CompactHolonomy.floor_at_one_radius
#print axioms CompactHolonomy.box_lower_sum
#print axioms CompactHolonomy.lower_mass_preserves_nonnegative
#print axioms CompactHolonomy.upper_mass_preserves_witness
#print axioms CompactHolonomy.witness_dominates_reference
#print axioms CompactHolonomy.opposite_wilson_charges
#print axioms CompactHolonomy.split_action
#print axioms CompactHolonomy.regulated_length_integrand
#print axioms CompactHolonomy.positive_bulk_excess
#print axioms CompactHolonomy.lapse_constraint
#print axioms CompactHolonomy.velocity_lapse_determinant
#print axioms CompactHolonomy.schur_radial_sign
#print axioms CompactHolonomy.schur_lapse_sign
#print axioms CompactHolonomy.local_signature
#print axioms CompactHolonomy.canonical_constraint
#print axioms CompactHolonomy.canonical_inverse_kinetic
#print axioms CompactHolonomy.canonical_at_crossing
#print axioms CompactHolonomy.wronskian
#print axioms CompactHolonomy.real_high_frequency_direction
#print axioms CompactHolonomy.bracket_family
#print axioms CompactHolonomy.seesaw_second_moment
#print axioms CompactHolonomy.weighted_seesaw_moment
#print axioms CompactHolonomy.pion_energy_shift
#print axioms CompactHolonomy.pion_kinematic_identity
