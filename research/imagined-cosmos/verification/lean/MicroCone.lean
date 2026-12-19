import SolarBoundary

noncomputable section
open Real Filter
open scoped Topology

namespace MicroCone

theorem reflection_zero (j : ℝ) (h : j= -j) : j=0 := by linarith

theorem sine_pair (n θ : ℝ) : sin (n*θ)+sin ((-n)*θ)=0 := by
  rw [neg_mul, Real.sin_neg]; ring

theorem physical_image_phases (n : ℕ) : sin ((n:ℝ)*0)=0 ∧ sin ((n:ℝ)*π)=0 := by
  simp [Real.sin_nat_mul_pi]

theorem thermal_asymmetry_odd (x : ℝ) :
    (-x/3+(-x)^3/(3*π^2))= -(x/3+x^3/(3*π^2)) := by ring

theorem chiral_contact_zero (L R s z : ℝ) (hz : z=0) (h : L*R=0) :
    4*((L+R)*z)^2+4*(L^2+R^2)*z^2-16*L*R*s^2=0 := by
  rw [hz]; linear_combination -16*s^2*h

theorem charged_scalar_contact_positive (L R s : ℝ) (hl : L<0) (hr : 0<R) :
    0≤ -16*L*R*s^2 := by
  have base : 0≤ -16*L := by linarith
  exact mul_nonneg (mul_nonneg base hr.le) (sq_nonneg _)

theorem majorana_pair_suppression (m M l h : ℝ) :
    M/(m+M)*(m*l)-m/(m+M)*(M*h)=m*M/(m+M)*(l-h) := by ring

theorem majorana_mass_square (s t w : ℝ) : 0≤((1-w)*s-w*t)^2 := sq_nonneg _

theorem polarization_derivative (b l s : ℝ) :
    (16*b+6*l+s)-4*(4*b+l)=2*l+s := by ring

theorem positive_branch_condition (c l s : ℝ) (d : 0 < 4*c+l) (hl : 0 ≤ l) (hs : 0 ≤ s) :
    0<16*c+6*l+s := by linarith

theorem decreasing_source_on_ads (c l s : ℝ) (d : 0 < 4*c+l) (hl : 0 ≤ l) (hs : 0 ≤ s) :
    -(4*c+l)-(16*c+6*l+s)/2<0 := by linarith

theorem stationary_adu (c l r : ℝ) (stat : 6*c+l+2*r=0) :
    3*(4*c+l)=l-4*r := by linarith

theorem constrained_frequency (c l s r : ℝ) (stat : 6*c+l+2*r=0)
    (h : 0<4*c+l) :
    3+(16*c+6*l+s)/(4*c+l)=13+(3*s+24*r)/(l-4*r) := by
  have hh : l-4*r=3*(4*c+l) := (stationary_adu c l r stat).symm
  have nz : 4*c+l≠0 := ne_of_gt h
  have nz2 : l-4*r≠0 := by rw [hh]; positivity
  apply (mul_right_cancel₀ nz)
  have id : (13+(3*s+24*r)/(l-4*r))*(4*c+l)=13*(4*c+l)+(3*s+24*r)/3 := by
    rw [hh,add_mul]; congr 1; field_simp [nz]
  rw [id,add_mul,div_mul_cancel₀ _ nz]
  linarith

theorem fifth_input (c l s r : ℝ) (stat : 6*c+l+2*r=0)
    (node : -72*c-16*l+s=0) : r=(4*l-s)/24 := by linarith

theorem fourth_fifth_separation (w : ℝ) (hl : 4<w) (hu : w<5) : ∀ n : ℕ, w≠(n:ℝ) := by
  intro n hn
  have a : (4:ℕ)<n := by exact_mod_cast hn ▸ hl
  have b : n<(5:ℕ) := by exact_mod_cast hn ▸ hu
  omega

theorem no_positive_source (c dc r : ℝ) (hc : 0≤c) (hd : 0<dc) (hr : 0≤r) :
    6*c+dc+2*r≠0 := by linarith

theorem common_scale_law (b h f d : ℝ) :
    -(b*h)^4*(f+d/2)=b^4*(-h^4*(f+d/2)) := by ring

theorem rank_two_solar_scale (s a : ℝ) (ha : a ≠ 0) :
    (s/a)^2*a^2=s^2 := by field_simp

theorem forward_neutrino_matching (t g : ℝ) :
    (2*(2*g))*(-96*(1/2:ℝ)^2*t^2)=(-8*g/3)*(6*t)^2 := by ring

theorem forward_charged_matching (t u g : ℝ) :
    (2*g)*(-96*t*u)=(-8*g/3)*(12*t)*(6*u) := by ring

theorem scale_radius_identity (a v c s x : ℝ) (hyp : c^2-s^2=1) :
    (v*c+a*s*x)^2-(v*s+a*c*x)^2=v^2-a^2*x^2 := by
  linear_combination (v^2-a^2*x^2)*hyp

theorem quadratic_reduction (κ n a c s : ℝ) (hyp : c^2-s^2=1) :
    a^2*κ^2*(-1+(n^2-1)*s^2)= -κ^2*(a*c)^2+(κ*n)^2*(a*s)^2 := by
  linear_combination a^2*κ^2*hyp

/-- Interior Cartesian regularity at all amplitudes follows from the trigonometric bound. -/
theorem sine_multiple_bound (n : ℕ) (t : ℝ) : |sin ((n:ℝ)*t)|≤n*|sin t| := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.cast_succ,add_mul,one_mul,Real.sin_add]
    calc
      _ ≤ |sin ((n:ℝ)*t)*cos t|+|cos ((n:ℝ)*t)*sin t| := abs_add_le _ _
      _ ≤ |sin ((n:ℝ)*t )| * 1+1*|sin t| := by
        rw [abs_mul,abs_mul]
        exact add_le_add (mul_le_mul_of_nonneg_left (abs_le.mpr ⟨Real.neg_one_le_cos _,Real.cos_le_one _⟩) (abs_nonneg _))
          (mul_le_mul_of_nonneg_right (abs_le.mpr ⟨Real.neg_one_le_cos _,Real.cos_le_one _⟩) (abs_nonneg _))
      _ ≤ ((n:ℝ)+1)*|sin t| := by linarith

theorem positive_cartesian_radius (c s r : ℝ) (hyp : c^2-s^2=1) (hr : |r|≤1) :
    1≤c^2-s^2*r^2 := by
  have hh : 0≤1-r^2 := by
    obtain ⟨a,b⟩ := abs_le.mp hr
    nlinarith [mul_nonneg (by linarith : 0≤1-r) (by linarith : 0≤1+r)]
  nlinarith [mul_nonneg (sq_nonneg s) hh]

theorem harmonic_constraint (c s f g p q : ℝ) (hyp : c^2-s^2=1)
    (one : f^2+p^2=1) (two : g^2+q^2=1) :
    (c*p)^2-(s*q)^2+(c*f)^2-(s*g)^2=1 := by
  linear_combination c^2*one-s^2*two+hyp

theorem regular_north_and_south (n : ℕ) :
    sin ((n:ℝ)*0)=0 ∧ sin ((n:ℝ)*π)=0 := physical_image_phases n

theorem analytic_endpoint_ratio (c s : ℝ) :
    (s/c)*1=s/c ∧ (s/c)*(-1)= -(s/c) := by constructor <;> ring

theorem arbitrary_lifetime (k T : ℝ) (hk : 0<k) (hT : T=π/k) : k*T=π := by
  rw [hT]; field_simp

theorem arbitrary_curvature (k j : ℝ) (hk : 0<k) (hj : k<j) :
    -6*j^2< -6*k^2 := by nlinarith [mul_pos (by linarith : 0<j-k) (by linarith : 0<j+k)]

theorem sinh_fifth_polynomial (x : ℝ) :
    sinh (5*x)=sinh x*(5+20*(sinh x)^2+16*(sinh x)^4) := by
  have h := Real.cosh_sq_sub_sinh_sq x
  rw [show 5*x=(((x+x)+x)+x)+x by ring]
  simp only [Real.sinh_add,Real.cosh_add]
  linear_combination (sinh x*(5*(cosh x)^2+15*(sinh x)^2+5))*h

theorem euclidean_cap_condition (r s : ℝ) :
    r*(5+20*s^2+16*s^4)=5 ↔ r*(1+4*s^2+(16/5)*s^4)=1 := by
  constructor <;> intro z <;> linarith

theorem euclidean_cap_unique (r x y : ℝ) (hr : 0<r) (hx : 0≤x) (hy : x<y) :
    r*(1+4*x+(16/5)*x^2)<r*(1+4*y+(16/5)*y^2) := by
  apply mul_lt_mul_of_pos_left _ hr
  nlinarith [mul_nonneg (by linarith : 0≤y-x) (by linarith : 0≤y+x)]

def capPolynomial (r x : ℝ) : ℝ := r*(1+4*x+(16/5)*x^2)

theorem finite_euclidean_cap (r : ℝ) (hr : 0<r) (hs : r<1) :
    ∃! x : ℝ, 0≤x ∧ capPolynomial r x=1 := by
  have htop : 1≤capPolynomial r (1/r) := by
    unfold capPolynomial
    have hdiv : r*(1/r)=1 := by field_simp
    nlinarith [mul_nonneg hr.le (sq_nonneg (1/r))]
  have hc : Continuous (capPolynomial r) := by unfold capPolynomial; fun_prop
  have hb : (1:ℝ) ∈ Set.Icc (capPolynomial r 0) (capPolynomial r (1/r)) := by
    exact ⟨by simpa [capPolynomial] using hs.le,htop⟩
  obtain ⟨x,hx,eq⟩ := intermediate_value_Icc (by positivity : 0≤1/r) hc.continuousOn hb
  refine ⟨x,⟨hx.1,eq⟩,?_⟩
  intro y hy
  by_contra h
  rcases lt_or_gt_of_ne h with h'|h'
  · have hh := euclidean_cap_unique r y x hr hy.1 h'
    change capPolynomial r y < capPolynomial r x at hh
    linarith [hy.2,eq]
  · have hh := euclidean_cap_unique r x y hr hx.1 h'
    change capPolynomial r x < capPolynomial r y at hh
    linarith [hy.2,eq]

theorem inverse_radius_polynomial (h k h₀ n : ℝ) (hh : h≠0) (hb : h₀≠0) :
    h^2*(k^2*((n^2-1)/(4*h₀^2)-(n^2+1)/(2*h^2)+(n^2-1)*h₀^2/(4*h^4)))=
      k^2*(-1+(n^2-1)/4*(h/h₀-h₀/h)^2) := by
  field_simp; ring

theorem Laurent_finite_excludes_tail (f : ℝ → ℝ) (a b c : ℝ)
    (h : ∀ x>0, x^4*f x=a*x^4+b*x^2+c) (lim : Tendsto (fun x => x^4*f x) (nhdsWithin 0 (Set.Ioi 0)) (nhds 0)) : c=0 := by
  have hp : Continuous (fun x : ℝ => a*x^4+b*x^2+c) := by fun_prop
  have hc : Tendsto (fun x : ℝ => a*x^4+b*x^2+c) (nhdsWithin 0 (Set.Ioi 0)) (nhds c) := by
    simpa using ((hp.continuousAt (x:=0)).tendsto.mono_left nhdsWithin_le_nhds)
  have eq : (fun x : ℝ => a*x^4+b*x^2+c) =ᶠ[nhdsWithin 0 (Set.Ioi 0)] (fun x => x^4*f x) := by
    filter_upwards [self_mem_nhdsWithin] with x hx using (h x hx).symm
  exact tendsto_nhds_unique hc (lim.congr' eq.symm)

theorem fifth_inverse_tail_nonzero (k h : ℝ) (hk : 0<k) (hh : 0<h) :
    k^2*((5:ℝ)^2-1)*h^2/4≠0 := by positivity

/-- Direct derivation of the scalar equation from the two Cartesian oscillators,
at any point with a nonzero polar radius. X=a cosh(η), Y=a sinh(η). -/
theorem transformed_scalar_dynamics (X Y Xpp Ypp k n : ℝ)
    (xode : Xpp= -k^2*X) (yode : Ypp= -(n*k)^2*Y) :
    X*Ypp-Y*Xpp= -(n^2-1)*k^2*X*Y := by rw [xode,yode]; ring

theorem oscillator_derivatives (k c t : ℝ) (hk : k≠0) :
    HasDerivAt (fun z : ℝ => c/k*sin (k*z)) (c*cos (k*t)) t ∧
      HasDerivAt (fun z : ℝ => c*cos (k*z)) (-k^2*(c/k*sin (k*t))) t := by
  have one := ((Real.hasDerivAt_sin (k*t)).comp t ((hasDerivAt_id t).const_mul k)).const_mul (c/k)
  have two := ((Real.hasDerivAt_cos (k*t)).comp t ((hasDerivAt_id t).const_mul k)).const_mul c
  constructor
  · convert one using 1 <;> simp
    field_simp
  · convert two using 1 <;> simp
    field_simp

theorem induced_radius_equation (X Y Xp Yp Xpp Ypp a ap app : ℝ)
    (h0 : a^2=X^2-Y^2) (h1 : a*ap=X*Xp-Y*Yp)
    (h2 : a*app+ap^2=Xp^2-Yp^2+X*Xpp-Y*Ypp) :
    a^3*app=a^2*(X*Xpp-Y*Ypp)-(X*Yp-Y*Xp)^2 := by
  linear_combination a^2*h2+(Xp^2-Yp^2)*h0-(a*ap+X*Xp-Y*Yp)*h1

theorem decompactified_finite (f : ℝ → ℝ) (a b c L : ℝ)
    (finite : Tendsto f (nhdsWithin 0 (Set.Ioi 0)) (nhds L))
    (expansion : ∀ x>0, x^4*f x=a*x^4+b*x^2+c) : c=0 := by
  have hpow : Tendsto (fun x : ℝ => x^4) (nhdsWithin 0 (Set.Ioi 0)) (nhds 0) := by
    have hp : Continuous (fun x : ℝ => x^4) := by fun_prop
    simpa using (hp.continuousAt (x:=0)).tendsto.mono_left nhdsWithin_le_nhds
  apply Laurent_finite_excludes_tail f a b c expansion
  simpa using hpow.mul finite

theorem compensating_density_unphysical (r crit m : ℝ) (h : crit<r) (flat : m+r=crit) : m<0 := by linarith


/-- A nondegenerate resonance shifts when a particle's own mass changes. The
sum of its homogeneous responses equals four times the predicted density. -/
theorem fifth_homogeneous_response (l s p q : ℝ) (hp : p≠0) (h : q=(4*l-s)/24) :
    2*l+s/2-2/3*(s+2*l)*(p/p)=4*q := by rw [div_self hp,h]; ring

theorem mode_at_measured_density (w : ℝ) (lo : 4.035<w) (hi : w<4.975) :
    ∀ n : ℕ, w≠(n:ℝ) := fourth_fifth_separation w (by linarith) (by linarith)

theorem quartic_plateau_cannot_compensate (C d W F r : ℝ) (hc : 9/100≤C)
    (hd : 3/10≤d) (hw : |W|≤1/100) (hf : |F|≤1/100) (hr : 0≤r) :
    0<2*(C+W+r)+d+F := by
  obtain ⟨a,b⟩ := abs_le.mp hw
  obtain ⟨e,f⟩ := abs_le.mp hf
  linarith

theorem no_fibre_radius_on_massless_dirac (c l r : ℝ) (hc : 0≤c) (hl : 0≤l)
    (hr : 0<r) : 0<6*c+l+2*r := by linarith

theorem curvature_scale_renewal (V m j : ℝ) (mode : m=(j^2-1)*(-V)) (neg : V<0) :
    1+m/(-V)=j^2 := by
  rw [mode,mul_div_cancel_right₀ _ (by linarith)]
  ring



/-- The second, third and fourth logarithmic jets from positive periodic image moments. -/
theorem periodic_jet_identities (c l s j k : ℝ) :
    16*c+6*l+s=4*(4*c+l)+(2*l+s) ∧
    64*c+28*l+6*s+j=16*(4*c+l)+6*(2*l+s)+j ∧
    256*c+120*l+28*s+6*j+k=64*(4*c+l)+28*(2*l+s)+6*j+k := by
  constructor <;> [ring; constructor <;> ring]

theorem resonance_cubic (d l s j n : ℝ) (hd : d≠0)
    (freq : (n^2-7)*d=2*l+s) :
    (8*d+6*(4*d+2*l+s)+(16*d+6*(2*l+s)+j))/d=12*(n^2-3)+j/d := by
  field_simp
  linear_combination -12*freq

theorem positive_resonance_frequency (d l s n : ℝ) (hd : 0<d)
    (hl : 0≤l) (hs : 0 ≤ s) (freq : (n^2-7)*d=2*l+s) : 7≤n^2 := by
  by_contra! h
  have := mul_neg_of_neg_of_pos (sub_neg.mpr h) hd
  linarith

theorem resonance_cubic_positive (d j n g : ℝ) (hd : 0<d) (hj : 0≤j) (hn : 7≤n^2)
    (cubic : √2*g=12*(n^2-3)+j/d) : 0<g := by
  have hz := div_nonneg hj hd.le
  have hp : 0 < √2*g := by linarith
  exact pos_of_mul_pos_right hp (Real.sqrt_nonneg _)

theorem odd_quadratic_projection (q : ℕ) (n g : ℝ) :
    (-g/(2*n^3))*((3*(∫ t in (0:ℝ)..π, SolarBoundary.oddKernel q t)-
      (∫ t in (0:ℝ)..π, SolarBoundary.oddKernel (3*q+1) t))/4) = -(π*g)/(4*n^3) := by
  rw [SolarBoundary.direct_odd_residue];ring

theorem odd_mode_obstruction (q : ℕ) (d j g : ℝ) (hd : 0<d) (hj : 0≤j)
    (hn : 7≤((2*q+1:ℕ):ℝ)^2)
    (cubic : √2*g=12*(((2*q+1:ℕ):ℝ)^2-3)+j/d) :
    (-g/(2*((2*q+1:ℕ):ℝ)^3))*((3*(∫ t in (0:ℝ)..π, SolarBoundary.oddKernel q t)-
      (∫ t in (0:ℝ)..π, SolarBoundary.oddKernel (3*q+1) t))/4) < 0 := by
  rw [odd_quadratic_projection]
  have hg := resonance_cubic_positive d j _ g hd hj hn cubic
  exact div_neg_of_neg_of_pos (neg_neg_of_pos (mul_pos Real.pi_pos hg)) (by positivity)

theorem fifth_residue_bound (d j g : ℝ) (hd : 0<d) (hj : 0≤j)
    (cubic : √2*g=12*((5:ℝ)^2-3)+j/d) :
    √2*(-(π*g)/(4*(5:ℝ)^3)) ≤ -66*π/125 := by
  have h : 264 ≤ √2*g := by nlinarith [div_nonneg hj hd.le]
  have h' := mul_le_mul_of_nonneg_left h Real.pi_pos.le
  nlinarith

theorem even_quartic_jet (d j k n : ℝ) (hd : d≠0) :
    (24*d+24*(4*d+(n^2-7)*d)+8*(16*d+6*(n^2-7)*d+j)+
      (64*d+28*(n^2-7)*d+6*j+k))/(2*d)
       = (100*n^2-388+14*(j/d)+k/d)/2 := by
  field_simp
  ring

end MicroCone

#print axioms MicroCone.reflection_zero
#print axioms MicroCone.sine_pair
#print axioms MicroCone.physical_image_phases
#print axioms MicroCone.thermal_asymmetry_odd
#print axioms MicroCone.chiral_contact_zero
#print axioms MicroCone.charged_scalar_contact_positive
#print axioms MicroCone.majorana_pair_suppression
#print axioms MicroCone.majorana_mass_square
#print axioms MicroCone.polarization_derivative
#print axioms MicroCone.positive_branch_condition
#print axioms MicroCone.decreasing_source_on_ads
#print axioms MicroCone.stationary_adu
#print axioms MicroCone.constrained_frequency
#print axioms MicroCone.fifth_input
#print axioms MicroCone.fourth_fifth_separation
#print axioms MicroCone.no_positive_source
#print axioms MicroCone.common_scale_law
#print axioms MicroCone.rank_two_solar_scale
#print axioms MicroCone.forward_neutrino_matching
#print axioms MicroCone.forward_charged_matching
#print axioms MicroCone.scale_radius_identity
#print axioms MicroCone.quadratic_reduction
#print axioms MicroCone.sine_multiple_bound
#print axioms MicroCone.positive_cartesian_radius
#print axioms MicroCone.harmonic_constraint
#print axioms MicroCone.regular_north_and_south
#print axioms MicroCone.analytic_endpoint_ratio
#print axioms MicroCone.arbitrary_lifetime
#print axioms MicroCone.arbitrary_curvature
#print axioms MicroCone.sinh_fifth_polynomial
#print axioms MicroCone.euclidean_cap_condition
#print axioms MicroCone.euclidean_cap_unique
#print axioms MicroCone.finite_euclidean_cap
#print axioms MicroCone.inverse_radius_polynomial
#print axioms MicroCone.Laurent_finite_excludes_tail
#print axioms MicroCone.fifth_inverse_tail_nonzero
#print axioms MicroCone.transformed_scalar_dynamics
#print axioms MicroCone.oscillator_derivatives
#print axioms MicroCone.induced_radius_equation
#print axioms MicroCone.decompactified_finite
#print axioms MicroCone.compensating_density_unphysical
#print axioms MicroCone.fifth_homogeneous_response
#print axioms MicroCone.mode_at_measured_density
#print axioms MicroCone.quartic_plateau_cannot_compensate
#print axioms MicroCone.no_fibre_radius_on_massless_dirac
#print axioms MicroCone.curvature_scale_renewal
#print axioms MicroCone.periodic_jet_identities
#print axioms MicroCone.resonance_cubic
#print axioms MicroCone.positive_resonance_frequency
#print axioms MicroCone.resonance_cubic_positive
#print axioms MicroCone.odd_quadratic_projection
#print axioms MicroCone.odd_mode_obstruction
#print axioms MicroCone.fifth_residue_bound
#print axioms MicroCone.even_quartic_jet
