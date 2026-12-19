import Mathlib
noncomputable section
open Set Filter
namespace PrimordialCurrent

theorem current_velocity (Kv Bv H Hs J : ℝ) (flat : Kv+3*Hs*Bv=0)
    (flux : J=Kv+3*H*Bv) : J=3*(H-Hs)*Bv := by
  linear_combination flux+flat

theorem shift_energy (s j t e W : ℝ) (width : W=2*e) :
    (4*(s/2-e*t^2))*(j/2)-(-2*e+4*e*t)=s*j+W-W*(j*t^2+2*t) := by
  rw [width];ring

theorem exact_local_background (s T m r j t W h : ℝ)
    (clock : h=1+j*t)
    (energy : h^2=T+m+r+s*j+W-W*(j*t^2+2*t)) :
    (j+W)*(h^2-1)=j*(m+r+T-1+s*j+W) := by
  have h2 : h^2-1=j*(j*t^2+2*t) := by rw [clock];ring
  linear_combination j*energy+W*h2

theorem vacuum_response (j W D : ℝ) (eqn : (j+W)*D=j)
    (hj : 0<j) (hw : 0<W) : 0<D ∧ D<1 := by
  have p : 0<j+W:=by linarith
  constructor
  · exact pos_of_mul_pos_right (by linarith only [eqn,hj] : 0<(j+W)*D) p.le
  · apply (mul_lt_mul_iff_right₀ p).mp
    nlinarith only [eqn,hw]

theorem compensated_response (j W Y dY dj : ℝ)
    (eqn : (j+W)*dY+dj*Y=dj*(j+W)*Y/j) (hj : j≠0) :
    j*(j+W)*dY=W*Y*dj := by
  field_simp at eqn
  linear_combination eqn

theorem matter_clock_relabel (m j W T s k : ℝ) :
    (m+s*(1-k)*j)+s*(k*j)=m+s*j ∧ (T+(1-k)*W)-1+k*W=T-1+W ∧
     k*W*j=W*(k*j) := by constructor <;> [ring; constructor <;> ring]

theorem measured_combinations (a b c d : ℝ)
    (e1 : a+b+c+d=0) (e2 : 64*a+16*b+8*c+d=0)
    (e3 : 729*a+81*b+27*c+d=0) (e4 : 4096*a+256*b+64*c+d=0) :
    a=0 ∧ b=0 ∧ c=0 ∧ d=0 := by
  exact ⟨by linarith,by linarith,by linarith,by linarith⟩

theorem background_difference (r x A B D K L P : ℝ) :
    (r*x^4+A*x^3+B)*(x^3+P)-(r*x^4+K*x^3+L)*(x^3+D)=
    (A-K)*x^6+r*(P-D)*x^4+(B-L+A*P-K*D)*x^3+B*P-L*D := by ring

theorem coefficient_identifiability (r A B D K L P : ℝ) (hr : r≠0)
    (b : r*(P-D)=0) (a : A-K=0) (c : B-L+A*P-K*D=0) :
    A=K ∧ B=L ∧ D=P := by
  have eqd : P=D:= sub_eq_zero.mp ((mul_eq_zero.mp b).resolve_left hr)
  have eqa:=sub_eq_zero.mp a
  subst P;subst K
  exact ⟨rfl,by linarith,rfl⟩

theorem entropy_gauge_invariant (dc dj H time : ℝ) :
    (dj+3*H*time)-(dc+3*H*time)=dj-dc := by ring

theorem particle_flux_difference (dc dj V Vc L dp K T : ℝ)
    (current : dj= -T-K*(V-L*dp)) (material : dc= -T-K*Vc) :
    dj-dc= -K*(V-Vc-L*dp) := by
  rw [current,material];ring

theorem velocity_solve (A xi dP P L T k F : ℝ) (hA : A≠0)
    (charge : F=A*(dP+xi*P)+L*(T+k*P)) :
    dP=(F-L*(T+k*P))/A-xi*P := by
  field_simp
  linear_combination -charge

theorem hamiltonian_pivot (T D u E k eta J L F Q V A w : ℝ)
    (density : u=J*(F+w*(F-L*(T+Q*V))/A))
    (ham : T=k*eta+3*(D+u)/(2*E)) (he : E≠0) (ha : A≠0) :
    (2*E*A+3*J*w*L)*T=2*E*A*k*eta+3*A*(D+J*F)+3*J*w*(F-L*Q*V) := by
  field_simp at density ham
  linear_combination A*ham+3*density

theorem finite_entropy_amplitude (A S p : ℝ) (ha : A≠0)
    (indicial : 2*A*p= -2*A*p+S) : p=S/(4*A) := by
  field_simp
  linarith only [indicial, mul_comm A p]

theorem adiabatic_amplitude (A h p : ℝ) (ha : A≠0)
    (indicial : 4*A*p= -2*A*p-h/2-h/3) : p= -5*h/(36*A) := by
  field_simp
  linarith only [indicial, mul_comm A p]

theorem regular_scalar_velocity (p2 p4 : ℝ) :
    (2*p2+4*p4)+2*(p2+p4)=4*p2+6*p4 := by ring

theorem charge_log_coefficient (q x C : ℝ) (k : q≠0) (slope : C= -q^2*x)
    (regular : C=0) : x=0 := by
  rw [regular] at slope
  rcases mul_eq_zero.mp slope.symm with h|h
  · exact False.elim ((neg_ne_zero.mpr (pow_ne_zero 2 k)) h)
  · exact h

theorem bounded_primitive (F dF : ℝ → ℝ) (B d : ℝ) (b0 : 0≤B) (dp : 0<d)
    (deriv : ∀ x:ℝ, HasDerivAt F (dF x) x) (uniform : ∀ x≤0, |F x|≤B)
    (slope : ∀ x≤0, d≤dF x) : False := by
  let t := -(2*B+1)/d
  have ht : t<0:=div_neg_of_neg_of_pos (by linarith) dp
  have ct : ContinuousOn F (Icc t 0) := (continuous_iff_continuousAt.2
    (fun x => (deriv x).continuousAt)).continuousOn
  obtain ⟨x,hx,h⟩:=exists_hasDerivAt_eq_slope F dF ht ct (fun x _ => deriv x)
  have hft:=(abs_le.mp (uniform t ht.le)).1
  have a0:=(abs_le.mp (uniform 0 le_rfl)).2
  have hs:=slope x hx.2.le
  have mult:=mul_le_mul_of_nonneg_right hs (sub_nonneg.mpr ht.le)
  have eqn:=(eq_div_iff (sub_ne_zero.mpr ht.ne')).1 h
  have ratio : d*(0-t)=2*B+1 := by dsimp [t];field_simp;ring
  linarith only [mult,eqn,ratio,hft,a0]

theorem neutrino_coefficients (R : ℝ) (hr : 0≤R) :
    let E:= -(5+4*R)/(12*(15+4*R))
    let g:ℝ:= -1/36
    let n:= -(23+4*R)/(36*(15+4*R))
    let sig:=2/(3*(15+4*R))
    E=(1-R)*g+R*n ∧ 3*n= -1/12-sig ∧ 2*sig=2*(1+12*E)/15 := by
  dsimp
  have h : (15+4*R)≠0 := by positivity
  constructor
  · field_simp;ring
  · constructor <;> field_simp <;> ring

theorem entropy_radiation_metric (h A S : ℝ)
    (ham : h/2=3*(-2*h/3+A*S)/2) : h=A*S := by linarith

theorem fixed_material_lifts_relabel (s j k : ℝ) (hs : s≠0) (hj : j≠0)
    (material : s*(1-k)*j=0) : k=1 := by
  have p:=(mul_eq_zero.mp material).resolve_right hj
  have q:=(mul_eq_zero.mp p).resolve_left hs
  linarith

theorem absolute_scale_free (A B h alpha : ℝ) (ha : alpha≠0)
    (curve : A=h*B) : A=(h/alpha)*(alpha*B) := by rw [curve];field_simp

theorem freely_falling_response (j W : ℝ) (hj : j+W≠0) :
    j/(j+W)-3*j*W/(2*(j+W)^2)=j*(j-W/2)/(j+W)^2 := by field_simp;ring

theorem opposite_tidal_response (j W : ℝ) (hj : 0<j) (crossing : j<W/2) :
    j*(j-W/2)/(j+W)^2<0 := by
  apply div_neg_of_neg_of_pos (mul_neg_of_pos_of_neg hj (sub_neg.mpr crossing))
  exact sq_pos_of_pos (by linarith)
end PrimordialCurrent

#print axioms PrimordialCurrent.current_velocity
#print axioms PrimordialCurrent.shift_energy
#print axioms PrimordialCurrent.exact_local_background
#print axioms PrimordialCurrent.vacuum_response
#print axioms PrimordialCurrent.compensated_response
#print axioms PrimordialCurrent.matter_clock_relabel
#print axioms PrimordialCurrent.measured_combinations
#print axioms PrimordialCurrent.background_difference
#print axioms PrimordialCurrent.coefficient_identifiability
#print axioms PrimordialCurrent.entropy_gauge_invariant
#print axioms PrimordialCurrent.particle_flux_difference
#print axioms PrimordialCurrent.velocity_solve
#print axioms PrimordialCurrent.hamiltonian_pivot
#print axioms PrimordialCurrent.finite_entropy_amplitude
#print axioms PrimordialCurrent.adiabatic_amplitude
#print axioms PrimordialCurrent.regular_scalar_velocity
#print axioms PrimordialCurrent.charge_log_coefficient
#print axioms PrimordialCurrent.bounded_primitive
#print axioms PrimordialCurrent.neutrino_coefficients
#print axioms PrimordialCurrent.entropy_radiation_metric
#print axioms PrimordialCurrent.fixed_material_lifts_relabel
#print axioms PrimordialCurrent.absolute_scale_free

#print axioms PrimordialCurrent.freely_falling_response
#print axioms PrimordialCurrent.opposite_tidal_response
