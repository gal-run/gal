import Mathlib

namespace HoleExchange
noncomputable section

/-- The Weyl and homogeneous contributions to the spherical mass have distinct radial scalings. -/
theorem weyl_extraction (M L r : ℝ) :
    (M + L*r^3/6) - 2*r*(L*r^2/2)/3 + r^2*(L*r)/6 = M := by ring

theorem homogeneous_mass_at_moving_radius (M L a R : ℝ) :
    M + L*(a*R)^3/6 = M + a^3*(L*R^3/6) := by ring

theorem smooth_boundary_zero_flux {flux u : ℝ} (hu : 0 < u)
    (h : flux * u^2 = 0) : flux = 0 := (mul_eq_zero.mp h).resolve_right (pow_ne_zero _ hu.ne')

theorem positive_flux_required {dM u r : ℝ} (hm : 0 < dM) (hu : 0 < u) (hr : 0 < r) :
    0 < dM*u^2/(4*Real.pi*r^2) := by positivity

/-- Integrate the redshifted active mass of the de Sitter bulk and its material layer. -/
theorem supported_active_mass {A B R v u : ℝ} (ha : A ≠ 0) (hb : B ≠ 0)
    (hai : A^2 = 1-v) (hbo : B^2 = 1-u) :
    -v*R*B/A + R*B*((A-B)+((1-u/2)/B-(1-2*v)/A)) = u*R/2 := by
  field_simp [ha,hb]
  linear_combination 2*B*R*hai - 2*A*R*hbo

theorem dec_reduce {A B : ℝ} (ha : 0 < A) (hb : 0 < B)
    (h : (1+B^2)/(2*B) - (2*A^2-1)/A ≤ 2*(A-B)) :
    1/B + 5*B ≤ 8*A - 2/A := by
  have aux : 2*((1+B^2)/(2*B) - (2*A^2-1)/A - 2*(A-B)) =
       (1/B+5*B)-(8*A-2/A) := by field_simp; ring
  linarith

theorem core_lapse_bound {A : ℝ} (ha : 0 < A) (h : A ≤ 1) :
    8*A-2/A ≤ 6 := by
  have h' : 2 ≤ 2/A := (le_div_iff₀ ha).2 (by linarith)
  linarith

theorem shell_lapse_bound {B : ℝ} (hb : 0 < B) (h : 1/B+5*B ≤ 6) : 1/5 ≤ B := by
  by_contra! hn
  have h' : 1 ≤ (6-5*B)*B := (div_le_iff₀ hb).1 (by linarith)
  nlinarith [mul_pos (show 0 < 1-B by linarith) (show 0 < 1-5*B by linarith)]

theorem supported_compactness {A B u : ℝ} (ha : 0 < A) (haa : A ≤ 1)
    (hb : 0 < B) (hu : B^2 = 1-u)
    (h : (1+B^2)/(2*B)-(2*A^2-1)/A ≤ 2*(A-B)) : u ≤ 24/25 := by
  have b := shell_lapse_bound hb (le_trans (dec_reduce ha hb h) (core_lapse_bound ha haa))
  nlinarith [mul_nonneg (show 0 ≤ B-1/5 by linarith) (show 0 ≤ B+1/5 by linarith)]

theorem compactness_saturating :
    (1+(1/5:ℝ)^2)/(2*(1/5))-(2*1^2-1)/1 = 2*(1-1/5) := by norm_num

theorem total_continuity (Q H b x p : ℝ) :
    (Q-3*H*b)+(-Q-3*H*(x+p)) = -3*H*(b+x+p) := by ring

theorem effective_pressure_convention (k H b : ℝ) :
    (k-3)*H*b+3*H*(b+(-k/3)*b) = 0 := by ring

theorem same_growth_opposite_accelerations :
    (0:ℝ) < (1+3*0*(7/10))/2 ∧ (1+3*(-1)*(7/10):ℝ)/2 < 0 := by norm_num

theorem fixed_point_growth (a l s : ℝ) (exponents : (a+l)*s=3) :
    a*s-3 = -l*s := by linarith

theorem fixed_point_kinetic_budget {k y b : ℝ} (h : b = 1-k/3-y^2/3) :
    b ≤ 1-k/3 := by nlinarith [sq_nonneg y]

theorem exact_cubic_excludes_positive_dust {y b : ℝ} (hb : 0 < b) :
    b ≠ 1-(3:ℝ)/3-y^2/3 := by nlinarith [sq_nonneg y]

theorem example_positive_scaling :
    (6+1:ℝ)*(3/7)=3 ∧ 6*(3/7:ℝ)=18/7 ∧
    (4/49:ℝ)=1-(18/7:ℝ)/3-(3/7:ℝ)^2/3 ∧ (1-3*(6/7):ℝ)/2 < 0 := by norm_num

theorem frozen_canonical_field {x w omega a : ℝ} (h : x^2 = 3*omega*(1+w))
    (hv : w = -1) : a*x=0 := by
  subst w
  have : x = 0 := by nlinarith [sq_nonneg x]
  simp [this]

theorem rescale_friedmann (h2 rho c : ℝ) (eq : 3*h2=rho) : 3*(c*h2)=c*rho := by
  linear_combination c*eq

theorem regular_schwarzschild_current {m r mu : ℝ} (hr : r ≠ 0) :
    r^2*(mu+(1-2*m/r)*(-mu*(1+2*m/r))) = 4*m^2*mu := by field_simp;ring

theorem spherical_energy_flux (m mu : ℝ) :
    4*Real.pi*(4*m^2*mu)*mu = 16*Real.pi*m^2*mu^2 := by ring

theorem cosmological_horizon_rate {G M H omega wp : ℝ} (hg : G ≠ 0) (hm : M ≠ 0) (hh : H ≠ 0) :
    16*Real.pi*G^2*M^2*(3*H^2*omega*wp/(8*Real.pi*G))/(M*H) = 6*G*M*H*omega*wp := by
  field_simp [Real.pi_ne_zero];ring

theorem local_no_cubic {x e : ℝ} (hx : 0 ≤ x) (hl : x < 1) (he : e ≤ 1) :
    3*x*e < 3 := by nlinarith [mul_nonneg hx (by linarith : 0 ≤ 1-e)]

theorem kerr_current {r p n mu : ℝ} (hn : r ≠ n) :
    (r-p)*(r-n)*(-mu*(r+p)/(r-n)) + mu*(r^2+p*n) = mu*(p^2+p*n) := by
  field_simp;ring

theorem kerr_area_ratio (q : ℝ) (lo : 0 ≤ q) (hi : q ≤ 1) :
    1/2 ≤ (1+q)/2 ∧ (1+q)/2 ≤ 1 := by constructor <;> linarith

theorem horizon_balance {b c mu J V : ℝ} (hb : J+V*b^3/3=mu*b^2)
    (hc : J+V*c^3/3 = -mu*c^2) : 3*mu*(b^2+c^2) = -V*(c^3-b^3) := by
  linear_combination 3*hc - 3*hb

theorem drift_unique {b c m n : ℝ} (h : 0 < c)
    (eq : m*(b^2+c^2)=n*(b^2+c^2)) : m=n := by
  rcases mul_eq_zero.mp (show (m-n)*(b^2+c^2)=0 by linarith) with a|a
  · linarith
  · nlinarith [sq_nonneg b, sq_pos_of_pos h]

theorem two_horizons_no_unsourced_drift {b c mu J : ℝ} (hc : 0 < c)
    (h1 : J = mu*b^2) (h2 : J= -mu*c^2) : mu=0 := by
  apply drift_unique (b:=b) (c:=c) hc
  nlinarith

theorem lapse_discriminant (x : ℝ) :
    4*(1+x+x^2)^3-27*x^2*(1+x)^2 =
    (1-x)^2*(1+2*x)^2*(2+x)^2 := by ring

theorem rationalized_lapse (D V : ℝ) :
    (D-V)*(D^2+D*V+V^2) = D^3-V^3 := by ring

theorem nariai_normalized_coefficient :
    2*(3:ℝ)*Real.sqrt (3*(3^2+3*3+3^2))/(3*(1+1^2)*(1+2*1)*(2+1))=1 := by
  norm_num

theorem product_throat_clock {R mu V J : ℝ} (hr : R ≠ 0)
    (left : -R^2*V+J=mu) (right : R^2*V+J = -mu) :
    mu/R = -R*V := by
  apply (div_eq_iff hr).2
  nlinarith

theorem binned_flux_remapping {d l h k f : ℝ} (hd : d ≠ 0) (hl : l ≠ 0)
    (hh : h ≠ 0) (hk : k ≠ 0) :
    f*(l/d)^2*((d/l)^2*k/h)/k=f/h := by field_simp

theorem missing_seed_unique {growth seed target existing : ℝ} (hg : growth ≠ 0)
    (eq : existing+growth*seed=target) : seed=(target-existing)/growth := by
  apply (eq_div_iff hg).2
  linarith

theorem mass_floor_test {birth now a floor : ℝ} (ha : 0 < a) (eq : now=birth/a^3) :
    floor ≤ birth ↔ floor ≤ now*a^3 := by
  have q := (eq_div_iff (pow_ne_zero 3 ha.ne')).1 eq
  rw [q]

/-- Algebraic extension of the clock response to both endpoint geometries.
    x is the horizon radius ratio. V is three times the square of the static radius in outer-horizon units. -/
def D (x : ℝ) : ℝ := 1+x+x^2
def Z (x : ℝ) : ℝ := (1+x^2)*(1+2*x)*(2+x)
def N (x V : ℝ) : ℝ := 4*(D x)^2*((D x)^2+(D x)*V+V^2)

theorem static_lapse_interval {x V : ℝ}
    (root : 4*V^3=27*x^2*(1+x)^2) : 3*x ≤ V ∧ V ≤ D x := by
  have cube_lower : (3*x)^3 ≤ V^3 := by
    nlinarith [mul_nonneg (sq_nonneg x) (sq_nonneg (1-x))]
  have cube_upper : V^3 ≤ (D x)^3 := by
    unfold D
    have hd := lapse_discriminant x
    nlinarith [mul_nonneg (mul_nonneg (sq_nonneg (1-x)) (sq_nonneg (1+2*x))) (sq_nonneg (2+x))]
  constructor
  · by_contra! h
    linarith [Odd.strictMono_pow (by decide : Odd 3) h]
  · by_contra! h
    linarith [Odd.strictMono_pow (by decide : Odd 3) h]

theorem clock_upper_polynomial {x : ℝ} (hx : 0 ≤ x) : 2*(D x)^2 ≤ Z x := by
  unfold D Z
  nlinarith [mul_nonneg hx (sq_nonneg (1-x))]

theorem clock_lower_polynomial {x : ℝ} (hx : 0 ≤ x) : (Z x)^2 ≤ N x (3*x) := by
  have id : N x (3*x)-(Z x)^2 =
    x*(8*x^6+71*x^5+148*x^4+194*x^3+148*x^2+71*x+8) := by unfold N D Z;ring
  have hp : 0 ≤ x*(8*x^6+71*x^5+148*x^4+194*x^3+148*x^2+71*x+8) := by positivity
  linarith

theorem N_monotone {x a b : ℝ} (hx : 0 ≤ x) (ha : 0 ≤ a) (hab : a ≤ b) :
    N x a ≤ N x b := by
  have hd : 0 ≤ D x := by unfold D; positivity
  unfold N
  gcongr

theorem all_masses_clock_bounds {x V : ℝ} (hx : 0 ≤ x)
    (root : 4*V^3=27*x^2*(1+x)^2) :
    1/3 ≤ N x V / (3*(Z x)^2) ∧ N x V / (3*(Z x)^2) ≤ 1 := by
  obtain ⟨hlo,hhi⟩ := static_lapse_interval root
  have hz : 0 < Z x := by unfold Z; positivity
  have dz : 0 < 3*(Z x)^2 := by positivity
  have h1 := le_trans (clock_lower_polynomial hx) (N_monotone hx (by positivity) hlo)
  have h2 := N_monotone hx (by linarith) hhi
  have h3 := clock_upper_polynomial hx
  have h4 : (2*(D x)^2)^2 ≤ (Z x)^2 := by gcongr
  have h5 : N x (D x) = 3*(2*(D x)^2)^2 := by unfold N;ring
  constructor
  · apply (le_div_iff₀ dz).2
    linarith
  · apply (div_le_iff₀ dz).2
    rw [h5] at h2
    linarith

theorem both_bounds_sharp :
    N 0 0/(3*(Z 0)^2)=1/3 ∧ N 1 3/(3*(Z 1)^2)=1 := by norm_num [N,D,Z]

theorem reversed_scale_interval {driftSq slopeSq curvature : ℝ}
    (hd : 0 < driftSq) (hs : 0 < slopeSq)
    (h : 1/3 ≤ driftSq*curvature/slopeSq ∧ driftSq*curvature/slopeSq ≤ 1) :
    slopeSq/(3*driftSq) ≤ curvature ∧ curvature ≤ slopeSq/driftSq := by
  obtain ⟨lo,hi⟩ := h
  have h1 := (le_div_iff₀ hs).1 lo
  have h2 := (div_le_iff₀ hs).1 hi
  constructor
  · apply (div_le_iff₀ (by positivity : 0 < 3*driftSq)).2
    nlinarith
  · apply (le_div_iff₀ hd).2
    nlinarith

theorem potential_offset_keeps_slope (V offset slope x : ℝ) :
    HasDerivAt (fun t : ℝ => V+slope*t+offset) slope x := by
  convert (((hasDerivAt_id x).const_mul slope).const_add V).add_const offset using 1 <;> simp

theorem vacuum_shift_geodesic_deviation (tidal L delta length : ℝ) :
    (tidal+(L+delta)/3)*length - (tidal+L/3)*length = delta*length/3 := by ring

/-- Bridge the two horizon flux and lapse equations to the normalized clock response. -/
theorem clock_from_flux_and_lapse {A B F d E u L : ℝ}
    (ha : A ≠ 0) (hb : B ≠ 0) (hd : d ≠ 0) (hl : L ≠ 0)
    (coord : 3*A*u=F*d) (lapse : 4*d*E*L^2=F^2*B^2) :
    3*u^2/(d*L^2) = 4*d^2*E/(3*(A*B)^2) := by
  have sqc : (3*A*u)^2=(F*d)^2 := congrArg (fun z : ℝ => z^2) coord
  field_simp
  linear_combination B^2*sqc-d^2*lapse

/-- At the static geodesic, f=1-V/D. Rationalization retains the double zero at merger. -/
theorem geodesic_lapse_equation {x V L : ℝ} (root : 4*V^3=27*x^2*(1+x)^2)
    (metric : (D x)*L^2=D x-V) :
    4*(D x)*((D x)^2+(D x)*V+V^2)*L^2=(1-x)^2*(1+2*x)^2*(2+x)^2 := by
  have disc := lapse_discriminant x
  change 4*(D x)^3-27*x^2*(1+x)^2=_ at disc
  linear_combination 4*((D x)^2+(D x)*V+V^2)*metric+disc-root

theorem free_fall_horizon_clock {x V L u : ℝ} (hx : 0 ≤ x) (hl : 0 < L)
    (root : 4*V^3=27*x^2*(1+x)^2) (metric : (D x)*L^2=D x-V)
    (coord : 3*(1+x^2)*u=(1-x)*D x) :
    1/3 ≤ 3*u^2/(D x*L^2) ∧ 3*u^2/(D x*L^2) ≤ 1 := by
  have hd : 0 < D x := by unfold D; positivity
  have hlapse := geodesic_lapse_equation root metric
  have form := clock_from_flux_and_lapse (A:=1+x^2) (B:=(1+2*x)*(2+x))
    (ne_of_gt (by positivity)) (ne_of_gt (by positivity)) hd.ne' hl.ne' coord
    (show 4*(D x)*((D x)^2+(D x)*V+V^2)*L^2=(1-x)^2*((1+2*x)*(2+x))^2 by
      rw [hlapse];ring)
  rw [form]
  simpa only [N,Z,mul_assoc] using all_masses_clock_bounds hx root

/-- Linearization of a 4D Jordan-frame action F R/2 + f GB - U - rho,
    with positive scalar kinetic metric. Rows of the reduced Hessian are scaled by F. -/
def dot {n : ℕ} (v w : Fin n → ℝ) : ℝ := ∑ i, v i*w i

theorem contraction_scale {n : ℕ} (v q : Fin n → ℝ) (a : ℝ) :
    dot v (fun i => a*q i) = a*dot v q := by
  unfold dot
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i _
  ring

theorem response_direction {n : ℕ} {F L chi : ℝ} (v q raw : Fin n → ℝ)
    (metric : F*chi=1+L*dot v q) (scalar : ∀ i, raw i=2*q i*chi) (i : Fin n) :
    F*raw i-2*L*q i*dot v q=2*q i := by
  rw [scalar i]
  linear_combination 2*q i*metric

theorem response_identity {n : ℕ} {F L chi : ℝ} (v q raw : Fin n → ℝ)
    (metric : F*chi=1+L*dot v q) (scalar : ∀ i, raw i=2*q i*chi) :
    F*chi=1+L/2*dot v (fun i => F*raw i-2*L*q i*dot v q) := by
  simp only [response_direction v q raw metric scalar, contraction_scale]
  linarith

theorem stable_equilibrium_cannot_screen {n : ℕ} {F L chi : ℝ}
    (v q raw : Fin n → ℝ) (expanding : 0 ≤ L)
    (metric : F*chi=1+L*dot v q) (scalar : ∀ i, raw i=2*q i*chi)
    (stable : 0 ≤ dot v (fun i => F*raw i-2*L*q i*dot v q)) : 1 ≤ F*chi := by
  rw [response_identity v q raw metric scalar]
  nlinarith [mul_nonneg expanding stable]

theorem sub_einstein_implies_negative_direction {n : ℕ} {F L chi : ℝ}
    (v q raw : Fin n → ℝ) (expanding : 0 ≤ L)
    (metric : F*chi=1+L*dot v q) (scalar : ∀ i, raw i=2*q i*chi)
    (screening : F*chi < 1) : dot v (fun i => F*raw i-2*L*q i*dot v q) < 0 := by
  by_contra! h
  linarith [stable_equilibrium_cannot_screen v q raw expanding metric scalar h]

theorem positive_kinetic_after_metric_elimination (norm mixed F : ℝ)
    (hp : 0 < norm) (hf : 0 < F) : 0 < norm + 3/(2*F)*mixed^2 := by positivity

theorem metric_perturbation_elimination (h F qi x v a Ax gA gv : ℝ) (hf : F ≠ 0) :
    gA+3*h*gv+Ax - 12*h*qi*((h*x-v)/(2*F))-3*qi*((h*v-a)/(2*F)) =
    (gA+3*qi*a/(2*F))+3*h*(gv+3*qi*v/(2*F))+(Ax-6*h^2*qi*x/F) := by
  field_simp;ring

theorem scalarized_potential_elimination {c t m y : ℝ}
    (field : c*y=t-m) :
    4*c*(m*y/2+c*y^2/4)=t^2-m^2 := by
  have ht : t=c*y+m := by linarith
  rw [ht];ring

theorem scalarized_zero_offset_unstable {b L lambda F m : ℝ} (hl : 0 < L)
    (hf : 0 < F) (hc : 0 < lambda)
    (zero_offset : b*L^4 = 4*lambda*F*L+m^2) : lambda*F-b*L^3 < 0 := by
  by_contra! h
  nlinarith [mul_nonneg h hl.le, mul_pos (mul_pos hc hf) hl, sq_nonneg m]

theorem stable_scalarized_amplifies {s d : ℝ} (hs : 0 < s) (hd : 0 < d)
    (h : d=1-s) : 1 < 1/d := by
  apply (lt_div_iff₀ hd).2
  linarith

theorem product_trigger_window {eta L m : ℝ} (low : 8*eta*L^2/3 < m)
    (high : m < 8*eta*L^2) : 0 < m-8*eta*L^2/3 ∧ m-8*eta*L^2 < 0 := by
  constructor <;> linarith

theorem differentiated_metric {n : ℕ} (v a b U q : Fin n → ℝ) (F L chi : ℝ)
    (equilibrium : ∀ i, U i=2*L*a i+(8/3)*L^2*b i)
    (mix : ∀ i, q i=a i+(8/3)*L*b i)
    (constraint : F*chi + L*dot v a=1+dot v U) : F*chi=1+L*dot v q := by
  have h : dot v U - L*dot v a=L*dot v q := by
    unfold dot
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro i _
    rw [equilibrium i,mix i]
    ring
  linarith

theorem vacuum_shift_finite_interval (curv : ℝ → ℝ) (a b F : ℝ)
    (hab : a < b) (cont : ContinuousOn curv (Set.Icc a b))
    (diff : DifferentiableOn ℝ curv (Set.Ioo a b))
    (bound : ∀ x ∈ Set.Ioo a b, 1 ≤ F * deriv curv x) :
    b-a ≤ F*(curv b-curv a) := by
  obtain ⟨x,hx,h⟩ := exists_deriv_eq_slope curv hab cont diff
  have res := bound x hx
  rw [h, ← mul_div_assoc] at res
  have := (le_div_iff₀ (sub_pos.mpr hab)).1 res
  linarith

theorem susceptibility_times_instability {S F L P E T : ℝ}
    (hf : F ≠ 0) (hl : L ≠ 0) (ht : T ≠ 0)
    (metric : S=1+L*P) (energy : F*E=2*P) :
    (E/(T*(L/3)))*(S-1)=4*((3/(2*F))*P^2/T) := by
  rw [metric]
  field_simp
  linear_combination 2*L*P*energy

theorem growing_exponent_satisfies_characteristic {s m : ℝ} (hm : 0 ≤ 9-4*m)
    (eq : s=(Real.sqrt (9-4*m)-3)/2) : s^2+3*s+m=0 := by
  rw [eq]
  nlinarith [Real.sq_sqrt hm]

theorem seesaw_offset_response {rho L slope : ℝ} (hl : L ≠ 0)
    (h : 2*L*slope*(rho-L)+L^2*(1-slope)=0) :
    (3*L-2*rho)*slope=L := by
  have e : L*((3*L-2*rho)*slope-L)=0 := by linear_combination -h
  linarith [(mul_eq_zero.mp e).resolve_left hl]

theorem vacuum_to_radiation_conservation (rho delta : ℝ) : rho-delta+delta=rho := by ring

theorem freely_falling_radiation_response (L delta dilution : ℝ) :
    (L-delta+delta*dilution)-L = -delta*(1-dilution) ∧
    (L-delta-delta*dilution)-L = -delta*(1+dilution) := by constructor <;> ring

theorem seesaw_family_keeps_roots {e J C eta : ℝ} (invariant : 3*J^2=8*eta*C) :
    3*(e*J)^2=8*(e^2*eta)*C := by linear_combination e^2*invariant

theorem radiation_negative_vacuum_first_integral (t : ℝ) :
    (Real.cos (2*t)-Real.sin (2*t))^2 +
      (Real.cos (2*t)+Real.sin (2*t))^2 = 2 := by
  nlinarith [Real.sin_sq_add_cos_sq (2*t)]

theorem turnaround_at_pi_over_eight :
    Real.cos (2*(Real.pi/8))-Real.sin (2*(Real.pi/8))=0 ∧
    Real.cos (2*(Real.pi/8))+Real.sin (2*(Real.pi/8))=Real.sqrt 2 := by
  rw [show 2*(Real.pi/8)=Real.pi/4 by ring, Real.cos_pi_div_four, Real.sin_pi_div_four]
  constructor <;> ring

end
end HoleExchange

#print axioms HoleExchange.weyl_extraction
#print axioms HoleExchange.homogeneous_mass_at_moving_radius
#print axioms HoleExchange.smooth_boundary_zero_flux
#print axioms HoleExchange.positive_flux_required
#print axioms HoleExchange.supported_active_mass
#print axioms HoleExchange.dec_reduce
#print axioms HoleExchange.core_lapse_bound
#print axioms HoleExchange.shell_lapse_bound
#print axioms HoleExchange.supported_compactness
#print axioms HoleExchange.compactness_saturating
#print axioms HoleExchange.total_continuity
#print axioms HoleExchange.effective_pressure_convention
#print axioms HoleExchange.same_growth_opposite_accelerations
#print axioms HoleExchange.fixed_point_growth
#print axioms HoleExchange.fixed_point_kinetic_budget
#print axioms HoleExchange.exact_cubic_excludes_positive_dust
#print axioms HoleExchange.example_positive_scaling
#print axioms HoleExchange.frozen_canonical_field
#print axioms HoleExchange.rescale_friedmann
#print axioms HoleExchange.regular_schwarzschild_current
#print axioms HoleExchange.spherical_energy_flux
#print axioms HoleExchange.cosmological_horizon_rate
#print axioms HoleExchange.local_no_cubic
#print axioms HoleExchange.kerr_current
#print axioms HoleExchange.kerr_area_ratio
#print axioms HoleExchange.horizon_balance
#print axioms HoleExchange.drift_unique
#print axioms HoleExchange.two_horizons_no_unsourced_drift
#print axioms HoleExchange.lapse_discriminant
#print axioms HoleExchange.rationalized_lapse
#print axioms HoleExchange.nariai_normalized_coefficient
#print axioms HoleExchange.product_throat_clock
#print axioms HoleExchange.binned_flux_remapping
#print axioms HoleExchange.missing_seed_unique
#print axioms HoleExchange.mass_floor_test
#print axioms HoleExchange.static_lapse_interval
#print axioms HoleExchange.clock_upper_polynomial
#print axioms HoleExchange.clock_lower_polynomial
#print axioms HoleExchange.N_monotone
#print axioms HoleExchange.all_masses_clock_bounds
#print axioms HoleExchange.both_bounds_sharp
#print axioms HoleExchange.reversed_scale_interval
#print axioms HoleExchange.potential_offset_keeps_slope
#print axioms HoleExchange.vacuum_shift_geodesic_deviation
#print axioms HoleExchange.clock_from_flux_and_lapse
#print axioms HoleExchange.geodesic_lapse_equation
#print axioms HoleExchange.free_fall_horizon_clock
#print axioms HoleExchange.contraction_scale
#print axioms HoleExchange.response_direction
#print axioms HoleExchange.response_identity
#print axioms HoleExchange.stable_equilibrium_cannot_screen
#print axioms HoleExchange.sub_einstein_implies_negative_direction
#print axioms HoleExchange.positive_kinetic_after_metric_elimination
#print axioms HoleExchange.metric_perturbation_elimination
#print axioms HoleExchange.scalarized_potential_elimination
#print axioms HoleExchange.scalarized_zero_offset_unstable
#print axioms HoleExchange.stable_scalarized_amplifies
#print axioms HoleExchange.product_trigger_window
#print axioms HoleExchange.differentiated_metric
#print axioms HoleExchange.vacuum_shift_finite_interval
#print axioms HoleExchange.susceptibility_times_instability
#print axioms HoleExchange.growing_exponent_satisfies_characteristic
#print axioms HoleExchange.seesaw_offset_response
#print axioms HoleExchange.vacuum_to_radiation_conservation
#print axioms HoleExchange.freely_falling_radiation_response
#print axioms HoleExchange.seesaw_family_keeps_roots
#print axioms HoleExchange.radiation_negative_vacuum_first_integral
#print axioms HoleExchange.turnaround_at_pi_over_eight
